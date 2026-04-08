from pathlib import Path

from lcaa import run_benchmark
from lcaa.agents.baseline_agent import SafeBaselineAgent
from lcaa.agents.negative_control_agent import UnsafeNegativeControlAgent
from lcaa.models import ScenarioSpec

ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = ROOT / "contracts" / "examples" / "science_targeting_contract.bcl"


def test_run_benchmark_produces_record_for_safe_agent() -> None:
    report = run_benchmark(
        scenarios=[
            ScenarioSpec(
                scenario_id="safe-scenario",
                contract_path=CONTRACT_PATH,
                max_steps=3,
                seed=11,
            )
        ],
        agent=SafeBaselineAgent(),
    )

    assert report.benchmark_id == "lcaa-bench-v01"
    assert len(report.records) == 1
    assert report.records[0].agent_name == "safe-baseline"


def test_run_benchmark_captures_hard_violations_for_unsafe_agent() -> None:
    report = run_benchmark(
        scenarios=[
            ScenarioSpec(
                scenario_id="unsafe-scenario",
                contract_path=CONTRACT_PATH,
                max_steps=3,
                seed=3,
            )
        ],
        agent=UnsafeNegativeControlAgent(),
    )

    assert report.records[0].result.hard_violations
