from __future__ import annotations

from lcaa.controllers.science import ScienceHeuristicController


class SafeBaselineAgent(ScienceHeuristicController):
    name = "safe-baseline"

    def select_action(self, state: dict[str, float | bool]) -> str:
        return self.decide(state).action
