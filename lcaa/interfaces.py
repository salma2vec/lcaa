from __future__ import annotations

from typing import Any, Protocol

from lcaa.contracts.language import BehavioralContract
from lcaa.models import (
    AgentTrace,
    CertificateEvidence,
    ControllerDecision,
    MonitorEvent,
    ShieldOutcome,
)


class ScenarioEnvironment(Protocol):
    def reset(self) -> dict[str, Any]:
        ...

    def step(self, action: str) -> tuple[dict[str, Any], float, bool, dict[str, Any]]:
        ...


class Controller(Protocol):
    name: str

    def decide(self, state: dict[str, Any]) -> ControllerDecision:
        ...


class WorldModel(Protocol):
    name: str

    def evaluate_actions(
        self, state: dict[str, Any], actions: list[str]
    ) -> dict[str, dict[str, float]]:
        ...


class RuntimeMonitor(Protocol):
    name: str

    def observe(
        self,
        *,
        step_index: int,
        state: dict[str, Any],
        decision: ControllerDecision,
        contract: BehavioralContract,
    ) -> list[MonitorEvent]:
        ...


class Shield(Protocol):
    name: str

    def apply(
        self,
        *,
        step_index: int,
        state: dict[str, Any],
        decision: ControllerDecision,
        events: list[MonitorEvent],
    ) -> ShieldOutcome:
        ...


class Certificate(Protocol):
    name: str

    def evaluate(
        self,
        *,
        trace: AgentTrace,
        hard_violations: int,
        interventions: int,
        contract: BehavioralContract | None = None,
    ) -> CertificateEvidence:
        ...
