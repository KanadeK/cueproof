# CueProof

## Problem statement

How might a stage manager prove that a planned scene shift is physically executable before a crew
tries it under blackout and time pressure?

## Recommended direction

CueProof compiles an ordered show plan into a scheduled movement proof. Each task names one item,
one handler, a source, a destination, a handling duration, and optional dependencies. The compiler
carries item and handler locations forward, includes both approach and carrying time from a venue
route graph, and checks every transition deadline. A feasible plan becomes a master run sheet,
per-handler sheets,
a preset list, proof JSON, and an SVG timeline. An infeasible plan exits non-zero at the first real
contradiction and explains the smallest input change that can resolve it.

The target user is a stage manager, assistant stage manager, props lead, or deck chief currently
maintaining related spreadsheets by hand. Success means they can model one representative show,
catch an impossible move before rehearsal, and hand each crew member a generated sequence without
retyping the master sheet.

## Key assumptions to validate

- [x] Existing open-source theatre products emphasize inventory, scripts, cueing, and clocks rather
  than timed physical-state proof. See `RESEARCH.md`.
- [ ] A compact YAML model is understandable enough for a technically comfortable production team.
  Validate with the complete example and schema guide.
- [ ] Sequential tasks per handler plus explicit `after` dependencies capture a useful first class
  of shifts. Validate with feasible and intentionally impossible fixtures.

## MVP scope

- YAML input with locations, walking routes, handlers, items, transitions, and movement tasks.
- Shortest approach and item-movement time on an undirected venue graph.
- Stable task scheduling with explicit dependencies and implicit per-handler/per-item order.
- Proof of item-source continuity and transition deadlines.
- JSON, CSV, Markdown, and SVG outputs generated only for feasible plans.
- `check`, `compile`, and packaged `demo` commands.

## Not doing (and why)

- Inventory CRUD, accounts, or cloud collaboration — mature tools already cover them.
- Script parsing or OCR — unreliable inference would weaken the proof.
- Automatic task assignment or route optimization — v0.1 proves a human-authored plan.
- Multi-person lifts, collision geometry, rigging, automation, or safety certification — these need
  richer physical models and professional judgment.
- Live show control — CueProof prepares paperwork; it does not fire cues.
