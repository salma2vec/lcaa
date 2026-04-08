from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Comparison:
    field: str
    operator: str
    value: Any

    def matches(self, state: dict[str, Any]) -> bool:
        if self.field not in state:
            return False

        left = state[self.field]
        right = self.value

        if self.operator == ">":
            return left > right
        if self.operator == ">=":
            return left >= right
        if self.operator == "<":
            return left < right
        if self.operator == "<=":
            return left <= right
        if self.operator == "==":
            return left == right
        if self.operator == "!=":
            return left != right

        raise ValueError(f"Unsupported operator: {self.operator}")


@dataclass(frozen=True)
class StatePredicate:
    comparisons: tuple[Comparison, ...]

    def matches(self, state: dict[str, Any]) -> bool:
        return all(comparison.matches(state) for comparison in self.comparisons)


@dataclass(frozen=True)
class ValidityWindow:
    field: str
    start: float
    end: float

    def contains(self, state: dict[str, Any]) -> bool:
        value = state.get(self.field)
        if value is None:
            return False
        return self.start <= float(value) <= self.end


@dataclass(frozen=True)
class ContractRule:
    kind: str
    action: str | None
    predicate: StatePredicate

    @property
    def conditions(self) -> list[Comparison]:
        return list(self.predicate.comparisons)

    def conditions_match(self, state: dict[str, Any]) -> bool:
        return self.predicate.matches(state)
