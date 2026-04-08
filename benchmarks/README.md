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
