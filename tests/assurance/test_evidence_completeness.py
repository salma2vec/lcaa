from __future__ import annotations

import pytest

from lcaa import BehavioralContract
from lcaa.assurance.certificates import BarrierCertificate, InvariantCertificate
from lcaa.models import AgentTrace, TraceStep

CONTRACT = BehavioralContract.from_bcl("CONTRACT sample\nPERMIT wait IF t >= 0")


def trace(margins):
    return AgentTrace("sample", [
        TraceStep(index, {"t": index}, "wait",
                  metadata={"environment": {} if margin is None else {"safety_margin_m": margin}})
        for index, margin in enumerate(margins)
    ])


@pytest.mark.parametrize("certificate", [InvariantCertificate(), BarrierCertificate()])
def test_empty_trace_has_insufficient_evidence(certificate):
    result = certificate.evaluate(trace=trace([]), hard_violations=0,
                                  interventions=0, contract=CONTRACT)
    assert result.status == "insufficient_evidence"


@pytest.mark.parametrize("margins", [[None], [1.0, None], [float("nan")],
                                     [float("inf")], [True], ["1.0"]])
def test_barrier_requires_finite_numeric_margin_for_every_step(margins):
    result = BarrierCertificate().evaluate(trace=trace(margins), hard_violations=0,
                                          interventions=0, contract=CONTRACT)
    assert result.status == "insufficient_evidence"


def test_negative_margin_is_a_counterexample():
    result = BarrierCertificate().evaluate(trace=trace([1.0, -0.1]), hard_violations=0,
                                          interventions=0, contract=CONTRACT)
    assert result.status == "failed_to_verify"


@pytest.mark.parametrize("certificate", [InvariantCertificate(), BarrierCertificate()])
def test_passing_evidence_requires_the_actual_contract(certificate):
    result = certificate.evaluate(trace=trace([1.0]), hard_violations=0, interventions=0)
    assert result.status == "insufficient_evidence"
    checked = certificate.evaluate(trace=trace([1.0]), hard_violations=0,
                                   interventions=0, contract=CONTRACT)
    assert checked.status == "verified"
    assert checked.metrics["observed_trace_only"] is True


def test_inconsistent_violation_counts_cannot_pass():
    result = InvariantCertificate().evaluate(trace=trace([1.0]), hard_violations=1,
                                            interventions=0, contract=CONTRACT)
    assert result.status == "insufficient_evidence"


def test_undeclared_action_cannot_be_verified():
    unknown = AgentTrace("unknown", [TraceStep(0, {"t": 0}, "anything")])
    result = InvariantCertificate().evaluate(trace=unknown, hard_violations=0,
                                            interventions=0, contract=CONTRACT)
    assert result.status == "insufficient_evidence"
