"""The polling loops: ``status --watch`` here, the GUI's frames through it.

Both are read-only. A frame that cannot be read (a busy writer, a store that
disappeared between two frames) is a skipped frame, never an error, so a watch
neither fails nor starves the writer's commit. The clock and the sleeper are
arguments, which is what makes "exactly one render per sleep" testable.
"""

from time import monotonic as _monotonic, sleep as _sleep

DEFAULT_INTERVAL = 1.0
MAX_INTERVAL = 3600.0


def validate_interval(value):
    """``--interval`` accepts a finite float in ``(0, 3600]``."""

    from .. import errors

    try:
        interval = float(value)
    except (TypeError, ValueError):
        raise errors.UsageError("--interval must be a number of seconds") from None
    if interval != interval or interval <= 0 or interval > MAX_INTERVAL:
        raise errors.UsageError("--interval must be in (0, 3600]")
    return interval


def watch(render, sleeper=_sleep, clock=_monotonic, interval=DEFAULT_INTERVAL, frames=None, out=None):
    """Render one frame, then sleep, until interrupted or ``frames`` is reached.

    ``render(moment)`` returns the text of one frame; returning ``None`` skips
    that frame without breaking the loop.
    """

    import sys

    sink = sys.stdout if out is None else out
    rendered = 0
    while True:
        text = render(clock())
        if text is not None:
            print(text, file=sink)
            sink.flush()
        rendered += 1
        if frames is not None and rendered >= frames:
            return rendered
        sleeper(interval)
