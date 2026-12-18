"""J-5793 (F-6747): what the machine was doing across a slow tick, for the [tick-cost] log line only.

Process CPU time far below wall time means the tick waited (disk, paging, another process), not computed.
Nothing here reaches a model or any store. Every read fails open."""
from __future__ import annotations

import time


def snapshot() -> tuple:
    """(wall, process CPU seconds, disk counters or None). Cheap: about 0.1 ms."""
    try:
        import psutil
        io = psutil.disk_io_counters()
    except Exception:
        io = None
    return (time.perf_counter(), time.process_time(), io)


def describe(start: tuple | None) -> str:
    """' [machine: ...]' for the span since `start`; '' when there is nothing to say."""
    if not start:
        return ""
    try:
        wall, cpu, io = start
        w2, c2, io2 = snapshot()
        parts = [f"process cpu {(c2 - cpu) * 1000.0:.0f} ms"]
        try:
            import psutil
            parts.append(f"ram available {psutil.virtual_memory().available / 2**20:.0f} MB")
        except Exception:
            pass
        span = w2 - wall
        if io is not None and io2 is not None and span > 0:
            parts.append(f"disk read {(io2.read_bytes - io.read_bytes) / 2**20 / span:.1f} MB/s, "
                         f"write {(io2.write_bytes - io.write_bytes) / 2**20 / span:.1f} MB/s")
        return " [machine: " + ", ".join(parts) + "]"
    except Exception:
        return ""
