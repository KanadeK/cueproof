# Spec: CueProof v0.1.0

## Objective

Build a Python CLI that turns a human-authored backstage movement plan into a deterministic proof
and executable run sheets. It must detect impossible item sources, unreachable locations,
dependency cycles, and transition overruns before writing operational artifacts.

## Technology

- Python 3.11+; development and release verification use Python 3.12.
- `argparse` for the CLI and standard-library graph/scheduling/rendering code.
- PyYAML 6.x with `yaml.safe_load` at the untrusted input boundary. PyYAML's official documentation
  warns that `yaml.load` can construct arbitrary Python objects and recommends `safe_load` for
  simple data: <https://pyyaml.org/wiki/PyYAMLDocumentation>.
- Hatchling for wheel/sdist builds; uv for repeatable local commands.

## Commands

```console
uv sync --all-groups
uv run cueproof check examples/feasible-show.yaml
uv run cueproof compile examples/feasible-show.yaml --out build/demo
uv run cueproof demo --out build/packaged-demo
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv build
```

## Input contract

The root YAML mapping has `version: 1`, `show`, `locations`, `routes`, `handlers`, `items`, and
`transitions`.

```yaml
version: 1
show:
  title: Moonlight Cafe
locations:
  - id: props_sl
    name: Stage-left prop table
routes:
  - from: props_sl
    to: cafe_table
    seconds: 5
handlers:
  - id: sam
    name: Sam
    starts_at: props_sl
items:
  - id: letter
    name: Sealed letter
    starts_at: props_sl
transitions:
  - id: preset
    name: House preset
    window_seconds: 60
    tasks:
      - id: set-letter
        action: PRESET
        item: letter
        handler: sam
        from: props_sl
        to: cafe_table
        work_seconds: 4
        after: []
```

IDs begin with an ASCII letter, contain only ASCII letters, numbers, underscores, or hyphens, and
are unique in their collection. Locations referenced by routes, starts, and tasks must exist. Route
and duration values are finite non-negative numbers; transition windows are positive. Routes are
undirected. `after` references tasks in the same transition.

## Scheduling contract

1. Item and handler locations carry forward from the previous transition.
2. Tasks explicitly depend on `after`; tasks sharing a handler or item also depend on the previous
   such task in source order.
3. A stable topological order schedules ready tasks in source order.
4. Handler approach uses the shortest route from their current location to the task source. Item
   movement uses the shortest route from source to destination.
5. Task start is the maximum of dependency completion, handler availability, and item availability.
   Finish is start plus approach time, movement time, and `work_seconds`; the latter represents
   handling at the endpoints rather than travel.
6. The declared task source must equal the item's current location. A missing route, mismatch,
   cycle, or finish after `window_seconds` makes the plan infeasible.

The compiler proves this declared plan. It does not choose handlers or reorder source-order tasks
that share a handler or item.

## Output and errors

`check` writes no files. `compile` first checks the full plan and writes an output directory only
when feasible. Outputs are:

- `proof.json`: versioned machine-readable schedule and final locations.
- `master-run-sheet.csv`: every scheduled task in performance order.
- `preset.md`: initial locations for items and handlers.
- `run-sheets/<handler-id>.md`: one ordered sheet per handler.
- `timeline.svg`: standalone visual timeline with accessible text labels.

Exit codes are stable: `0` feasible/success, `1` invalid input or I/O, `2` valid but infeasible.
Boundary errors and feasibility conflicts use a stable uppercase diagnostic code and a concrete
repair hint. Internal programming errors are not caught or rewritten.

## Project structure

```text
src/cueproof/       package and bundled demo
tests/              unit and CLI integration tests
examples/           feasible and failing plans
docs/               decisions, research, acceptance, repair guide
tasks/              implementation plan and checklist
.github/workflows/  CI and release automation
```

## Code style

Typed dataclasses represent validated internal data. Boundary conversion is explicit; internal
functions trust those types.

```python
def compile_show(show: Show) -> Proof:
    """Return a proof or raise the first concrete feasibility conflict."""
```

Ruff owns formatting/imports. Names describe the stage-management concept rather than generic
framework patterns.

## Testing strategy

- Unit tests: input conversion, shortest paths, ordering, state continuity, deadlines.
- Integration tests: CLI exit codes and complete artifact generation from real YAML fixtures.
- Package smoke: install the built wheel in a clean environment and run the bundled demo.
- Coverage gate: at least 90% statement coverage, with no skipped tests.

## Boundaries

- Always: safe-load input, constrain generated-path IDs, fail on invalid references, test new
  behavior, keep output deterministic.
- Ask first: widening the physical model, adding a service/database/UI, publishing outside GitHub.
- Never: infer moves from scripts, claim safety certification, swallow internal errors, add telemetry.

## Success criteria

1. The feasible example exits 0 and creates all five artifact classes.
2. Failing examples independently demonstrate source mismatch, unreachable route, dependency cycle,
   and deadline overrun with exit 2 and repair guidance.
3. Tests, lint, formatting, typing, build, and clean-wheel smoke pass locally and in GitHub Actions.
4. A public GitHub repository, immutable `v0.1.0` tag, and GitHub Release with wheel and sdist exist.
5. README contains copy-paste acceptance commands and troubleshooting links.
6. Author/committer and contributor metadata show only the intended user identity; then a Gmail
   completion notice is sent to the connected account owner.
