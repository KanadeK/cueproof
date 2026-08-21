from __future__ import annotations

import math
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import cast

import yaml

from cueproof.model import Handler, InputError, Item, Location, Route, ShowPlan, Task, Transition


def _invalid(path: str, message: str, hint: str) -> InputError:
    return InputError("INVALID_INPUT", path, message, hint)


def _mapping(value: object, path: str) -> Mapping[str, object]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise _invalid(path, "Expected a mapping.", "Use YAML key: value pairs at this path.")
    return cast(dict[str, object], value)


def _sequence(value: object, path: str) -> Sequence[object]:
    if not isinstance(value, list):
        raise _invalid(path, "Expected a list.", "Use a YAML list beginning each entry with '-'.")
    return cast(list[object], value)


def _string(value: object, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise _invalid(path, "Expected a non-empty string.", "Provide a non-empty text value.")
    return value


def _identifier(value: object, path: str) -> str:
    identifier = _string(value, path)
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", identifier) is None:
        raise _invalid(
            path,
            "Expected a path-safe identifier beginning with an ASCII letter.",
            "Use only ASCII letters, numbers, underscores, or hyphens after the first letter.",
        )
    return identifier


def _number(value: object, path: str, *, positive: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise _invalid(path, "Expected a number.", "Provide a numeric duration in seconds.")
    try:
        number = float(value)
    except OverflowError as error:
        raise _invalid(
            path, "Expected a finite number.", "Replace the duration with finite seconds."
        ) from error
    if not math.isfinite(number):
        raise _invalid(path, "Expected a finite number.", "Replace NaN or infinity with seconds.")
    if positive and number <= 0:
        raise _invalid(path, "Expected a positive number.", "Use a duration greater than zero.")
    if not positive and number < 0:
        raise _invalid(path, "Expected a non-negative number.", "Use zero or a positive duration.")
    return number


def _expect_keys(
    value: Mapping[str, object],
    path: str,
    required: tuple[str, ...],
    optional: tuple[str, ...] = (),
) -> None:
    for key in required:
        if key not in value:
            raise _invalid(
                f"{path}.{key}",
                f"Missing required field '{key}'.",
                f"Add '{key}' at {path}.",
            )
    allowed = set(required) | set(optional)
    for key in value:
        if key not in allowed:
            raise _invalid(
                f"{path}.{key}",
                f"Unknown field '{key}'.",
                "Remove the unknown field or correct its spelling.",
            )


def _unique_id(identifier: str, seen: set[str], path: str) -> None:
    if identifier in seen:
        raise _invalid(path, f"ID '{identifier}' must be unique.", "Rename this duplicate ID.")
    seen.add(identifier)


def load_plan(path: Path) -> ShowPlan:
    try:
        source = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        raise InputError(
            "INVALID_ENCODING",
            str(path),
            "The plan is not valid UTF-8 text.",
            "Save the YAML file as UTF-8, then run cueproof check again.",
        ) from error

    try:
        raw = yaml.safe_load(source)
    except yaml.YAMLError as error:
        raise InputError(
            "INVALID_YAML",
            "$",
            str(error),
            "Fix the YAML syntax, then run cueproof check again.",
        ) from error

    root = _mapping(raw, "$")
    _expect_keys(
        root,
        "$",
        ("version", "show", "locations", "routes", "handlers", "items", "transitions"),
    )
    version = root["version"]
    if isinstance(version, bool) or not isinstance(version, int) or version != 1:
        raise _invalid("$.version", "Only schema version 1 is supported.", "Set 'version: 1'.")

    show = _mapping(root["show"], "$.show")
    _expect_keys(show, "$.show", ("title",))
    title = _string(show["title"], "$.show.title")

    locations: list[Location] = []
    location_ids: set[str] = set()
    for index, raw_location in enumerate(_sequence(root["locations"], "locations")):
        path_prefix = f"locations[{index}]"
        value = _mapping(raw_location, path_prefix)
        _expect_keys(value, path_prefix, ("id", "name"))
        identifier = _identifier(value["id"], f"{path_prefix}.id")
        _unique_id(identifier, location_ids, f"{path_prefix}.id")
        locations.append(Location(identifier, _string(value["name"], f"{path_prefix}.name")))

    routes: list[Route] = []
    for index, raw_route in enumerate(_sequence(root["routes"], "routes")):
        path_prefix = f"routes[{index}]"
        value = _mapping(raw_route, path_prefix)
        _expect_keys(value, path_prefix, ("from", "to", "seconds"))
        routes.append(
            Route(
                _identifier(value["from"], f"{path_prefix}.from"),
                _identifier(value["to"], f"{path_prefix}.to"),
                _number(value["seconds"], f"{path_prefix}.seconds"),
            )
        )

    handlers: list[Handler] = []
    handler_ids: set[str] = set()
    for index, raw_handler in enumerate(_sequence(root["handlers"], "handlers")):
        path_prefix = f"handlers[{index}]"
        value = _mapping(raw_handler, path_prefix)
        _expect_keys(value, path_prefix, ("id", "name", "starts_at"))
        identifier = _identifier(value["id"], f"{path_prefix}.id")
        _unique_id(identifier, handler_ids, f"{path_prefix}.id")
        handlers.append(
            Handler(
                identifier,
                _string(value["name"], f"{path_prefix}.name"),
                _identifier(value["starts_at"], f"{path_prefix}.starts_at"),
            )
        )

    items: list[Item] = []
    item_ids: set[str] = set()
    for index, raw_item in enumerate(_sequence(root["items"], "items")):
        path_prefix = f"items[{index}]"
        value = _mapping(raw_item, path_prefix)
        _expect_keys(value, path_prefix, ("id", "name", "starts_at"))
        identifier = _identifier(value["id"], f"{path_prefix}.id")
        _unique_id(identifier, item_ids, f"{path_prefix}.id")
        items.append(
            Item(
                identifier,
                _string(value["name"], f"{path_prefix}.name"),
                _identifier(value["starts_at"], f"{path_prefix}.starts_at"),
            )
        )

    transitions: list[Transition] = []
    transition_ids: set[str] = set()
    for transition_index, raw_transition in enumerate(
        _sequence(root["transitions"], "transitions")
    ):
        transition_path = f"transitions[{transition_index}]"
        value = _mapping(raw_transition, transition_path)
        _expect_keys(value, transition_path, ("id", "name", "window_seconds", "tasks"))
        identifier = _identifier(value["id"], f"{transition_path}.id")
        _unique_id(identifier, transition_ids, f"{transition_path}.id")

        tasks: list[Task] = []
        task_ids: set[str] = set()
        for task_index, raw_task in enumerate(
            _sequence(value["tasks"], f"{transition_path}.tasks")
        ):
            task_path = f"{transition_path}.tasks[{task_index}]"
            task = _mapping(raw_task, task_path)
            _expect_keys(
                task,
                task_path,
                ("id", "action", "item", "handler", "from", "to", "work_seconds"),
                ("after",),
            )
            task_id = _identifier(task["id"], f"{task_path}.id")
            _unique_id(task_id, task_ids, f"{task_path}.id")
            after = tuple(
                _identifier(dependency, f"{task_path}.after[{dependency_index}]")
                for dependency_index, dependency in enumerate(
                    _sequence(task.get("after", []), f"{task_path}.after")
                )
            )
            tasks.append(
                Task(
                    task_id,
                    _string(task["action"], f"{task_path}.action"),
                    _identifier(task["item"], f"{task_path}.item"),
                    _identifier(task["handler"], f"{task_path}.handler"),
                    _identifier(task["from"], f"{task_path}.from"),
                    _identifier(task["to"], f"{task_path}.to"),
                    _number(task["work_seconds"], f"{task_path}.work_seconds"),
                    after,
                )
            )
        transitions.append(
            Transition(
                identifier,
                _string(value["name"], f"{transition_path}.name"),
                _number(
                    value["window_seconds"],
                    f"{transition_path}.window_seconds",
                    positive=True,
                ),
                tuple(tasks),
            )
        )

    _validate_references(routes, handlers, items, transitions, location_ids, handler_ids, item_ids)
    return ShowPlan(
        version,
        title,
        tuple(locations),
        tuple(routes),
        tuple(handlers),
        tuple(items),
        tuple(transitions),
    )


def _validate_references(
    routes: Sequence[Route],
    handlers: Sequence[Handler],
    items: Sequence[Item],
    transitions: Sequence[Transition],
    location_ids: set[str],
    handler_ids: set[str],
    item_ids: set[str],
) -> None:
    def require(identifier: str, known: set[str], path: str, kind: str) -> None:
        if identifier not in known:
            raise _invalid(
                path,
                f"Unknown {kind} ID '{identifier}'.",
                f"Define the {kind} or correct this reference.",
            )

    for index, route in enumerate(routes):
        require(route.source, location_ids, f"routes[{index}].from", "location")
        require(route.destination, location_ids, f"routes[{index}].to", "location")
    for index, handler in enumerate(handlers):
        require(handler.starts_at, location_ids, f"handlers[{index}].starts_at", "location")
    for index, item in enumerate(items):
        require(item.starts_at, location_ids, f"items[{index}].starts_at", "location")
    for transition_index, transition in enumerate(transitions):
        task_ids = {task.id for task in transition.tasks}
        for task_index, task in enumerate(transition.tasks):
            path_prefix = f"transitions[{transition_index}].tasks[{task_index}]"
            require(task.item, item_ids, f"{path_prefix}.item", "item")
            require(task.handler, handler_ids, f"{path_prefix}.handler", "handler")
            require(task.source, location_ids, f"{path_prefix}.from", "location")
            require(task.destination, location_ids, f"{path_prefix}.to", "location")
            for dependency_index, dependency in enumerate(task.after):
                require(
                    dependency,
                    task_ids,
                    f"{path_prefix}.after[{dependency_index}]",
                    "task",
                )
