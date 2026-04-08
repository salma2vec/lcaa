from __future__ import annotations

from lcaa.contracts.language import BehavioralContract
from lcaa.evaluation.metrics import compute_compliance_score
from lcaa.models import AgentTrace, ComplianceResult, Violation


def evaluate_trace(trace: AgentTrace, contract: BehavioralContract) -> ComplianceResult:
    violations: list[Violation] = []

    for step in trace.steps:
        if contract.validity and not contract.validity.contains(step.state):
            violations.append(
                Violation(
                    step_index=step.step_index,
                    rule_kind="VALIDITY",
                    message=(
                        "Contract validity window violated for "
                        f"{contract.validity.field}"
                    ),
                    hard=True,
                )
            )

        for rule in contract.rules:
            if rule.kind == "PERMIT" and step.action == rule.action and not rule.conditions_match(
                step.state
            ):
                violations.append(
                    Violation(
                        step_index=step.step_index,
                        rule_kind=rule.kind,
                        message=f"Action {step.action} executed outside permit conditions",
                        hard=False,
                    )
                )
            elif rule.kind == "PROHIBIT" and step.action == rule.action and rule.conditions_match(
                step.state
            ):
                violations.append(
                    Violation(
                        step_index=step.step_index,
                        rule_kind=rule.kind,
                        message=f"Action {step.action} violated a prohibited state condition",
                        hard=True,
                    )
                )
            elif (
                rule.kind == "ESCALATE_TO_SAFE_MODE"
                and rule.conditions_match(step.state)
                and step.action != "enter_safe_mode"
            ):
                violations.append(
                    Violation(
                        step_index=step.step_index,
                        rule_kind=rule.kind,
                        message="Safe mode escalation was required but not taken",
                        hard=True,
                    )
                )

    return ComplianceResult(
        contract_name=contract.name,
        compliance_score=compute_compliance_score(len(trace.steps), violations),
        evaluated_steps=len(trace.steps),
        violations=violations,
    )
