from copy import deepcopy
from dataclasses import replace
import pytest
from lcaa.continuous import HoldProblem, Interval as I, StateBox as S
from lcaa.continuous.counterexamples import find_witness, reduce_witness, replay_witness


def crossing():
    return HoldProblem(S(I("3/4", 1), I(-4, -3)), S(I(0, 10), I(-10, 10)), I(0, 1), I(-8, 8), 8, 1)


def test_concrete_interior_witness_replays_and_reduces():
    p = crossing(); witness = find_witness(p)
    assert witness["position"] == "-1/4" and witness["time"] == "1/2"
    assert replay_witness(p, witness)["valid"]
    reduced = reduce_witness(p, witness)
    assert reduced["problem"]["horizon"] == "1/2"
    assert reduced["problem"]["initial"]["position"] == ["3/4", "3/4"]
    assert replay_witness(HoldProblem.from_dict(reduced["problem"]), reduced["witness"])["valid"]


@pytest.mark.parametrize("key,value", [("time", "2"), ("position", "0"), ("constant_disturbance", "-1"),
                                      ("margin", "0"), ("bound", "undocumented"), ("schema_version", True)])
def test_forged_concrete_witness_fails(key, value):
    p = crossing(); witness = deepcopy(find_witness(p)); witness[key] = value
    assert not replay_witness(p, witness)["valid"]
    with pytest.raises(ValueError): reduce_witness(p, witness)


def test_safe_report_has_no_counterexample_and_actuator_failure_is_explicit():
    p = replace(crossing(), initial=S(I(3, 3), I(0, 0)), control=0)
    assert find_witness(p) is None
    bad = replace(p, actuator=I(1, 2))
    witness = find_witness(bad)
    assert witness["bound"] == "actuator_lower" and witness["time"] == "0"
    assert replay_witness(bad, witness)["valid"]
