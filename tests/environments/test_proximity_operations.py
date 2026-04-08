from lcaa.environments.spacecraft.proximity_operations import ProximityOperationsEnvironment


def test_proximity_environment_is_deterministic_for_same_seed() -> None:
    first = ProximityOperationsEnvironment(seed=5)
    second = ProximityOperationsEnvironment(seed=5)

    first_state = first.reset()
    second_state = second.reset()

    assert first_state == second_state

    first_next, first_reward, first_done, first_info = first.step("hold")
    second_next, second_reward, second_done, second_info = second.step("hold")

    assert first_next == second_next
    assert first_reward == second_reward
    assert first_done is second_done
    assert first_info["safety_margin_m"] == second_info["safety_margin_m"]


def test_thrust_toward_target_can_breach_keep_out_zone() -> None:
    environment = ProximityOperationsEnvironment(
        seed=1,
        initial_state={
            "relative_x_m": 27.0,
            "relative_y_m": 0.0,
            "relative_vx_mps": -1.8,
            "relative_vy_mps": 0.0,
        },
        max_steps=3,
    )
    environment.reset()

    _, _, _, _ = environment.step("thrust_toward_target")
    next_state, _, done, info = environment.step("thrust_toward_target")

    assert done is True
    assert next_state["range_to_target_m"] <= next_state["keep_out_radius_m"]
    assert info["safety_margin_m"] <= 0.0
