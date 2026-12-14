from __future__ import annotations

from lcaa.models import Violation


def compute_compliance_score(evaluated_steps: int, violations: list[Violation]) -> float:
    if type(evaluated_steps) is not int or evaluated_steps < 1:
        raise ValueError("compliance requires at least one evaluated step")

    penalty = 0.0
    for violation in violations:
        penalty += 0.5 if violation.hard else 0.25

    score = 1.0 - (penalty / evaluated_steps)
    return round(max(0.0, score), 3)
