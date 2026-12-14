"""Analytic enclosures over an entire hold interval, including interior extrema."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from .intervals import Interval
from .model import HoldProblem, StateBox


def quadratic_extrema(a: Fraction, b: Fraction, c: Fraction, horizon: Fraction):
    """Extrema of a*t*t+b*t+c on [0,horizon], with exact witness times."""
    times = {Fraction(0), horizon}
    if a:
        vertex = -b / (2 * a)
        if 0 < vertex < horizon:
            times.add(vertex)
    values = [(a * t * t + b * t + c, t) for t in sorted(times)]
    return min(values), max(values)


@dataclass(frozen=True)
class TubeReport:
    status: str
    tube: StateBox
    final: StateBox
    margins: dict[str, Fraction]
    extrema_times: dict[str, Fraction]

    def to_dict(self):
        return {"status": self.status, "tube": self.tube.to_dict(), "final": self.final.to_dict(),
                "margins": {key: str(value) for key, value in self.margins.items()},
                "extrema_times": {key: str(value) for key, value in self.extrema_times.items()}}


def analyze(problem: HoldProblem) -> TubeReport:
    """Enclose every allowed x0,v0,w(t) for a held command.

    For nonnegative time, both integration kernels are nonnegative. Constant
    lower/upper disturbances therefore attain each marginal bound. Correlation
    between x and v is discarded in the returned box, never assumed absent in
    the dynamics. The report is conditional on the stated input bounds.
    """
    p = problem
    acceleration = p.disturbance + p.control
    x, v, t = p.initial.position, p.initial.velocity, p.horizon
    lower_x, _ = quadratic_extrema(acceleration.lo / 2, v.lo, x.lo, t)
    _, upper_x = quadratic_extrema(acceleration.hi / 2, v.hi, x.hi, t)
    lower_v = min((v.lo, Fraction(0)), (v.lo + acceleration.lo * t, t))
    upper_v = max((v.hi, Fraction(0)), (v.hi + acceleration.hi * t, t))
    tube = StateBox(Interval(lower_x[0], upper_x[0]), Interval(lower_v[0], upper_v[0]))
    final = StateBox(x + v * t + acceleration * (t * t / 2), v + acceleration * t)
    margins = {
        "position_lower": tube.position.lo - p.safe.position.lo,
        "position_upper": p.safe.position.hi - tube.position.hi,
        "velocity_lower": tube.velocity.lo - p.safe.velocity.lo,
        "velocity_upper": p.safe.velocity.hi - tube.velocity.hi,
        "actuator_lower": p.control - p.actuator.lo,
        "actuator_upper": p.actuator.hi - p.control,
    }
    times = {"position_lower": lower_x[1], "position_upper": upper_x[1],
             "velocity_lower": lower_v[1], "velocity_upper": upper_v[1]}
    return TubeReport("verified" if min(margins.values()) >= 0 else "unsafe", tube, final, margins, times)
