"""J-5467: the waking stall probe writes a stack only when its switch is on. Temp log path; no model, no live store."""
import asyncio
import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import flow_switch, wake_stall_probe as wp  # noqa: E402


def _blocking_reader():
    time.sleep(0.6)


async def _stall():
    wp.start()
    await asyncio.sleep(0.2)
    _blocking_reader()
    await asyncio.sleep(0.1)


def main() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="J5467_"))
    flow_switch._SWITCH_F = tmp / "none.json"
    wp.LOG = tmp / "wake.jsonl"
    wp.POLL_S, wp.AFTER_S, wp.RESAMPLE_S = 0.02, 0.2, 5.0

    os.environ.pop("NASCENCE_FLOW_WAKE_STACK_PROBE", None)
    asyncio.run(_stall())
    wp._thread.join(2)
    assert not wp.LOG.exists(), "switch off must write nothing"

    os.environ["NASCENCE_FLOW_WAKE_STACK_PROBE"] = "1"
    asyncio.run(_stall())
    wp._thread.join(2)
    rows = [json.loads(x) for x in wp.LOG.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 1, rows
    assert any("_blocking_reader" in f for f in rows[0]["loop_stack"]), rows[0]["loop_stack"]
    assert not wp._thread.is_alive(), "thread must end with its loop"
    print("PASS")


if __name__ == "__main__":
    main()
