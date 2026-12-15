"""Tells whether you are using the mouse or keyboard, so the agent can pause before it acts.

The desktop says how long it has been since its last input, from anyone. Input that came from
sending the task or pressing Resume, or from the agent's own clicks, is not yours to count.
"""

import logging
import time
from typing import Callable

log = logging.getLogger(__name__)

ACTIVE_WITHIN = 3.0  # input this recent means you are using the desktop
GRACE = 2.0  # input this soon after a start or a resume is the press that did it
OWN_SLACK = 0.5  # input this close to one of the agent's own steps is the agent's

Idle = Callable[[], float | None]


class HandsOff:
    def __init__(self, idle: Idle | None, clock: Callable[[], float] = time.monotonic):
        self._idle = idle
        self._clock = clock
        self._ignore_until = float("-inf")
        self._own: tuple[float, float] | None = None
        self._acting_since: float | None = None

    def started(self) -> None:
        """A task began or was resumed: what was pressed to do that does not count."""
        self._ignore_until = self._clock() + GRACE

    def acting(self) -> None:
        """The agent is about to send input of its own."""
        self._acting_since = self._clock()

    def acted(self) -> None:
        """The agent's input is over."""
        if self._acting_since is not None:
            self._own = (self._acting_since, self._clock())
            self._acting_since = None

    def user_active(self) -> bool:
        idle = self._read()
        if idle is None or idle >= ACTIVE_WITHIN:
            return False
        last_input = self._clock() - idle
        if last_input <= self._ignore_until:
            return False
        if self._own is not None and self._own[0] - OWN_SLACK <= last_input <= self._own[1] + OWN_SLACK:
            return False
        if self._acting_since is not None and last_input >= self._acting_since - OWN_SLACK:
            return False
        return True

    def _read(self) -> float | None:
        if self._idle is None:
            return None
        try:
            idle = self._idle()
        except (OSError, ValueError):
            return None
        return idle if isinstance(idle, (int, float)) and idle >= 0 else None


def desktop_idle() -> Idle | None:
    """Seconds since the last input on this desktop, or None where that cannot be read."""
    try:
        from computer_use_agent.activity import build_idle_probe
    except ModuleNotFoundError:
        return None
    probe = build_idle_probe()
    if probe is None:
        log.info("Cannot tell when the mouse or keyboard is used here; the agent will not pause for it")
    return probe
