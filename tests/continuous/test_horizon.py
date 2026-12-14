from dataclasses import replace
from fractions import Fraction as F
import pytest
from lcaa.continuous import HoldProblem, Interval as I, StateBox as S
from lcaa.continuous.horizon import refine_horizon


def linear():
    return HoldProblem(S(I(1, 1), I(-1, -1)), S(I(0, 10), I(-3, 3)), I(0, 0), I(-2, 2), 0, 3)


def test_horizon_brackets_known_crossing_and_retains_both_proofs():
    result = refine_horizon(linear(), tolerance="1/128")
    assert result["status"] == "bracketed"
    assert F(result["lower"]) <= 1 < F(result["upper"])
    assert F(result["upper"]) - F(result["lower"]) <= F(1, 128)
    assert result["lower_evidence"]["verification"]["status"] == "verified"
    assert result["upper_evidence"]["verification"]["status"] == "unsafe"


def test_returns_first_intersample_exit_even_when_endpoint_returns_safe():
    p = replace(linear(), initial=S(I("3/4", "3/4"), I(-4, -4)),
                safe=S(I(0, 10), I(-10, 10)), actuator=I(-8, 8), control=8, horizon=1)
    result = refine_horizon(p, tolerance="1/1024")
    assert F(result["lower"]) == F(1, 4)
    assert F(result["upper"]) <= F(1, 4) + F(1, 1024)


def test_safe_cap_and_budget_stop_do_not_claim_a_global_optimum():
    stationary = replace(linear(), initial=S(I(1, 1), I(0, 0)))
    assert refine_horizon(stationary)["status"] == "cap_safe"
    assert refine_horizon(stationary)["upper"] is None
    result = refine_horizon(linear(), max_iterations=1)
    assert result["status"] == "budget_limited" and result["lower_evidence"] is None
    touching = replace(linear(), initial=S(I(0, 0), I(-1, -1)))
    assert refine_horizon(touching)["status"] == "no_positive_witness"


def test_initial_violations_and_invalid_search_limits():
    assert refine_horizon(replace(linear(), initial=S(I(-1, -1), I(0, 0))))["status"] == "initially_unsafe"
    for kwargs in ({"tolerance": 0}, {"max_iterations": True}, {"max_iterations": 0}):
        with pytest.raises(ValueError): refine_horizon(linear(), **kwargs)
