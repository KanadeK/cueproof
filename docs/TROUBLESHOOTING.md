# Troubleshooting and repair flow

## Setup or command not found

Run `uv sync --all-groups`, then prefix commands with `uv run`. If `uv` is unavailable, create a
Python 3.11+ virtual environment and install the project with `python -m pip install -e .`.

## Invalid YAML or input (`exit 1`)

Read the reported field path, fix the first boundary error, and rerun `cueproof check`. Common fixes
are using spaces instead of tabs, making IDs unique, and defining a referenced location, item,
handler, or task. Save the file as UTF-8. IDs must begin with an ASCII letter and then use only
letters, numbers, `_`, or `-`.

## Output already exists or writing fails (`exit 1`)

CueProof never mixes output into an existing directory. Choose a new `--out` path. If an I/O error
left a partial newly generated directory, inspect it, remove only that generated directory, fix the
reported permission or disk problem, and compile again to a new path.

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

Open the failing GitHub Actions step and run that exact command locally with its reported Python
version. Do not disable the check. For packaging failures, build again, install the new wheel in an
isolated environment as shown in `ACCEPTANCE.md`, and run `cueproof demo` to a new output path.
