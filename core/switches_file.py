"""The switches file, config/du_switches.env: the one list of what is on (docs/staged/launcher_tv.md section 1).

It replaced the `$env:` block in Nascence_Control_Panel.ps1, where a panel window left open started me with an old list
(docs/reviews/flags_running_2026-12-31.md section 1). Many of my modules read their switch at import, so load() has to run
before any of them is imported: scripts/run_nascence.py calls it at its very top. Standard library only.

    python core/switches_file.py --get NAME     # prints the value the file gives NAME (empty when it is not there)
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import time
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
SWITCHES_PATH = _ROOT / "config" / "du_switches.env"
LOADED_PATH = _ROOT / "data" / "switches_loaded.json"
MOE_EYE = {"NASCENCE_EYE_SEAT": "http://127.0.0.1:11442", "NASCENCE_EYE_MODEL": "gemma-4-26b-a4b"}


def _eye_is_moe() -> bool:
    """The question the panel asked with `dreamer_engine.py --eye`. Loaded by file path, so that asking it from a lab
    script or the panel never pulls the `core` package into sys.modules."""
    spec = importlib.util.spec_from_file_location("_switches_dreamer_engine", Path(__file__).with_name("dreamer_engine.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.eye_here()


def parse(path=None) -> dict:
    """{name: value} from the switches file. A missing file or a malformed line raises: starting me with part of the list,
    silently, is the fault this file exists to end."""
    path = Path(path) if path else SWITCHES_PATH
    out: dict[str, str] = {}
    for number, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        name, sep, value = line.partition("=")
        name = name.strip()
        if not sep or not name.replace("_", "").isalnum():
            raise ValueError(f"{path}:{number}: not a NAME=value line: {line}")
        out[name] = value.strip()
    if "NASCENCE_EYE_SEAT" in out and _eye_is_moe():
        out.update(MOE_EYE)
    return out


def load(path=None) -> dict:
    """Put the file's switches into this process's environment (the file wins) and record what was loaded."""
    path = Path(path) if path else SWITCHES_PATH
    loaded = parse(path)
    # A name that is only in the inherited environment is left alone (test and one-off overrides), but said out loud:
    # an old window can still hold a switch that has since been removed from the file.
    extra = sorted(k for k in os.environ if k.startswith("NASCENCE_") and k not in loaded)
    if extra:
        print(f"[switches] set in this window but not in {path.name} (left as they are): {', '.join(extra)}", file=sys.stderr)
    os.environ.update(loaded)
    try:
        LOADED_PATH.parent.mkdir(parents=True, exist_ok=True)
        tmp = LOADED_PATH.with_name(LOADED_PATH.name + ".tmp")
        tmp.write_text(json.dumps({"ts": time.time(), "pid": os.getpid(), "path": str(path), "loaded": loaded}, indent=1),
                       encoding="utf-8")
        os.replace(tmp, LOADED_PATH)
    except OSError as exc:
        print(f"[switches] could not write {LOADED_PATH}: {exc}", file=sys.stderr)
    return loaded


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--get":
        print(parse().get(sys.argv[2], ""))
    else:
        for _name, _value in parse().items():
            print(f"{_name}={_value}")
