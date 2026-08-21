from __future__ import annotations

import csv
import html
import json
from io import StringIO
from pathlib import Path

from cueproof.model import InputError, Proof, ShowPlan


def write_artifacts(plan: ShowPlan, proof: Proof, output: Path) -> tuple[Path, ...]:
    if output.exists():
        raise InputError(
            "OUTPUT_EXISTS",
            str(output),
            f"Output path '{output}' already exists.",
            "Choose a new output path or remove the old generated directory first.",
        )

    contents: dict[Path, str] = {
        Path("proof.json"): _proof_json(plan, proof),
        Path("master-run-sheet.csv"): _master_csv(plan, proof),
        Path("preset.md"): _preset_markdown(plan),
        Path("timeline.svg"): _timeline_svg(plan, proof),
    }
    handler_names = {handler.id: handler.name for handler in plan.handlers}
    for handler in plan.handlers:
        contents[Path("run-sheets") / f"{handler.id}.md"] = _handler_markdown(
            plan, proof, handler.id, handler_names[handler.id]
        )

    output.mkdir(parents=True)
    written: list[Path] = []
    for relative_path, content in contents.items():
        destination = output / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8", newline="\n")
        written.append(destination)
    return tuple(written)


def _proof_json(plan: ShowPlan, proof: Proof) -> str:
    transition_names = {transition.id: transition.name for transition in plan.transitions}
    handler_names = {handler.id: handler.name for handler in plan.handlers}
    item_names = {item.id: item.name for item in plan.items}
    location_names = {location.id: location.name for location in plan.locations}
    payload = {
        "schema_version": proof.schema_version,
        "show": proof.title,
        "feasible": True,
        "task_count": proof.task_count,
        "transitions": [
            {
                "id": transition.id,
                "name": transition_names[transition.id],
                "window_seconds": transition.window_seconds,
                "finish_seconds": transition.finish_seconds,
                "tasks": [
                    {
                        "id": task.task_id,
                        "action": task.action,
                        "handler": {"id": task.handler_id, "name": handler_names[task.handler_id]},
                        "item": {"id": task.item_id, "name": item_names[task.item_id]},
                        "from": {"id": task.source, "name": location_names[task.source]},
                        "to": {
                            "id": task.destination,
                            "name": location_names[task.destination],
                        },
                        "start_seconds": task.start_seconds,
                        "approach_seconds": task.approach_seconds,
                        "move_seconds": task.move_seconds,
                        "work_seconds": task.work_seconds,
                        "finish_seconds": task.finish_seconds,
                    }
                    for task in transition.tasks
                ],
            }
            for transition in proof.transitions
        ],
        "final_locations": {
            "items": proof.final_item_locations,
            "handlers": proof.final_handler_locations,
        },
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def _master_csv(plan: ShowPlan, proof: Proof) -> str:
    transition_names = {transition.id: transition.name for transition in plan.transitions}
    handler_names = {handler.id: handler.name for handler in plan.handlers}
    item_names = {item.id: item.name for item in plan.items}
    location_names = {location.id: location.name for location in plan.locations}
    output = StringIO(newline="")
    fields = (
        "transition",
        "transition_name",
        "window_seconds",
        "task",
        "action",
        "handler",
        "handler_name",
        "item",
        "item_name",
        "from",
        "from_name",
        "to",
        "to_name",
        "start_seconds",
        "approach_seconds",
        "move_seconds",
        "work_seconds",
        "finish_seconds",
    )
    writer = csv.DictWriter(output, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for transition in proof.transitions:
        for task in transition.tasks:
            writer.writerow(
                {
                    "transition": transition.id,
                    "transition_name": _csv_text(transition_names[transition.id]),
                    "window_seconds": _seconds(transition.window_seconds),
                    "task": task.task_id,
                    "action": _csv_text(task.action),
                    "handler": task.handler_id,
                    "handler_name": _csv_text(handler_names[task.handler_id]),
                    "item": task.item_id,
                    "item_name": _csv_text(item_names[task.item_id]),
                    "from": task.source,
                    "from_name": _csv_text(location_names[task.source]),
                    "to": task.destination,
                    "to_name": _csv_text(location_names[task.destination]),
                    "start_seconds": _seconds(task.start_seconds),
                    "approach_seconds": _seconds(task.approach_seconds),
                    "move_seconds": _seconds(task.move_seconds),
                    "work_seconds": _seconds(task.work_seconds),
                    "finish_seconds": _seconds(task.finish_seconds),
                }
            )
    return output.getvalue()


def _preset_markdown(plan: ShowPlan) -> str:
    location_names = {location.id: location.name for location in plan.locations}
    lines = [
        f"# Preset: {plan.title}",
        "",
        "## Initial item preset",
        "",
        "| Item | Location |",
        "| --- | --- |",
    ]
    lines.extend(
        f"| {item.name} (`{item.id}`) | {location_names[item.starts_at]} (`{item.starts_at}`) |"
        for item in plan.items
    )
    lines.extend(["", "## Crew starting positions", "", "| Crew | Location |", "| --- | --- |"])
    lines.extend(
        f"| {handler.name} (`{handler.id}`) | "
        f"{location_names[handler.starts_at]} (`{handler.starts_at}`) |"
        for handler in plan.handlers
    )
    return "\n".join(lines) + "\n"


def _handler_markdown(plan: ShowPlan, proof: Proof, handler_id: str, handler_name: str) -> str:
    item_names = {item.id: item.name for item in plan.items}
    location_names = {location.id: location.name for location in plan.locations}
    lines = [
        f"# CueProof run sheet: {handler_name}",
        "",
        f"Show: **{plan.title}**",
        "",
    ]
    for transition in proof.transitions:
        tasks = [task for task in transition.tasks if task.handler_id == handler_id]
        if not tasks:
            continue
        lines.extend(
            [
                f"## {transition.name}",
                "",
                f"Window: {_seconds(transition.window_seconds)} seconds",
                "",
                "| Start | Finish | Action | Item | Move |",
                "| ---: | ---: | --- | --- | --- |",
            ]
        )
        lines.extend(
            f"| {_seconds(task.start_seconds)}s | {_seconds(task.finish_seconds)}s | "
            f"{task.action} | {item_names[task.item_id]} | "
            f"{location_names[task.source]} → {location_names[task.destination]} |"
            for task in tasks
        )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _timeline_svg(plan: ShowPlan, proof: Proof) -> str:
    row_height = 34
    transition_header = 42
    height = 70 + sum(transition_header + row_height * len(t.tasks) for t in proof.transitions)
    width = 1200
    chart_x = 360
    chart_width = 790
    palette = ("#2563eb", "#db2777", "#059669", "#d97706", "#7c3aed", "#0891b2")
    handler_colors = {
        handler.id: palette[index % len(palette)] for index, handler in enumerate(plan.handlers)
    }
    handler_names = {handler.id: handler.name for handler in plan.handlers}
    item_names = {item.id: item.name for item in plan.items}
    title = html.escape(f"{plan.title} movement timeline")
    elements = [
        '<svg xmlns="http://www.w3.org/2000/svg" role="img" '
        f'aria-labelledby="title desc" viewBox="0 0 {width} {height}">',
        f'<title id="title">{title}</title>',
        '<desc id="desc">Scheduled backstage moves grouped by transition.</desc>',
        f'<rect width="{width}" height="{height}" fill="#f8fafc"/>',
        '<text x="30" y="38" font-family="system-ui, sans-serif" font-size="24" '
        f'font-weight="700" fill="#0f172a">{title}</text>',
    ]
    y = 70
    for transition in proof.transitions:
        transition_name = html.escape(transition.name)
        elements.append(
            f'<text x="30" y="{y + 22}" font-family="system-ui, sans-serif" '
            f'font-size="17" font-weight="700" fill="#334155">{transition_name} · '
            f"{_seconds(transition.window_seconds)}s window</text>"
        )
        y += transition_header
        for task in transition.tasks:
            task_label = html.escape(
                f"{task.task_id} · {handler_names[task.handler_id]} · {item_names[task.item_id]}"
            )
            x = chart_x + chart_width * task.start_seconds / transition.window_seconds
            bar_width = max(
                2.0,
                chart_width
                * (task.finish_seconds - task.start_seconds)
                / transition.window_seconds,
            )
            color = handler_colors[task.handler_id]
            task_title = html.escape(
                f"{task.task_id}: {_seconds(task.start_seconds)}s–{_seconds(task.finish_seconds)}s"
            )
            elements.extend(
                [
                    f'<text x="30" y="{y + 21}" font-family="system-ui, sans-serif" '
                    f'font-size="13" fill="#334155">{task_label}</text>',
                    f'<line x1="{chart_x}" y1="{y + 17}" '
                    f'x2="{chart_x + chart_width}" y2="{y + 17}" '
                    'stroke="#cbd5e1" stroke-width="1"/>',
                    f'<rect x="{x:.2f}" y="{y + 7}" width="{bar_width:.2f}" height="20" '
                    f'rx="4" fill="{color}"><title>{task_title}</title></rect>',
                ]
            )
            y += row_height
    elements.append("</svg>")
    return "\n".join(elements) + "\n"


def _seconds(value: float) -> str:
    return f"{value:.1f}"


def _csv_text(value: str) -> str:
    return f"'{value}" if value.lstrip().startswith(("=", "+", "-", "@")) else value
