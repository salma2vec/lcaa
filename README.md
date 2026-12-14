# lcaa-bench

Make an autonomy controller's operating rules executable, then reproduce where it breaks them.

lcaa-bench combines executable behavioral contracts with an exact continuous-time assurance workbench. The discrete spacecraft science-targeting scenarios model battery state, communication windows, anomalies, and observation choices. The continuous extension checks a one-dimensional double integrator with interval state and disturbance, including what happens between samples.

Contracts use a small line-oriented BCL format or canonical JSON. `PERMIT` defines soft operating conditions, `PROHIBIT` defines hard exclusions, and escalation rules require safe mode. Actions must be declared. Missing, incompatible, or nonfinite evidence produces a hard failure; malformed contracts and empty traces are rejected.

## Run

Python 3.11+; the package has no runtime dependencies.

```bash
python -m pip install -e '.[dev]'
python examples/demo_contract.py
python examples/run_science_targeting.py
python examples/run_benchmark.py
lcaa-continuous analyze examples/continuous_hold.json --output /tmp/hold.json
lcaa-continuous verify /tmp/hold.json
lcaa-continuous shield examples/continuous_hold.json --candidates 0,4,8,12
lcaa-continuous replay benchmarks/continuous_v1.json
python -m pytest -q
```

Use `BehavioralContract.from_file()` and `evaluate_trace()` to score your own recorded actions. Each result retains the violated rule, step index, and hard/soft classification, so a score can be traced back to a concrete counterexample.

## Continuous assurance

Exact rational extrema bound the complete trajectory during a held input. A separate checker reconstructs the bounds by corner enumeration; a candidate shield, safe-duration brackets, delayed-measurement propagation, trace composition, and concrete counterexample replay all use those checked artifacts. If no candidate is safe, the shield returns `blocked` without inventing a fallback.

The [retained 37-case experiment](benchmarks/continuous_v1.json) includes five fixed controls and 32 seeded cases. Under each case's declared uncertainty, unfiltered commands selected 13 unsafe holds; endpoint checks selected 2; a midpoint-only shield selected 8. The interval shield selected none and blocked 2 cases. These are paired synthetic controls, not measured failure probabilities. [Protocol and exact mathematics](docs/research/continuous-assurance.md).

The local release gate passes 119 tests, including forged certificates, interior extrema, unsafe trace narrowing, delayed observations, counterexample replay, and CLI behavior. CI runs the suite, retained-result replay, and an installed-wheel smoke check on Python 3.11 and 3.12.

Scope: declared one-dimensional dynamics and toy discrete scenarios. Bounds on uncertainty are input assumptions. Results do not cover arbitrary nonlinear dynamics, calibrated sensor errors, or flight certification. The behavioral score summarizes rule penalties, not a safety probability.

[Contract semantics](docs/architecture/contract-semantics.md) / [Prior work](docs/research/literature-map.md) / [Use cases and sources](docs/research/users-and-use-cases.md) / [Apache 2.0 license](LICENSE).
