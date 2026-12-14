import pytest
from lcaa.continuous import HoldProblem, Interval as I, StateBox as S
from lcaa.continuous.observations import CommandSegment as C, Measurement as M, prepare_observed_problem
from lcaa.continuous.shield import select


def template():
    return HoldProblem(S(I(2, 2), I(-2, -2)), S(I(0, 10), I(-5, 5)), I(0, 0), I(-4, 4), 0, "3/4")


def test_latency_changes_the_required_intervention():
    p = template()
    assert select(p, [0, 4]).status == "accepted"
    prepared = prepare_observed_problem(p, M(0, 2, -2, 0, 0), "1/2", [C(0, "1/2", 0)], 1)
    assert prepared["status"] == "ready"
    current = HoldProblem.from_dict(prepared["problem"])
    assert current.initial.position == I(1, 1)
    assert select(current, [0, 4]).status == "filtered"


def test_measurement_errors_propagate_instead_of_becoming_point_estimates():
    result = prepare_observed_problem(template(), M(0, 2, -2, "1/10", "1/5"),
                                      "1/2", [C(0, "1/2", 0)], 1)
    assert HoldProblem.from_dict(result["problem"]).initial.position == I("4/5", "6/5")


def test_stale_future_or_incomplete_history_is_rejected():
    cases = [(M(0, 2, -2, 0, 0), "1/2", [], 1),
             (M(0, 2, -2, 0, 0), "1/2", [C("1/4", "1/2", 0)], 1),
             (M(0, 2, -2, 0, 0), "1/2", [C(0, "1/2", 0)], "1/4"),
             (M(1, 2, -2, 0, 0), 0, [], 1)]
    for measurement, now, history, age in cases:
        assert prepare_observed_problem(template(), measurement, now, history, age)["status"] == "rejected"


def test_piecewise_commands_are_composed_and_recorded():
    result = prepare_observed_problem(template(), M(0, 5, 0, 0, 0), 1,
                                      [C(0, "1/2", 1), C("1/2", 1, -1)], 1)
    state = HoldProblem.from_dict(result["problem"]).initial
    assert state == S(I("21/4", "21/4"), I(0, 0))
    assert len(result["history"]) == 2


def test_invalid_error_bounds_and_unsafe_history_cannot_authorize_a_command():
    for error in (-1, True, 0.1):
        with pytest.raises(ValueError): M(0, 2, -2, error, 0)
    result = prepare_observed_problem(template(), M(0, 2, -2, 0, 0), 1, [C(0, 1, -4)], 1)
    assert result["status"] == "rejected" and result["problem"] is None
