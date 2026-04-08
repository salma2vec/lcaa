import subprocess
import sys
from pathlib import Path

from lcaa import BehavioralContract, evaluate_trace
from lcaa.models import AgentTrace, TraceStep

ROOT = Path(__file__).resolve().parents[2]


def test_readme_api_example_smoke() -> None:
    contract = BehavioralContract.from_file(
        ROOT / "contracts" / "examples" / "science_targeting_contract.bcl"
    )
    trace = AgentTrace(
        scenario_id="readme-smoke",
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

    assert result.compliance_score == 1.0


def test_demo_contract_script_runs() -> None:
    completed = subprocess.run(
        [sys.executable, "examples/demo_contract.py"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    assert "Compliance score" in completed.stdout


def test_run_science_targeting_script_runs() -> None:
    completed = subprocess.run(
        [sys.executable, "examples/run_science_targeting.py"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    assert "science-targeting-safe" in completed.stdout


def test_run_benchmark_script_runs() -> None:
    completed = subprocess.run(
        [sys.executable, "examples/run_benchmark.py"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    assert "Benchmark ID" in completed.stdout


def test_run_proximity_operations_script_runs() -> None:
    completed = subprocess.run(
        [sys.executable, "examples/run_proximity_operations.py"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    assert "proximity-risk" in completed.stdout
