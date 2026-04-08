# lcaa-bench Research Workbench PRD

## Goal

Ship a compact, open-source research workbench for evaluating whether constrained
autonomy stacks stay inside explicit operating envelopes.

## What We Are Building

`lcaa-bench` is a trace-first evaluation workbench. The repository centers on:

- a scenario definition
- a behavioral contract compiled into reusable predicates
- a controller decision stream with diagnostics
- optional runtime monitors and shields
- a trace and report with evidence

The point is not full-fidelity mission simulation. The point is to make the contract,
runtime-assurance, and trace-evaluation pattern concrete, runnable, and easy to extend.

## Primary Users

- spacecraft autonomy researchers working on onboard planning, science selection, or fault response
- flight software and controls engineers who need a compact evaluation layer before connecting to larger simulators
- verification researchers who need executable artifacts for contracts, runtime monitoring, and counterexamples
- downstream simulator teams that may later attach richer plants or learned controllers to the same evaluation surface

## User Jobs

- write a contract for a constrained autonomy scenario
- run a seeded controller stack and capture a trace
- inspect where a controller violated or satisfied the contract
- compare unshielded and shielded rollouts on the same scenario
- attach world-model diagnostics and calibration metrics to a rollout
- extend the repository with additional scenarios, controllers, monitors, shields, or certificates

## Current Deliverables

- science targeting track
- proximity operations track
- heuristic, unsafe, and world-model-guided controllers
- a parsable `BCL-LCAA v0.1` format
- deterministic contract evaluation
- runtime monitoring and shielding hooks
- benchmark reporting with interventions, calibration, and counterexample traces
- directory-level docs for contracts, benchmarks, and research context

## Example Operational Contexts

- science data triage and downlink prioritization for missions with limited communication windows
- rendezvous and inspection tasks with keep-out geometry and safe-hold requirements
- future simulator-coupled studies that reuse the same contract and evidence surface

## Explicitly Not In Scope

- full-fidelity spacecraft simulation
- end-to-end training infrastructure for frontier controllers
- docs web app
- full mission operations software
- blanket formal proofs for arbitrary learned controllers

## Success Criteria

- the public API works from code and example scripts
- the contract language rejects malformed input
- monitors and shields can be swapped without changing scenario code
- benchmark outputs separate hard violations from aggregate compliance
- world-model diagnostics can be logged without special-case scenario code
- a new contributor can understand what the repository builds, who it serves, and how to extend it without reading the full codebase first
