"""Flip a factory-flow switch without a restart (BUILD_PLAN section 0). Running `on` or `off` is the founder's act.

    python scripts/flow_switch.py show            every known switch: file value, env value, effective state (READ-ONLY)
    python scripts/flow_switch.py on NAME         set NAME true in data/flow_switches.json
    python scripts/flow_switch.py off NAME        set NAME false (an explicit off also overrides a launcher env line)
    python scripts/flow_switch.py on NAME --force accept a name that is not in core.flow_switch.SWITCHES

`show` never creates or writes any file. `on` / `off` write the file atomically (temp file + os.replace) and append one
line {ts, name, value} to data/flow_switch_log.jsonl. Du's process picks the change up within 10 seconds.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from core import flow_switch  # noqa: E402

LOG_F = flow_switch._DATA / "flow_switch_log.jsonl"


def _read(path: Path) -> dict:
    try:
        if path.exists():
            v = json.loads(path.read_text(encoding="utf-8")) or {}
            return v if isinstance(v, dict) else {}
    except Exception:
        pass
    return {}


def _write_atomic(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp{os.getpid()}")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def show(path: Path | None = None) -> int:
    path = Path(path or flow_switch._SWITCH_F)
    filev = _read(path)
    known = flow_switch.all_switches()
    print(f"switch file: {path} ({'present' if path.exists() else 'absent: everything falls to env, then off'})")
    n_on = 0
    for name in list(known) + sorted(k for k in filev if k not in known):
        env = os.environ.get(flow_switch.ENV_PREFIX + name.upper(), "")
        if name in filev:
            eff, src = flow_switch._truthy(filev[name]), "file"
        else:
            eff, src = env.strip().lower() in flow_switch._TRUE, ("env" if env else "default")
        n_on += 1 if eff else 0
        mark = "" if name in known else "  [unknown name]"
        print(f"  {'ON ' if eff else 'off'}  {name:<18} ({src}){mark}  {known.get(name, '')}")
    print(f"{n_on} on, {len(known)} known")
    return 0


def flip(name: str, value: bool, force: bool = False, path: Path | None = None, log_path: Path | None = None) -> int:
    name = str(name or "").strip()
    if not name:
        print("refused: empty switch name")
        return 2
    if name not in flow_switch.all_switches() and not force:
        print(f"refused: '{name}' is not a known switch (see `show`); pass --force to set it anyway")
        return 2
    path = Path(path or flow_switch._SWITCH_F)
    log_path = Path(log_path or LOG_F)
    cur = _read(path)
    cur[name] = bool(value)
    _write_atomic(path, cur)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"ts": round(time.time(), 1), "name": name, "value": bool(value)}, ensure_ascii=False) + "\n")
    flow_switch._reset_cache()
    print(f"{name} = {'on' if value else 'off'}  ({path}); a running process sees it within 10 s")
    return 0


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Show or flip a factory-flow switch.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show")
    for c in ("on", "off"):
        p = sub.add_parser(c)
        p.add_argument("name")
        p.add_argument("--force", action="store_true", help="accept a name not in the known list")
    a = ap.parse_args(argv)
    if a.cmd == "show":
        return show()
    return flip(a.name, a.cmd == "on", force=a.force)


if __name__ == "__main__":
    raise SystemExit(main())
