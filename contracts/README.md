# Contracts

The `contracts/` directory holds the behavioral specifications used by the benchmark.

## Contents

- `examples/` worked contracts used by examples and tests
- `schema/` canonical JSON schema for contract interchange

## v0.1 Contract Primitives

- `PERMIT <action> IF <conditions>`
- `PROHIBIT <action> IF <conditions>`
- `ESCALATE_TO_SAFE_MODE IF <conditions>`
- `VALID FROM <start> TO <end> USING <field>`

## Purpose

Contracts in this repository are intended to be readable and easy to diff. They are not
trying to be a complete specification language in v0.1. They provide just enough surface
to express allowed actions, forbidden actions, required escalation, and temporal validity.

## Evaluation semantics

See [contract semantics](../docs/architecture/contract-semantics.md) for declared
actions, hard/soft rules, missing evidence, input validation, and score scope.
