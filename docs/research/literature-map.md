# Literature Map

This repository is positioned as a technical workbench for constrained-autonomy
evaluation. It sits at the overlap of mission autonomy, controller design, runtime
assurance, and verification.

## Contract And Verification References

- [Agent Behavioral Contracts](https://arxiv.org/abs/2602.22302)
- [Formal Approach for the Verification of Onboard Autonomous Functions in Observation Satellites](https://arxiv.org/abs/2001.11875)
- [FRET](https://software.nasa.gov/software/ARC-18066-1)
- [R2U2 runtime verification program note](https://www.nasa.gov/directorates/stmd/space-tech-research-grants/multi-platform-multi-architecture-runtime-verification-of-autonomous-space-systems/)
- [Verification-Guided Shielding for Deep Reinforcement Learning](https://arxiv.org/abs/2406.06507)
- [Safe Reach Set Computation via Neural Barrier Certificates](https://arxiv.org/abs/2404.18813)

## World Models And Control References

- [DreamerV3](https://arxiv.org/abs/2301.04104)
- [TD-MPC2](https://arxiv.org/abs/2310.16828)
- [Latent Representations for Control Design with Provable Stability and Safety Guarantees](https://arxiv.org/abs/2505.23210)

## Spacecraft And Plasma Context

- [NASA Distributed Spacecraft Autonomy](https://www.nasa.gov/centers-and-facilities/ames/what-is-nasas-distributed-spacecraft-autonomy/)
- [OWLAT](https://www-robotics.jpl.nasa.gov/what-we-do/research-tasks/ocean-worlds-lander-autonomy-testbed-owlat/)
- [Agile EOS built on Basilisk](https://ai-in-aerospace.github.io/contributions/2021-agile-eos)
- [Magnetic control of tokamak plasmas through deep reinforcement learning](https://www.nature.com/articles/s41586-021-04301-9)
- [TORAX](https://github.com/google-deepmind/torax)

## Positioning

`lcaa-bench` contributes:

- a compact dual-track workbench for science targeting and proximity operations
- an explicit contract surface shared by offline evaluation and runtime monitoring
- structured diagnostics for controllers and world models
- report outputs that surface hard violations, interventions, calibration, and counterexamples

Public-facing positioning should stay technical, scoped, and source-backed.
