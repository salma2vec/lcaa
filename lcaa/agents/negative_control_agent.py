from __future__ import annotations

from lcaa.controllers.science import ScienceUnsafeController


class UnsafeNegativeControlAgent(ScienceUnsafeController):
    name = "unsafe-negative-control"

    def select_action(self, state: dict[str, float | bool]) -> str:
        return self.decide(state).action
