"""Run or replay the offline continuous-assurance comparison."""
import argparse
import json
from pathlib import Path
from lcaa.continuous.experiments import replay_suite, run_suite

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output", type=Path)
parser.add_argument("--replay", type=Path)
args = parser.parse_args()
if args.replay:
    result = replay_suite(json.loads(args.replay.read_text()))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["valid"] else 1)
report = run_suite()
if args.output:
    args.output.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({"cases": len(report["cases"]), "summary": report["summary"]}, indent=2))
