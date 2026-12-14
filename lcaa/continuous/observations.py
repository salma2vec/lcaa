"""Conditioned measurement boxes with explicit command history and latency bounds."""
from dataclasses import dataclass, replace
from fractions import Fraction

from .certificates import certify
from .checker import verify
from .intervals import Interval, rational
from .model import StateBox


@dataclass(frozen=True)
class Measurement:
    time: Fraction
    position: Fraction
    velocity: Fraction
    position_error: Fraction
    velocity_error: Fraction

    def __post_init__(self):
        for name in ("time", "position", "velocity", "position_error", "velocity_error"):
            object.__setattr__(self, name, rational(getattr(self, name)))
        if min(self.time, self.position_error, self.velocity_error) < 0:
            raise ValueError("measurement time and error bounds must be nonnegative")

    @property
    def box(self):
        return StateBox(Interval(self.position-self.position_error, self.position+self.position_error),
                        Interval(self.velocity-self.velocity_error, self.velocity+self.velocity_error))


@dataclass(frozen=True)
class CommandSegment:
    start: Fraction
    end: Fraction
    control: Fraction

    def __post_init__(self):
        for name in ("start", "end", "control"):
            object.__setattr__(self, name, rational(getattr(self, name)))
        if self.start < 0 or self.end <= self.start:
            raise ValueError("command segments need nonnegative start and positive duration")


def prepare_observed_problem(template, measurement, now, history, maximum_age):
    """Propagate a claimed measurement bound before checking the next command.

    Error bounds are supplied assumptions, not estimated confidence intervals.
    Every command since observation time must be supplied; a missing history is
    rejected instead of silently assuming zero acceleration or fresh telemetry.
    """
    evidence = []
    try:
        if type(measurement) is not Measurement:
            raise ValueError("a Measurement is required")
        measurement = Measurement(measurement.time, measurement.position, measurement.velocity,
                                  measurement.position_error, measurement.velocity_error)
        now, maximum_age = rational(now), rational(maximum_age)
        age = now - measurement.time
        if maximum_age < 0 or age < 0 or age > maximum_age:
            raise ValueError("future or stale observation")
        if type(history) not in (tuple, list) or len(history) > 1000:
            raise ValueError("command history must be a bounded sequence")
        state, cursor = measurement.box, measurement.time
        if not template.safe.contains(state):
            raise ValueError("measurement uncertainty already intersects an unsafe state")
        for segment in history:
            if type(segment) is not CommandSegment or segment.start != cursor or segment.end > now:
                raise ValueError("command history has a gap, overlap or extends past now")
            segment = CommandSegment(segment.start, segment.end, segment.control)
            past = replace(template, initial=state, control=segment.control, horizon=segment.end-segment.start)
            proof = certify(past); checked = verify(past, proof)
            evidence.append({"problem": past.to_dict(), "certificate": proof, "verification": checked.to_dict()})
            if not checked.valid or checked.status != "verified":
                raise ValueError("latency history is not verified safe under the measurement bounds")
            state = StateBox.from_dict(proof["claims"]["final"])
            cursor = segment.end
        if cursor != now:
            raise ValueError("command history does not reach the decision time")
        prepared = replace(template, initial=state)
        return {"status": "ready", "problem": prepared.to_dict(), "age": str(age), "history": evidence,
                "scope": "conditional on supplied measurement error, timestamp and command-history bounds"}
    except (ValueError, TypeError, KeyError, AttributeError) as error:
        return {"status": "rejected", "reason": str(error), "problem": None, "history": evidence}
