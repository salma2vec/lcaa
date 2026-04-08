# Users And Use Cases

This document answers three practical questions for the repository:

- what exactly is being built
- what it is for
- who it is for

## What Exactly Is Being Built

`lcaa-bench` is a reproducible workbench for constrained-autonomy evaluation. The core
unit is not a checkpoint or a mission simulator. It is the tuple:

```text
scenario + contract + controller diagnostics + monitor/shield events + trace + report
```

The repository is designed to make that tuple easy to construct, inspect, and extend.

## What It Is For

The immediate purpose is to give researchers and engineers a compact environment for
testing whether a controller stack stayed inside a declared operating envelope. The
near-term use is methodological:

- compare safe, unsafe, and shielded controllers on the same scenario
- encode operational constraints in a readable contract
- make hard violations explicit rather than burying them in one aggregate score
- attach world-model diagnostics and calibration metrics to the same rollout
- create a starting point for larger benchmark suites tied to higher-fidelity simulators

## Who It Is For

## 1. Spacecraft autonomy researchers

These users work on onboard decision-making, planning, science prioritization, guidance,
or fault handling. They need a benchmark surface that is small enough to modify quickly
but still structured enough to reflect real operational constraints.

Why this is a credible audience:

- [JPL OWLS](https://www.jpl.nasa.gov/go/owls/onboard-science-autonomy/) describes onboard science autonomy that compresses and prioritizes data for downlink when communication is limited.
- [NASA DSA](https://www.nasa.gov/centers-and-facilities/ames/what-is-nasas-distributed-spacecraft-autonomy/) describes distributed onboard planning and reactive operations across multiple spacecraft.
- [OWLAT](https://www-robotics.jpl.nasa.gov/what-we-do/research-tasks/ocean-worlds-lander-autonomy-testbed-owlat/) provides a shared interface for testing autonomy solutions against representative lander operations.

## 2. Flight software and controls engineers

These users may already have simulation or mission software, but they do not yet have a
compact contract-and-trace evaluation layer. For them, `lcaa-bench` is a worked example
that can sit in front of a richer simulator or operations stack.

Typical uses:

- prototype contract rules before wiring them into mission-specific tooling
- validate that a controller respects obvious operational boundaries
- create seeded traces for internal review and regression tests
- test whether a runtime monitor or shield changes failure behavior in a measurable way

## 3. Verification and formal methods researchers

These users care less about the toy environment itself and more about the structure of the
artifact. The value is that the benchmark encodes constraints explicitly and emits concrete
violations at the trace level, while keeping controller diagnostics and interventions
available as part of the same record.

Typical uses:

- test alternative contract languages
- compare monitoring or trace-analysis strategies
- compare invariant and barrier evidence on the same traces
- use the benchmark as a minimal reproducible case before moving to richer hybrid-system settings

## 4. Plasma control researchers

This is a forward-looking audience rather than the core user today. The point is not to
build a plasma simulator here. The point is to establish an evaluation surface that could
later attach to existing simulator ecosystems.

Why this matters:

- The [TCV results in Nature](https://www.nature.com/articles/s41586-021-04301-9) show real-time magnetic control over a diverse set of plasma configurations.
- The [TORAX project](https://github.com/google-deepmind/torax) is an example of the kind of open simulation infrastructure that future benchmark adapters should plug into.

## Track Roles

- science targeting is the resource-constrained planning track
- proximity operations is the safety-geometry track
- future simulator adapters are expected to reuse the same contract, diagnostics, and report surface
