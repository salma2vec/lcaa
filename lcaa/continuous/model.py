"""Schema for x'=v, v'=u+w(t), held u and measurable bounded w(t).

Position, velocity, acceleration and time use one consistent unit system. The
schema describes a mathematical assumption, not a measured model attestation.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json

from .intervals import Interval, fields, rational


@dataclass(frozen=True)
class StateBox:
    position: Interval
    velocity: Interval

    def __post_init__(self):
        if type(self.position) is not Interval or type(self.velocity) is not Interval:
            raise ValueError("state requires position and velocity intervals")

    @classmethod
    def from_dict(cls, value):
        fields(value, {"position", "velocity"}, "state")
        return cls(Interval.parse(value["position"]), Interval.parse(value["velocity"]))

    def to_dict(self):
        return {"position": self.position.to_list(), "velocity": self.velocity.to_list()}

    def contains(self, other):
        return self.position.contains(other.position) and self.velocity.contains(other.velocity)


@dataclass(frozen=True)
class HoldProblem:
    initial: StateBox
    safe: StateBox
    disturbance: Interval
    actuator: Interval
    control: Fraction
    horizon: Fraction

    def __post_init__(self):
        if type(self.initial) is not StateBox or type(self.safe) is not StateBox:
            raise ValueError("initial and safe must be StateBox values")
        if type(self.disturbance) is not Interval or type(self.actuator) is not Interval:
            raise ValueError("disturbance and actuator must be intervals")
        object.__setattr__(self, "control", rational(self.control))
        object.__setattr__(self, "horizon", rational(self.horizon))
        if self.horizon <= 0:
            raise ValueError("horizon must be positive")

    def to_dict(self):
        return {"schema_version": 1, "initial": self.initial.to_dict(), "safe": self.safe.to_dict(),
                "disturbance": self.disturbance.to_list(), "actuator": self.actuator.to_list(),
                "control": str(self.control), "horizon": str(self.horizon)}

    @classmethod
    def from_dict(cls, value):
        fields(value, {"schema_version", "initial", "safe", "disturbance", "actuator", "control", "horizon"}, "hold problem")
        if type(value["schema_version"]) is not int or value["schema_version"] != 1:
            raise ValueError("unsupported hold schema")
        return cls(StateBox.from_dict(value["initial"]), StateBox.from_dict(value["safe"]),
                   Interval.parse(value["disturbance"]), Interval.parse(value["actuator"]),
                   value["control"], value["horizon"])

    def fingerprint(self):
        return hashlib.sha256(json.dumps(self.to_dict(), sort_keys=True, separators=(",", ":")).encode()).hexdigest()
