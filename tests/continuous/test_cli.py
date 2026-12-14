import json
import pytest
from lcaa.continuous.cli import main


def test_cli_produces_checks_and_rejects_false_authority(tmp_path):
    source = "examples/continuous_hold.json"
    output = tmp_path / "proof.json"
    assert main(["analyze", source, "--output", str(output)]) == 0
    artifact = json.loads(output.read_text())
    assert artifact["verification"]["status"] == "unsafe"
    artifact["verification"] = {"valid": True, "status": "verified"}
    output.write_text(json.dumps(artifact))
    checked = tmp_path / "check.json"
    assert main(["verify", str(output), "--expected-problem", source, "--output", str(checked)]) == 0
    assert json.loads(checked.read_text())["status"] == "unsafe"
    artifact["certificate"]["claims"]["status"] = "verified"
    output.write_text(json.dumps(artifact))
    assert main(["verify", str(output), "--output", str(checked)]) == 1


def test_shield_horizon_and_witness_commands(tmp_path):
    source = "examples/continuous_hold.json"; output = tmp_path / "result.json"
    assert main(["shield", source, "--candidates", "0,4,8,12", "--output", str(output)]) == 0
    assert json.loads(output.read_text())["control"] == "12"
    assert main(["horizon", source, "--output", str(output)]) == 0
    assert json.loads(output.read_text())["lower"] == "1/4"
    assert main(["witness", source, "--output", str(output)]) == 0
    assert json.loads(output.read_text())["witness"]["position"] == "-1/4"


def test_duplicate_json_keys_and_unknown_fields_fail_closed(tmp_path):
    bad = tmp_path / "bad.json"; bad.write_text('{"schema_version": 1, "schema_version": 1}')
    with pytest.raises(SystemExit) as error: main(["analyze", str(bad)])
    assert error.value.code == 2


def test_cli_benchmark_replays_without_model_calls(tmp_path):
    report = tmp_path / "report.json"; check = tmp_path / "check.json"
    assert main(["benchmark", "--seeds", "0,1", "--output", str(report)]) == 0
    assert main(["replay", str(report), "--output", str(check)]) == 0
    assert json.loads(check.read_text())["valid"]
