# Architecture

CueProof is one deterministic local compiler:

```text
UTF-8 YAML
    │ safe parse + strict boundary validation
    ▼
typed ShowPlan
    │ route graph + stable dependency schedule + carried state
    ▼
immutable Proof
    │ one-way rendering
    ├── proof.json
    ├── master-run-sheet.csv
    ├── preset.md
    ├── run-sheets/*.md
    └── timeline.svg
```

## Module boundaries

| Module | Owns | Does not own |
| --- | --- | --- |
| `loader.py` | Safe YAML parsing, exact schema, references, boundary diagnostics | Scheduling decisions |
| `model.py` | Typed internal contract and expected failure types | I/O |
| `scheduler.py` | Graph travel, ordering, state continuity, deadline proof | YAML or presentation |
| `render.py` | Artifacts derived from a completed proof | Feasibility logic |
| `cli.py` | Commands, stable exit codes, expected boundary errors | Broad exception recovery |

After `load_plan`, internal code trusts the typed model. Programming errors are deliberately not
caught and rewritten as user mistakes.

## Scheduling model

Routes form an undirected weighted graph. Dijkstra's algorithm supplies crew approach and item
movement times. Each transition is topologically ordered by explicit `after` edges plus implicit
source-order edges for a shared crew member or item. Ready tasks retain YAML source order, making
the same input produce byte-stable output.

For each task:

```text
start  = max(explicit dependency finishes, crew available, item available)
finish = start + crew approach + item movement + endpoint work
```

Item and crew destinations become the starting state for later tasks. The compiler reports the
first contradiction because that is the smallest actionable repair surface.

## Trust boundaries

The YAML file and output path are external input. The loader uses PyYAML `safe_load`, rejects
unknown fields, unsafe identifiers, invalid references, non-finite numbers, and non-UTF-8 text.
Generated SVG text is escaped and spreadsheet-formula prefixes are neutralized in CSV text. The
tool performs no network requests, executes no authored content, stores no credentials, and emits
no telemetry.

`compile` proves the complete plan before creating the output directory. It refuses an existing
directory to prevent stale/current mixtures. A filesystem error during rendering may leave a
partial new directory; remove that generated directory and rerun after fixing the I/O problem.

## Deliberate tradeoffs

- Human-authored assignments, rather than an optimizer: transparent proof beats surprising plans.
- One YAML schema, rather than a plugin system: v0.1 stays reviewable and reproducible.
- No service or database: show files remain portable, diffable, and local.
- Shortest-time routes, not geometry: enough to expose timing contradictions without implying a
  collision or safety model.

See [ADR-0001](decisions/0001-deterministic-local-compiler.md) for the decision record.
