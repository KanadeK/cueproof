# CueProof

[![CI](https://github.com/KanadeK/cueproof/actions/workflows/ci.yml/badge.svg)](https://github.com/KanadeK/cueproof/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/KanadeK/cueproof)](https://github.com/KanadeK/cueproof/releases/latest)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB)](https://www.python.org/)
[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

**Catch impossible backstage moves before tech rehearsal does.**

CueProof is a local-first CLI compiler for theatre props and scene shifts. Give it a YAML plan of
locations, routes, crew, items, and timed transitions. It carries physical state through the show,
accounts for crew approach and item travel, respects dependencies, and either emits usable run
sheets or stops at the first concrete contradiction.

![CueProof timeline for the bundled Moonlight Cafe demo](docs/demo/timeline.svg)

## What it proves

- Every item starts each task where the task says it is.
- The assigned crew member and item can traverse declared venue routes.
- Explicit dependencies and shared crew/item work are ordered consistently.
- Every task finishes inside its transition window.

CueProof does not invent assignments or infer moves from a script. It proves the plan you wrote.

## Quick start

Install the released wheel as an isolated command with [uv](https://docs.astral.sh/uv/):

```console
uv tool install https://github.com/KanadeK/cueproof/releases/download/v0.1.0/cueproof-0.1.0-py3-none-any.whl
cueproof demo --out cueproof-demo
```

Or run from source:

```console
git clone https://github.com/KanadeK/cueproof.git
cd cueproof
uv sync --locked --all-groups
uv run cueproof check examples/feasible-show.yaml
uv run cueproof compile examples/feasible-show.yaml --out build/my-show
```

A successful check is explicit:

```text
PASS  Moonlight Cafe: 10 tasks across 3 transitions are feasible.
```

An impossible plan exits `2` with a stable code and repair direction:

```text
ERROR [TRANSITION_OVERRUN] transitions[0].tasks[0]: Task 'move-prop' finishes at 6.0s, overrunning 'shift' by 1.0s.
Repair: Reassign work to a parallel handler, shorten the route or handling time, move preparation earlier, or use a rehearsed longer window.
```

## Input in one minute

```yaml
version: 1
show:
  title: Moonlight Cafe
locations:
  - id: props_sl
    name: Stage-left prop table
  - id: cafe_table
    name: Cafe table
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
```

See the [complete example](examples/feasible-show.yaml) and [schema reference](docs/SCHEMA.md).

## Generated operational package

`compile` and `demo` create a new output directory containing:

| Artifact | Use |
| --- | --- |
| `proof.json` | Versioned machine-readable proof and final locations |
| `master-run-sheet.csv` | Every task in scheduled order |
| `preset.md` | Initial item and crew locations |
| `run-sheets/<crew>.md` | One ordered sheet per crew member |
| `timeline.svg` | Accessible standalone timing overview |

Outputs are written only after the complete plan is feasible. CueProof refuses an existing output
directory so stale and current artifacts cannot be mixed.

## Exit codes

| Code | Meaning |
| ---: | --- |
| `0` | Feasible plan or successful compilation |
| `1` | Invalid YAML/input or filesystem failure |
| `2` | Valid plan that is physically infeasible under the declared model |

The four feasibility diagnostics are `ITEM_SOURCE_MISMATCH`, `NO_ROUTE`, `DEPENDENCY_CYCLE`, and
`TRANSITION_OVERRUN`. Follow the [repair flow](docs/TROUBLESHOOTING.md) or run the
[copy-paste acceptance commands](docs/ACCEPTANCE.md).

## Scope and evidence

CueProof prepares paperwork; it does not fire live cues and is not a safety certification. Complex
rigging, collisions, multi-person lifts, automation, and human factors still require qualified
production judgment.

The [research record](docs/RESEARCH.md) explains the workflow gap and closest open-source projects.
The [architecture](docs/ARCHITECTURE.md) documents the deterministic compiler and its tradeoffs.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Security reports belong in a private
[GitHub security advisory](https://github.com/KanadeK/cueproof/security/advisories/new).

## License

[MITNC-1.0](LICENSE)
