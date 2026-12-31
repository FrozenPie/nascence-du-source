"""J-5890 (F-6879): a test that asserts the switch-off behaviour must not read the tree's live flow switches.

Usage, after ``core`` is importable::

    import _pin_switches; _pin_switches.all_off()

Points core.flow_switch at a file that does not exist and drops any NASCENCE_FLOW_* env line, so every switch reads
False. A test that wants one on sets NASCENCE_FLOW_<NAME>=1 after this call.
"""
from __future__ import annotations

import os
import tempfile
from pathlib import Path


def all_off() -> None:
    from core import flow_switch
    flow_switch._SWITCH_F = Path(tempfile.mkdtemp(prefix="no_switches_")) / "flow_switches.json"
    for name in [k for k in os.environ if k.startswith(flow_switch.ENV_PREFIX)]:
        del os.environ[name]
