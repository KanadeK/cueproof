# Acceptance

These commands are the release gate. Run them from the repository root on Python 3.12.

```powershell
uv sync --all-groups
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest
uv run cueproof check examples/feasible-show.yaml
uv run cueproof compile examples/feasible-show.yaml --out build/acceptance
uv build
```

Then install the wheel into a clean temporary environment and run `cueproof demo`. The release
workflow performs the same package smoke check before publishing assets.

Expected failure checks:

```powershell
uv run cueproof check examples/fails-item-source.yaml
uv run cueproof check examples/fails-no-route.yaml
uv run cueproof check examples/fails-cycle.yaml
uv run cueproof check examples/fails-deadline.yaml
```

Each command must exit `2`, print its documented diagnostic code, and include a repair hint.
