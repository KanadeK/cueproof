import tomllib
from importlib.resources import files
from pathlib import Path

import pytest

from cueproof import __version__
from cueproof.cli import main

EXAMPLES = Path(__file__).parents[1] / "examples"


def test_package_version_matches_project_metadata() -> None:
    pyproject = tomllib.loads((EXAMPLES.parent / "pyproject.toml").read_text(encoding="utf-8"))

    assert __version__ == pyproject["project"]["version"]


def test_usage_errors_exit_one(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as caught:
        main([])

    assert caught.value.code == 1
    assert "the following arguments are required: command" in capsys.readouterr().err


def test_check_reports_a_feasible_plan_without_writing_files(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main(["check", str(EXAMPLES / "feasible-show.yaml")])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert captured.err == ""
    assert "PASS  Moonlight Cafe: 10 tasks across 3 transitions are feasible." in captured.out


@pytest.mark.parametrize(
    ("filename", "code"),
    (
        ("fails-item-source.yaml", "ITEM_SOURCE_MISMATCH"),
        ("fails-no-route.yaml", "NO_ROUTE"),
        ("fails-cycle.yaml", "DEPENDENCY_CYCLE"),
        ("fails-deadline.yaml", "TRANSITION_OVERRUN"),
    ),
)
def test_check_returns_two_with_a_repair_hint_for_conflicts(
    filename: str, code: str, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = main(["check", str(EXAMPLES / filename)])

    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.out == ""
    assert f"ERROR [{code}]" in captured.err
    assert "Repair:" in captured.err


def test_compile_writes_artifacts_only_after_a_complete_proof(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    output = tmp_path / "show"

    exit_code = main(["compile", str(EXAMPLES / "feasible-show.yaml"), "--out", str(output)])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert captured.err == ""
    assert "Wrote 6 artifacts" in captured.out
    assert (output / "proof.json").is_file()


def test_compile_failure_leaves_no_output_directory(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    output = tmp_path / "show"

    exit_code = main(["compile", str(EXAMPLES / "fails-deadline.yaml"), "--out", str(output)])

    assert exit_code == 2
    assert not output.exists()
    assert "TRANSITION_OVERRUN" in capsys.readouterr().err


def test_missing_input_returns_one_as_an_io_boundary_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = main(["check", str(tmp_path / "missing.yaml")])

    assert exit_code == 1
    assert "ERROR [IO_ERROR]" in capsys.readouterr().err


def test_demo_uses_the_same_example_shipped_in_the_repository(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    packaged = files("cueproof").joinpath("data/demo-show.yaml").read_text(encoding="utf-8")
    repository = (EXAMPLES / "feasible-show.yaml").read_text(encoding="utf-8")
    assert packaged == repository

    output = tmp_path / "demo"
    exit_code = main(["demo", "--out", str(output)])

    assert exit_code == 0
    assert (output / "timeline.svg").is_file()
    assert "Moonlight Cafe" in capsys.readouterr().out
