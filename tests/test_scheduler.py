import pytest

from cueproof.model import (
    Handler,
    Item,
    Location,
    PlanConflict,
    Route,
    ShowPlan,
    Task,
    Transition,
)
from cueproof.scheduler import compile_show

LOCATIONS = (
    Location("a", "A"),
    Location("b", "B"),
    Location("c", "C"),
    Location("d", "D"),
)
ROUTES = (
    Route("a", "b", 2),
    Route("b", "c", 3),
    Route("a", "c", 10),
)


def make_plan(
    transitions: tuple[Transition, ...],
    *,
    routes: tuple[Route, ...] = ROUTES,
    handlers: tuple[Handler, ...] = (Handler("h1", "Harper", "a"),),
    items: tuple[Item, ...] = (Item("p1", "Letter", "b"),),
) -> ShowPlan:
    return ShowPlan(1, "Test show", LOCATIONS, routes, handlers, items, transitions)


def move(
    task_id: str,
    *,
    item: str = "p1",
    handler: str = "h1",
    source: str = "b",
    destination: str = "c",
    work: float = 1,
    after: tuple[str, ...] = (),
) -> Task:
    return Task(task_id, "MOVE", item, handler, source, destination, work, after)


def test_compile_show_uses_shortest_routes_dependencies_and_carried_state() -> None:
    handlers = (Handler("h1", "Harper", "a"), Handler("h2", "Morgan", "c"))
    items = (Item("p1", "Letter", "b"), Item("p2", "Tray", "c"))
    transitions = (
        Transition(
            "preset",
            "Preset",
            20,
            (
                move("letter-to-c"),
                move(
                    "tray-to-a",
                    item="p2",
                    handler="h2",
                    source="c",
                    destination="a",
                    work=0,
                    after=("letter-to-c",),
                ),
            ),
        ),
        Transition(
            "shift",
            "Shift",
            20,
            (
                move("letter-to-a", source="c", destination="a", work=0),
                move("tray-to-b", item="p2", source="a", destination="b", work=0),
            ),
        ),
    )

    proof = compile_show(make_plan(transitions, handlers=handlers, items=items))

    preset_tasks = proof.transitions[0].tasks
    assert preset_tasks[0].approach_seconds == 2
    assert preset_tasks[0].move_seconds == 3
    assert preset_tasks[0].finish_seconds == 6
    assert preset_tasks[1].start_seconds == 6
    assert preset_tasks[1].move_seconds == 5
    assert preset_tasks[1].finish_seconds == 11

    shift_tasks = proof.transitions[1].tasks
    assert shift_tasks[0].finish_seconds == 5
    assert shift_tasks[1].start_seconds == 5
    assert shift_tasks[1].approach_seconds == 0
    assert shift_tasks[1].finish_seconds == 7
    assert proof.final_item_locations == {"p1": "a", "p2": "b"}
    assert proof.final_handler_locations == {"h1": "b", "h2": "a"}
    assert proof.task_count == 4


def test_compile_show_rejects_item_source_mismatch() -> None:
    transition = Transition(
        "shift", "Shift", 20, (move("wrong-source", source="a", destination="c"),)
    )

    with pytest.raises(PlanConflict) as caught:
        compile_show(make_plan((transition,)))

    assert caught.value.code == "ITEM_SOURCE_MISMATCH"
    assert caught.value.path == "transitions[0].tasks[0].from"
    assert "currently at 'b'" in caught.value.message
    assert "Change 'from'" in caught.value.hint


def test_compile_show_serializes_two_handlers_moving_the_same_item() -> None:
    handlers = (Handler("h1", "Harper", "a"), Handler("h2", "Morgan", "c"))
    tasks = (
        move("to-c"),
        move("to-a", handler="h2", source="c", destination="a", work=0),
    )

    proof = compile_show(make_plan((Transition("shift", "Shift", 20, tasks),), handlers=handlers))

    assert proof.transitions[0].tasks[1].start_seconds == 6
    assert proof.final_item_locations["p1"] == "a"


def test_compile_show_rejects_unreachable_item_move() -> None:
    transition = Transition("shift", "Shift", 20, (move("to-d", destination="d"),))

    with pytest.raises(PlanConflict) as caught:
        compile_show(make_plan((transition,)))

    assert caught.value.code == "NO_ROUTE"
    assert caught.value.path == "transitions[0].tasks[0].to"
    assert "'b' to 'd'" in caught.value.message
    assert "Add a route" in caught.value.hint


def test_compile_show_rejects_dependency_cycle() -> None:
    handlers = (Handler("h1", "Harper", "a"), Handler("h2", "Morgan", "c"))
    items = (Item("p1", "Letter", "b"), Item("p2", "Tray", "c"))
    tasks = (
        move("first", after=("second",)),
        move(
            "second",
            item="p2",
            handler="h2",
            source="c",
            destination="a",
            after=("first",),
        ),
    )

    with pytest.raises(PlanConflict) as caught:
        compile_show(
            make_plan((Transition("shift", "Shift", 20, tasks),), handlers=handlers, items=items)
        )

    assert caught.value.code == "DEPENDENCY_CYCLE"
    assert caught.value.path == "transitions[0].tasks"
    assert "first" in caught.value.message
    assert "Remove or reverse" in caught.value.hint


def test_compile_show_rejects_transition_overrun() -> None:
    transition = Transition("shift", "Shift", 5, (move("too-slow"),))

    with pytest.raises(PlanConflict) as caught:
        compile_show(make_plan((transition,)))

    assert caught.value.code == "TRANSITION_OVERRUN"
    assert caught.value.path == "transitions[0].tasks[0]"
    assert "6.0s" in caught.value.message
    assert "1.0s" in caught.value.message
    assert "Reassign" in caught.value.hint
