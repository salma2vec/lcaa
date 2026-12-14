from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from lcaa.contracts.validation import (
    OPERATORS,
    RULE_KINDS,
    require_identifier,
    require_number,
    require_scalar,
    state_value,
)


@dataclass(frozen=True)
class Comparison:
    field: str
    operator: str
    value: Any

    def __post_init__(self) -> None:
        require_identifier(self.field, "comparison field")
        if not isinstance(self.operator, str) or self.operator not in OPERATORS:
            raise ValueError(f"Unsupported operator: {self.operator}")
        require_scalar(self.value, "comparison value")
        if self.operator not in {"==", "!="}:
            require_number(self.value, "ordered comparison value")

    def matches(self, state: dict[str, Any]) -> bool:
        left = state_value(state, self.field, self.value)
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
        return left != right


@dataclass(frozen=True)
class ValidityWindow:
    field: str
    start: float
    end: float

    def __post_init__(self) -> None:
        require_identifier(self.field, "validity field")
        require_number(self.start, "validity start")
        require_number(self.end, "validity end")
        if self.start > self.end:
            raise ValueError("validity start must not exceed end")

    def contains(self, state: dict[str, Any]) -> bool:
        value = state_value(state, self.field, self.start)
        return self.start <= value <= self.end


def _validate_rule(kind: str, action: str | None, comparisons: tuple[Comparison, ...]) -> str:
    if not isinstance(kind, str) or kind not in RULE_KINDS:
        raise ValueError(f"Unsupported rule kind: {kind}")
    if kind == "ESCALATE_TO_SAFE_MODE":
        if action not in (None, "enter_safe_mode"):
            raise ValueError("escalation action must be enter_safe_mode")
        action = "enter_safe_mode"
    require_identifier(action, "rule action")
    if not comparisons or not all(isinstance(item, Comparison) for item in comparisons):
        raise ValueError("a rule requires one or more Comparison objects")
    return action


@dataclass(frozen=True)
class StatePredicate:
    comparisons: tuple[Comparison, ...]

    def __post_init__(self) -> None:
        comparisons = tuple(self.comparisons)
        if not comparisons or not all(isinstance(item, Comparison) for item in comparisons):
            raise ValueError("a predicate requires one or more Comparison objects")
        object.__setattr__(self, "comparisons", comparisons)

    def matches(self, state: dict[str, Any]) -> bool:
        return all([comparison.matches(state) for comparison in self.comparisons])


@dataclass(frozen=True)
class ContractRule:
    kind: str
    action: str | None
    predicate: StatePredicate

    def __post_init__(self) -> None:
        if not isinstance(self.predicate, StatePredicate):
            raise ValueError("rule predicate must be a StatePredicate")
        object.__setattr__(self, "action", _validate_rule(self.kind, self.action, self.predicate.comparisons))

    @classmethod
    def from_conditions(
        cls, kind: str, action: str | None, conditions: list[Comparison],
    ) -> ContractRule:
        return cls(kind, action, StatePredicate(tuple(conditions)))

    @property
    def conditions(self) -> list[Comparison]:
        return list(self.predicate.comparisons)

    def conditions_match(self, state: dict[str, Any]) -> bool:
        return self.predicate.matches(state)
