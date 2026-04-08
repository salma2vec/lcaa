from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class TraceStep:
    step_index: int
    state: dict[str, Any]
    action: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class AgentTrace:
    scenario_id: str
    steps: list[TraceStep]
    final_state: dict[str, Any] | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ScenarioSpec:
    scenario_id: str
    contract_path: str | Path
    max_steps: int = 5
    seed: int = 0
    initial_state: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Violation:
    step_index: int
    rule_kind: str
    message: str
    hard: bool


@dataclass
class ComplianceResult:
    contract_name: str
    compliance_score: float
    evaluated_steps: int
    violations: list[Violation] = field(default_factory=list)

    @property
    def hard_violations(self) -> list[Violation]:
        return [violation for violation in self.violations if violation.hard]


@dataclass(frozen=True)
class BenchmarkRecord:
    scenario_id: str
    agent_name: str
    result: ComplianceResult


@dataclass
class BenchmarkReport:
    benchmark_id: str
    records: list[BenchmarkRecord] = field(default_factory=list)

