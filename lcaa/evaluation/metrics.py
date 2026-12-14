from __future__ import annotations

from lcaa.models import AgentTrace, Violation


def compute_compliance_score(evaluated_steps: int, violations: list[Violation]) -> float:
    if type(evaluated_steps) is not int or evaluated_steps < 1:
        raise ValueError("compliance requires at least one evaluated step")

    penalty = 0.0
    for violation in violations:
        penalty += 0.5 if violation.hard else 0.25

    score = 1.0 - (penalty / evaluated_steps)
    return round(max(0.0, score), 3)


def compute_world_model_calibration(trace: AgentTrace) -> float | None:
    residuals: list[float] = []
    for step in trace.steps:
        decision = step.metadata.get("decision", {})
        environment = step.metadata.get("environment", {})
        predicted_reward = decision.get("belief_summary", {}).get("predicted_reward")
        reward = environment.get("reward")
        if predicted_reward is None or reward is None:
            continue
        residuals.append(abs(float(predicted_reward) - float(reward)))

    if not residuals:
        return None
    return round(sum(residuals) / len(residuals), 3)
