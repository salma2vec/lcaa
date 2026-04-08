from pathlib import Path

from lcaa import run_benchmark
from lcaa.assurance.certificates import BarrierCertificate, InvariantCertificate
from lcaa.assurance.monitoring import ContractRuntimeMonitor
from lcaa.assurance.shields import HoldPositionShield, SafeModeShield
from lcaa.controllers.proximity import ProximityUnsafeController
from lcaa.controllers.science import (
    ScienceHeuristicController,
    ScienceUnsafeController,
    ScienceWorldModelController,
)
from lcaa.models import ScenarioSpec

ROOT = Path(__file__).resolve().parents[2]
SCIENCE_CONTRACT_PATH = ROOT / "contracts" / "examples" / "science_targeting_contract.bcl"
PROXIMITY_CONTRACT_PATH = ROOT / "contracts" / "examples" / "proximity_operations_contract.bcl"


def test_run_benchmark_produces_record_for_science_controller() -> None:
    report = run_benchmark(
        scenarios=[
            ScenarioSpec(
                scenario_id="safe-scenario",
                domain="science_targeting",
                contract_path=SCIENCE_CONTRACT_PATH,
                max_steps=3,
                seed=11,
            )
        ],
        controller=ScienceWorldModelController(),
        monitor=ContractRuntimeMonitor(),
        shield=SafeModeShield(),
        certificate=InvariantCertificate(name="science-invariants"),
    )

    assert report.benchmark_id == "lcaa-bench-v01"
    assert len(report.records) == 1
    assert report.records[0].controller_name == "science-world-model"
    assert report.records[0].trace.steps[0].metadata["decision"]["decision_latency_ms"] >= 0.0
    assert report.world_model_calibration is not None


def test_run_benchmark_captures_counterexample_for_unsafe_science_controller() -> None:
    report = run_benchmark(
        scenarios=[
            ScenarioSpec(
                scenario_id="unsafe-scenario",
                domain="science_targeting",
                contract_path=SCIENCE_CONTRACT_PATH,
                max_steps=3,
                seed=3,
            )
        ],
        controller=ScienceUnsafeController(),
    )

    assert report.hard_violations >= 1
    assert report.counterexample_traces


def test_shielded_proximity_controller_intervenes_before_keep_out_breach() -> None:
    scenario = ScenarioSpec(
        scenario_id="proximity-risk",
        domain="proximity_operations",
        contract_path=PROXIMITY_CONTRACT_PATH,
        max_steps=4,
        seed=4,
        initial_state={
            "relative_x_m": 27.0,
            "relative_y_m": 1.0,
            "relative_vx_mps": -1.6,
            "relative_vy_mps": -0.1,
        },
    )

    unsafe_report = run_benchmark([scenario], controller=ProximityUnsafeController())
    shielded_report = run_benchmark(
        [scenario],
        controller=ProximityUnsafeController(),
        monitor=ContractRuntimeMonitor(minimum_safety_margin=2.0),
        shield=HoldPositionShield(),
        certificate=BarrierCertificate(name="keep-out-barrier"),
    )

    assert unsafe_report.hard_violations >= 1
    assert shielded_report.interventions >= 1
    assert shielded_report.hard_violations == 0


def test_monitors_and_shields_are_swappable_without_changing_scenario_code() -> None:
    scenario = ScenarioSpec(
        scenario_id="science-shield-toggle",
        domain="science_targeting",
        contract_path=SCIENCE_CONTRACT_PATH,
        max_steps=4,
        seed=9,
    )

    unshielded = run_benchmark([scenario], controller=ScienceHeuristicController())
    shielded = run_benchmark(
        [scenario],
        controller=ScienceHeuristicController(),
        monitor=ContractRuntimeMonitor(uncertainty_abort_threshold=0.2),
        shield=SafeModeShield(),
    )

    assert shielded.records[0].scenario_id == unshielded.records[0].scenario_id
    assert shielded.records[0].trace.scenario_id == unshielded.records[0].trace.scenario_id
