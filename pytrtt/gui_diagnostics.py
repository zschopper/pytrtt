"""Opt-in watchdog for GUI lifecycle diagnostics; never terminates the application."""

import faulthandler
import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def hang_diagnostics(path: Path | None) -> Iterator[None]:
    """Dump Python thread stacks periodically until the debug session finishes."""
    if path is None:
        yield
        return
    with path.open("a", encoding="utf-8") as stream:
        stream.write(f"Watchdog armed: pid={os.getpid()} interval=60s\n")
        stream.flush()
        faulthandler.dump_traceback_later(60, repeat=True, file=stream)
        try:
            yield
        finally:
            faulthandler.cancel_dump_traceback_later()
