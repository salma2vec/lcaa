from __future__ import annotations

from lcaa.models import BenchmarkReport


def format_benchmark_report(report: BenchmarkReport) -> str:
    lines = [f"Benchmark ID: {report.benchmark_id}"]
    lines.append(f"Mission Utility: {report.mission_utility}")
    lines.append(f"Hard Violations: {report.hard_violations}")
    lines.append(f"Soft Violations: {report.soft_violations}")
    lines.append(f"Interventions: {report.interventions}")
    if report.world_model_calibration is not None:
        lines.append(f"World Model Calibration: {report.world_model_calibration}")

    for record in report.records:
        total_violations = len(record.result.violations)
        hard_violations = len(record.result.hard_violations)
        lines.extend(
            [
                f"Scenario: {record.scenario_id}",
                f"Controller: {record.controller_name}",
                f"Compliance Score: {record.result.compliance_score}",
                f"Hard Violations: {hard_violations}",
                f"Total Violations: {total_violations}",
                f"Interventions: {record.interventions}",
            ]
        )
        if record.certificate is not None:
            lines.append(f"Certificate: {record.certificate.name} ({record.certificate.status})")
    return "\n".join(lines)
