"""Checked dyadic brackets for a safe hold duration under fixed assumptions."""
from dataclasses import replace
from fractions import Fraction

from .certificates import certify
from .checker import verify
from .intervals import rational


def refine_horizon(problem, tolerance="1/1024", max_iterations=64):
    """Find a safe lower witness and unsafe upper witness within the caller cap.

    Full-interval feasibility is monotone in duration for this fixed held-input
    problem. A safe caller cap is only a cap-safe result, never a global maximum.
    A zero lower bound is not represented as a positive-duration certificate.
    """
    tolerance = rational(tolerance)
    if tolerance <= 0 or type(max_iterations) is not int or not 1 <= max_iterations <= 512:
        raise ValueError("positive tolerance and 1..512 iterations required")

    def checked_at(duration):
        candidate = replace(problem, horizon=duration)
        proof = certify(candidate)
        checked = verify(candidate, proof)
        if not checked.valid:
            raise RuntimeError("horizon evidence failed independent checking")
        return {"problem": candidate.to_dict(), "certificate": proof, "verification": checked.to_dict()}

    if not problem.safe.contains(problem.initial) or not problem.actuator.contains(problem.control):
        return {"status": "initially_unsafe", "lower": "0", "upper": "0", "iterations": 0,
                "lower_evidence": None, "upper_evidence": checked_at(problem.horizon),
                "meaning": "initial state or held command already violates the declared bounds"}
    lo, hi = Fraction(0), problem.horizon
    lower_evidence, upper_evidence = None, checked_at(hi)
    if upper_evidence["verification"]["status"] == "verified":
        return {"status": "cap_safe", "lower": str(hi), "upper": None, "iterations": 0,
                "lower_evidence": upper_evidence, "upper_evidence": None,
                "meaning": "caller cap is checked safe; a larger duration was not claimed"}
    iterations = 0
    while hi - lo > tolerance and iterations < max_iterations:
        midpoint = (lo + hi) / 2
        evidence = checked_at(midpoint)
        iterations += 1
        if evidence["verification"]["status"] == "verified":
            lo, lower_evidence = midpoint, evidence
        else:
            hi, upper_evidence = midpoint, evidence
    status = "budget_limited" if hi - lo > tolerance else "bracketed" if lo else "no_positive_witness"
    return {"status": status, "lower": str(lo), "upper": str(hi), "iterations": iterations,
            "lower_evidence": lower_evidence, "upper_evidence": upper_evidence,
            "meaning": "positive lower witness is safe; upper witness is unsafe under the same fixed model"}
