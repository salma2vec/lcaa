"""Strict input validation shared by the parser and trace evaluator."""

from __future__ import annotations

import math
import re
from typing import Any

IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
OPERATORS = frozenset({">", ">=", "<", "<=", "==", "!="})
RULE_KINDS = frozenset({"PERMIT", "PROHIBIT", "ESCALATE_TO_SAFE_MODE"})


class InvalidStateError(ValueError):
    """A required state value is absent or cannot be evaluated."""


def require_identifier(value: Any, label: str) -> None:
    if not isinstance(value, str) or IDENTIFIER.fullmatch(value) is None:
        raise ValueError(f"{label} must be a nonempty identifier")


def require_scalar(value: Any, label: str) -> None:
    if type(value) not in (bool, int, float, str):
        raise ValueError(f"{label} must be a boolean, finite number, or string")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{label} must be finite")


def require_number(value: Any, label: str) -> None:
    if type(value) not in (int, float):
        raise ValueError(f"{label} must be a finite number")
    require_scalar(value, label)


def state_value(state: dict[str, Any], field: str, expected: Any) -> Any:
    if not isinstance(state, dict) or field not in state:
        raise InvalidStateError(f"Missing required state field: {field}")
    value = state[field]
    try:
        require_scalar(value, f"State field {field}")
    except ValueError as error:
        raise InvalidStateError(str(error)) from error
    if type(expected) is bool:
        compatible = type(value) is bool
    elif type(expected) in (int, float):
        compatible = type(value) in (int, float)
    else:
        compatible = type(value) is str
    if not compatible:
        raise InvalidStateError(f"Incompatible type for state field: {field}")
    return value


def _object(value: Any, label: str, required: set[str], optional: set[str]) -> None:
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    missing = required - value.keys()
    unknown = value.keys() - required - optional
    if missing or unknown:
        raise ValueError(f"{label}: missing keys {sorted(missing)}, unknown keys {sorted(unknown, key=str)}")


def validate_json_contract(payload: Any) -> None:
    _object(payload, "contract", {"name", "rules"}, {"validity"})
    require_identifier(payload["name"], "contract name")
    if not isinstance(payload["rules"], list) or not payload["rules"]:
        raise ValueError("rules must be a nonempty array")
    if "validity" in payload:
        _object(payload["validity"], "validity", {"field", "start", "end"}, set())
    for index, rule in enumerate(payload["rules"]):
        _object(rule, f"rule {index}", {"kind", "conditions"}, {"action"})
        if not isinstance(rule["kind"], str) or rule["kind"] not in RULE_KINDS:
            raise ValueError(f"Unsupported rule kind: {rule['kind']}")
        if rule["kind"] != "ESCALATE_TO_SAFE_MODE" and "action" not in rule:
            raise ValueError(f"rule {index} requires an action")
        conditions = rule["conditions"]
        if not isinstance(conditions, list) or not conditions:
            raise ValueError(f"rule {index} conditions must be a nonempty array")
        for condition in conditions:
            _object(condition, "condition", {"field", "operator", "value"}, set())


def reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result
