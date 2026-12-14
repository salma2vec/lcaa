# lcaa-bench

Make an autonomy controller's operating rules executable, then reproduce where it breaks them.

lcaa-bench evaluates spacecraft science-targeting policies against explicit behavioral contracts. Seeded scenarios model battery state, communication windows, anomalies, and observation choices. A rule-based baseline and a scripted negative control generate action traces; the evaluator reports hard violations separately from an aggregate compliance score.

Contracts use a small line-oriented BCL format or canonical JSON. `PERMIT` defines soft operating conditions, `PROHIBIT` defines hard exclusions, and escalation rules require safe mode. Actions must be declared. Missing, incompatible, or nonfinite evidence produces a hard failure; malformed contracts and empty traces are rejected.

## Run

Python 3.11+; the package has no runtime dependencies.

```bash
python -m pip install -e '.[dev]'
python examples/demo_contract.py
python examples/run_science_targeting.py
python examples/run_benchmark.py
python -m pytest -q
```

Use `BehavioralContract.from_file()` and `evaluate_trace()` to score your own recorded actions. Each result retains the violated rule, step index, and hard/soft classification, so a score can be traced back to a concrete counterexample.

## Verified behavior

[CI passed all 59 tests](https://github.com/salma2vec/lcaa/actions/runs/49377772527) on Python 3.11, including deterministic scenarios, baseline/negative-control comparisons, malformed contracts, undeclared actions, missing evidence, and example entry points. The package also built and installed successfully.

Scope: discrete traces in a toy spacecraft environment. The score summarizes declared-rule penalties; it is not a safety probability or flight certification.

[Contract semantics](docs/architecture/contract-semantics.md) / [Prior work](docs/research/literature-map.md) / [Use cases and sources](docs/research/users-and-use-cases.md) / [Apache 2.0 license](LICENSE).
