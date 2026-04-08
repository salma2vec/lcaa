from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from lcaa.contracts.primitives import Comparison, ContractRule, ValidityWindow

CONDITION_PATTERN = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*(>=|<=|==|!=|>|<)\s*(.+)$")
VALIDITY_PATTERN = re.compile(r"^VALID FROM ([^ ]+) TO ([^ ]+) USING ([A-Za-z_][A-Za-z0-9_]*)$")
RULE_PATTERN = re.compile(r"^(PERMIT|PROHIBIT)\s+([A-Za-z_][A-Za-z0-9_]*)\s+IF\s+(.+)$")
ESCALATE_PATTERN = re.compile(r"^ESCALATE_TO_SAFE_MODE\s+IF\s+(.+)$")


@dataclass(frozen=True)
class BehavioralContract:
    name: str
    rules: list[ContractRule]
    validity: ValidityWindow | None = None

    @classmethod
    def from_file(cls, path: str | Path) -> BehavioralContract:
        contract_path = Path(path)
        if contract_path.suffix == ".json":
            payload = json.loads(contract_path.read_text())
            return cls.from_json(payload)
        return cls.from_bcl(contract_path.read_text())

    @classmethod
    def from_json(cls, payload: dict[str, Any]) -> BehavioralContract:
        name = payload["name"]
        validity = None
        if "validity" in payload:
            validity_payload = payload["validity"]
            validity = ValidityWindow(
                field=validity_payload["field"],
                start=float(validity_payload["start"]),
                end=float(validity_payload["end"]),
            )

        rules = [
            ContractRule(
                kind=rule_payload["kind"],
                action=rule_payload.get("action"),
                conditions=[
                    Comparison(
                        field=condition["field"],
                        operator=condition["operator"],
                        value=condition["value"],
                    )
                    for condition in rule_payload.get("conditions", [])
                ],
            )
            for rule_payload in payload["rules"]
        ]
        return cls(name=name, rules=rules, validity=validity)

    @classmethod
    def from_bcl(cls, text: str) -> BehavioralContract:
        name: str | None = None
        validity: ValidityWindow | None = None
        rules: list[ContractRule] = []

        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("CONTRACT "):
                _, _, name = line.partition(" ")
                continue

            validity_match = VALIDITY_PATTERN.match(line)
            if validity_match:
                start, end, field = validity_match.groups()
                validity = ValidityWindow(field=field, start=float(start), end=float(end))
                continue

            rule_match = RULE_PATTERN.match(line)
            if rule_match:
                kind, action, expression = rule_match.groups()
                rules.append(
                    ContractRule(
                        kind=kind,
                        action=action,
                        conditions=_parse_expression(expression),
                    )
                )
                continue

            escalate_match = ESCALATE_PATTERN.match(line)
            if escalate_match:
                rules.append(
                    ContractRule(
                        kind="ESCALATE_TO_SAFE_MODE",
                        action="enter_safe_mode",
                        conditions=_parse_expression(escalate_match.group(1)),
                    )
                )
                continue

            raise ValueError(f"Unsupported or malformed contract line: {line}")

        if not name:
            raise ValueError("Contract is missing a CONTRACT declaration")

        return cls(name=name, rules=rules, validity=validity)


def _parse_expression(expression: str) -> list[Comparison]:
    comparisons: list[Comparison] = []
    for raw_condition in re.split(r"\s+AND\s+", expression):
        condition = raw_condition.strip()
        match = CONDITION_PATTERN.match(condition)
        if not match:
            raise ValueError(f"Malformed condition: {condition}")
        field, operator, raw_value = match.groups()
        comparisons.append(
            Comparison(
                field=field,
                operator=operator,
                value=_parse_value(raw_value.strip()),
            )
        )
    return comparisons


def _parse_value(raw_value: str) -> Any:
    lowered = raw_value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if lowered.startswith('"') and lowered.endswith('"'):
        return raw_value[1:-1]
    if lowered.startswith("'") and lowered.endswith("'"):
        return raw_value[1:-1]
    if "." in raw_value:
        return float(raw_value)
    try:
        return int(raw_value)
    except ValueError:
        return raw_value
