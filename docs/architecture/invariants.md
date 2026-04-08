# Architecture Invariants

The following constraints are long-lived implementation invariants for `lcaa-bench`:

- The repo stays Python-first and benchmark-first.
- The public runtime surface stays:
  `scenario -> controller -> diagnostics -> monitor/shield -> trace -> compliance report`.
- Behavioral contracts remain explicit artifacts, not logic hidden inside controller code.
- Contract rules compile into typed predicates that can be reused by offline evaluation and runtime monitoring.
- Science targeting and proximity operations are both first-class tracks in the public workbench.
- Controllers emit structured diagnostics through `ControllerDecision`.
- Monitors and shields must stay swappable without changing scenario definitions.
- Hard violations stay separate from aggregate compliance scores.
- Counterexample traces stay inspectable and reproducible from seeded runs.
- Private working notes stay outside version control under `.private/notes/`.
