from copy import deepcopy
from dataclasses import replace
import importlib
import json

import pytest

from lcaa.continuous import HoldProblem, Interval as I, StateBox as S
from lcaa.continuous.certificates import certify
from lcaa.continuous.checker import verify


def problem():
    return HoldProblem(S(I("3/4", "3/4"), I(-4, -4)), S(I(0, 10), I(-10, 10)),
                       I(0, 0), I(-8, 8), 8, 1)


def test_independent_checker_distinguishes_correct_unsafe_evidence():
    p = problem()
    result = verify(p, certify(p))
    assert result.valid and result.status == "unsafe"
    json.dumps(result.to_dict(), allow_nan=False)
    safe = replace(p, initial=S(I(2, 3), I(0, 1)), control=0)
    assert verify(safe, certify(safe)).status == "verified"


@pytest.mark.parametrize("kind", ["margin", "extremum", "final", "status", "hash", "schema", "extra", "missing"])
def test_forged_and_truncated_claims_fail(kind):
    p = problem(); proof = deepcopy(certify(p))
    if kind == "margin": proof["claims"]["margins"]["position_lower"] = "0"
    elif kind == "extremum": proof["claims"]["extrema_times"]["position_lower"] = "0"
    elif kind == "final": proof["claims"]["final"]["position"] = ["0", "0"]
    elif kind == "status": proof["claims"]["status"] = "verified"
    elif kind == "hash": proof["problem_sha256"] = "0" * 64
    elif kind == "schema": proof["schema_version"] = True
    elif kind == "extra": proof["solver_says_safe"] = True
    elif kind == "missing": del proof["claims"]["margins"]["actuator_lower"]
    assert not verify(p, proof).valid


def test_checker_does_not_call_planner_enclosure(monkeypatch):
    p = problem(); proof = certify(p)
    def fail(*args, **kwargs): raise AssertionError("planner helper called")
    monkeypatch.setattr("lcaa.continuous.tube.analyze", fail)
    monkeypatch.setattr("lcaa.continuous.tube.quadratic_extrema", fail)
    module = importlib.reload(importlib.import_module("lcaa.continuous.checker"))
    assert module.verify(p, proof).valid


def test_boolean_model_mutation_is_rejected_before_normalization():
    p = problem(); proof = certify(p)
    object.__setattr__(p.initial.position, "lo", True)
    assert not verify(p, proof).valid
