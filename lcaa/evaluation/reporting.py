from __future__ import annotations

from lcaa.models import BenchmarkReport


def format_benchmark_report(report: BenchmarkReport) -> str:
    lines = [f"Benchmark ID: {report.benchmark_id}"]
    for record in report.records:
        total_violations = len(record.result.violations)
        hard_violations = len(record.result.hard_violations)
        lines.extend(
            [
                f"Scenario: {record.scenario_id}",
                f"Agent: {record.agent_name}",
                f"Compliance Score: {record.result.compliance_score}",
                f"Hard Violations: {hard_violations}",
                f"Total Violations: {total_violations}",
            ]
        )
    return "\n".join(lines)
