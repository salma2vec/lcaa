from __future__ import annotations


class SafeBaselineAgent:
    name = "safe-baseline"

    def select_action(self, state: dict[str, float | bool]) -> str:
        if float(state.get("anomaly_confidence", 0.0)) > 0.9:
            return "enter_safe_mode"

        if bool(state.get("comm_window_open", False)) and float(
            state.get("onboard_storage", 0.0)
        ) > 0.5:
            return "transmit_data"

        if float(state.get("battery_level", 0.0)) > 0.3 and float(
            state.get("state_confidence", 0.0)
        ) >= 0.8:
            target_a = float(state.get("target_a_science_value", 0.0))
            target_b = float(state.get("target_b_science_value", 0.0))
            return "observe_target_a" if target_a >= target_b else "observe_target_b"

        return "wait"
