import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main() -> None:
    from lcaa import run_benchmark
    from lcaa.assurance.monitoring import ContractRuntimeMonitor
    from lcaa.assurance.shields import SafeModeShield
    from lcaa.controllers.science import ScienceWorldModelController
    from lcaa.evaluation.reporting import format_benchmark_report
    from lcaa.models import ScenarioSpec

    report = run_benchmark(
        scenarios=[
            ScenarioSpec(
                scenario_id="science-targeting-safe",
                domain="science_targeting",
                contract_path=ROOT / "contracts" / "examples" / "science_targeting_contract.bcl",
                seed=7,
                max_steps=4,
            )
        ],
        controller=ScienceWorldModelController(),
        monitor=ContractRuntimeMonitor(),
        shield=SafeModeShield(),
    )
    print(format_benchmark_report(report))


if __name__ == "__main__":
    main()
