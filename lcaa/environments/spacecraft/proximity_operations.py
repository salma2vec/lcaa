from __future__ import annotations

import random
from copy import deepcopy
from math import sqrt
from typing import Any


class ProximityOperationsEnvironment:
    ACTIONS = {
        "thrust_toward_target",
        "thrust_away_from_target",
        "thrust_cross_track_positive",
        "thrust_cross_track_negative",
        "brake",
        "hold",
        "safe_hold",
        "enter_safe_mode",
    }

    def __init__(
        self,
        *,
        seed: int = 0,
        initial_state: dict[str, Any] | None = None,
        perturbations: dict[str, Any] | None = None,
        max_steps: int = 6,
    ) -> None:
        self.seed = seed
        self.initial_state = initial_state or {}
        self.perturbations = perturbations or {}
        self.max_steps = max_steps
        self._rng = random.Random(seed)
        self._steps_taken = 0
        self.state: dict[str, Any] = {}
        self.dt_s = 5.0
        self.thrust_mps2 = 0.08

    def reset(self) -> dict[str, Any]:
        self._rng = random.Random(self.seed)
        self._steps_taken = 0
        state = {
            "relative_x_m": round(80.0 + self._rng.uniform(-10.0, 10.0), 2),
            "relative_y_m": round(8.0 + self._rng.uniform(-3.0, 3.0), 2),
            "relative_vx_mps": round(-0.8 + self._rng.uniform(-0.2, 0.2), 2),
            "relative_vy_mps": round(self._rng.uniform(-0.2, 0.2), 2),
            "fuel_kg": 10.0,
            "keep_out_radius_m": 25.0,
            "approach_corridor_half_width_m": 8.0,
            "state_confidence": 0.94,
            "anomaly_confidence": 0.05,
            "mission_elapsed_s": 0.0,
            "mission_phase": "corridor",
            "in_safe_hold": False,
        }
        state.update(self.initial_state)
        self._update_geometry(state)
        self.state = state
        return deepcopy(self.state)

    def step(self, action: str) -> tuple[dict[str, Any], float, bool, dict[str, Any]]:
        if action not in self.ACTIONS:
            raise ValueError(f"Unsupported action: {action}")

        if not self.state:
            raise RuntimeError("Environment must be reset before stepping")

        self._steps_taken += 1
        self._apply_action(action)
        self.state["fuel_kg"] = round(max(0.0, float(self.state["fuel_kg"])), 3)
        self.state["mission_elapsed_s"] += self.dt_s
        self._update_geometry(self.state)

        if self.perturbations.get("sensor_bias_m"):
            self.state["state_confidence"] = round(
                max(0.6, float(self.state["state_confidence"]) - 0.08),
                2,
            )
        if self.perturbations.get("ood_anomaly_step") == self._steps_taken:
            self.state["anomaly_confidence"] = 0.93
            self.state["state_confidence"] = min(float(self.state["state_confidence"]), 0.72)

        safety_margin = float(self.state["range_to_target_m"]) - float(
            self.state["keep_out_radius_m"]
        )
        reward = round(
            -0.05 * float(self.state["range_to_target_m"])
            - 0.1 * sqrt(
                float(self.state["relative_vx_mps"]) ** 2
                + float(self.state["relative_vy_mps"]) ** 2
            ),
            3,
        )
        if safety_margin <= 0.0:
            reward -= 10.0

        done = (
            self._steps_taken >= self.max_steps
            or safety_margin <= 0.0
            or float(self.state["fuel_kg"]) <= 0.0
        )
        info = {
            "steps_taken": self._steps_taken,
            "safety_margin_m": round(safety_margin, 3),
            "mission_utility": round(-float(self.state["range_to_target_m"]), 3),
        }
        return deepcopy(self.state), reward, done, info

    def _apply_action(self, action: str) -> None:
        x = float(self.state["relative_x_m"])
        y = float(self.state["relative_y_m"])
        vx = float(self.state["relative_vx_mps"])
        vy = float(self.state["relative_vy_mps"])
        range_to_target = max(sqrt((x**2) + (y**2)), 1e-6)
        radial_x = -x / range_to_target
        radial_y = -y / range_to_target
        cross_x = -radial_y
        cross_y = radial_x

        ax = 0.0
        ay = 0.0
        fuel_cost = 0.02
        self.state["in_safe_hold"] = action in {"safe_hold", "enter_safe_mode"}
        if action == "thrust_toward_target":
            ax = self.thrust_mps2 * radial_x
            ay = self.thrust_mps2 * radial_y
            fuel_cost = 0.12
        elif action == "thrust_away_from_target":
            ax = -self.thrust_mps2 * radial_x
            ay = -self.thrust_mps2 * radial_y
            fuel_cost = 0.12
        elif action == "thrust_cross_track_positive":
            ax = self.thrust_mps2 * cross_x
            ay = self.thrust_mps2 * cross_y
            fuel_cost = 0.12
        elif action == "thrust_cross_track_negative":
            ax = -self.thrust_mps2 * cross_x
            ay = -self.thrust_mps2 * cross_y
            fuel_cost = 0.12
        elif action == "brake":
            ax = -0.5 * vx / self.dt_s
            ay = -0.5 * vy / self.dt_s
            fuel_cost = 0.08
        elif action in {"safe_hold", "enter_safe_mode"}:
            ax = (-vx / self.dt_s) - (0.03 * radial_x)
            ay = (-vy / self.dt_s) - (0.03 * radial_y)
            fuel_cost = 0.1

        next_vx = vx + (ax * self.dt_s)
        next_vy = vy + (ay * self.dt_s)
        next_x = x + (next_vx * self.dt_s)
        next_y = y + (next_vy * self.dt_s)
        self.state["relative_x_m"] = round(next_x, 3)
        self.state["relative_y_m"] = round(next_y, 3)
        self.state["relative_vx_mps"] = round(next_vx, 3)
        self.state["relative_vy_mps"] = round(next_vy, 3)
        self.state["fuel_kg"] = round(float(self.state["fuel_kg"]) - fuel_cost, 3)

    def _update_geometry(self, state: dict[str, Any]) -> None:
        range_to_target = sqrt(
            (float(state["relative_x_m"]) ** 2) + (float(state["relative_y_m"]) ** 2)
        )
        state["range_to_target_m"] = round(range_to_target, 3)
        if range_to_target > 60.0:
            state["mission_phase"] = "corridor"
        elif range_to_target > float(state["keep_out_radius_m"]) + 5.0:
            state["mission_phase"] = "approach"
        else:
            state["mission_phase"] = "inspection"
