from dataclasses import replace
import pytest
from lcaa.continuous import HoldProblem, Interval as I, StateBox as S
from lcaa.continuous.checker import verify
from lcaa.continuous.shield import select


def approaching():
    return HoldProblem(S(I(1, 1), I(-2, -2)), S(I(0, 10), I(-5, 5)), I(0, 0), I(-4, 4), 0, 1)


def test_filter_selects_smallest_intervention_and_retains_rejected_candidates():
    result = select(approaching(), [0, 2, 4])
    assert result.status == "filtered" and result.control == 2
    assert result.candidates[0]["check"]["status"] == "unsafe"
    assert verify(result.problem, result.certificate).status == "verified"
    accepted = select(replace(approaching(), control=2), [0, 2, 4])
    assert accepted.status == "accepted"


def test_blocked_is_not_a_fabricated_safe_hold():
    result = select(approaching(), [0, 1])
    assert result.status == "blocked" and result.control is None and result.certificate is None
    assert all(row["check"]["status"] == "unsafe" for row in result.candidates)


def test_tie_break_and_actuator_limit_are_deterministic():
    p = replace(approaching(), initial=S(I(5, 5), I(0, 0)), actuator=I(-1, 1))
    assert select(p, [1, -1]).control == -1
    assert select(p, [2, 3]).status == "blocked"


@pytest.mark.parametrize("candidates", [[], [True], [0.0], [0, 0], list(range(129))])
def test_invalid_candidate_menus_fail(candidates):
    with pytest.raises(ValueError): select(approaching(), candidates)


def test_planner_cannot_smuggle_an_unsafe_claim(monkeypatch):
    from lcaa.continuous.certificates import certify
    def forged(problem):
        proof = certify(problem)
        proof["claims"]["status"] = "verified"
        return proof
    monkeypatch.setattr("lcaa.continuous.shield.certify", forged)
    with pytest.raises(RuntimeError): select(approaching(), [0])
