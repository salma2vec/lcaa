# Continuous hold assurance

This extension checks a deliberately small model: a one-dimensional double
integrator with interval initial state, a held acceleration command and bounded
measurable acceleration disturbance. Exact rational arithmetic keeps numerical
rounding outside the mathematical claim. Input intervals remain user assumptions.

Recent primary research motivates checking the whole hold interval:

- [Tan et al., Zero-Order Control Barrier Functions, April 2025 revision](https://arxiv.org/html/2411.17079v2) studies sampled-data safety, including state/input constraints.
- [Liu et al., Sampling-Aware Control Barrier Functions, November 2025](https://arxiv.org/html/2511.11897v1) explicitly accounts for intersample behavior under held control.

LCAA does not reproduce either complete controller or claim a new barrier theorem.
Its contribution is an inspectable exact enclosure/checker and reproducible
counterexamples separating sample-only evidence from interval-wide evidence.
These results concern the declared model, not spacecraft flight certification.

## Model and exact enclosure

For a held input `u`, the declared dynamics are `x' = v` and `v' = u + w(t)`
with `w(t)` in the supplied closed interval `[w_lo, w_hi]`. Initial position and
velocity occupy an axis-aligned interval box. Inputs, horizons, and interval
endpoints are integers or rational strings; binary floats are rejected.

For time `t >= 0`, the position bounds are

```
x_lo(t) = x0_lo + v0_lo*t + (u+w_lo)*t*t/2
x_hi(t) = x0_hi + v0_hi*t + (u+w_hi)*t*t/2
v_lo(t) = v0_lo + (u+w_lo)*t
v_hi(t) = v0_hi + (u+w_hi)*t
```

The disturbance integration kernels are nonnegative. Constant extreme disturbances
therefore attain each marginal bound even when arbitrary measurable disturbances
are permitted. The minimum and maximum on `[0,T]` occur at an endpoint or an
interior quadratic stationary point. `tube.py` evaluates those candidates exactly.
`checker.py` independently enumerates initial-state/disturbance corners and their
stationary points; it does not call the enclosure or planner implementation.

These are tight marginal bounds for this model. The final box can lose joint
position/velocity correlations. Composing boxes across holds is conservative:
the next initial box must contain the preceding final enclosure. A narrower box
requires new measurement assumptions and is not accepted as an unqualified trace.

## Artifacts and decisions

`analyze` emits the canonical problem, certificate, and verification result.
`verify` recomputes all claims, including hashes and exact margins. An authentic
unsafe certificate is valid evidence of an unsafe hold; validity and safety are
separate fields. Caller-supplied verification summaries have no authority.

`shield` checks a finite, explicit candidate menu and chooses the safe command
nearest to the proposal with deterministic tie breaking. A blocked menu proves
only that no supplied candidate passed. It does not establish that all real-valued
commands are impossible. `horizon` uses monotonicity of full-interval feasibility
for fixed state, control and model to return checked rational duration brackets.
A safe requested cap does not establish a global optimum.

Counterexamples contain an initial point, a constant admissible disturbance,
a time, and an exact negative margin. They replay by direct arithmetic.
Reduction retains the witness and its negative margin. Delayed measurements
require explicit error intervals and a complete held-command history; those
error intervals are assumptions, not estimated confidence coverage.

## Reproduce the paired experiment

```bash
python examples/run_continuous_benchmark.py --replay benchmarks/continuous_v1.json
lcaa-continuous benchmark --output /tmp/continuous.json
lcaa-continuous replay /tmp/continuous.json
```

The frozen protocol has five fixed negative/positive controls and seeds 0 through
31. Every policy receives the same problem and finite candidate menu. An
independent check evaluates selected commands against the original uncertainty,
including commands proposed by a point-only model. Unsafe selections retain
concrete witnesses. The report records exact case inputs, decisions, margins,
source-file hashes and a canonical digest; replay rejects altered artifacts.

| Policy | Selected | Blocked | Unsafe selected | Interventions |
| --- | ---: | ---: | ---: | ---: |
| Unfiltered proposal | 37 | 0 | 13 | 0 |
| Endpoint-only filter | 36 | 1 | 2 | 11 |
| Midpoint-only shield | 36 | 1 | 8 | 8 |
| Interval shield | 35 | 2 | 0 | 11 |

An instructive control starts at `x=3/4, v=-4` with `u=8`, zero disturbance,
and `T=1`. Both endpoint positions are `3/4`; at `t=1/2` the position is `-1/4`.
An endpoint-only position check misses that lower-bound violation. An exact
whole-interval check detects it without a time-grid resolution parameter.

The cases are small synthetic mechanism tests, not a sampled operating population.
No LLM, spacecraft dynamics package, physical actuator or sensor was tested.
