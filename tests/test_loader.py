from pathlib import Path

import pytest

from cueproof.loader import load_plan
from cueproof.model import InputError

VALID_PLAN = """\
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
        after: []
"""


def write_plan(tmp_path: Path, content: str = VALID_PLAN) -> Path:
    path = tmp_path / "show.yaml"
    path.write_text(content, encoding="utf-8")
    return path


def test_load_plan_converts_valid_yaml_to_typed_model(tmp_path: Path) -> None:
    plan = load_plan(write_plan(tmp_path))

    assert plan.version == 1
    assert plan.title == "Moonlight Cafe"
    assert plan.locations[1].id == "cafe_table"
    assert plan.routes[0].seconds == 5
    assert plan.handlers[0].starts_at == "props_sl"
    assert plan.items[0].name == "Sealed letter"
    assert plan.transitions[0].tasks[0].after == ()


def test_load_plan_rejects_invalid_yaml_with_a_repairable_boundary_error(tmp_path: Path) -> None:
    with pytest.raises(InputError) as caught:
        load_plan(write_plan(tmp_path, "version: ["))

    assert caught.value.code == "INVALID_YAML"
    assert caught.value.path == "$"
    assert "Fix the YAML syntax" in caught.value.hint


def test_load_plan_uses_safe_yaml_loading(tmp_path: Path) -> None:
    content = VALID_PLAN.replace("version: 1", "version: !!python/tuple [1]")

    with pytest.raises(InputError) as caught:
        load_plan(write_plan(tmp_path, content))

    assert caught.value.code == "INVALID_YAML"


def test_load_plan_rejects_unknown_fields_instead_of_ignoring_typos(tmp_path: Path) -> None:
    content = VALID_PLAN.replace("version: 1", "version: 1\nsurprise: true")

    with pytest.raises(InputError) as caught:
        load_plan(write_plan(tmp_path, content))

    assert caught.value.code == "INVALID_INPUT"
    assert caught.value.path == "$.surprise"
    assert "Remove the unknown field" in caught.value.hint


def test_load_plan_rejects_duplicate_ids(tmp_path: Path) -> None:
    duplicate = "  - id: props_sl\n    name: Duplicate table\n"
    content = VALID_PLAN.replace("routes:\n", duplicate + "routes:\n")

    with pytest.raises(InputError) as caught:
        load_plan(write_plan(tmp_path, content))

    assert caught.value.path == "locations[2].id"
    assert "unique" in caught.value.message


def test_load_plan_rejects_references_to_unknown_locations(tmp_path: Path) -> None:
    content = VALID_PLAN.replace("starts_at: props_sl", "starts_at: nowhere", 1)

    with pytest.raises(InputError) as caught:
        load_plan(write_plan(tmp_path, content))

    assert caught.value.path == "handlers[0].starts_at"
    assert "nowhere" in caught.value.message
    assert "Define the location" in caught.value.hint


def test_load_plan_rejects_after_reference_outside_its_transition(tmp_path: Path) -> None:
    content = VALID_PLAN.replace("after: []", "after: [missing-task]")

    with pytest.raises(InputError) as caught:
        load_plan(write_plan(tmp_path, content))

    assert caught.value.path == "transitions[0].tasks[0].after[0]"
    assert "missing-task" in caught.value.message


def test_load_plan_rejects_ids_that_could_escape_generated_paths(tmp_path: Path) -> None:
    content = VALID_PLAN.replace("id: sam", "id: ../../outside")

    with pytest.raises(InputError) as caught:
        load_plan(write_plan(tmp_path, content))

    assert caught.value.path == "handlers[0].id"
    assert "letters, numbers, underscores, or hyphens" in caught.value.hint


@pytest.mark.parametrize("duration", (".nan", ".inf", "-.inf"))
def test_load_plan_rejects_non_finite_durations(tmp_path: Path, duration: str) -> None:
    content = VALID_PLAN.replace("seconds: 5", f"seconds: {duration}")

    with pytest.raises(InputError) as caught:
        load_plan(write_plan(tmp_path, content))

    assert caught.value.path == "routes[0].seconds"
    assert "finite" in caught.value.message


def test_load_plan_rejects_a_duration_too_large_for_the_scheduler(tmp_path: Path) -> None:
    content = VALID_PLAN.replace("seconds: 5", f"seconds: 1{'0' * 400}")

    with pytest.raises(InputError) as caught:
        load_plan(write_plan(tmp_path, content))

    assert caught.value.path == "routes[0].seconds"
    assert "finite" in caught.value.message


def test_load_plan_rejects_non_utf8_input_with_a_repair_hint(tmp_path: Path) -> None:
    path = tmp_path / "show.yaml"
    path.write_bytes(b"version: \xff")

    with pytest.raises(InputError) as caught:
        load_plan(path)

    assert caught.value.code == "INVALID_ENCODING"
    assert "UTF-8" in caught.value.hint
