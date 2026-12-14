from dataclasses import replace
from lcaa import BehavioralContract
from lcaa.continuous import HoldProblem, Interval as I, StateBox as S
from lcaa.continuous.certificates import certify
from lcaa.continuous.trace import HoldRecord, check_trace


def base():
    return HoldProblem(S(I(4, 6), I(0, 0)), S(I(0, 10), I(-5, 5)), I(0, 0), I(-4, 4), 0, 1)


def record(p, time=0):
    return HoldRecord(time, "apply", p, certify(p))


def test_contiguous_trace_and_exact_contract_bridge():
    contract = BehavioralContract.from_bcl("CONTRACT hold\nPERMIT apply IF certificate_valid == true\nPROHIBIT apply IF continuous_verified == false")
    result = check_trace([record(base()), record(base(), 1)], contract)
    assert result["valid"] and result["status"] == "verified" and result["end_time"] == "2"
    assert result["contract"]["violations"] == []


def test_uncertainty_cannot_be_silently_narrowed():
    narrowed = replace(base(), initial=S(I(5, 5), I(0, 0)))
    assert not check_trace([record(base()), record(narrowed, 1)])["valid"]
    enlarged = replace(base(), initial=S(I(3, 7), I(0, 0)))
    assert check_trace([record(base()), record(enlarged, 1)])["valid"]


def test_gaps_overlaps_and_assumption_drift_are_rejected():
    for time in (0, 2, "1/2"):
        assert not check_trace([record(base()), record(base(), time)])["valid"]
    changed = replace(base(), disturbance=I(-1, 1))
    assert not check_trace([record(base()), record(changed, 1)])["valid"]
    assert not check_trace([])["valid"]
    assert not check_trace([record(base()), record(base(), 1)], max_records=1)["valid"]


def test_intersample_failure_remains_hard_contract_evidence():
    p = HoldProblem(S(I("3/4", "3/4"), I(-4, -4)), S(I(0, 10), I(-10, 10)), I(0, 0), I(-8, 8), 8, 1)
    contract = BehavioralContract.from_bcl("CONTRACT hold\nPROHIBIT apply IF continuous_verified == false")
    result = check_trace([record(p)], contract)
    assert result["valid"] and result["status"] == "unsafe"
    assert result["contract"]["violations"][0]["hard"]
