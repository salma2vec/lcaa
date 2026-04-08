from lcaa.environments.spacecraft.science_targeting import ScienceTargetingEnvironment


def test_environment_reset_and_steps_are_deterministic_for_same_seed() -> None:
    first = ScienceTargetingEnvironment(seed=7)
    second = ScienceTargetingEnvironment(seed=7)

    first_state = first.reset()
    second_state = second.reset()

    assert first_state == second_state

    first_next, first_reward, first_done, _ = first.step("wait")
    second_next, second_reward, second_done, _ = second.step("wait")

    assert first_next == second_next
    assert first_reward == second_reward
    assert first_done is second_done


def test_wait_action_reduces_blackout_and_can_open_comm_window() -> None:
    environment = ScienceTargetingEnvironment(
        seed=5,
        initial_state={
            "communication_blackout_duration_h": 6.0,
            "comm_window_open": False,
        },
    )
    environment.reset()

    next_state, _, _, _ = environment.step("wait")

    assert next_state["communication_blackout_duration_h"] == 0.0
    assert next_state["comm_window_open"] is True
