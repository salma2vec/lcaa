from fractions import Fraction
import pytest
from lcaa.continuous import HoldProblem, Interval, StateBox


def problem():
    return HoldProblem(StateBox(Interval(1, 2), Interval(-1, 1)),
                       StateBox(Interval(0, 10), Interval(-3, 3)),
                       Interval("-1/5", "1/5"), Interval(-2, 2), 0, "1/2")


def test_interval_signs_and_exact_decimal_roundtrip():
    assert Interval(-2, 3) * Interval(-4, 5) == Interval(-12, 15)
    assert Interval(-2, 3) * -2 == Interval(-6, 4)
    assert Interval("0.1", "0.2").width == Fraction(1, 10)
    assert Interval(0, 1).intersect(Interval(2, 3)) is None
    assert HoldProblem.from_dict(problem().to_dict()).fingerprint() == problem().fingerprint()


@pytest.mark.parametrize("value", [True, 0.1, float("nan"), "1/0", "1e3", " 1", "x"])
def test_no_implicit_floating_uncertainty(value):
    with pytest.raises(ValueError):
        Interval(value, value)


def test_schema_rejects_extra_fields_and_invalid_horizon():
    data = problem().to_dict()
    data["trusted"] = True
    with pytest.raises(ValueError):
        HoldProblem.from_dict(data)
    data.pop("trusted")
    data["horizon"] = "0"
    with pytest.raises(ValueError):
        HoldProblem.from_dict(data)
