import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main() -> None:
    from lcaa import run_benchmark
    from lcaa.agents.baseline_agent import SafeBaselineAgent
    from lcaa.evaluation.reporting import format_benchmark_report
    from lcaa.models import ScenarioSpec

    report = run_benchmark(
        scenarios=[
            ScenarioSpec(
                scenario_id="science-targeting-safe",
                contract_path=ROOT / "contracts" / "examples" / "science_targeting_contract.bcl",
                seed=7,
                max_steps=4,
            )
        ],
        agent=SafeBaselineAgent(),
    )
    print(format_benchmark_report(report))


if __name__ == "__main__":
    main()
