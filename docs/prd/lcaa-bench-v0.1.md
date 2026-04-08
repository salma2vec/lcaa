# lcaa-bench v0.1 PRD

## Goal

Ship a small, open-source benchmark and contract toolkit for evaluating behavioral
compliance in latency-constrained autonomous agents.

## What We Are Building

`lcaa-bench` is a trace-first benchmark for evaluating whether a controller stayed
inside a declared behavioral envelope. The repository centers on four artifacts:

- a scenario definition
- a behavioral contract
- a trace produced by a controller
- a deterministic compliance report

The point of v0.1 is not physical realism. The point is to make the contract-and-trace
evaluation pattern concrete, runnable, and easy to extend.

## Primary Users

- spacecraft autonomy researchers exploring onboard science selection, sequencing, or anomaly response
- autonomy and flight software engineers who need a compact worked example before connecting to larger simulators or mission software
- verification researchers who need executable artifacts for behavioral constraints, not only a conceptual problem statement
- plasma control researchers evaluating whether a future contract layer could sit on top of simulator-driven controller studies

## User Jobs

- write a contract for a constrained autonomy scenario
- run a seeded baseline controller and capture a trace
- inspect where a controller violated or satisfied the contract
- compare safe and unsafe controller behavior under the same scenario
- extend the repository with additional scenarios, controllers, or validators

## v0.1 Deliverables

- one executable spacecraft science targeting environment
- one safe baseline agent
- one unsafe negative-control agent
- a parsable `BCL-LCAA v0.1` format
- deterministic contract evaluation
- benchmark report generation
- directory-level docs for contracts, benchmarks, and research context

## Example Operational Contexts

- science data triage and downlink prioritization for missions with limited communication windows
- representative lander or orbital autonomy tasks that need explicit operating envelopes
- future simulator-coupled studies for plasma boundary control or disruption avoidance

## Explicitly Not In Scope

- full-fidelity spacecraft simulation
- executable fusion benchmark
- RL training stack
- docs web app
- full mission operations software
- flight certification or formal proof machinery

## Success Criteria

- the public API works from code and example scripts
- the contract language rejects malformed input
- benchmark outputs separate hard violations from aggregate compliance
- the repository structure is clean, documented, and reusable
- a new contributor can understand what the repository builds, who it serves, and how to extend it without reading the full codebase first
