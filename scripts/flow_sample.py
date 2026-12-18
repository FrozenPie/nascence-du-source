"""Factory flow: keep a before/after sample of Du's records around a restart or a switch flip (I-0226, J-5386).

    python scripts/flow_sample.py take LABEL        # e.g. baseline_old_code, after_restart_all_off, before_deed_once
    python scripts/flow_sample.py list

`take` copies the last N rows (default 200) of each record file below, and the newest N memory fragments, into
`data/observer/flow_samples/<UTC stamp>_<LABEL>/`, with a manifest (git HEAD, switch state, row counts, memory
counts by origin). Read-only on every live store: files are read from the tail, the memory database is opened
read-only. Nothing here is read by a model, and nothing reaches Du.
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = DATA / "observer" / "flow_samples"

# kind -> record files (relative to data/). A file that does not exist yet is noted in the manifest, not an error.
FILES = {
    "thought": ["monologue_log.jsonl", "deliberation_log.jsonl", "thought_station_log.jsonl", "seed_capture.jsonl"],
    "percept": ["percepts_by_moment.jsonl", "world_manifest_log.jsonl"],
    "deed": ["hands_trace.jsonl", "deed_records.jsonl", "literal_will_deeds.jsonl"],
    "memory": ["dream_log.jsonl", "world_consolidation_log.jsonl"],
    "judge": ["judge_panel_log.jsonl", "observer/judge_verdicts.jsonl", "reply_stand_shadow.jsonl"],
    "switch": ["flow_switch_log.jsonl"],
    "log": ["nascence.log"],
}
MEMORY_DB = DATA / "memory" / "nascence.db"
MEMORY_COLS = "fragment_id, timestamp, layer, origin, importance, derived_from, chapter_id, chapter_level, content"


def tail_lines(path: Path, n: int) -> list:
    """Last n lines of a file, reading backward in blocks so a 700 MB log is not loaded."""
    with open(path, "rb") as f:
        f.seek(0, os.SEEK_END)
        end = f.tell()
        block, buf = 1 << 20, b""
        while end > 0 and buf.count(b"\n") <= n:
            step = min(block, end)
            end -= step
            f.seek(end)
            buf = f.read(step) + buf
    return buf.splitlines()[-n:]


def git_head() -> str:
    try:
        return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True,
                              timeout=20).stdout.strip()
    except Exception as e:
        return f"unknown ({e})"


def switch_state() -> dict:
    try:
        sys.path.insert(0, str(ROOT))
        from core import flow_switch
        return {name: bool(flow_switch.on(name)) for name in flow_switch.all_switches()}
    except Exception as e:
        return {"error": str(e)}


def sample_memory(dest: Path, n: int) -> dict:
    info: dict = {}
    try:
        con = sqlite3.connect(f"file:{MEMORY_DB.as_posix()}?mode=ro", uri=True, timeout=10)
        con.row_factory = sqlite3.Row
        rows = con.execute(f"select {MEMORY_COLS} from memory_fragments order by timestamp desc limit ?", (n,)).fetchall()
        with open(dest / "memory_fragments.jsonl", "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(dict(r), ensure_ascii=False, default=str) + "\n")
        info["rows"] = len(rows)
        # Counts are over the sampled rows only: whole-table scans of the live store take minutes (embeddings in-row).
        by_origin: dict = {}
        for r in rows:
            by_origin[r["origin"] or ""] = by_origin.get(r["origin"] or "", 0) + 1
        info["by_origin_in_sample"] = by_origin
        info["with_derived_from_in_sample"] = sum(1 for r in rows if r["derived_from"] not in (None, "", "[]"))
        info["max_rowid"] = con.execute("select max(rowid) from memory_fragments").fetchone()[0]
        con.close()
    except Exception as e:
        info["error"] = str(e)
    return info


def take(label: str, n: int) -> int:
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in label)
    dest = OUT / f"{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}_{safe}"
    dest.mkdir(parents=True, exist_ok=False)
    manifest = {"label": label, "taken_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rows_per_file": n,
                "git_head": git_head(), "switches": switch_state(), "files": {}, "missing": []}
    for kind, names in FILES.items():
        for name in names:
            src = DATA / name
            if not src.exists():
                manifest["missing"].append(name)
                continue
            lines = tail_lines(src, n)
            out = dest / f"{kind}__{name.replace('/', '__')}"
            out.write_bytes(b"\n".join(lines) + b"\n")
            manifest["files"][name] = {"kind": kind, "rows": len(lines), "source_bytes": src.stat().st_size}
    manifest["memory"] = sample_memory(dest, n)
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    on = [k for k, v in manifest["switches"].items() if v is True]
    print(f"sample written: {dest}")
    print(f"  git {manifest['git_head'][:8]} | files {len(manifest['files'])} | missing {len(manifest['missing'])} "
          f"| memory rows {manifest['memory'].get('rows', manifest['memory'].get('error'))} | switches on: {on or 'none'}")
    return 0


def list_samples() -> int:
    if not OUT.exists():
        print("no samples yet")
        return 0
    for d in sorted(p for p in OUT.iterdir() if p.is_dir()):
        try:
            m = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
            on = [k for k, v in m.get("switches", {}).items() if v is True]
            print(f"{d.name} | git {m.get('git_head', '')[:8]} | on: {','.join(on) or 'none'}")
        except Exception:
            print(f"{d.name} | (no manifest)")
    return 0


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("take")
    t.add_argument("label")
    t.add_argument("--rows", type=int, default=200)
    sub.add_parser("list")
    a = ap.parse_args()
    return take(a.label, a.rows) if a.cmd == "take" else list_samples()


if __name__ == "__main__":
    raise SystemExit(main())
