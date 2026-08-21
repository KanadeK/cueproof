# ADR-0001: Use a deterministic local compiler

## Status

Accepted

## Date

2026-08-21

## Context

Stage-management documents already describe presets, shift tasks, timings, assignments, and run
sheets. The missing capability is a reproducible check that those documents agree about item state,
crew travel, dependencies, and deadlines. The first release must remain usable without accounts,
venue connectivity, or a hosted service.

## Decision

Build one local Python CLI. Validate YAML once into typed dataclasses, compile it with a stable DAG
scheduler and shortest-path travel times, then render every artifact from the same immutable proof.

## Alternatives considered

- **Spreadsheet macros:** close to existing practice, but harder to test, version, and run across
  platforms; rejected.
- **Hosted collaborative application:** useful for editing, but adds accounts, synchronization, and
  operations before proving the core value; rejected for v0.1.
- **Automatic assignment optimizer:** can propose a different show plan, while the immediate need
  is to verify a stage manager's declared plan; deferred.

## Consequences

- The same file produces deterministic diagnostics and artifacts on every supported platform.
- Users retain local, reviewable source data and can use Git for change history.
- The model cannot certify geometry, collisions, or human safety.
- Rich collaboration and optimization would require a future contract decision, not an incidental
  extension of the scheduler.
