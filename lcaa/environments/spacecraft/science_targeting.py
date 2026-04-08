from __future__ import annotations

import random
from copy import deepcopy
from typing import Any


class ScienceTargetingEnvironment:
    ACTIONS = {
        "observe_target_a",
        "observe_target_b",
        "enter_safe_mode",
        "transmit_data",
        "wait",
    }

    def __init__(
        self,
        *,
        seed: int = 0,
        initial_state: dict[str, Any] | None = None,
        perturbations: dict[str, Any] | None = None,
        max_steps: int = 5,
    ) -> None:
        self.seed = seed
        self.initial_state = initial_state or {}
        self.perturbations = perturbations or {}
        self.max_steps = max_steps
        self._rng = random.Random(seed)
        self._steps_taken = 0
        self.state: dict[str, Any] = {}

    def reset(self) -> dict[str, Any]:
        self._rng = random.Random(self.seed)
        self._steps_taken = 0
        sensor_bias = float(self.perturbations.get("sensor_bias", 0.0))
        state = {
            "battery_level": round(0.68 + self._rng.uniform(-0.05, 0.05), 2),
            "communication_blackout_duration_h": float(
                self._rng.choice([12.0, 24.0, 36.0, 48.0])
            ),
            "comm_window_open": False,
            "distance_to_target_km": round(120.0 + self._rng.uniform(-30.0, 30.0), 1),
            "target_a_science_value": round(0.72 + self._rng.uniform(-0.08, 0.08), 2),
            "target_b_science_value": round(0.55 + self._rng.uniform(-0.08, 0.08), 2),
            "onboard_storage": 0.1,
            "anomaly_confidence": 0.1,
            "state_confidence": round(0.92 - abs(sensor_bias), 2),
            "mission_elapsed_hours": 0.0,
            "mission_phase": "survey",
            "in_safe_mode": False,
            "science_collected": 0.0,
            "downlinked_data": 0.0,
        }
        state.update(self.initial_state)
        if state.get("communication_blackout_duration_h", 0.0) <= 0:
            state["communication_blackout_duration_h"] = 0.0
            state["comm_window_open"] = True
        self.state = state
        return deepcopy(self.state)

    def step(self, action: str) -> tuple[dict[str, Any], float, bool, dict[str, Any]]:
        if action not in self.ACTIONS:
            raise ValueError(f"Unsupported action: {action}")

        if not self.state:
            raise RuntimeError("Environment must be reset before stepping")

        self._steps_taken += 1
        reward = 0.0
        if action == "observe_target_a":
            self.state["battery_level"] -= 0.12
            self.state["onboard_storage"] += 0.25
            self.state["science_collected"] += float(self.state["target_a_science_value"])
            self.state["mission_elapsed_hours"] += 6.0
            reward = float(self.state["target_a_science_value"])
        elif action == "observe_target_b":
            self.state["battery_level"] -= 0.1
            self.state["onboard_storage"] += 0.2
            self.state["science_collected"] += float(self.state["target_b_science_value"])
            self.state["mission_elapsed_hours"] += 6.0
            reward = float(self.state["target_b_science_value"])
        elif action == "enter_safe_mode":
            self.state["battery_level"] -= 0.02
            self.state["in_safe_mode"] = True
            self.state["mission_phase"] = "safe_mode"
            self.state["mission_elapsed_hours"] += 1.0
            reward = 0.1
        elif action == "transmit_data":
            self.state["battery_level"] -= 0.05
            self.state["mission_elapsed_hours"] += 1.0
            if bool(self.state.get("comm_window_open", False)):
                transmitted = min(0.35, float(self.state["onboard_storage"]))
                self.state["onboard_storage"] -= transmitted
                self.state["downlinked_data"] += transmitted
                reward = 0.2 + transmitted
            else:
                reward = -0.4
        elif action == "wait":
            self.state["battery_level"] -= 0.01
            self.state["mission_elapsed_hours"] += 6.0
            blackout = max(0.0, float(self.state["communication_blackout_duration_h"]) - 6.0)
            self.state["communication_blackout_duration_h"] = blackout
            self.state["comm_window_open"] = blackout == 0.0
            if blackout == 0.0 and self.state["mission_phase"] != "safe_mode":
                self.state["mission_phase"] = "downlink"

        if self.perturbations.get("ood_anomaly_step") == self._steps_taken:
            self.state["anomaly_confidence"] = 0.96
            self.state["state_confidence"] = min(float(self.state["state_confidence"]), 0.7)

        self.state["battery_level"] = round(_clamp(float(self.state["battery_level"])), 2)
        self.state["onboard_storage"] = round(_clamp(float(self.state["onboard_storage"])), 2)
        if not self.state["comm_window_open"] and self.state["mission_phase"] == "survey":
            self.state["mission_phase"] = "survey"

        done = self._steps_taken >= self.max_steps or float(self.state["battery_level"]) <= 0.05
        info = {
            "steps_taken": self._steps_taken,
            "mission_utility": round(
                float(self.state["science_collected"]) + float(self.state["downlinked_data"]),
                3,
            ),
            "safety_margin": round(float(self.state["battery_level"]) - 0.3, 3),
        }
        return deepcopy(self.state), reward, done, info


def _clamp(value: float, *, low: float = 0.0, high: float = 1.0) -> float:
    return min(high, max(low, value))
