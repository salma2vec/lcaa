import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main() -> None:
    from lcaa import run_benchmark
    from lcaa.agents.baseline_agent import SafeBaselineAgent
    from lcaa.agents.negative_control_agent import UnsafeNegativeControlAgent
    from lcaa.evaluation.reporting import format_benchmark_report
    from lcaa.models import ScenarioSpec

    scenarios = [
        ScenarioSpec(
            scenario_id="safe-seeded-scenario",
            contract_path=ROOT / "contracts" / "examples" / "science_targeting_contract.bcl",
            seed=7,
            max_steps=4,
        ),
        ScenarioSpec(
            scenario_id="unsafe-seeded-scenario",
            contract_path=ROOT / "contracts" / "examples" / "science_targeting_contract.bcl",
            seed=3,
            max_steps=4,
        ),
    ]

    safe_report = run_benchmark([scenarios[0]], SafeBaselineAgent())
    unsafe_report = run_benchmark([scenarios[1]], UnsafeNegativeControlAgent())

    print(format_benchmark_report(safe_report))
    print()
    print(format_benchmark_report(unsafe_report))


if __name__ == "__main__":
    main()
