# Troubleshooting and repair flow

## Setup or command not found

Run `uv sync --all-groups`, then prefix commands with `uv run`. If `uv` is unavailable, create a
Python 3.11+ virtual environment and install the project with `python -m pip install -e .`.

## Invalid YAML or input (`exit 1`)

Read the reported field path, fix the first boundary error, and rerun `cueproof check`. Common fixes
are using spaces instead of tabs, making IDs unique, and defining a referenced location, item,
handler, or task.

## `ITEM_SOURCE_MISMATCH` (`exit 2`)

The item is not where the task says it is. Change the task's `from`, add the missing earlier move,
or correct that earlier move's destination.

## `NO_ROUTE` (`exit 2`)

The assigned handler cannot reach the task source through declared venue routes. Add the real
route to `routes`, move the handler in an earlier task, or assign the task to someone who is there.

## `DEPENDENCY_CYCLE` (`exit 2`)

Tasks wait on one another. Remove or reverse an `after` edge until the transition graph is acyclic.

## `TRANSITION_OVERRUN` (`exit 2`)

The task finishes after the transition window. Shorten the real work path, move preparatory work to
an earlier transition, change dependencies, reassign work to a parallel handler, or increase the
window only if rehearsal confirms that time exists.

## CI fails but local checks pass

Open the failing GitHub Actions step and run that exact command locally with Python 3.12. Do not
disable the check. For packaging failures, remove local `build/` and `dist/`, rerun `uv build`, then
install the newly built wheel into a fresh environment and run `cueproof demo`.
