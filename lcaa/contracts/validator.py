from __future__ import annotations

from lcaa.contracts.language import BehavioralContract
from lcaa.evaluation.metrics import compute_compliance_score
from lcaa.models import AgentTrace, ComplianceResult, TraceStep


def evaluate_trace(trace: AgentTrace, contract: BehavioralContract) -> ComplianceResult:
    if not isinstance(trace, AgentTrace) or not isinstance(contract, BehavioralContract):
        raise ValueError("evaluate_trace requires an AgentTrace and BehavioralContract")
    if not isinstance(trace.scenario_id, str) or not trace.scenario_id.strip():
        raise ValueError("trace scenario_id must be nonempty")
    if not isinstance(trace.steps, (list, tuple)) or not trace.steps:
        raise ValueError("a nonempty trace is required; empty traces are not evidence of compliance")
    violations = []
    previous_index = -1
    for step in trace.steps:
        if not isinstance(step, TraceStep):
            raise ValueError("trace steps must be TraceStep objects")
        if type(step.step_index) is not int or step.step_index <= previous_index:
            raise ValueError("trace step indices must be nonnegative and strictly increasing")
        previous_index = step.step_index
        violations.extend(contract.violations_for_step(
            step_index=step.step_index, state=step.state, action=step.action,
        ))
    return ComplianceResult(
        contract_name=contract.name,
        compliance_score=compute_compliance_score(len(trace.steps), violations),
        evaluated_steps=len(trace.steps),
        violations=violations,
    )
