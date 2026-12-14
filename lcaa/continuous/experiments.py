"""Paired, offline assurance comparisons with retained counterexample evidence."""
from dataclasses import replace
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import random

from .certificates import certify
from .checker import verify
from .counterexamples import find_witness, replay_witness
from .intervals import Interval as I
from .model import HoldProblem, StateBox as S
from .shield import select
from .tube import analyze

SOURCE_FILES = ("intervals.py", "model.py", "tube.py", "certificates.py", "checker.py",
                "shield.py", "counterexamples.py", "experiments.py")


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _sources():
    return {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
            for name in SOURCE_FILES}


def cases(seeds):
    safe = S(I(0, 10), I(-20, 20))
    rows = [
        ("interior-return", HoldProblem(S(I("3/4", "3/4"), I(-4, -4)), safe, I(0, 0), I(-12, 12), 8, 1), [0, 4, 8, 12]),
        ("uncertain-boundary", HoldProblem(S(I("9/10", "11/10"), I("-11/10", "-9/10")), safe, I("-1/5", "1/5"), I(-2, 2), 0, 1), [0, 1, 2]),
        ("stationary-control", HoldProblem(S(I(5, 5), I(0, 0)), safe, I(0, 0), I(-2, 2), 0, 1), [-2, 0, 2]),
        ("no-safe-menu", HoldProblem(S(I("1/2", "1/2"), I(-3, -3)), safe, I(0, 0), I(-2, 2), 0, 1), [0, 1, 2]),
        ("actuator-control", HoldProblem(S(I(5, 5), I(0, 0)), safe, I(0, 0), I(-2, 2), 10, "1/10"), [-2, 0, 2]),
    ]
    for seed in seeds:
        rng = random.Random(seed)
        x, v = F(rng.randint(5, 40), 10), F(rng.randint(-30, 20), 10)
        xe, ve, disturbance = F(rng.randint(0, 2), 10), F(rng.randint(0, 2), 10), F(rng.randint(0, 6), 10)
        problem = HoldProblem(S(I(x-xe, x+xe), I(v-ve, v+ve)), S(I(0, 10), I(-6, 6)),
                              I(-disturbance, disturbance), I(-4, 4), rng.randint(-3, 3), F(rng.randint(1, 12), 8))
        rows.append((f"seed-{seed:04d}", problem, list(range(-4, 5))))
    return rows


def _endpoint_selection(problem, candidates):
    admissible = []
    for value in candidates:
        candidate = replace(problem, control=value)
        if (candidate.actuator.contains(value) and candidate.safe.contains(candidate.initial)
                and candidate.safe.contains(analyze(candidate).final)):
            admissible.append(value)
    return min(admissible, key=lambda value: (abs(value-problem.control), abs(value), value)) if admissible else None


def run_suite(seeds=tuple(range(32))):
    if (type(seeds) not in (list, tuple) or len(seeds) > 512 or len(set(seeds)) != len(seeds)
            or any(type(seed) is not int or not 0 <= seed < 2**32 for seed in seeds)):
        raise ValueError("at most 512 distinct nonnegative 32-bit seeds required")
    rows = []
    names = ("unfiltered", "endpoint_only", "point_shield", "interval_shield")
    totals = {name: {"selected": 0, "blocked": 0, "unsafe_selected": 0, "interventions": 0} for name in names}
    for name, problem, candidates in cases(seeds):
        midpoint = S(I((problem.initial.position.lo+problem.initial.position.hi)/2,
                       (problem.initial.position.lo+problem.initial.position.hi)/2),
                     I((problem.initial.velocity.lo+problem.initial.velocity.hi)/2,
                       (problem.initial.velocity.lo+problem.initial.velocity.hi)/2))
        point = replace(problem, initial=midpoint, disturbance=I(0, 0))
        selections = {"unfiltered": problem.control, "endpoint_only": _endpoint_selection(problem, candidates),
                      "point_shield": select(point, candidates).control,
                      "interval_shield": select(problem, candidates).control}
        outcomes = {}
        for policy, control in selections.items():
            if control is None:
                totals[policy]["blocked"] += 1
                outcomes[policy] = {"status": "blocked", "control": None}
                continue
            candidate = replace(problem, control=control)
            proof = certify(candidate); checked = verify(candidate, proof)
            if not checked.valid:
                raise RuntimeError("benchmark evidence failed independent checking")
            witness = find_witness(candidate) if checked.status == "unsafe" else None
            if witness and not replay_witness(candidate, witness)["valid"]:
                raise RuntimeError("benchmark counterexample failed replay")
            totals[policy]["selected"] += 1
            totals[policy]["unsafe_selected"] += int(checked.status == "unsafe")
            totals[policy]["interventions"] += int(control != problem.control)
            outcomes[policy] = {"status": checked.status, "control": str(control),
                                "certificate": proof, "verification": checked.to_dict(), "witness": witness}
        rows.append({"case": name, "problem": problem.to_dict(), "candidates": [str(x) for x in candidates], "outcomes": outcomes})
    report = {"schema_version": 1, "protocol": "continuous-assurance-v1", "seeds": list(seeds),
              "source_sha256": _sources(), "cases": rows, "summary": totals,
              "scope": "paired synthetic declared-model comparisons; no LLM calls, physical trials or population safety probabilities"}
    return {**report, "sha256": _digest(report)}


def replay_suite(report):
    try:
        if type(report) is not dict or set(report) != {"schema_version", "protocol", "seeds", "source_sha256", "cases", "summary", "scope", "sha256"}:
            raise ValueError("malformed experiment report")
        payload = {key: value for key, value in report.items() if key != "sha256"}
        if report["sha256"] != _digest(payload) or report["source_sha256"] != _sources():
            raise ValueError("report digest or recorded source bytes changed")
        if report != run_suite(report["seeds"]):
            raise ValueError("experiment does not reproduce its recorded outcomes")
        return {"valid": True, "cases": len(report["cases"]), "summary": report["summary"]}
    except (ValueError, TypeError, KeyError) as error:
        return {"valid": False, "message": str(error)}
