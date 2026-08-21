from __future__ import annotations

import heapq

from cueproof.model import (
    PlanConflict,
    Proof,
    ScheduledTask,
    ShowPlan,
    Transition,
    TransitionProof,
)

Graph = dict[str, list[tuple[str, float]]]


def compile_show(plan: ShowPlan) -> Proof:
    graph = _build_graph(plan)
    item_locations = {item.id: item.starts_at for item in plan.items}
    handler_locations = {handler.id: handler.starts_at for handler in plan.handlers}
    transition_proofs: list[TransitionProof] = []

    for transition_index, transition in enumerate(plan.transitions):
        task_order = _task_order(transition, transition_index)
        handler_available = {handler.id: 0.0 for handler in plan.handlers}
        item_available = {item.id: 0.0 for item in plan.items}
        finishes: dict[str, float] = {}
        scheduled: list[ScheduledTask] = []

        for task_index in task_order:
            task = transition.tasks[task_index]
            task_path = f"transitions[{transition_index}].tasks[{task_index}]"
            current_item_location = item_locations[task.item]
            if current_item_location != task.source:
                raise PlanConflict(
                    "ITEM_SOURCE_MISMATCH",
                    f"{task_path}.from",
                    f"Item '{task.item}' is currently at '{current_item_location}', "
                    f"not '{task.source}'.",
                    "Change 'from', correct the earlier destination, or add the missing move.",
                )

            dependency_finish = max((finishes[dependency] for dependency in task.after), default=0)
            start = max(
                dependency_finish,
                handler_available[task.handler],
                item_available[task.item],
            )
            approach = _shortest_time(
                graph,
                handler_locations[task.handler],
                task.source,
                f"{task_path}.from",
            )
            movement = _shortest_time(
                graph,
                task.source,
                task.destination,
                f"{task_path}.to",
            )
            finish = start + approach + movement + task.work_seconds
            if finish > transition.window_seconds:
                overrun = finish - transition.window_seconds
                raise PlanConflict(
                    "TRANSITION_OVERRUN",
                    task_path,
                    f"Task '{task.id}' finishes at {finish:.1f}s, overrunning "
                    f"'{transition.id}' by {overrun:.1f}s.",
                    "Reassign work to a parallel handler, shorten the route or handling time, "
                    "move preparation earlier, or use a rehearsed longer window.",
                )

            scheduled.append(
                ScheduledTask(
                    transition.id,
                    task.id,
                    task.action,
                    task.item,
                    task.handler,
                    task.source,
                    task.destination,
                    start,
                    approach,
                    movement,
                    task.work_seconds,
                    finish,
                )
            )
            finishes[task.id] = finish
            handler_available[task.handler] = finish
            item_available[task.item] = finish
            handler_locations[task.handler] = task.destination
            item_locations[task.item] = task.destination

        transition_proofs.append(
            TransitionProof(
                transition.id,
                transition.name,
                transition.window_seconds,
                max((task.finish_seconds for task in scheduled), default=0),
                tuple(scheduled),
            )
        )

    return Proof(
        1,
        plan.title,
        tuple(transition_proofs),
        item_locations,
        handler_locations,
    )


def _build_graph(plan: ShowPlan) -> Graph:
    graph: Graph = {location.id: [] for location in plan.locations}
    for route in plan.routes:
        graph[route.source].append((route.destination, route.seconds))
        graph[route.destination].append((route.source, route.seconds))
    return graph


def _shortest_time(graph: Graph, source: str, destination: str, path: str) -> float:
    if source == destination:
        return 0

    distances = {source: 0.0}
    pending = [(0.0, source)]
    visited: set[str] = set()
    while pending:
        distance, location = heapq.heappop(pending)
        if location in visited:
            continue
        if location == destination:
            return distance
        visited.add(location)
        for neighbour, seconds in graph[location]:
            next_distance = distance + seconds
            if next_distance < distances.get(neighbour, float("inf")):
                distances[neighbour] = next_distance
                heapq.heappush(pending, (next_distance, neighbour))

    raise PlanConflict(
        "NO_ROUTE",
        path,
        f"No declared route connects '{source}' to '{destination}'.",
        "Add a route that connects these locations or change the assigned move.",
    )


def _task_order(transition: Transition, transition_index: int) -> list[int]:
    dependencies = [set(task.after) for task in transition.tasks]
    previous_by_handler: dict[str, str] = {}
    previous_by_item: dict[str, str] = {}
    for index, task in enumerate(transition.tasks):
        if task.handler in previous_by_handler:
            dependencies[index].add(previous_by_handler[task.handler])
        if task.item in previous_by_item:
            dependencies[index].add(previous_by_item[task.item])
        previous_by_handler[task.handler] = task.id
        previous_by_item[task.item] = task.id

    remaining = set(range(len(transition.tasks)))
    completed: set[str] = set()
    ordered: list[int] = []
    while remaining:
        ready = [index for index in sorted(remaining) if dependencies[index] <= completed]
        if not ready:
            blocked = ", ".join(transition.tasks[index].id for index in sorted(remaining))
            raise PlanConflict(
                "DEPENDENCY_CYCLE",
                f"transitions[{transition_index}].tasks",
                f"Tasks contain a dependency cycle: {blocked}.",
                "Remove or reverse an 'after' dependency until the tasks are acyclic.",
            )
        for index in ready:
            remaining.remove(index)
            ordered.append(index)
            completed.add(transition.tasks[index].id)
    return ordered
