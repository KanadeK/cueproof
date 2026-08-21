# Implementation plan: CueProof v0.1.0

## Architecture decisions

- One Python package and one CLI process; no service, database, or browser application.
- YAML is validated once into typed dataclasses. Scheduling code trusts that internal contract.
- A stable DAG scheduler plus Dijkstra travel times is sufficient for the declared-plan proof.
- Renderers consume the proof only; they do not duplicate scheduling logic.

## Phase 1: contract and core proof

- [ ] Task 1: Add typed input/output models and strict YAML boundary conversion.
- [ ] Task 2: Add route calculation and stable dependency scheduling.
- [ ] Task 3: Add item continuity and transition deadline proof.

### Checkpoint

- [ ] Focused tests prove the four required conflicts and one feasible multi-transition show.

## Phase 2: useful CLI and artifacts

- [ ] Task 4: Add `check` with stable exit/error semantics.
- [ ] Task 5: Add proof JSON, CSV, preset, per-handler Markdown, and SVG renderers.
- [ ] Task 6: Add `compile` and bundled `demo` end-to-end flows.

### Checkpoint

- [ ] The feasible example generates operational artifacts; failing examples write nothing.

## Phase 3: release

- [ ] Task 7: Complete README, schema guide, contribution/security docs, and demo artifacts.
- [ ] Task 8: Add CI and tag release automation with clean-wheel smoke testing.
- [ ] Task 9: Run review, quality gates, package audit, public release, and notification.

## Risks and mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| YAML becomes a miniature programming language | High | Keep one task shape and one dependency field |
| Scheduler implies safety certification | High | State declared-plan scope in CLI and docs |
| Automatic ordering surprises crews | Medium | Preserve source order for shared handlers/items |
| Outputs disagree | Medium | Render every artifact from one proof object |

## Open questions

None for v0.1. Broader physical modeling is explicitly deferred.
