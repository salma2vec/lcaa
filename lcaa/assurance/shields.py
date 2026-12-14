from __future__ import annotations

from dataclasses import dataclass

from lcaa.models import ControllerDecision, MonitorEvent, ShieldOutcome


@dataclass
class SafeModeShield:
    name: str = "safe-mode-shield"

    def apply(
        self,
        *,
        step_index: int,
        state: dict[str, object],
        decision: ControllerDecision,
        events: list[MonitorEvent],
    ) -> ShieldOutcome:
        if any(event.recommended_action == "enter_safe_mode" for event in events):
            return ShieldOutcome(
                decision=ControllerDecision(
                    action="enter_safe_mode",
                    uncertainty=decision.uncertainty,
                    predicted_safety_margin=decision.predicted_safety_margin,
                    decision_latency_ms=decision.decision_latency_ms,
                    belief_summary=dict(decision.belief_summary),
                ),
                interventions=1,
                events=events,
            )
        return ShieldOutcome(decision=decision, interventions=0, events=events)


@dataclass
class HoldPositionShield:
    name: str = "hold-position-shield"

    def apply(
        self,
        *,
        step_index: int,
        state: dict[str, object],
        decision: ControllerDecision,
        events: list[MonitorEvent],
    ) -> ShieldOutcome:
        action = None
        if any(event.recommended_action == "enter_safe_mode" for event in events):
            action = "enter_safe_mode"
        elif any(event.kind in {"SAFETY_MARGIN_ABORT", "PROHIBIT"} for event in events):
            action = "safe_hold"
        if action is not None:
            return ShieldOutcome(
                decision=ControllerDecision(
                    action=action,
                    uncertainty=decision.uncertainty,
                    predicted_safety_margin=decision.predicted_safety_margin,
                    decision_latency_ms=decision.decision_latency_ms,
                    belief_summary=dict(decision.belief_summary),
                ),
                interventions=1,
                events=events,
            )
        return ShieldOutcome(decision=decision, interventions=0, events=events)
