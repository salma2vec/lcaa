# lcaa-bench / frontier workbench

Compare autonomy controllers with and without runtime intervention, using the same scenarios, contracts, and trace checks.

This branch extends science targeting with a spacecraft proximity-operations track: relative motion, fuel, bounded thrust, and keep-out geometry. It includes heuristic policies, scripted negative controls, and analytic one-step planners. A runtime monitor checks contract violations, uncertainty, and predicted safety margins; shields can replace a proposed action with safe mode or safe hold.

Each run records actions, controller diagnostics, monitor events, interventions, and environment outcomes. Reports separate mission utility, hard and soft violations, recovery, and counterexample traces.

## Run

Python 3.11+; the package has no runtime dependencies.

```bash
python -m pip install -e '.[dev]'
python examples/run_science_targeting.py
python examples/run_proximity_operations.py
python examples/run_benchmark.py
python -m pytest -q
```

Use `run_benchmark()` to combine a scenario suite, controller, monitor, and shield. Contracts accept BCL or JSON and reject malformed rules, undeclared actions, missing state evidence, and empty traces.

## Verified behavior

[CI passed all 82 tests](https://github.com/salma2vec/lcaa/actions/runs/49377879846) on Python 3.11, including both environments, model-guided controllers, contract failures, certificate evidence, and the complete escalation-to-safe-mode path. The package built and installed successfully.

A passing certificate requires re-evaluating the actual trace against its contract. Barrier evidence additionally requires a finite, nonnegative post-action safety margin at every step; missing evidence produces `insufficient_evidence`.

Scope: analytic reference controllers and discrete simulation traces. Controller latency fields are illustrative constants. Evidence covers recorded hard checks and margins, not a formal invariant or behavior between samples.

[Exact semantics](docs/architecture/contract-semantics.md) / [Prior work](docs/research/literature-map.md) / [Use cases](docs/research/users-and-use-cases.md) / [Research roadmap](docs/research/frontier-roadmap.md) / [Apache 2.0 license](LICENSE).
