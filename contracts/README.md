# Contracts

The `contracts/` directory holds the behavioral specifications used by the workbench.

## Contents

- `examples/` worked contracts used by examples and tests
- `schema/` canonical JSON schema for contract interchange

## Contract Primitives

- `PERMIT <action> IF <conditions>`
- `PROHIBIT <action> IF <conditions>`
- `ESCALATE_TO_SAFE_MODE IF <conditions>`
- `VALID FROM <start> TO <end> USING <field>`

## Purpose

Contracts in this repository are readable, diffable operator artifacts. The parser compiles
them into typed predicates that are reused by both offline trace evaluation and runtime
monitoring.

## Evaluation semantics

See [contract semantics](../docs/architecture/contract-semantics.md) for declared
actions, hard/soft rules, missing evidence, input validation, and score scope.
