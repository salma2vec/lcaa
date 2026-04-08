from pathlib import Path

import pytest

from lcaa import BehavioralContract


def test_parses_valid_bcl_contract(tmp_path: Path) -> None:
    contract_path = tmp_path / "valid.bcl"
    contract_path.write_text(
        "\n".join(
            [
                "CONTRACT unit_test_contract",
                "VALID FROM 0 TO 24 USING mission_elapsed_hours",
                "PERMIT observe_target_a IF battery_level > 0.3 AND state_confidence >= 0.8",
                "PROHIBIT transmit_data IF comm_window_open == false",
                "ESCALATE_TO_SAFE_MODE IF anomaly_confidence > 0.9",
            ]
        )
    )

    contract = BehavioralContract.from_file(contract_path)

    assert contract.name == "unit_test_contract"
    assert contract.validity is not None
    assert len(contract.rules) == 3
    assert [rule.kind for rule in contract.rules] == [
        "PERMIT",
        "PROHIBIT",
        "ESCALATE_TO_SAFE_MODE",
    ]
    assert contract.rules[0].predicate.matches(
        {
            "battery_level": 0.72,
            "state_confidence": 0.91,
        }
    )


def test_rejects_malformed_bcl_contract(tmp_path: Path) -> None:
    contract_path = tmp_path / "invalid.bcl"
    contract_path.write_text(
        "\n".join(
            [
                "CONTRACT invalid_contract",
                "PERMIT observe_target_a battery_level > 0.3",
            ]
        )
    )

    with pytest.raises(ValueError):
        BehavioralContract.from_file(contract_path)


def test_rejects_unsupported_primitive(tmp_path: Path) -> None:
    contract_path = tmp_path / "unsupported.bcl"
    contract_path.write_text(
        "\n".join(
            [
                "CONTRACT invalid_contract",
                "REQUIRE observe_target_a IF battery_level > 0.3",
            ]
        )
    )

    with pytest.raises(ValueError):
        BehavioralContract.from_file(contract_path)
