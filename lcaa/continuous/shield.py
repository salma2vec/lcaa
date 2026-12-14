"""Finite-candidate runtime assurance with an explicit no-safe-action outcome."""
from dataclasses import dataclass, replace
from fractions import Fraction

from .certificates import certify
from .checker import verify
from .intervals import rational
from .model import HoldProblem


@dataclass(frozen=True)
class ShieldResult:
    status: str
    control: Fraction | None
    problem: HoldProblem | None
    certificate: dict | None
    candidates: tuple[dict, ...]

    def to_dict(self):
        return {"status": self.status, "control": None if self.control is None else str(self.control),
                "problem": None if self.problem is None else self.problem.to_dict(),
                "certificate": self.certificate, "candidates": list(self.candidates)}


def select(problem: HoldProblem, candidates) -> ShieldResult:
    """Choose the closest checked candidate, never assume zero input is safe.

    The preference is distance to proposal, then effort, then numeric command.
    This is a finite-menu intervention rule, not a continuous optimal controller.
    """
    if type(candidates) not in (tuple, list) or not 1 <= len(candidates) <= 128:
        raise ValueError("provide between 1 and 128 candidate commands")
    values = [rational(value) for value in candidates]
    if len(set(values)) != len(values):
        raise ValueError("candidate commands must be distinct")
    evidence, safe = [], []
    for value in values:
        candidate = replace(problem, control=value)
        certificate = certify(candidate)
        checked = verify(candidate, certificate)
        if not checked.valid:
            raise RuntimeError("candidate certificate failed independent checking")
        evidence.append({"control": str(value), "check": checked.to_dict()})
        if checked.status == "verified":
            safe.append((abs(value - problem.control), abs(value), value, candidate, certificate))
    if not safe:
        return ShieldResult("blocked", None, None, None, tuple(evidence))
    _, _, value, chosen, proof = min(safe, key=lambda row: row[:3])
    status = "accepted" if value == problem.control else "filtered"
    return ShieldResult(status, value, chosen, proof, tuple(evidence))
