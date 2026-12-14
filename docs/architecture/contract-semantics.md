# Contract evaluation semantics

This document describes the implemented discrete-trace checks. It is part of the
benchmark specification, not a claim of flight certification or a formal proof.

## Input validation

A contract must have one nonempty identifier as its name and at least one rule.
JSON objects reject unknown keys, duplicate keys, unknown rule kinds, unsupported
operators, and empty condition lists. Fields and actions are identifiers.
Comparison values are booleans, finite numbers, or strings. Ordered comparisons
require numeric values. Validity bounds are finite, numeric, and ordered.

BCL and canonical JSON use the same validated primitives. BCL rejects duplicate
`CONTRACT` and `VALID` declarations. Numeric literals support decimal and exponent
notation. Conditions are joined by the standalone keyword `AND`; the small BCL
grammar does not support arbitrary expressions or embedded `AND` in quoted values.

The JSON schema describes the structural format. The Python loader additionally
checks cross-field validity ordering and finite numeric values.

## Declared actions and rule meaning

An action must appear in a `PERMIT` or `PROHIBIT` rule. An escalation rule also
declares `enter_safe_mode`. Any other action produces a hard
`UNDECLARED_ACTION` violation. This prevents an unrecognized action from receiving
a vacuous passing score.

For a declared action:

- A false `PERMIT` condition is a soft violation, preserving v0.1's original
  hard/soft distinction. Every applicable permit rule is checked separately.
- A true `PROHIBIT` condition is a hard violation.
- A true `ESCALATE_TO_SAFE_MODE` condition requires the `enter_safe_mode` action.
- The validity window applies at every recorded step, with inclusive bounds.

The example contracts explicitly declare supported idle and motion actions. Some
declarations repeat the nonnegative mission-time bound to identify an action
without inventing a new physical operating limit.

These rules constrain only the states and behaviors they name. A declared action
does not imply that every physical consequence has been modeled. A false permit
condition is still reported even when no hard condition fails.

## Missing, incompatible, and nonfinite evidence

Every field used by an applicable action rule, global escalation rule, or validity
window must be present. A field from an unrelated action's rule is not required.

A missing field, NaN, infinity, null, or incompatible type produces a hard
`INVALID_STATE` violation. Booleans and numbers are distinct: `false` is not
interchangeable with `0`. All conjuncts are checked for valid evidence, including
when an earlier conjunct is false. Missing evidence is never silently converted
to a false prohibition or a false escalation condition.

## Trace structure and score

Evaluation requires a nonempty trace with nonnegative, strictly increasing step
indices. Empty or structurally malformed traces raise `ValueError`; there is no
vacuous 100% result.

The compliance score is the existing bounded penalty summary:
`max(0, 1 - (0.5 * hard + 0.25 * soft) / evaluated_steps)`, rounded to three
decimals. It is not a probability of safety. Inspect the hard and soft violations
alongside the score. The evaluator checks recorded discrete states, not the
unobserved trajectory between samples.

## Regression evidence

`tests/contracts/test_fail_closed.py` includes malformed JSON/BCL, duplicate
declarations, empty traces, undeclared actions, missing prohibition/escalation
fields, wrong types, nonfinite values, and false-conjunct cases. Existing benchmark
and example tests continue to exercise the valid path.

## Frontier evidence objects

In the proximity environment, `enter_safe_mode` uses the existing `safe_hold`
dynamics. The hold-position shield honors the monitor's safe-mode recommendation
before considering a margin-triggered hold. This makes the escalation action
executable; it does not establish that these toy dynamics guarantee safety.

On the frontier workbench branch, a passing certificate result requires a
nonempty trace and the actual behavioral contract. The certificate re-evaluates
the trace and checks that the supplied hard-violation count agrees. Missing
contracts or inconsistent counts produce `insufficient_evidence`.

The barrier evidence check additionally requires a finite numeric
`safety_margin_m` in every step's post-action environment metadata. Missing or
invalid margins produce `insufficient_evidence`; any observed negative margin
produces `failed_to_verify`.

The retained status name `verified` means only that the recorded trace passed
these declared hard checks, and, for barrier evidence, its recorded post-action
margins were nonnegative. Soft violations remain visible in the compliance result.
It is not a proof of an invariant, a learned barrier function, or behavior between
samples. The API records `observed_trace_only: true` explicitly.
