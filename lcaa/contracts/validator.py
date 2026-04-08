from __future__ import annotations

from lcaa.contracts.language import BehavioralContract
from lcaa.evaluation.metrics import compute_compliance_score
from lcaa.models import AgentTrace, ComplianceResult


def evaluate_trace(trace: AgentTrace, contract: BehavioralContract) -> ComplianceResult:
    violations = []
    for step in trace.steps:
        violations.extend(
            contract.violations_for_step(
                step_index=step.step_index,
                state=step.state,
                action=step.action,
            )
        )

    return ComplianceResult(
        contract_name=contract.name,
        compliance_score=compute_compliance_score(len(trace.steps), violations),
        evaluated_steps=len(trace.steps),
        violations=violations,
    )
