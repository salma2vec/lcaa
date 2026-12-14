"""Certificate creation; all authority comes from the separate checker."""
from .tube import analyze


def certify(problem):
    return {"schema_version": 1, "kind": "continuous_hold",
            "problem_sha256": problem.fingerprint(), "claims": analyze(problem).to_dict()}
