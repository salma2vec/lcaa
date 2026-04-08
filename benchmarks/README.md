# Benchmarks

The `benchmarks/` directory holds scenario-suite definitions for `lcaa-bench`.

## Scenario Fields

Each scenario definition records:

- `scenario_id` unique name for the case
- `domain` scenario family to instantiate
- `contract_path` contract to apply
- `seed` deterministic seed for the environment
- `max_steps` rollout horizon
- `initial_state` optional partial state override
- `perturbations` optional deterministic perturbation settings

## Current Suites

- `spacecraft_v01.json` science targeting cases
- `proximity_v01.json` proximity operations cases

Both suites share the same controller, monitor, shield, trace, and reporting surface.
