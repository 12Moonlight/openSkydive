"""Asks the app to let go of Esc while a step presses keys.

While a task runs, the app holds Esc as a global shortcut so that Esc Esc can stop it.
A held shortcut never reaches other apps, so a step that presses keys first asks the
app to let go, waits until it has, and hands Esc back once the step is over.
"""

import asyncio
import logging
from typing import Any, Callable

log = logging.getLogger(__name__)

# How long a step waits for the app to let go of Esc before going ahead anyway.
READY_TIMEOUT = 1.0


class KeyHold:
    def __init__(self, say: Callable[..., None], timeout: float = READY_TIMEOUT):
        self._say = say
        self._timeout = timeout
        self._ready = asyncio.Event()
        self.held = False

    async def hold(self) -> None:
        """Ask the app to let go of Esc, and wait until it says it has."""
        if self.held:
            return
        self._ready.clear()
        self.held = True
        self._say("keys", active=True)
        try:
            await asyncio.wait_for(self._ready.wait(), self._timeout)
        except TimeoutError:
            log.warning("The app did not confirm that Esc is free; pressing keys anyway")

    def ready(self) -> None:
        """The app has let go of Esc."""
        self._ready.set()

    def release(self, *_: Any) -> None:
        """The step is over: the app may hold Esc again."""
        if self.held:
            self.held = False
            self._say("keys", active=False)
