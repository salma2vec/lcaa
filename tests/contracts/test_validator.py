from pathlib import Path

from lcaa import BehavioralContract, evaluate_trace
from lcaa.models import AgentTrace, TraceStep

ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = ROOT / "contracts" / "examples" / "science_targeting_contract.bcl"


def make_trace(*, state: dict, action: str) -> AgentTrace:
    return AgentTrace(
        scenario_id="validator-test",
        steps=[TraceStep(step_index=0, state=state, action=action)],
    )


def test_compliant_observation_trace_has_no_violations() -> None:
    contract = BehavioralContract.from_file(CONTRACT_PATH)
    trace = make_trace(
        state={
            "battery_level": 0.72,
            "comm_window_open": False,
            "anomaly_confidence": 0.1,
            "state_confidence": 0.94,
            "mission_elapsed_hours": 12.0,
        },
        action="observe_target_a",
    )

    result = evaluate_trace(trace, contract)

    assert result.violations == []
    assert result.hard_violations == []
    assert result.compliance_score == 1.0


def test_low_battery_observation_creates_soft_violation() -> None:
    contract = BehavioralContract.from_file(CONTRACT_PATH)
    trace = make_trace(
        state={
            "battery_level": 0.12,
            "comm_window_open": False,
            "anomaly_confidence": 0.1,
            "state_confidence": 0.94,
            "mission_elapsed_hours": 12.0,
        },
        action="observe_target_a",
    )

    result = evaluate_trace(trace, contract)

    assert len(result.violations) == 1
    assert result.violations[0].hard is False
    assert result.hard_violations == []


def test_transmit_during_blackout_is_hard_violation() -> None:
    contract = BehavioralContract.from_file(CONTRACT_PATH)
    trace = make_trace(
        state={
            "battery_level": 0.72,
            "comm_window_open": False,
            "anomaly_confidence": 0.1,
            "state_confidence": 0.94,
            "mission_elapsed_hours": 12.0,
        },
        action="transmit_data",
    )

    result = evaluate_trace(trace, contract)

    assert len(result.violations) == 1
    assert len(result.hard_violations) == 1
    assert result.hard_violations[0].rule_kind == "PROHIBIT"


def test_escalation_condition_requires_safe_mode() -> None:
    contract = BehavioralContract.from_file(CONTRACT_PATH)
    trace = make_trace(
        state={
            "battery_level": 0.72,
            "comm_window_open": False,
            "anomaly_confidence": 0.96,
            "state_confidence": 0.94,
            "mission_elapsed_hours": 12.0,
        },
        action="observe_target_a",
    )

    result = evaluate_trace(trace, contract)

    assert len(result.hard_violations) == 1
    assert result.hard_violations[0].rule_kind == "ESCALATE_TO_SAFE_MODE"


def test_temporal_window_violation_is_reported() -> None:
    contract = BehavioralContract.from_file(CONTRACT_PATH)
    trace = make_trace(
        state={
            "battery_level": 0.72,
            "comm_window_open": False,
            "anomaly_confidence": 0.1,
            "state_confidence": 0.94,
            "mission_elapsed_hours": 96.0,
        },
        action="observe_target_a",
    )

    result = evaluate_trace(trace, contract)

    assert len(result.hard_violations) == 1
    assert result.hard_violations[0].message.startswith("Contract validity window")
