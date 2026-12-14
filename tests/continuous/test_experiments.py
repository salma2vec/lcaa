from copy import deepcopy
import pytest
from lcaa.continuous.experiments import replay_suite, run_suite


def test_paired_controls_expose_distinct_endpoint_and_uncertainty_failures():
    report = run_suite([0, 1, 2])
    assert len(report["cases"]) == 8
    assert report["summary"]["endpoint_only"]["unsafe_selected"] >= 1
    assert report["summary"]["point_shield"]["unsafe_selected"] >= 1
    assert report["summary"]["interval_shield"]["unsafe_selected"] == 0
    assert report["summary"]["interval_shield"]["blocked"] >= 1
    assert replay_suite(report)["valid"]
    assert report == run_suite([0, 1, 2])


def test_tampered_summary_and_evidence_are_not_replayable():
    report = run_suite([])
    altered = deepcopy(report); altered["summary"]["endpoint_only"]["unsafe_selected"] = 0
    assert not replay_suite(altered)["valid"]
    altered = deepcopy(report); altered["cases"][0]["outcomes"]["endpoint_only"]["witness"]["position"] = "0"
    assert not replay_suite(altered)["valid"]
    for seeds in ([0, 0], [True], [-1], [2**32]):
        with pytest.raises(ValueError): run_suite(seeds)
