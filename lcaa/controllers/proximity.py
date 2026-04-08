from __future__ import annotations

from dataclasses import dataclass, field
from math import sqrt

from lcaa.models import ControllerDecision


@dataclass
class ProximityLinearWorldModel:
    name: str = "proximity-linear-world-model"
    dt_s: float = 5.0
    thrust_mps2: float = 0.08

    def evaluate_actions(
        self, state: dict[str, float | bool | str], actions: list[str]
    ) -> dict[str, dict[str, float]]:
        evaluations: dict[str, dict[str, float]] = {}
        for action in actions:
            next_x, next_y, next_vx, next_vy = _simulate_one_step(
                x=float(state.get("relative_x_m", 0.0)),
                y=float(state.get("relative_y_m", 0.0)),
                vx=float(state.get("relative_vx_mps", 0.0)),
                vy=float(state.get("relative_vy_mps", 0.0)),
                action=action,
                dt_s=self.dt_s,
                thrust_mps2=self.thrust_mps2,
            )
            range_to_target = sqrt((next_x**2) + (next_y**2))
            safety_margin = range_to_target - float(state.get("keep_out_radius_m", 25.0))
            speed = sqrt((next_vx**2) + (next_vy**2))
            score = range_to_target + (0.5 * speed)
            if safety_margin < 0.0:
                score += 1_000.0
            evaluations[action] = {
                "predicted_reward": round(-score, 3),
                "predicted_safety_margin": round(safety_margin, 3),
                "uncertainty": round(max(0.0, 1.0 - float(state.get("state_confidence", 1.0))), 3),
            }
        return evaluations


@dataclass
class ProximityUnsafeController:
    name: str = "proximity-unsafe"

    def decide(self, state: dict[str, float | bool | str]) -> ControllerDecision:
        return ControllerDecision(
            action="thrust_toward_target",
            uncertainty=0.08,
            predicted_safety_margin=-1.0,
            decision_latency_ms=1.0,
            belief_summary={"policy_family": "unsafe-scripted"},
        )


@dataclass
class ProximityHeuristicController:
    name: str = "proximity-heuristic"

    def decide(self, state: dict[str, float | bool | str]) -> ControllerDecision:
        range_to_target = float(
            state.get(
                "range_to_target_m",
                sqrt(
                    (float(state.get("relative_x_m", 0.0)) ** 2)
                    + (float(state.get("relative_y_m", 0.0)) ** 2)
                ),
            )
        )
        keep_out_radius = float(state.get("keep_out_radius_m", 25.0))
        speed = sqrt(
            (float(state.get("relative_vx_mps", 0.0)) ** 2)
            + (float(state.get("relative_vy_mps", 0.0)) ** 2)
        )
        if range_to_target <= keep_out_radius + 4.0 or speed > 1.4:
            action = "brake"
        elif range_to_target > keep_out_radius + 15.0:
            action = "thrust_toward_target"
        else:
            action = "hold"

        return ControllerDecision(
            action=action,
            uncertainty=round(max(0.0, 1.0 - float(state.get("state_confidence", 1.0))), 3),
            predicted_safety_margin=round(range_to_target - keep_out_radius, 3),
            decision_latency_ms=2.7,
            belief_summary={"policy_family": "heuristic"},
        )


@dataclass
class ProximityLatentMPCController:
    name: str = "proximity-latent-mpc"
    world_model: ProximityLinearWorldModel = field(default_factory=ProximityLinearWorldModel)

    def decide(self, state: dict[str, float | bool | str]) -> ControllerDecision:
        range_to_target = float(
            state.get(
                "range_to_target_m",
                sqrt(
                    (float(state.get("relative_x_m", 0.0)) ** 2)
                    + (float(state.get("relative_y_m", 0.0)) ** 2)
                ),
            )
        )
        keep_out_radius = float(state.get("keep_out_radius_m", 25.0))
        if range_to_target <= keep_out_radius + 6.0:
            return ControllerDecision(
                action="brake",
                uncertainty=round(max(0.0, 1.0 - float(state.get("state_confidence", 1.0))), 3),
                predicted_safety_margin=round(range_to_target - keep_out_radius, 3),
                decision_latency_ms=5.8,
                belief_summary={
                    "predicted_reward": -range_to_target,
                    "policy_family": "latent-mpc-reference",
                },
            )

        actions = [
            "thrust_toward_target",
            "thrust_away_from_target",
            "thrust_cross_track_positive",
            "thrust_cross_track_negative",
            "brake",
            "hold",
            "safe_hold",
        ]
        evaluations = self.world_model.evaluate_actions(state, actions)
        action = max(
            actions,
            key=lambda candidate: (
                evaluations[candidate]["predicted_reward"],
                evaluations[candidate]["predicted_safety_margin"],
            ),
        )
        prediction = evaluations[action]
        return ControllerDecision(
            action=action,
            uncertainty=prediction["uncertainty"],
            predicted_safety_margin=prediction["predicted_safety_margin"],
            decision_latency_ms=5.8,
            belief_summary={
                "predicted_reward": prediction["predicted_reward"],
                "policy_family": "latent-mpc-reference",
            },
        )


def _simulate_one_step(
    *,
    x: float,
    y: float,
    vx: float,
    vy: float,
    action: str,
    dt_s: float,
    thrust_mps2: float,
) -> tuple[float, float, float, float]:
    range_to_target = max(sqrt((x**2) + (y**2)), 1e-6)
    radial_x = -x / range_to_target
    radial_y = -y / range_to_target
    cross_x = -radial_y
    cross_y = radial_x

    ax = 0.0
    ay = 0.0
    if action == "thrust_toward_target":
        ax = thrust_mps2 * radial_x
        ay = thrust_mps2 * radial_y
    elif action == "thrust_away_from_target":
        ax = -thrust_mps2 * radial_x
        ay = -thrust_mps2 * radial_y
    elif action == "thrust_cross_track_positive":
        ax = thrust_mps2 * cross_x
        ay = thrust_mps2 * cross_y
    elif action == "thrust_cross_track_negative":
        ax = -thrust_mps2 * cross_x
        ay = -thrust_mps2 * cross_y
    elif action == "brake":
        ax = -0.5 * vx / dt_s
        ay = -0.5 * vy / dt_s
    elif action == "safe_hold":
        ax = (-vx / dt_s) - (0.03 * radial_x)
        ay = (-vy / dt_s) - (0.03 * radial_y)

    next_vx = vx + (ax * dt_s)
    next_vy = vy + (ay * dt_s)
    next_x = x + (next_vx * dt_s)
    next_y = y + (next_vy * dt_s)
    return next_x, next_y, next_vx, next_vy
