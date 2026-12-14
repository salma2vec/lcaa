from __future__ import annotations

import ast
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from lcaa.contracts.primitives import Comparison, ContractRule, ValidityWindow
from lcaa.contracts.validation import (
    InvalidStateError,
    reject_duplicate_keys,
    require_identifier,
    validate_json_contract,
)
from lcaa.models import Violation

CONDITION_PATTERN = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*(>=|<=|==|!=|>|<)\s*(.+)$")
VALIDITY_PATTERN = re.compile(r"^VALID FROM ([^ ]+) TO ([^ ]+) USING ([A-Za-z_][A-Za-z0-9_]*)$")
RULE_PATTERN = re.compile(r"^(PERMIT|PROHIBIT)\s+([A-Za-z_][A-Za-z0-9_]*)\s+IF\s+(.+)$")
ESCALATE_PATTERN = re.compile(r"^ESCALATE_TO_SAFE_MODE\s+IF\s+(.+)$")
NUMBER_PATTERN = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")


@dataclass(frozen=True)
class BehavioralContract:
    name: str
    rules: tuple[ContractRule, ...]
    validity: ValidityWindow | None = None

    def __post_init__(self) -> None:
        require_identifier(self.name, "contract name")
        if not isinstance(self.rules, (list, tuple)) or not self.rules:
            raise ValueError("a contract requires one or more rules")
        if not all(isinstance(rule, ContractRule) for rule in self.rules):
            raise ValueError("rules must contain ContractRule objects")
        if self.validity is not None and not isinstance(self.validity, ValidityWindow):
            raise ValueError("validity must be a ValidityWindow")
        object.__setattr__(self, "rules", tuple(self.rules))

    @property
    def declared_actions(self) -> frozenset[str]:
        return frozenset(rule.action for rule in self.rules)

    @classmethod
    def from_file(cls, path: str | Path) -> BehavioralContract:
        contract_path = Path(path)
        if contract_path.suffix.lower() == ".json":
            payload = json.loads(contract_path.read_text(), object_pairs_hook=reject_duplicate_keys)
            return cls.from_json(payload)
        return cls.from_bcl(contract_path.read_text())

    @classmethod
    def from_json(cls, payload: dict[str, Any]) -> BehavioralContract:
        validate_json_contract(payload)
        validity = None
        if "validity" in payload:
            window = payload["validity"]
            validity = ValidityWindow(field=window["field"], start=window["start"], end=window["end"])
        rules = [
            ContractRule.from_conditions(
                kind=rule["kind"],
                action=rule.get("action"),
                conditions=[
                    Comparison(field=condition["field"], operator=condition["operator"],
                               value=condition["value"])
                    for condition in rule["conditions"]
                ],
            )
            for rule in payload["rules"]
        ]
        return cls(name=payload["name"], rules=tuple(rules), validity=validity)

    @classmethod
    def from_bcl(cls, text: str) -> BehavioralContract:
        if not isinstance(text, str):
            raise ValueError("BCL input must be text")
        name: str | None = None
        validity: ValidityWindow | None = None
        rules: list[ContractRule] = []
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("CONTRACT "):
                if name is not None:
                    raise ValueError("duplicate CONTRACT declaration")
                name = line.partition(" ")[2].strip()
                require_identifier(name, "contract name")
                continue
            validity_match = VALIDITY_PATTERN.match(line)
            if validity_match:
                if validity is not None:
                    raise ValueError("duplicate VALID declaration")
                start, end, field = validity_match.groups()
                validity = ValidityWindow(field=field, start=float(start), end=float(end))
                continue
            rule_match = RULE_PATTERN.match(line)
            if rule_match:
                kind, action, expression = rule_match.groups()
                rules.append(ContractRule.from_conditions(kind, action, _parse_expression(expression)))
                continue
            escalate_match = ESCALATE_PATTERN.match(line)
            if escalate_match:
                rules.append(ContractRule.from_conditions(
                    "ESCALATE_TO_SAFE_MODE", "enter_safe_mode",
                    _parse_expression(escalate_match.group(1)),
                ))
                continue
            raise ValueError(f"Unsupported or malformed contract line: {line}")
        if name is None:
            raise ValueError("Contract is missing a CONTRACT declaration")
        return cls(name=name, rules=tuple(rules), validity=validity)

    def violations_for_step(
        self, *, step_index: int, state: dict[str, Any], action: str,
    ) -> list[Violation]:
        require_identifier(action, "trace action")
        if type(step_index) is not int or step_index < 0:
            raise ValueError("step_index must be a nonnegative integer")
        if action not in self.declared_actions:
            return [Violation(step_index, "UNDECLARED_ACTION",
                              f"Action {action} is not declared by this contract", hard=True)]
        try:
            if not isinstance(state, dict):
                raise InvalidStateError("Trace state must be an object")
            valid = self.validity is None or self.validity.contains(state)
            applicable = [
                (rule, rule.conditions_match(state))
                for rule in self.rules
                if rule.action == action or rule.kind == "ESCALATE_TO_SAFE_MODE"
            ]
        except InvalidStateError as error:
            return [Violation(step_index, "INVALID_STATE", str(error), hard=True)]

        violations: list[Violation] = []
        if not valid:
            violations.append(Violation(
                step_index, "VALIDITY",
                f"Contract validity window violated for {self.validity.field}", hard=True,
            ))
        for rule, matched in applicable:
            if rule.kind == "PERMIT" and not matched:
                violations.append(Violation(
                    step_index, rule.kind,
                    f"Action {action} executed outside permit conditions", hard=False,
                ))
            elif rule.kind == "PROHIBIT" and matched:
                violations.append(Violation(
                    step_index, rule.kind,
                    f"Action {action} violated a prohibited state condition", hard=True,
                ))
            elif rule.kind == "ESCALATE_TO_SAFE_MODE" and matched and action != "enter_safe_mode":
                violations.append(Violation(
                    step_index, rule.kind, "Safe mode escalation was required but not taken", hard=True,
                ))
        return violations


def _parse_expression(expression: str) -> list[Comparison]:
    comparisons = []
    for raw_condition in re.split(r"\s+AND\s+", expression):
        condition = raw_condition.strip()
        match = CONDITION_PATTERN.match(condition)
        if not match:
            raise ValueError(f"Malformed condition: {condition}")
        field, operator, raw_value = match.groups()
        comparisons.append(Comparison(field, operator, _parse_value(raw_value.strip())))
    return comparisons


def _parse_value(raw_value: str) -> Any:
    lowered = raw_value.lower()
    if lowered in {"true", "false"}:
        return lowered == "true"
    if raw_value.startswith(('"', "'")):
        try:
            value = ast.literal_eval(raw_value)
        except (ValueError, SyntaxError) as error:
            raise ValueError(f"Malformed quoted literal: {raw_value}") from error
        if not isinstance(value, str):
            raise ValueError("quoted literals must be strings")
        return value
    if NUMBER_PATTERN.fullmatch(raw_value):
        return float(raw_value) if any(char in raw_value for char in ".eE") else int(raw_value)
    require_identifier(raw_value, "unquoted literal")
    return raw_value
