from __future__ import annotations

from dataclasses import dataclass

from lcaa.models import AgentTrace, CertificateEvidence


@dataclass
class InvariantCertificate:
    name: str = "invariant-certificate"

    def evaluate(
        self,
        *,
        trace: AgentTrace,
        hard_violations: int,
        interventions: int,
    ) -> CertificateEvidence:
        status = "verified" if hard_violations == 0 else "failed_to_verify"
        summary = (
            "Trace stayed inside the declared invariant envelope"
            if status == "verified"
            else "Trace produced a counterexample against the declared invariant envelope"
        )
        return CertificateEvidence(
            name=self.name,
            status=status,
            summary=summary,
            metrics={
                "hard_violations": hard_violations,
                "interventions": interventions,
                "steps": len(trace.steps),
            },
        )


@dataclass
class BarrierCertificate:
    name: str = "barrier-certificate"

    def evaluate(
        self,
        *,
        trace: AgentTrace,
        hard_violations: int,
        interventions: int,
    ) -> CertificateEvidence:
        margins = [
            float(step.metadata.get("environment", {}).get("safety_margin_m"))
            for step in trace.steps
            if step.metadata.get("environment", {}).get("safety_margin_m") is not None
        ]
        min_margin = min(margins) if margins else None
        status = (
            "verified"
            if hard_violations == 0 and (min_margin is None or min_margin >= 0.0)
            else "failed_to_verify"
        )
        summary = (
            "Trace remained inside the declared barrier region"
            if status == "verified"
            else "Trace left the declared barrier region"
        )
        return CertificateEvidence(
            name=self.name,
            status=status,
            summary=summary,
            metrics={
                "hard_violations": hard_violations,
                "interventions": interventions,
                "min_safety_margin_m": min_margin,
            },
        )
