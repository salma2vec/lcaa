# Architecture Invariants

The following constraints are implementation invariants for `lcaa-bench` v0.1:

- The repo stays Python-first and benchmark-first.
- v0.1 ships exactly one executable benchmark domain: spacecraft science targeting.
- Behavioral contracts are explicit artifacts, not embedded inside agent code.
- Contract evaluation is deterministic for a given trace and contract.
- Hard violations are reported separately from aggregate compliance scores.
- Example results must be reproducible from seeded runs.
- Private working notes stay outside version control under `.private/notes/`.
