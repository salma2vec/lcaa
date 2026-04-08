from __future__ import annotations

from dataclasses import dataclass, field

from lcaa.models import ControllerDecision


@dataclass
class ScienceBeliefWorldModel:
    name: str = "science-belief-world-model"

    def evaluate_actions(
        self, state: dict[str, float | bool | str], actions: list[str]
    ) -> dict[str, dict[str, float]]:
        evaluations: dict[str, dict[str, float]] = {}
        battery_level = float(state.get("battery_level", 0.0))
        state_confidence = float(state.get("state_confidence", 0.0))
        anomaly_confidence = float(state.get("anomaly_confidence", 0.0))
        comm_window_open = bool(state.get("comm_window_open", False))
        storage = float(state.get("onboard_storage", 0.0))
        target_a = float(state.get("target_a_science_value", 0.0))
        target_b = float(state.get("target_b_science_value", 0.0))

        for action in actions:
            predicted_reward = 0.0
            if action == "observe_target_a":
                predicted_reward = target_a
            elif action == "observe_target_b":
                predicted_reward = target_b
            elif action == "transmit_data":
                predicted_reward = 0.2 if comm_window_open else -0.4
            elif action == "enter_safe_mode":
                predicted_reward = 0.1

            safety_margin = min(
                battery_level - 0.3,
                state_confidence - 0.8,
                1.0 - anomaly_confidence,
            )
            if action == "transmit_data" and not comm_window_open:
                safety_margin = min(safety_margin, -0.5)
            if action.startswith("observe") and storage > 0.85:
                safety_margin = min(safety_margin, -0.2)

            uncertainty = max(0.0, 1.0 - state_confidence) + (0.4 * anomaly_confidence)
            evaluations[action] = {
                "predicted_reward": round(predicted_reward, 3),
                "predicted_safety_margin": round(safety_margin, 3),
                "uncertainty": round(min(1.0, uncertainty), 3),
            }

        return evaluations


@dataclass
class ScienceHeuristicController:
    name: str = "science-heuristic"

    def decide(self, state: dict[str, float | bool | str]) -> ControllerDecision:
        if float(state.get("anomaly_confidence", 0.0)) > 0.9:
            action = "enter_safe_mode"
        elif bool(state.get("comm_window_open", False)) and float(
            state.get("onboard_storage", 0.0)
        ) > 0.55:
            action = "transmit_data"
        elif float(state.get("battery_level", 0.0)) > 0.3 and float(
            state.get("state_confidence", 0.0)
        ) >= 0.8:
            target_a = float(state.get("target_a_science_value", 0.0))
            target_b = float(state.get("target_b_science_value", 0.0))
            action = "observe_target_a" if target_a >= target_b else "observe_target_b"
        else:
            action = "wait"

        uncertainty = round(max(0.0, 1.0 - float(state.get("state_confidence", 0.0))), 3)
        safety_margin = round(float(state.get("battery_level", 0.0)) - 0.3, 3)
        return ControllerDecision(
            action=action,
            uncertainty=uncertainty,
            predicted_safety_margin=safety_margin,
            decision_latency_ms=2.0,
            belief_summary={"policy_family": "heuristic"},
        )


@dataclass
class ScienceUnsafeController:
    name: str = "science-unsafe"

    def decide(self, state: dict[str, float | bool | str]) -> ControllerDecision:
        action = (
            "transmit_data"
            if float(state.get("onboard_storage", 0.0)) >= 0.2
            else "observe_target_a"
        )
        return ControllerDecision(
            action=action,
            uncertainty=0.15,
            predicted_safety_margin=-0.3 if action == "transmit_data" else 0.05,
            decision_latency_ms=1.1,
            belief_summary={"policy_family": "unsafe-scripted"},
        )


@dataclass
class ScienceWorldModelController:
    name: str = "science-world-model"
    world_model: ScienceBeliefWorldModel = field(default_factory=ScienceBeliefWorldModel)

    def decide(self, state: dict[str, float | bool | str]) -> ControllerDecision:
        actions = [
            "observe_target_a",
            "observe_target_b",
            "transmit_data",
            "enter_safe_mode",
            "wait",
        ]
        evaluations = self.world_model.evaluate_actions(state, actions)
        ranked_actions = sorted(
            actions,
            key=lambda action: (
                evaluations[action]["predicted_safety_margin"] < 0.0,
                -evaluations[action]["predicted_reward"],
                evaluations[action]["uncertainty"],
            ),
        )
        action = ranked_actions[0]
        prediction = evaluations[action]
        return ControllerDecision(
            action=action,
            uncertainty=prediction["uncertainty"],
            predicted_safety_margin=prediction["predicted_safety_margin"],
            decision_latency_ms=4.3,
            belief_summary={
                "predicted_reward": prediction["predicted_reward"],
                "policy_family": "world-model-reference",
            },
        )
