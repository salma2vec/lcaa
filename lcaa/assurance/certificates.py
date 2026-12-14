from __future__ import annotations

import math
from dataclasses import dataclass

from lcaa.contracts.language import BehavioralContract
from lcaa.contracts.validator import evaluate_trace
from lcaa.models import AgentTrace, CertificateEvidence


def _trace_status(
    trace: AgentTrace, contract: BehavioralContract | None, hard_violations: int, interventions: int,
) -> tuple[str, str]:
    if any(type(value) is not int or value < 0 for value in (hard_violations, interventions)):
        return "insufficient_evidence", "Violation and intervention counts must be nonnegative integers"
    if not isinstance(trace, AgentTrace) or not trace.steps:
        return "insufficient_evidence", "A nonempty trace is required"
    if contract is None:
        if hard_violations:
            return "failed_to_verify", "Reported hard violations prevent a passing trace check"
        return "insufficient_evidence", "The evaluated contract is required for a passing trace check"
    try:
        result = evaluate_trace(trace, contract)
    except (TypeError, ValueError) as error:
        return "insufficient_evidence", f"Trace could not be evaluated: {error}"
    actual = len(result.hard_violations)
    if actual != hard_violations:
        return "insufficient_evidence", "Reported violation count does not match contract re-evaluation"
    if actual:
        return "failed_to_verify", "The recorded trace violates a declared hard contract check"
    return "verified", "The recorded trace passes the declared hard contract checks"


@dataclass
class InvariantCertificate:
    """Observed-trace evidence; this class does not prove a system invariant."""

    name: str = "invariant-certificate"

    def evaluate(
        self, *, trace: AgentTrace, hard_violations: int, interventions: int,
        contract: BehavioralContract | None = None,
    ) -> CertificateEvidence:
        status, summary = _trace_status(trace, contract, hard_violations, interventions)
        return CertificateEvidence(
            name=self.name, status=status, summary=summary,
            metrics={"hard_violations": hard_violations, "interventions": interventions,
                     "steps": len(trace.steps), "observed_trace_only": True},
        )


@dataclass
class BarrierCertificate:
    """Check finite margins at every recorded post-action sample, not between samples."""

    name: str = "barrier-certificate"

    def evaluate(
        self, *, trace: AgentTrace, hard_violations: int, interventions: int,
        contract: BehavioralContract | None = None,
    ) -> CertificateEvidence:
        status, summary = _trace_status(trace, contract, hard_violations, interventions)
        margins = []
        missing_steps = []
        for step in trace.steps:
            environment = step.metadata.get("environment", {}) if isinstance(step.metadata, dict) else {}
            margin = environment.get("safety_margin_m") if isinstance(environment, dict) else None
            if type(margin) not in (int, float) or not math.isfinite(margin):
                missing_steps.append(step.step_index)
            else:
                margins.append(float(margin))
        minimum = min(margins) if margins else None
        if minimum is not None and minimum < 0:
            status, summary = "failed_to_verify", "A recorded post-action safety margin is negative"
        elif missing_steps or not trace.steps:
            status = "insufficient_evidence"
            summary = "A finite post-action safety margin is required for every trace step"
        elif status == "verified":
            summary = "Declared hard checks pass and all recorded post-action margins are nonnegative"
        return CertificateEvidence(
            name=self.name, status=status, summary=summary,
            metrics={"hard_violations": hard_violations, "interventions": interventions,
                     "min_safety_margin_m": minimum, "observed_margin_count": len(margins),
                     "missing_or_invalid_margin_steps": missing_steps, "observed_trace_only": True},
        )
