# Changelog

All notable changes to this project are documented here.

## [0.1.0] - 2026-08-21

### Added

- Strict, safe YAML schema for venue routes, crew, props, transitions, and move tasks.
- Deterministic route-aware scheduling with item continuity, dependencies, and deadlines.
- `check`, `compile`, and packaged `demo` commands with stable exit codes and repair hints.
- Proof JSON, master CSV, preset, crew run sheets, and accessible SVG timeline output.
- Feasible and intentionally failing example plans covering all four conflict types.
- Windows/Linux CI, coverage gate, type/lint checks, package smoke test, and tag release workflow.

### Security

- Restrict identifiers used in generated paths, reject non-finite durations and non-UTF-8 input,
  parse YAML with `safe_load`, escape SVG text, and neutralize spreadsheet formulas in CSV text.

[0.1.0]: https://github.com/KanadeK/cueproof/releases/tag/v0.1.0
