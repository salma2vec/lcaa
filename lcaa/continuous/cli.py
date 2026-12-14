"""Offline CLI for exact hold reports, shields, duration brackets and replay."""
import argparse
import json
import os
from pathlib import Path
import tempfile

from .certificates import certify
from .checker import verify
from .counterexamples import find_witness, reduce_witness
from .experiments import replay_suite, run_suite
from .horizon import refine_horizon
from .intervals import fields
from .model import HoldProblem
from .shield import select


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path):
    path = Path(path)
    if path.stat().st_size > 32 * 1024 * 1024:
        raise ValueError("input exceeds 32 MiB")
    def invalid(value):
        raise ValueError(f"nonfinite JSON number: {value}")
    return json.loads(path.read_text(), object_pairs_hook=_unique, parse_constant=invalid)


def _write(value, destination):
    text = json.dumps(value, indent=2, allow_nan=False) + "\n"
    if destination is None:
        print(text, end="")
        return
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=destination.parent,
                                         prefix=".lcaa-", delete=False) as stream:
            temporary = Path(stream.name); stream.write(text)
        os.replace(temporary, destination)
    finally:
        if temporary is not None and temporary.exists(): temporary.unlink()


def artifact(problem):
    certificate = certify(problem)
    return {"schema_version": 1, "problem": problem.to_dict(), "certificate": certificate,
            "verification": verify(problem, certificate).to_dict()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("analyze", "shield", "horizon", "witness"):
        sub = commands.add_parser(name); sub.add_argument("problem", type=Path); sub.add_argument("--output", type=Path)
        if name == "shield": sub.add_argument("--candidates", required=True, help="comma-separated exact commands")
        if name == "horizon": sub.add_argument("--tolerance", default="1/1024"); sub.add_argument("--max-iterations", type=int, default=64)
    sub = commands.add_parser("verify"); sub.add_argument("artifact", type=Path)
    sub.add_argument("--expected-problem", type=Path); sub.add_argument("--output", type=Path)
    sub = commands.add_parser("benchmark"); sub.add_argument("--seeds", default=",".join(map(str, range(32))))
    sub.add_argument("--output", type=Path)
    sub = commands.add_parser("replay"); sub.add_argument("report", type=Path); sub.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        status = 0
        if args.command == "benchmark":
            result = run_suite([int(x) for x in args.seeds.split(",") if x])
        elif args.command == "replay":
            result = replay_suite(read_json(args.report)); status = 0 if result["valid"] else 1
        elif args.command == "verify":
            data = read_json(args.artifact)
            fields(data, {"schema_version", "problem", "certificate", "verification"}, "artifact")
            if type(data["schema_version"]) is not int or data["schema_version"] != 1:
                raise ValueError("unsupported artifact schema")
            p = HoldProblem.from_dict(data["problem"])
            if args.expected_problem and HoldProblem.from_dict(read_json(args.expected_problem)).fingerprint() != p.fingerprint():
                raise ValueError("artifact does not match the expected problem")
            result = verify(p, data["certificate"]).to_dict()
            status = 0 if result["valid"] else 1
        else:
            p = HoldProblem.from_dict(read_json(args.problem))
            if args.command == "analyze": result = artifact(p)
            elif args.command == "shield":
                decision = select(p, args.candidates.split(",")); result = decision.to_dict()
                status = 2 if decision.status == "blocked" else 0
            elif args.command == "horizon": result = refine_horizon(p, args.tolerance, args.max_iterations)
            else:
                witness = find_witness(p)
                result = {"witness": witness, "reduction": reduce_witness(p, witness) if witness else None}
        _write(result, args.output)
        return status
    except (ValueError, TypeError, OSError, KeyError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
