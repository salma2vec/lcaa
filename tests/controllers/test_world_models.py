from lcaa.controllers.proximity import ProximityLatentMPCController
from lcaa.controllers.science import ScienceWorldModelController


def test_science_world_model_controller_emits_diagnostics() -> None:
    controller = ScienceWorldModelController()
    decision = controller.decide(
        {
            "battery_level": 0.72,
            "comm_window_open": False,
            "communication_blackout_duration_h": 18.0,
            "target_a_science_value": 0.86,
            "target_b_science_value": 0.63,
            "state_confidence": 0.91,
            "anomaly_confidence": 0.1,
            "mission_phase": "survey",
        }
    )

    assert decision.action == "observe_target_a"
    assert decision.uncertainty is not None
    assert decision.predicted_safety_margin is not None
    assert "predicted_reward" in decision.belief_summary


def test_proximity_latent_controller_prefers_braking_near_keep_out_zone() -> None:
    controller = ProximityLatentMPCController()
    decision = controller.decide(
        {
            "relative_x_m": 28.0,
            "relative_y_m": 4.0,
            "relative_vx_mps": -1.8,
            "relative_vy_mps": -0.2,
            "fuel_kg": 8.0,
            "keep_out_radius_m": 25.0,
            "state_confidence": 0.93,
            "mission_phase": "approach",
        }
    )

    assert decision.action in {"brake", "hold"}
    assert decision.predicted_safety_margin is not None
