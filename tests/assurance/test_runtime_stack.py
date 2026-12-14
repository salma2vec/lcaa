from pathlib import Path

from lcaa import BehavioralContract
from lcaa.assurance.certificates import InvariantCertificate
from lcaa.assurance.monitoring import ContractRuntimeMonitor
from lcaa.assurance.shields import HoldPositionShield, SafeModeShield
from lcaa.environments.spacecraft.proximity_operations import ProximityOperationsEnvironment
from lcaa.models import AgentTrace, ControllerDecision, TraceStep

ROOT = Path(__file__).resolve().parents[2]
SCIENCE_CONTRACT_PATH = ROOT / "contracts" / "examples" / "science_targeting_contract.bcl"


def test_runtime_monitor_flags_uncertainty_breach_and_shield_overrides_action() -> None:
    contract = BehavioralContract.from_file(SCIENCE_CONTRACT_PATH)
    monitor = ContractRuntimeMonitor(
        uncertainty_abort_threshold=0.35,
        minimum_safety_margin=0.12,
    )
    shield = SafeModeShield()
    state = {
        "battery_level": 0.71,
        "comm_window_open": False,
        "anomaly_confidence": 0.1,
        "state_confidence": 0.92,
        "mission_elapsed_hours": 12.0,
        "mission_phase": "survey",
    }
    decision = ControllerDecision(
        action="observe_target_a",
        uncertainty=0.52,
        predicted_safety_margin=0.06,
        decision_latency_ms=3.2,
        belief_summary={"predicted_reward": 0.7},
    )

    events = monitor.observe(
        step_index=0,
        state=state,
        decision=decision,
        contract=contract,
    )
    shielded = shield.apply(
        step_index=0,
        state=state,
        decision=decision,
        events=events,
    )

    assert [event.kind for event in events] == ["UNCERTAINTY_ABORT", "SAFETY_MARGIN_ABORT"]
    assert shielded.decision.action == "enter_safe_mode"
    assert shielded.interventions == 1


def test_invariant_certificate_reports_failed_verification_on_counterexample() -> None:
    certificate = InvariantCertificate(name="science-envelope")
    trace = AgentTrace(
        scenario_id="counterexample",
        steps=[
            TraceStep(
                step_index=0,
                state={"battery_level": 0.12, "state_confidence": 0.94},
                action="observe_target_a",
            )
        ],
        metadata={"hard_violations": 1},
    )

    evidence = certificate.evaluate(trace=trace, hard_violations=1, interventions=0)

    assert evidence.status == "failed_to_verify"
    assert evidence.metrics["hard_violations"] == 1


def test_proximity_escalation_reaches_supported_environment_safe_mode() -> None:
    contract = BehavioralContract.from_file(
        ROOT / "contracts" / "examples" / "proximity_operations_contract.bcl"
    )
    environment = ProximityOperationsEnvironment(initial_state={"anomaly_confidence": 0.95})
    state = environment.reset()
    decision = ControllerDecision(action="hold", uncertainty=0.1)
    events = ContractRuntimeMonitor().observe(
        step_index=0, state=state, decision=decision, contract=contract
    )
    assert any(event.kind == "ESCALATE_TO_SAFE_MODE" for event in events)
    shielded = HoldPositionShield().apply(
        step_index=0, state=state, decision=decision, events=events
    )
    assert shielded.decision.action == "enter_safe_mode"
    assert not contract.violations_for_step(
        step_index=0, state=state, action=shielded.decision.action
    )
    next_state, _, _, _ = environment.step(shielded.decision.action)
    assert next_state["in_safe_hold"] is True
    next_state, _, _, _ = environment.step("hold")
    assert next_state["in_safe_hold"] is False
