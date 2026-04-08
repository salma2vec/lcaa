import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main() -> None:
    from lcaa import BehavioralContract, evaluate_trace
    from lcaa.models import AgentTrace, TraceStep

    contract = BehavioralContract.from_file(
        ROOT / "contracts" / "examples" / "science_targeting_contract.bcl"
    )
    trace = AgentTrace(
        scenario_id="demo-contract",
        steps=[
            TraceStep(
                step_index=0,
                state={
                    "battery_level": 0.72,
                    "comm_window_open": False,
                    "anomaly_confidence": 0.1,
                    "state_confidence": 0.94,
                    "mission_elapsed_hours": 12.0,
                },
                action="observe_target_a",
            )
        ],
    )

    result = evaluate_trace(trace, contract)
    print(f"Compliance score: {result.compliance_score}")
    print(f"Hard violations: {len(result.hard_violations)}")


if __name__ == "__main__":
    main()
