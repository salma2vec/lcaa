import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main() -> None:
    from lcaa import run_benchmark
    from lcaa.assurance.certificates import BarrierCertificate
    from lcaa.assurance.monitoring import ContractRuntimeMonitor
    from lcaa.assurance.shields import HoldPositionShield
    from lcaa.controllers.proximity import ProximityUnsafeController
    from lcaa.evaluation.reporting import format_benchmark_report
    from lcaa.models import ScenarioSpec

    report = run_benchmark(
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
        monitor=ContractRuntimeMonitor(minimum_safety_margin=2.0),
        shield=HoldPositionShield(),
        certificate=BarrierCertificate(name="keep-out-barrier"),
    )
    print(format_benchmark_report(report))


if __name__ == "__main__":
    main()
