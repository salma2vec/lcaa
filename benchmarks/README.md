# Benchmarks

The `benchmarks/` directory holds scenario-suite definitions for `lcaa-bench`.

## Scenario Fields

Each scenario definition records:

- `scenario_id` unique name for the case
- `contract_path` contract to apply
- `seed` deterministic seed for the environment
- `max_steps` rollout horizon
- `initial_state` optional partial state override

## v0.1

The current suite contains one executable spacecraft science targeting scenario. This is
deliberately small. The goal is to make the contract-and-trace evaluation loop explicit
before adding more scenario families.

## Continuous assurance v1

`continuous_v1.json` retains five fixed controls and 32 consecutive random seeds.
Every policy sees the same initial uncertainty, disturbance bounds and candidate
commands. Outcomes are exact declared-model checks, not physical trials.

| Policy | Selected | Blocked | Selected with a concrete unsafe trajectory |
| --- | ---: | ---: | ---: |
| Unfiltered proposal | 37 | 0 | 13 |
| Endpoint-only filter | 36 | 1 | 2 |
| Point-state, zero-disturbance shield | 36 | 1 | 8 |
| Full interval shield | 35 | 2 | 0 |

The interval shield intervened on 11 proposals. Its two blocked cases remain
blocked; they are not replaced by a fictional safe hold. The retained artifact
contains the exact problems, commands, certificates, concrete failure witnesses,
source hashes and all outcomes. The zero-unsafe entry is a result on this bounded
synthetic panel, not a measured physical failure probability.

```bash
python examples/run_continuous_benchmark.py --output /tmp/continuous.json
python examples/run_continuous_benchmark.py --replay benchmarks/continuous_v1.json
```

Replay rejects changed sources and altered outcomes. See
[continuous model and sources](../docs/research/continuous-assurance.md).
