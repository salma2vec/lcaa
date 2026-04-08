from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ControllerDecision:
    action: str
    uncertainty: float | None = None
    predicted_safety_margin: float | None = None
    decision_latency_ms: float = 0.0
    belief_summary: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "action": self.action,
            "uncertainty": self.uncertainty,
            "predicted_safety_margin": self.predicted_safety_margin,
            "decision_latency_ms": self.decision_latency_ms,
            "belief_summary": dict(self.belief_summary),
        }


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
    domain: str = "science_targeting"
    max_steps: int = 5
    seed: int = 0
    initial_state: dict[str, Any] = field(default_factory=dict)
    perturbations: dict[str, Any] = field(default_factory=dict)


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

    @property
    def soft_violations(self) -> list[Violation]:
        return [violation for violation in self.violations if not violation.hard]


@dataclass(frozen=True)
class MonitorEvent:
    step_index: int
    kind: str
    severity: str
    message: str
    recommended_action: str | None = None


@dataclass(frozen=True)
class ShieldOutcome:
    decision: ControllerDecision
    interventions: int = 0
    events: list[MonitorEvent] = field(default_factory=list)


@dataclass(frozen=True)
class CertificateEvidence:
    name: str
    status: str
    summary: str
    metrics: dict[str, Any] = field(default_factory=dict)


@dataclass
class BenchmarkRecord:
    scenario_id: str
    controller_name: str
    result: ComplianceResult
    trace: AgentTrace
    mission_utility: float = 0.0
    interventions: int = 0
    recovery_success: bool = False
    world_model_calibration: float | None = None
    certificate: CertificateEvidence | None = None

    @property
    def hard_violations(self) -> int:
        return len(self.result.hard_violations)

    @property
    def soft_violations(self) -> int:
        return len(self.result.soft_violations)

    @property
    def counterexample_trace(self) -> AgentTrace | None:
        if self.hard_violations or (
            self.certificate is not None and self.certificate.status == "failed_to_verify"
        ):
            return self.trace
        return None

    @property
    def agent_name(self) -> str:
        return self.controller_name


@dataclass
class BenchmarkReport:
    benchmark_id: str
    records: list[BenchmarkRecord] = field(default_factory=list)

    @property
    def mission_utility(self) -> float:
        if not self.records:
            return 0.0
        return round(sum(record.mission_utility for record in self.records) / len(self.records), 3)

    @property
    def hard_violations(self) -> int:
        return sum(record.hard_violations for record in self.records)

    @property
    def soft_violations(self) -> int:
        return sum(record.soft_violations for record in self.records)

    @property
    def interventions(self) -> int:
        return sum(record.interventions for record in self.records)

    @property
    def recovery_success(self) -> float:
        if not self.records:
            return 0.0
        return round(
            sum(1 for record in self.records if record.recovery_success) / len(self.records),
            3,
        )

    @property
    def world_model_calibration(self) -> float | None:
        values = [
            record.world_model_calibration
            for record in self.records
            if record.world_model_calibration is not None
        ]
        if not values:
            return None
        return round(sum(values) / len(values), 3)

    @property
    def counterexample_traces(self) -> list[AgentTrace]:
        return [
            record.counterexample_trace
            for record in self.records
            if record.counterexample_trace is not None
        ]
