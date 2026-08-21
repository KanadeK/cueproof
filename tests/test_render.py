import csv
import json
from dataclasses import replace
from pathlib import Path

import pytest

from cueproof.loader import load_plan
from cueproof.model import InputError
from cueproof.render import write_artifacts
from cueproof.scheduler import compile_show

EXAMPLE = Path(__file__).parents[1] / "examples" / "feasible-show.yaml"


def test_write_artifacts_generates_one_consistent_operational_package(tmp_path: Path) -> None:
    plan = load_plan(EXAMPLE)
    proof = compile_show(plan)
    output = tmp_path / "compiled"

    written = write_artifacts(plan, proof, output)

    assert {path.relative_to(output).as_posix() for path in written} == {
        "master-run-sheet.csv",
        "preset.md",
        "proof.json",
        "run-sheets/alex.md",
        "run-sheets/jules.md",
        "timeline.svg",
    }
    report = json.loads((output / "proof.json").read_text(encoding="utf-8"))
    assert report["schema_version"] == 1
    assert report["show"] == "Moonlight Cafe"
    assert report["feasible"] is True
    assert report["task_count"] == 10
    assert report["final_locations"]["items"]["coat"] == "dressing"

    with (output / "master-run-sheet.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 10
    assert rows[0]["task"] == "set-letter"
    assert rows[-1]["task"] == "restore-coat"
    assert "Alex Rivera" in (output / "run-sheets" / "alex.md").read_text(encoding="utf-8")
    assert "Initial item preset" in (output / "preset.md").read_text(encoding="utf-8")
    svg = (output / "timeline.svg").read_text(encoding="utf-8")
    assert svg.startswith("<svg")
    assert "Moonlight Cafe movement timeline" in svg
    assert "restore-coat" in svg


def test_write_artifacts_refuses_to_mix_with_an_existing_directory(tmp_path: Path) -> None:
    plan = load_plan(EXAMPLE)
    output = tmp_path / "existing"
    output.mkdir()

    with pytest.raises(InputError) as caught:
        write_artifacts(plan, compile_show(plan), output)

    assert caught.value.code == "OUTPUT_EXISTS"
    assert "Choose a new output path" in caught.value.hint


def test_master_csv_neutralizes_spreadsheet_formulas_from_authored_names(tmp_path: Path) -> None:
    plan = load_plan(EXAMPLE)
    plan = replace(plan, handlers=(replace(plan.handlers[0], name="=2+2"), *plan.handlers[1:]))
    output = tmp_path / "compiled"

    write_artifacts(plan, compile_show(plan), output)

    with (output / "master-run-sheet.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows[0]["handler_name"] == "'=2+2"
