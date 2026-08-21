from __future__ import annotations

from dataclasses import dataclass


class CueProofError(Exception):
    """Base class for expected user-facing failures."""

    def __init__(self, code: str, path: str, message: str, hint: str) -> None:
        super().__init__(message)
        self.code = code
        self.path = path
        self.message = message
        self.hint = hint


class InputError(CueProofError):
    """The input cannot be converted into CueProof's public contract."""


class PlanConflict(CueProofError):
    """The input is valid but the declared movement plan is infeasible."""


@dataclass(frozen=True)
class Location:
    id: str
    name: str


@dataclass(frozen=True)
class Route:
    source: str
    destination: str
    seconds: float


@dataclass(frozen=True)
class Handler:
    id: str
    name: str
    starts_at: str


@dataclass(frozen=True)
class Item:
    id: str
    name: str
    starts_at: str


@dataclass(frozen=True)
class Task:
    id: str
    action: str
    item: str
    handler: str
    source: str
    destination: str
    work_seconds: float
    after: tuple[str, ...]


@dataclass(frozen=True)
class Transition:
    id: str
    name: str
    window_seconds: float
    tasks: tuple[Task, ...]


@dataclass(frozen=True)
class ShowPlan:
    version: int
    title: str
    locations: tuple[Location, ...]
    routes: tuple[Route, ...]
    handlers: tuple[Handler, ...]
    items: tuple[Item, ...]
    transitions: tuple[Transition, ...]


@dataclass(frozen=True)
class ScheduledTask:
    transition_id: str
    task_id: str
    action: str
    item_id: str
    handler_id: str
    source: str
    destination: str
    start_seconds: float
    approach_seconds: float
    move_seconds: float
    work_seconds: float
    finish_seconds: float


@dataclass(frozen=True)
class TransitionProof:
    id: str
    name: str
    window_seconds: float
    finish_seconds: float
    tasks: tuple[ScheduledTask, ...]


@dataclass(frozen=True)
class Proof:
    schema_version: int
    title: str
    transitions: tuple[TransitionProof, ...]
    final_item_locations: dict[str, str]
    final_handler_locations: dict[str, str]

    @property
    def task_count(self) -> int:
        return sum(len(transition.tasks) for transition in self.transitions)
