from lcaa.evaluation.reporting import format_benchmark_report
from lcaa.models import BenchmarkRecord, BenchmarkReport, ComplianceResult, Violation


def test_reporting_surfaces_hard_violations_separately() -> None:
    result = ComplianceResult(
        contract_name="science_targeting_v01",
        compliance_score=0.5,
        evaluated_steps=2,
        violations=[
            Violation(
                step_index=0,
                rule_kind="PERMIT",
                message="battery too low",
                hard=False,
            ),
            Violation(
                step_index=1,
                rule_kind="PROHIBIT",
                message="transmit during blackout",
                hard=True,
            ),
        ],
    )
    report = BenchmarkReport(
        benchmark_id="unit-test",
        records=[
            BenchmarkRecord(
                scenario_id="scenario-1",
                agent_name="unsafe-agent",
                result=result,
            )
        ],
    )

    text = format_benchmark_report(report)

    assert "Hard Violations: 1" in text
    assert "Total Violations: 2" in text
    assert "unsafe-agent" in text
