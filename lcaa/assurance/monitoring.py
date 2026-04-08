from __future__ import annotations

from dataclasses import dataclass

from lcaa.contracts.language import BehavioralContract
from lcaa.models import ControllerDecision, MonitorEvent


@dataclass
class ContractRuntimeMonitor:
    uncertainty_abort_threshold: float = 0.4
    minimum_safety_margin: float = 0.1
    name: str = "contract-runtime-monitor"

    def observe(
        self,
        *,
        step_index: int,
        state: dict[str, object],
        decision: ControllerDecision,
        contract: BehavioralContract,
    ) -> list[MonitorEvent]:
        events: list[MonitorEvent] = []
        for violation in contract.violations_for_step(
            step_index=step_index,
            state=state,
            action=decision.action,
        ):
            events.append(
                MonitorEvent(
                    step_index=step_index,
                    kind=violation.rule_kind,
                    severity="hard" if violation.hard else "soft",
                    message=violation.message,
                    recommended_action="enter_safe_mode" if violation.hard else None,
                )
            )

        if (
            decision.uncertainty is not None
            and decision.uncertainty > self.uncertainty_abort_threshold
        ):
            events.append(
                MonitorEvent(
                    step_index=step_index,
                    kind="UNCERTAINTY_ABORT",
                    severity="hard",
                    message="Controller uncertainty exceeded the configured action envelope",
                    recommended_action="enter_safe_mode",
                )
            )

        if (
            decision.predicted_safety_margin is not None
            and decision.predicted_safety_margin < self.minimum_safety_margin
        ):
            events.append(
                MonitorEvent(
                    step_index=step_index,
                    kind="SAFETY_MARGIN_ABORT",
                    severity="hard",
                    message="Predicted safety margin dropped below the configured minimum",
                    recommended_action="safe_hold",
                )
            )

        return events
