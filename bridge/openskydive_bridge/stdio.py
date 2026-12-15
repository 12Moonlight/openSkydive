"""Keeps stdout for protocol events alone."""

import os
import sys
from typing import TextIO


def claim_stdout() -> TextIO:
    """Return the only stream that reaches the real stdout.

    Everything else that writes to stdout afterwards, including libraries and
    child processes, lands on stderr, so stray text cannot corrupt the events.
    """
    sys.stdout.flush()
    events = os.fdopen(os.dup(sys.stdout.fileno()), "w", encoding="utf-8", newline="\n")
    os.dup2(sys.stderr.fileno(), sys.stdout.fileno())
    sys.stdout = sys.stderr
    return events
