"""Check contiguous holds without silently discarding uncertain reachable states."""
from dataclasses import asdict, dataclass
from fractions import Fraction

from lcaa.contracts.validator import evaluate_trace
from lcaa.models import AgentTrace, TraceStep

from .checker import verify
from .intervals import fields, rational
from .model import HoldProblem, StateBox


@dataclass(frozen=True)
class HoldRecord:
    start_time: Fraction
    action: str
    problem: HoldProblem
    certificate: dict

    def __post_init__(self):
        object.__setattr__(self, "start_time", rational(self.start_time))
        if self.start_time < 0 or type(self.action) is not str or not self.action.isidentifier():
            raise ValueError("record needs a nonnegative time and an action identifier")
        if type(self.problem) is not HoldProblem or type(self.certificate) is not dict:
            raise ValueError("record requires its model and certificate")

    def to_dict(self):
        return {"start_time": str(self.start_time), "action": self.action,
                "problem": self.problem.to_dict(), "certificate": self.certificate}

    @classmethod
    def from_dict(cls, value):
        fields(value, {"start_time", "action", "problem", "certificate"}, "hold record")
        return cls(value["start_time"], value["action"], HoldProblem.from_dict(value["problem"]), value["certificate"])


def check_trace(records, contract=None, max_records=10000):
    """Compose universal hold evidence; fresh measurements need a separate assumption.

    The next initial box must COVER the previous final enclosure, not merely lie
    inside it. Narrowing a box without measurement evidence would drop possible
    trajectories. Dynamics and safety/actuator bounds must remain fixed.
    """
    checks, steps = [], []
    try:
        if type(max_records) is not int or max_records < 1:
            raise ValueError("max_records must be positive")
        if type(records) not in (tuple, list) or not 1 <= len(records) <= max_records:
            raise ValueError("a nonempty, bounded sequence of hold records is required")
        parsed = [HoldRecord.from_dict(r.to_dict()) if type(r) is HoldRecord else HoldRecord.from_dict(r)
                  for r in records]
        reference = parsed[0].problem
        previous_end, previous_final = None, None
        for index, record in enumerate(parsed):
            p = record.problem
            if (p.safe, p.disturbance, p.actuator) != (reference.safe, reference.disturbance, reference.actuator):
                raise ValueError("model assumptions changed between holds")
            if previous_end is not None and record.start_time != previous_end:
                raise ValueError("hold intervals must be contiguous, without gaps or overlaps")
            if previous_final is not None and not p.initial.contains(previous_final):
                raise ValueError("next initial box does not cover the previous reachable enclosure")
            checked = verify(p, record.certificate)
            checks.append(checked.to_dict())
            if not checked.valid:
                raise ValueError(f"hold {index} certificate rejected: {checked.message}")
            state = {"certificate_valid": True, "continuous_verified": checked.status == "verified",
                     "actuator_valid": p.actuator.contains(p.control), "hold_index": index}
            steps.append(TraceStep(index, state, record.action,
                                   {"continuous": record.to_dict(), "check": checked.to_dict()}))
            previous_end = record.start_time + p.horizon
            previous_final = StateBox.from_dict(record.certificate["claims"]["final"])
        contract_result = evaluate_trace(AgentTrace("continuous-holds", steps), contract) if contract else None
        safe = all(row["status"] == "verified" for row in checks)
        if contract_result and contract_result.hard_violations:
            safe = False
        return {"valid": True, "status": "verified" if safe else "unsafe", "checks": checks,
                "contract": asdict(contract_result) if contract_result else None,
                "start_time": str(parsed[0].start_time), "end_time": str(previous_end),
                "scope": "declared model and composed interval boxes; not an attestation of physical inputs"}
    except (ValueError, TypeError, KeyError, AttributeError) as error:
        return {"valid": False, "status": "rejected", "message": str(error), "checks": checks}
