# Continuous hold assurance

This extension checks a deliberately small model: a one-dimensional double
integrator with interval initial state, a held acceleration command and bounded
measurable acceleration disturbance. Exact rational arithmetic keeps numerical
rounding outside the mathematical claim. Input intervals remain user assumptions.

Recent primary research motivates checking the whole hold interval:

- [Tan et al., Zero-Order Control Barrier Functions, April 2025 revision](https://arxiv.org/html/2411.17079v2) studies sampled-data safety, including state/input constraints.
- [Liu et al., Sampling-Aware Control Barrier Functions, November 2025](https://arxiv.org/html/2511.11897v1) explicitly accounts for intersample behavior under held control.

LCAA does not reproduce either complete controller or claim a new barrier theorem.
Its planned contribution is an inspectable exact enclosure/checker and reproducible
counterexamples separating sample-only evidence from interval-wide evidence.
These results concern the declared model, not spacecraft flight certification.
