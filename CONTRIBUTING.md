# Contributing

CueProof welcomes focused bug fixes, documentation corrections, and examples grounded in real
backstage workflows. Open an issue before widening the physical model or public schema.

## Development

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```console
git clone https://github.com/KanadeK/cueproof.git
cd cueproof
uv sync --locked --all-groups
uv run pytest
```

Before proposing a change, run:

```console
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest
uv build
```

Add a failing behavior test before changing scheduler or boundary behavior. Validate external YAML
only in the loader; internal modules should trust typed data. Do not catch broad exceptions or add
silent fallbacks. Keep commits scoped and use an imperative subject.

For schema changes, update `docs/SCHEMA.md`, the complete example, failure fixtures, and the decision
record if the architecture changes.
