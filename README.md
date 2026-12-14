# lcaa-bench

**Research workbench for behavioral compliance in latency-constrained autonomy.**

`lcaa-bench` is a compact operator-facing harness for running constrained-autonomy
scenarios through the same evaluation surface:

```text
scenario -> controller -> diagnostics -> monitor/shield -> trace -> compliance report
```

The repository is tuned for two spacecraft tracks:

- science targeting under power, storage, and communication constraints
- proximity operations with keep-out geometry, bounded thrust, and runtime intervention

## Operator View

Each run produces four primary artifacts:

1. a scenario definition
2. a behavioral contract
3. a trace with controller diagnostics and runtime events
4. a report with compliance, interventions, and evidence

The workbench is designed for repeatable comparison between:

- heuristic controllers
- learned-policy adapters
- world-model-guided planners
- monitored or shielded variants of the same controller

## Included Tracks

### Science targeting

This track models onboard observation and downlink decisions with competing resource
constraints. The environment includes battery state, storage pressure, communication
blackout duration, mission phase, anomaly confidence, and state confidence.

Included controller surfaces:

- `ScienceHeuristicController`
- `ScienceUnsafeController`
- `ScienceWorldModelController`

Included assurance surfaces:

- contract runtime monitoring
- uncertainty-gated intervention
- safe-mode override
- invariant-style evidence

### Proximity operations

This track models a lightweight rendezvous and inspection corridor with simplified
relative motion, fuel use, keep-out geometry, and safe-hold logic.

Included controller surfaces:

- `ProximityHeuristicController`
- `ProximityUnsafeController`
- `ProximityLatentMPCController`

Included assurance surfaces:

- contract runtime monitoring
- safety-margin intervention
- hold-position or safe-hold override
- barrier-style evidence

## Quickstart

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip setuptools wheel pytest ruff
make test
```

## Running The Workbench

Science targeting:

```bash
.venv/bin/python examples/run_science_targeting.py
```

Proximity operations:

```bash
.venv/bin/python examples/run_proximity_operations.py
```

Combined benchmark surface:

```bash
.venv/bin/python examples/run_benchmark.py
```

## Public API

```python
from pathlib import Path

from lcaa import BehavioralContract, evaluate_trace, run_benchmark
from lcaa.assurance.monitoring import ContractRuntimeMonitor
from lcaa.assurance.shields import SafeModeShield
from lcaa.controllers.science import ScienceWorldModelController
from lcaa.models import ScenarioSpec

root = Path(".")

report = run_benchmark(
    scenarios=[
        ScenarioSpec(
            scenario_id="science-targeting-safe",
            domain="science_targeting",
            contract_path=root / "contracts/examples/science_targeting_contract.bcl",
            seed=7,
            max_steps=4,
        )
    ],
    controller=ScienceWorldModelController(),
    monitor=ContractRuntimeMonitor(),
    shield=SafeModeShield(),
)

contract = BehavioralContract.from_file(
    root / "contracts/examples/science_targeting_contract.bcl"
)
result = evaluate_trace(report.records[0].trace, contract)
print(report.mission_utility, result.compliance_score)
```

## Output Surface

Each `TraceStep` can carry:

- the chosen action
- decision latency
- uncertainty estimate
- predicted safety margin
- compact belief or latent summary
- runtime monitor events
- environment-side reward and safety diagnostics

Each `BenchmarkReport` surfaces:

- mission utility
- hard violations
- soft violations
- interventions
- recovery success
- world-model calibration when available
- counterexample traces for failed runs

## Repository Layout

```text
lcaa-bench/
├── benchmarks/          # Scenario-suite definitions
├── contracts/           # Contract examples and JSON schema
├── docs/                # Operator notes, architecture rules, and research map
├── examples/            # Runnable entrypoints
├── lcaa/                # Core package, controllers, environments, assurance, evaluation
├── paper/               # Manuscript scaffold and bibliography
└── tests/               # Contract, environment, evaluation, and smoke coverage
```

## Research Notes

The workbench is intentionally aligned with adjacent verification and control work rather
than framed as a greenfield area. The current source trail and frontier roadmap live in:

- [`docs/research/literature-map.md`](docs/research/literature-map.md)
- [`docs/research/users-and-use-cases.md`](docs/research/users-and-use-cases.md)
- [`docs/research/frontier-roadmap.md`](docs/research/frontier-roadmap.md)

## Validation semantics

Contracts reject malformed rules and invalid state evidence; traces require at least
one step and explicit action coverage. See [the implemented semantics](docs/architecture/contract-semantics.md)
for exact hard/soft behavior and the limits of discrete-trace evidence.

## License

Apache 2.0. See [LICENSE](LICENSE).
