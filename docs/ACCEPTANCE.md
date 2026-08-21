# Acceptance

These commands are the release gate. Run them from the repository root on Python 3.12.

```powershell
uv sync --all-groups
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest
uv run cueproof check examples/feasible-show.yaml
$acceptanceOut = Join-Path build "acceptance-$PID"
uv run cueproof compile examples/feasible-show.yaml --out $acceptanceOut
uv build
uv run --isolated --no-project --with .\dist\cueproof-0.1.0-py3-none-any.whl cueproof demo --out (Join-Path build "wheel-demo-$PID")
```

The final command installs only the wheel into an isolated uv environment and runs its bundled
demo. The release workflow performs the same package smoke check before publishing assets.

Expected failure checks:

```powershell
uv run cueproof check examples/fails-item-source.yaml
uv run cueproof check examples/fails-no-route.yaml
uv run cueproof check examples/fails-cycle.yaml
uv run cueproof check examples/fails-deadline.yaml
```

Each command must exit `2`, print its documented diagnostic code, and include a repair hint.

In PowerShell, inspect `$LASTEXITCODE` immediately after each command. A value other than `2` fails
the gate. Setup, parsing, and filesystem failures must exit `1`; feasible commands must exit `0`.
