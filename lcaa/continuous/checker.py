"""Independent corner/extremum enumeration for continuous-hold certificates.

No enclosure, shield or search helper is imported. Every scalar claim is
recomputed. Validity of an unsafe report is distinct from verified model safety.
"""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product

from .intervals import Interval, fields
from .model import HoldProblem, StateBox


@dataclass(frozen=True)
class ContinuousCheck:
    valid: bool
    status: str | None
    message: str
    minimum_margin: Fraction | None = None

    def to_dict(self):
        return {"valid": self.valid, "status": self.status, "message": self.message,
                "minimum_margin": None if self.minimum_margin is None else str(self.minimum_margin)}


def _validated(problem):
    if type(problem) is not HoldProblem:
        raise ValueError("expected a HoldProblem")
    def interval(value):
        if type(value) is not Interval:
            raise ValueError("invalid interval")
        return Interval(value.lo, value.hi)
    def state(value):
        if type(value) is not StateBox:
            raise ValueError("invalid state box")
        return StateBox(interval(value.position), interval(value.velocity))
    return HoldProblem(state(problem.initial), state(problem.safe), interval(problem.disturbance),
                       interval(problem.actuator), problem.control, problem.horizon)


def _independent_claims(p):
    positions, velocities, final_positions, final_velocities = [], [], [], []
    # Extremal constant disturbances attain the extremal integrals because
    # the time and double-integral kernels are nonnegative on the hold.
    for x, v, w in product((p.initial.position.lo, p.initial.position.hi),
                           (p.initial.velocity.lo, p.initial.velocity.hi),
                           (p.disturbance.lo, p.disturbance.hi)):
        acceleration = p.control + w
        times = [Fraction(0), p.horizon]
        if acceleration:
            stationary = -v / acceleration
            if 0 < stationary < p.horizon:
                times.append(stationary)
        positions.extend((x + v*t + acceleration*t*t/2, t) for t in times)
        velocities.extend((v + acceleration*t, t) for t in (Fraction(0), p.horizon))
        final_positions.append(x + v*p.horizon + acceleration*p.horizon*p.horizon/2)
        final_velocities.append(v + acceleration*p.horizon)
    xmin, xmax, vmin, vmax = min(positions), max(positions), min(velocities), max(velocities)
    margins = {"position_lower": xmin[0] - p.safe.position.lo,
               "position_upper": p.safe.position.hi - xmax[0],
               "velocity_lower": vmin[0] - p.safe.velocity.lo,
               "velocity_upper": p.safe.velocity.hi - vmax[0],
               "actuator_lower": p.control - p.actuator.lo,
               "actuator_upper": p.actuator.hi - p.control}
    minimum = min(margins.values())
    claims = {
        "status": "verified" if minimum >= 0 else "unsafe",
        "tube": {"position": [str(xmin[0]), str(xmax[0])], "velocity": [str(vmin[0]), str(vmax[0])]},
        "final": {"position": [str(min(final_positions)), str(max(final_positions))],
                  "velocity": [str(min(final_velocities)), str(max(final_velocities))]},
        "margins": {key: str(value) for key, value in margins.items()},
        "extrema_times": {"position_lower": str(xmin[1]), "position_upper": str(xmax[1]),
                          "velocity_lower": str(vmin[1]), "velocity_upper": str(vmax[1])},
    }
    return claims, minimum


def verify(problem, certificate):
    try:
        p = _validated(problem)
        fields(certificate, {"schema_version", "kind", "problem_sha256", "claims"}, "certificate")
        if type(certificate["schema_version"]) is not int or certificate["schema_version"] != 1:
            raise ValueError("unsupported certificate schema")
        if certificate["kind"] != "continuous_hold" or certificate["problem_sha256"] != p.fingerprint():
            raise ValueError("certificate kind or model fingerprint differs")
        claims, minimum = _independent_claims(p)
        if certificate["claims"] != claims:
            raise ValueError("claimed enclosure, extrema, margins or status differs from independent enumeration")
        return ContinuousCheck(True, claims["status"], "exact declared-model report independently checked", minimum)
    except (ValueError, TypeError, KeyError, AttributeError) as error:
        return ContinuousCheck(False, None, str(error))
