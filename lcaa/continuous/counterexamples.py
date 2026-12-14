"""Concrete extremal trajectories and small replayable failure reductions."""
from dataclasses import replace

from .certificates import certify
from .checker import verify
from .intervals import Interval, fields, rational
from .model import StateBox


def _margin(problem, bound, x, v):
    values = {"position_lower": x - problem.safe.position.lo,
              "position_upper": problem.safe.position.hi - x,
              "velocity_lower": v - problem.safe.velocity.lo,
              "velocity_upper": problem.safe.velocity.hi - v,
              "actuator_lower": problem.control - problem.actuator.lo,
              "actuator_upper": problem.actuator.hi - problem.control}
    if bound not in values:
        raise ValueError("unknown violated bound")
    return values[bound]


def replay_witness(problem, witness):
    """Check one concrete trajectory directly, without enclosure/search helpers."""
    try:
        fields(witness, {"schema_version", "problem_sha256", "bound", "initial_position", "initial_velocity",
                         "constant_disturbance", "time", "position", "velocity", "margin"}, "witness")
        if type(witness["schema_version"]) is not int or witness["schema_version"] != 1:
            raise ValueError("unsupported witness schema")
        if witness["problem_sha256"] != problem.fingerprint():
            raise ValueError("witness belongs to another problem")
        x0, v0, w, t = [rational(witness[key]) for key in
                       ("initial_position", "initial_velocity", "constant_disturbance", "time")]
        if not (problem.initial.position.contains(x0) and problem.initial.velocity.contains(v0)
                and problem.disturbance.contains(w) and 0 <= t <= problem.horizon):
            raise ValueError("witness is outside declared initial, disturbance or time bounds")
        x = x0 + v0*t + (problem.control+w)*t*t/2
        v = v0 + (problem.control+w)*t
        margin = _margin(problem, witness["bound"], x, v)
        if (rational(witness["position"]) != x or rational(witness["velocity"]) != v
                or rational(witness["margin"]) != margin or margin >= 0):
            raise ValueError("trajectory arithmetic or negative violation margin is incorrect")
        return {"valid": True, "margin": str(margin), "bound": witness["bound"]}
    except (ValueError, TypeError, KeyError, AttributeError) as error:
        return {"valid": False, "message": str(error)}


def find_witness(problem):
    proof = certify(problem)
    check = verify(problem, proof)
    if not check.valid:
        raise RuntimeError("cannot extract a witness from rejected enclosure evidence")
    if check.status == "verified":
        return None
    claims = proof["claims"]
    bound = min((key for key, margin in claims["margins"].items() if rational(margin) < 0),
                key=lambda key: (rational(claims["margins"][key]), key))
    upper = bound.endswith("upper")
    choose = (lambda interval: interval.hi) if upper else (lambda interval: interval.lo)
    x0, v0, w = choose(problem.initial.position), choose(problem.initial.velocity), choose(problem.disturbance)
    t = rational(claims["extrema_times"].get(bound, "0"))
    x = x0 + v0*t + (problem.control+w)*t*t/2
    v = v0 + (problem.control+w)*t
    witness = {"schema_version": 1, "problem_sha256": problem.fingerprint(), "bound": bound,
               "initial_position": str(x0), "initial_velocity": str(v0), "constant_disturbance": str(w),
               "time": str(t), "position": str(x), "velocity": str(v),
               "margin": str(_margin(problem, bound, x, v))}
    if not replay_witness(problem, witness)["valid"]:
        raise RuntimeError("extracted witness did not replay")
    return witness


def reduce_witness(problem, witness):
    """Collapse uncertain inputs to the witnessed corner and end at its violation."""
    if not replay_witness(problem, witness)["valid"]:
        raise ValueError("a valid original witness is required")
    x, v, w, t = [rational(witness[key]) for key in
                  ("initial_position", "initial_velocity", "constant_disturbance", "time")]
    reduced = replace(problem, initial=StateBox(Interval(x, x), Interval(v, v)),
                      disturbance=Interval(w, w), horizon=t if t > 0 else problem.horizon)
    proof = certify(reduced)
    checked = verify(reduced, proof)
    smaller_witness = {**witness, "problem_sha256": reduced.fingerprint()}
    if not checked.valid or checked.status != "unsafe" or not replay_witness(reduced, smaller_witness)["valid"]:
        raise RuntimeError("counterexample reduction lost the verified failure")
    return {"problem": reduced.to_dict(), "certificate": proof, "verification": checked.to_dict(),
            "witness": smaller_witness, "reduction": "point initial state, constant extremal disturbance, witnessed duration"}
