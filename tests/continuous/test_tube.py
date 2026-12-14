from fractions import Fraction as F
from itertools import product
from dataclasses import replace

from lcaa.continuous import HoldProblem, Interval as I, StateBox as S
from lcaa.continuous.tube import analyze


def crossing():
    return HoldProblem(S(I("3/4", "3/4"), I(-4, -4)), S(I(0, 10), I(-10, 10)),
                       I(0, 0), I(-8, 8), 8, 1)


def test_safe_samples_hide_interior_collision():
    p = crossing()
    result = analyze(p)
    assert p.safe.contains(p.initial) and p.safe.contains(result.final)
    assert result.status == "unsafe"
    assert result.tube.position.lo == F(-1, 4)
    assert result.extrema_times["position_lower"] == F(1, 2)


def test_bounded_disturbance_and_initial_uncertainty_enclose_all_corners():
    p = HoldProblem(S(I(3, 4), I(-2, 1)), S(I(-100, 100), I(-100, 100)),
                    I(-2, 3), I(-5, 5), "1/3", "7/4")
    result = analyze(p)
    for x, v, w, k in product((3, 4), (-2, 1), (-2, 0, 3), range(41)):
        t = p.horizon * F(k, 40)
        point = S(I(x + v*t + (p.control+w)*t*t/2, x + v*t + (p.control+w)*t*t/2),
                  I(v + (p.control+w)*t, v + (p.control+w)*t))
        assert result.tube.contains(point)


def test_actuator_violation_is_not_hidden_by_safe_position():
    p = replace(crossing(), initial=S(I(5, 5), I(0, 0)), control=1, horizon="1/10", actuator=I(0, 0))
    result = analyze(p)
    assert p.safe.contains(result.tube)
    assert result.status == "unsafe" and result.margins["actuator_upper"] == -1


def test_constant_and_linear_motion_and_touching_boundary():
    p = HoldProblem(S(I(1, 1), I(-1, -1)), S(I(0, 2), I(-2, 2)), I(0, 0), I(0, 0), 0, 1)
    r = analyze(p)
    assert r.status == "verified" and r.tube.position == I(0, 1)
    assert analyze(replace(p, horizon="1001/1000")).status == "unsafe"
    assert analyze(replace(p, initial=S(I(1, 1), I(0, 0)))).tube.position == I(1, 1)
