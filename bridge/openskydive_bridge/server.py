"""The bridge's loop: one command per line in, until the input ends."""

import logging
from typing import Awaitable, Callable, Protocol

from .protocol import Command, parse_command

log = logging.getLogger(__name__)


class CommandHandler(Protocol):
    async def handle(self, command: Command) -> None: ...

    async def close(self) -> None: ...


async def serve(read_line: Callable[[], Awaitable[str]], session: CommandHandler) -> None:
    """Hand each command line to the session; an empty read is the end of input."""
    try:
        while line := await read_line():
            command = parse_command(line)
            if command is None:
                if line.strip():
                    log.warning("Ignored a line that is not a command (%d characters)", len(line))
                continue
            try:
                await session.handle(command)
            except Exception as error:  # noqa: BLE001 - one bad command must not end the bridge
                log.error("Command %s failed: %s", command.type, type(error).__name__)
    finally:
        await session.close()
