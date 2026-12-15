"""What is known about the app's tasks from the events it sends."""

from dataclasses import dataclass, field
from typing import Any, Mapping

WORKING = "working"
WAITING = "waiting_for_user"
PAUSED = "paused"
DONE = "done"
FAILED = "failed"
STOPPED = "stopped"
LOST = "lost"
FINISHED = frozenset((DONE, FAILED, STOPPED, LOST))
CONNECTION_LOST = "The connection to openSkydive was lost"


@dataclass
class TaskView:
    """One task as far as its events have told."""

    id: str
    phase: str = WORKING
    steps: list[str] = field(default_factory=list)
    summary: str | None = None
    failure: str | None = None
    waiting_for: str | None = None

    @property
    def finished(self) -> bool:
        return self.phase in FINISHED

    def as_dict(self) -> dict[str, Any]:
        optional = {"summary": self.summary, "failure": self.failure, "waiting_for": self.waiting_for}
        return {
            "task": self.id,
            "phase": self.phase,
            "steps": list(self.steps),
            **{name: value for name, value in optional.items() if value is not None},
        }

    def _move(self, phase: str, *, waiting_for: str | None = None) -> None:
        self.phase = phase
        self.waiting_for = waiting_for


class RemoteState:
    """Follows every task the app reports; the latest one is the current one."""

    def __init__(self, remember: int = 20):
        self._remember = remember
        self._tasks: dict[str, TaskView] = {}
        self.current: TaskView | None = None
        self._handlers = {
            "thinking": self._thinking,
            "step": self._shown,
            "guide": self._shown,
            "confirm": self._confirm,
            "paused": self._paused,
            "resumed": self._working,
            "done": self._done,
            "failed": self._failed,
            "stopped": self._stopped,
        }

    @property
    def busy(self) -> bool:
        return self.current is not None and not self.current.finished

    def task(self, task_id: str) -> TaskView | None:
        return self._tasks.get(task_id)

    def apply(self, event: Mapping[str, Any]) -> None:
        handler = self._handlers.get(event.get("type"))
        task_id = event.get("task")
        if handler is None or not isinstance(task_id, str):
            return
        handler(self._view(task_id), event)

    def accepted(self, task_id: str) -> TaskView:
        """The app took a task up under this id; its events may not have begun yet."""
        return self._view(task_id)

    def lost(self) -> None:
        """The app went away: whatever was running can no longer be followed."""
        for view in self._tasks.values():
            if not view.finished:
                view._move(LOST)
                view.failure = CONNECTION_LOST

    def _view(self, task_id: str) -> TaskView:
        view = self._tasks.get(task_id)
        if view is None:
            view = self._tasks[task_id] = TaskView(task_id)
            self._forget_old()
        self.current = view
        return view

    def _forget_old(self) -> None:
        for task_id in list(self._tasks)[: -self._remember]:
            del self._tasks[task_id]

    def _thinking(self, view: TaskView, event: Mapping[str, Any]) -> None:
        if view.finished:
            view.steps, view.summary, view.failure = [], None, None
        if view.phase != PAUSED:
            view._move(WORKING)

    def _shown(self, view: TaskView, event: Mapping[str, Any]) -> None:
        view._move(WORKING)
        view.steps.append(str(event.get("title") or ""))

    def _working(self, view: TaskView, event: Mapping[str, Any]) -> None:
        view._move(WORKING)

    def _confirm(self, view: TaskView, event: Mapping[str, Any]) -> None:
        view._move(WAITING, waiting_for=str(event.get("question") or ""))

    def _paused(self, view: TaskView, event: Mapping[str, Any]) -> None:
        view._move(PAUSED, waiting_for=str(event.get("reason") or ""))

    def _done(self, view: TaskView, event: Mapping[str, Any]) -> None:
        view._move(DONE)
        view.summary = str(event.get("summary") or "")

    def _failed(self, view: TaskView, event: Mapping[str, Any]) -> None:
        reason, detail = str(event.get("reason") or ""), str(event.get("detail") or "")
        view._move(FAILED)
        view.failure = f"{reason} ({detail})" if detail else reason

    def _stopped(self, view: TaskView, event: Mapping[str, Any]) -> None:
        view._move(STOPPED)
