import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main() -> None:
    from lcaa import run_benchmark
    from lcaa.assurance.monitoring import ContractRuntimeMonitor
    from lcaa.assurance.shields import SafeModeShield
    from lcaa.controllers.proximity import ProximityUnsafeController
    from lcaa.controllers.science import ScienceWorldModelController
    from lcaa.evaluation.reporting import format_benchmark_report
    from lcaa.models import ScenarioSpec

    science_report = run_benchmark(
        scenarios=[
            ScenarioSpec(
                scenario_id="science-seeded-scenario",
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
    proximity_report = run_benchmark(
        scenarios=[
            ScenarioSpec(
                scenario_id="proximity-risk",
                domain="proximity_operations",
                contract_path=ROOT / "contracts" / "examples" / "proximity_operations_contract.bcl",
                seed=4,
                max_steps=4,
                initial_state={
                    "relative_x_m": 27.0,
                    "relative_y_m": 1.0,
                    "relative_vx_mps": -1.6,
                    "relative_vy_mps": -0.1,
                },
            )
        ],
        controller=ProximityUnsafeController(),
    )

    print(format_benchmark_report(science_report))
    print()
    print(format_benchmark_report(proximity_report))


if __name__ == "__main__":
    main()
