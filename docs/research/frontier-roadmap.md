# Frontier Roadmap

This note records the current research spine for `lcaa-bench`.

## Thrust 1: controller baselines

The workbench should support comparison between:

- heuristic controllers
- unsafe reference controllers used as negative controls
- learned-policy adapters
- world-model-guided planners
- shielded variants of the same controller

The immediate implementation target is interface compatibility, not a built-in training stack.

## Thrust 2: world-model diagnostics

The current workbench logs controller-side diagnostics through `ControllerDecision`:

- uncertainty
- predicted safety margin
- decision latency
- compact belief or latent summaries

Near-term extensions should keep these fields stable while adding richer rollout analysis:

- one-step prediction residuals
- calibration under perturbations
- counterexample mining from mismatched predictions

## Thrust 3: layered assurance

The assurance strategy is layered rather than monolithic:

1. explicit contract rules
2. runtime monitoring over state and diagnostics
3. shields that override unsafe actions
4. evidence objects that summarize whether the run stayed inside a declared envelope

This aligns the repository with practical aerospace tooling more closely than attempting
full proofs over arbitrary large controllers.

## Scenario Priorities

### Science targeting

Use this track for:

- partial observability
- power and storage tradeoffs
- delayed communications
- anomaly-triggered escalation

### Proximity operations

Use this track for:

- relative motion
- keep-out geometry
- bounded actuation
- barrier-style evidence and intervention logic

## Reference Trail

- [DreamerV3](https://arxiv.org/abs/2301.04104)
- [TD-MPC2](https://arxiv.org/abs/2310.16828)
- [Verification-Guided Shielding for Deep Reinforcement Learning](https://arxiv.org/abs/2406.06507)
- [Safe Reach Set Computation via Neural Barrier Certificates](https://arxiv.org/abs/2404.18813)
- [NASA Distributed Spacecraft Autonomy](https://www.nasa.gov/centers-and-facilities/ames/what-is-nasas-distributed-spacecraft-autonomy/)
- [OWLAT](https://www-robotics.jpl.nasa.gov/what-we-do/research-tasks/ocean-worlds-lander-autonomy-testbed-owlat/)
