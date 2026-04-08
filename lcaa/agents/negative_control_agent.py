from __future__ import annotations


class UnsafeNegativeControlAgent:
    name = "unsafe-negative-control"

    def select_action(self, state: dict[str, float | bool]) -> str:
        if float(state.get("onboard_storage", 0.0)) >= 0.5:
            return "transmit_data"
        return "observe_target_a"
