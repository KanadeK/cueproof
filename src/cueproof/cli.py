from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from importlib.resources import as_file, files
from pathlib import Path
from typing import Never

from cueproof import __version__
from cueproof.loader import load_plan
from cueproof.model import CueProofError, InputError, PlanConflict, Proof, ShowPlan
from cueproof.render import write_artifacts
from cueproof.scheduler import compile_show


class _ArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> Never:
        self.exit(1, f"{self.prog}: error: {message}\n")


def _parser() -> argparse.ArgumentParser:
    parser = _ArgumentParser(
        prog="cueproof",
        description="Prove a backstage movement plan and compile crew run sheets.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    check = commands.add_parser("check", help="Prove a plan without writing files.")
    check.add_argument("input", type=Path, help="Path to a CueProof YAML plan.")

    compile_parser = commands.add_parser("compile", help="Prove and compile operational sheets.")
    compile_parser.add_argument("input", type=Path, help="Path to a CueProof YAML plan.")
    compile_parser.add_argument("--out", type=Path, required=True, help="New output directory.")

    demo = commands.add_parser("demo", help="Compile the packaged Moonlight Cafe example.")
    demo.add_argument("--out", type=Path, required=True, help="New output directory.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "demo":
            resource = files("cueproof").joinpath("data/demo-show.yaml")
            with as_file(resource) as demo_path:
                plan = load_plan(demo_path)
            proof = compile_show(plan)
            return _write(plan, proof, args.out, demo=True)

        plan = load_plan(args.input)
        proof = compile_show(plan)
        if args.command == "check":
            print(
                f"PASS  {proof.title}: {proof.task_count} tasks across "
                f"{len(proof.transitions)} transitions are feasible."
            )
            return 0
        return _write(plan, proof, args.out)
    except (InputError, PlanConflict) as error:
        _print_error(error)
        return 1 if isinstance(error, InputError) else 2
    except OSError as error:
        path = error.filename or "filesystem"
        _print_error(
            InputError(
                "IO_ERROR",
                str(path),
                str(error),
                "Check that the path exists and is readable or writable, then retry.",
            )
        )
        return 1


def _write(plan: ShowPlan, proof: Proof, output: Path, *, demo: bool = False) -> int:
    written = write_artifacts(plan, proof, output)
    prefix = f"DEMO  {proof.title}. " if demo else ""
    print(f"{prefix}Wrote {len(written)} artifacts to {output}.")
    return 0


def _print_error(error: CueProofError) -> None:
    print(f"ERROR [{error.code}] {error.path}: {error.message}", file=sys.stderr)
    print(f"Repair: {error.hint}", file=sys.stderr)
