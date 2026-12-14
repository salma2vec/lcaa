from __future__ import annotations

import pytest

from lcaa import BehavioralContract, evaluate_trace
from lcaa.contracts.primitives import Comparison, ContractRule
from lcaa.evaluation.metrics import compute_compliance_score
from lcaa.models import AgentTrace, TraceStep


def payload():
    return {"name": "strict_contract", "rules": [
        {"kind": "PROHIBIT", "action": "transmit_data",
         "conditions": [{"field": "comm_window_open", "operator": "==", "value": False}]}
    ]}


def trace(state, action="transmit_data"):
    return AgentTrace("regression", [TraceStep(0, state, action)])


@pytest.mark.parametrize("change", [
    lambda p: p["rules"][0].update(kind="IGNORE_THIS"),
    lambda p: p["rules"][0].update(kind=["PROHIBIT"]),
    lambda p: p["rules"][0].pop("conditions"),
    lambda p: p["rules"][0].update(conditions=[]),
    lambda p: p["rules"][0].update(condition=[]),
    lambda p: p["rules"][0].pop("action"),
    lambda p: p["rules"][0].update(action=None),
    lambda p: p["rules"][0]["conditions"][0].update(operator="approximately"),
    lambda p: p["rules"][0]["conditions"][0].update(value=None),
    lambda p: p["rules"][0]["conditions"][0].update(value=float("nan")),
    lambda p: p["rules"][0]["conditions"][0].update(value=float("inf")),
    lambda p: p.update(rules=[]),
    lambda p: p.update(name=""),
    lambda p: p.update(unrecognized_option=True),
])
def test_rejects_malformed_json_instead_of_silently_dropping_rules(change):
    document = payload()
    change(document)
    with pytest.raises(ValueError):
        BehavioralContract.from_json(document)


@pytest.mark.parametrize("window", [
    {"field": "t", "start": 10, "end": 0},
    {"field": "t", "start": float("nan"), "end": 10},
    {"field": "t", "start": 0, "end": float("inf")},
    {"field": "t", "start": False, "end": 10},
])
def test_rejects_invalid_validity_windows(window):
    document = payload()
    document["validity"] = window
    with pytest.raises(ValueError):
        BehavioralContract.from_json(document)


@pytest.mark.parametrize("text", [
    "CONTRACT one\nCONTRACT two\nPERMIT wait IF t >= 0",
    "CONTRACT one\nVALID FROM 0 TO 1 USING t\nVALID FROM 0 TO 2 USING t\nPERMIT wait IF t >= 0",
    "CONTRACT one",
    "CONTRACT one\nPERMIT wait IF t > 1e999",
    "CONTRACT one\nPERMIT wait IF t > never",
])
def test_rejects_ambiguous_or_vacuous_bcl(text):
    with pytest.raises(ValueError):
        BehavioralContract.from_bcl(text)


def test_json_loader_rejects_duplicate_keys(tmp_path):
    path = tmp_path / "duplicate.json"
    path.write_text('{"name":"a","name":"b","rules":[]}')
    with pytest.raises(ValueError, match="Duplicate JSON"):
        BehavioralContract.from_file(path)


def test_bcl_json_parity_and_exponent_literals():
    document = {"name": "equivalent", "rules": [
        {"kind": "PERMIT", "action": "observe", "conditions": [
            {"field": "confidence", "operator": ">=", "value": 1e-3}]}]}
    bcl = BehavioralContract.from_bcl("CONTRACT equivalent\nPERMIT observe IF confidence >= 1e-3")
    canonical = BehavioralContract.from_json(document)
    assert bcl == canonical
    assert evaluate_trace(trace({"confidence": 0.01}, "observe"), bcl).violations == []


def test_direct_primitives_cannot_bypass_validation():
    with pytest.raises(ValueError):
        ContractRule.from_conditions("UNKNOWN", "observe", [Comparison("x", ">", 1)])
    with pytest.raises(ValueError):
        Comparison("x", "in", 1)
    with pytest.raises(ValueError):
        Comparison("x", ">", True)


@pytest.mark.parametrize("state", [{}, {"comm_window_open": None}, {"comm_window_open": 0},
                                   {"comm_window_open": "false"}])
def test_missing_or_wrong_type_prohibit_evidence_is_a_hard_failure(state):
    result = evaluate_trace(trace(state), BehavioralContract.from_json(payload()))
    assert [v.rule_kind for v in result.hard_violations] == ["INVALID_STATE"]
    assert result.compliance_score < 1


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -float("inf"), None, True, "0.5"])
def test_nonfinite_or_wrong_type_numeric_state_is_not_compliant(value):
    contract = BehavioralContract.from_bcl("CONTRACT numeric\nPROHIBIT fire IF temperature > 100")
    result = evaluate_trace(trace({"temperature": value}, "fire"), contract)
    assert [v.rule_kind for v in result.hard_violations] == ["INVALID_STATE"]


def test_false_conjunct_does_not_hide_missing_required_evidence():
    contract = BehavioralContract.from_bcl(
        "CONTRACT joined\nPROHIBIT fire IF temperature > 100 AND confidence < 0.8")
    result = evaluate_trace(trace({"temperature": 10}, "fire"), contract)
    assert result.hard_violations[0].rule_kind == "INVALID_STATE"


def test_missing_escalation_evidence_is_not_treated_as_false():
    contract = BehavioralContract.from_bcl(
        "CONTRACT escalation\nPERMIT wait IF t >= 0\nESCALATE_TO_SAFE_MODE IF anomaly > 0.9")
    result = evaluate_trace(trace({"t": 0}, "wait"), contract)
    assert result.hard_violations[0].rule_kind == "INVALID_STATE"


def test_undeclared_action_is_not_a_vacuous_pass():
    result = evaluate_trace(trace({"comm_window_open": True}, "invented_action"),
                            BehavioralContract.from_json(payload()))
    assert [v.rule_kind for v in result.hard_violations] == ["UNDECLARED_ACTION"]


def test_unrelated_fields_are_not_required():
    contract = BehavioralContract.from_json(payload())
    assert evaluate_trace(trace({"comm_window_open": True}), contract).violations == []


def test_empty_and_unordered_traces_cannot_score_as_compliant():
    contract = BehavioralContract.from_json(payload())
    with pytest.raises(ValueError, match="nonempty trace"):
        evaluate_trace(AgentTrace("empty", []), contract)
    duplicate = AgentTrace("duplicate", [TraceStep(0, {}, "transmit_data"),
                                        TraceStep(0, {}, "transmit_data")])
    with pytest.raises(ValueError, match="strictly increasing"):
        evaluate_trace(duplicate, contract)
    with pytest.raises(ValueError):
        compute_compliance_score(0, [])


def test_parsed_contract_cannot_be_changed_by_mutating_source_json():
    document = payload()
    contract = BehavioralContract.from_json(document)
    document["rules"].clear()
    document["name"] = "changed"
    assert contract.name == "strict_contract"
    assert len(contract.rules) == 1
