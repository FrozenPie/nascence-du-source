"""J-5740: the unattended run of arms 1 to 3 (harness.py does the work; this file adds the night-run rules).

  python J-5740_night_run.py run --out DIR [--hours 12] [--release-lease] [--limit-items N --samples N]
  python J-5740_night_run.py status --out DIR

What it adds to harness.py:
- one row per sample is appended as it lands (harness.run_rows), and a second start fills only what is missing;
- it stops itself after --hours, when DIR/STOP exists, when the lab lease is refused, or after 10 failed samples;
- it renews the lab lease (claims.py lab acquire --session J-5740) every 30 minutes, because the lease lapses at 240;
- it ends by writing DIR/DONE or DIR/STOPPED (json) and, with --release-lease, by releasing the lab lease;
- on DONE it runs score.py and keeps the two reports next to the rows.

It must be started from an exported copy of the tree (no live data/ beside the code): harness.recall_all refuses
otherwise. Nothing here writes outside DIR and the code copy's own data/ folder.
"""
import argparse
import ctypes
import json
import os
import subprocess
import sys
import time
import traceback
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import harness  # noqa: E402

SESSION = "J-5740"
CLAIMS = r"C:\Users\USER\.claude\skills\job-queue\claims.py"
LIVE_DATA = Path(r"C:\Nascence\data")
RENEW_S = 1800
MAX_FAILED = 10


def stamp():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def say(*parts):
    print(stamp(), *parts, flush=True)


def pid_alive(pid):
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))   # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        return False
    code = ctypes.c_ulong()
    ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(handle)
    return code.value == 259   # STILL_ACTIVE


def lease(action):
    r = subprocess.run([sys.executable, CLAIMS, "lab", action, "--session", SESSION, "--needs", "cpu,gpu",
                        "--note", "J-5740 reasoning battery night run"], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def live_canary():
    """Newest write time among Du's memory stores (data/memory). The -shm and -wal side files are left out:
    a read-only open of a WAL database may touch them."""
    newest, name = 0.0, ""
    for folder in (LIVE_DATA / "memory",):
        for p in folder.iterdir():
            if p.is_file() and not p.name.endswith(("-shm", "-wal")):
                m = p.stat().st_mtime
                if m > newest:
                    newest, name = m, str(p)
    return {"newest_mtime": newest, "file": name}


def count_rows(path):
    counts = {}
    if path.exists():
        with open(path, encoding="utf-8") as f:
            for r in map(json.loads, filter(str.strip, f)):
                counts[r["arm"]] = counts.get(r["arm"], 0) + 1
    return counts


def status(out):
    rows = count_rows(out / "rows.jsonl")
    total = sum(rows.values())
    print(f"rows: {total} of 900  {rows}")
    info = out / "run_info.json"
    if info.exists():
        d = json.loads(info.read_text(encoding="utf-8"))
        alive = pid_alive(d["pid"])
        print(f"pid {d['pid']} {'ALIVE' if alive else 'not running'}; started {d['started']}; "
              f"stops itself by {d['deadline']}")
        done_here = total - d["rows_at_start"]
        if alive and done_here > 0:
            per = (time.time() - d["started_ts"]) / done_here
            print(f"{per:.0f} s per row this start; about {(900 - total) * per / 3600:.1f} h left at that rate")
    for name in ("DONE", "STOPPED"):
        if (out / name).exists():
            print(name + ":", (out / name).read_text(encoding="utf-8"))
    return 0


def run(a):
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    pid_path = out / "run.pid"
    if pid_path.exists() and pid_alive(pid_path.read_text().strip() or 0):
        raise SystemExit(f"refused: a run is already alive (pid {pid_path.read_text().strip()})")
    pid_path.write_text(str(os.getpid()))
    for name in ("DONE", "STOPPED"):
        if (out / name).exists():
            (out / name).rename(out / f"{name}.before_{int(time.time())}")
    started = time.time()
    deadline = started + a.hours * 3600
    rows_path = out / "rows.jsonl"
    reason, failed = None, []
    try:
        code, text = lease("acquire")
        if code:
            raise RuntimeError(f"lab lease refused: {text}")
        os.environ["LAB_SESSION"] = SESSION
        with urllib.request.urlopen(a.base_url.rstrip("/") + "/v1/models", timeout=30) as r:
            served = [m.get("id") for m in json.load(r).get("data", [])]
        info = {"pid": os.getpid(), "started": stamp(), "started_ts": started,
                "deadline": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(deadline)), "hours": a.hours,
                "rows_at_start": sum(count_rows(rows_path).values()), "served_models": served,
                "code_root": str(harness.CODE_ROOT), "argv": sys.argv}
        (out / "run_info.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
        say("start", json.dumps(info))

        items = harness.load_items()
        h = argparse.Namespace(model=a.model, api="openai", base_url=a.base_url, temperature=0.7, num_ctx=24576,
                               max_tokens=4096, think=False, timeout=600.0, snapshot=a.snapshot)
        settings = {k: getattr(h, k) for k in ("model", "api", "base_url", "temperature", "num_ctx", "max_tokens",
                                               "think", "snapshot")}
        settings["system"], settings["think_user"] = harness.SYSTEM, harness.THINK_USER
        settings["answer_user"] = harness.ANSWER_USER
        settings_path, notes_path = out / "settings.json", out / "notes.json"
        if settings_path.exists() and json.loads(settings_path.read_text(encoding="utf-8")) != settings:
            raise RuntimeError("--out holds a run with other settings")
        settings_path.write_text(json.dumps(settings, indent=1), encoding="utf-8")
        if notes_path.exists():
            notes = json.loads(notes_path.read_text(encoding="utf-8"))
        else:
            before = live_canary()
            say("recall: copying the snapshot and recalling for all 60 items")
            notes = harness.recall_all(a.snapshot, items, out)
            notes_path.write_text(json.dumps(notes, ensure_ascii=False, indent=1), encoding="utf-8")
            after = live_canary()
            (out / "canary.json").write_text(json.dumps({"before": before, "after": after}, indent=1),
                                             encoding="utf-8")
            if after != before:
                raise RuntimeError(f"a live data file changed during recall: {after['file']}")
            say("recall done;", len(notes), "items have notes; live data/ untouched")
        if set(notes) != {it["item_id"] for it in items}:
            raise RuntimeError("notes.json does not cover the 60 items")
        if a.limit_items:
            items = items[:a.limit_items]

        state = {"renewed": time.time()}

        def stop(failed_now):
            nonlocal reason
            if time.time() >= deadline:
                reason = f"time limit of {a.hours} h reached"
            elif (out / "STOP").exists():
                reason = "STOP file found"
            elif len(failed_now) >= MAX_FAILED:
                reason = f"{len(failed_now)} samples failed: {failed_now[-1][1]}"
            elif time.time() - state["renewed"] > RENEW_S:
                code, text = lease("acquire")
                state["renewed"] = time.time()
                if code:
                    reason = f"lab lease refused on renewal: {text}"
            return reason is not None

        for attempt in (1, 2):   # the second pass re-runs samples that failed in the first
            failed = harness.run_rows(items, list(harness.ARMS), notes, rows_path,
                                      lambda seed: harness.make_call(h, seed), stop=stop, samples=a.samples)
            for key, error in failed:
                say("FAILED", *key, error)
            if reason or not failed:
                break
        if not reason and failed:
            reason = f"{len(failed)} samples still failed after two passes; start again to fill them"
    except BaseException as exc:   # SystemExit from harness refusals included: the marker must still be written
        reason = f"{type(exc).__name__}: {exc}"
        say(traceback.format_exc())
    counts = count_rows(rows_path)
    summary = {"ended": stamp(), "rows": counts, "total": sum(counts.values()),
               "hours_run": round((time.time() - started) / 3600, 2)}
    full = not a.limit_items and a.samples is None
    try:
        if reason:
            summary["reason"] = reason
            (out / "STOPPED").write_text(json.dumps(summary, indent=1), encoding="utf-8")
        elif full:
            for name, extra in (("score_arm3_vs_arm2.txt", []),
                                ("score_arm2_vs_arm1.txt", ["--treat", "arm2", "--control", "arm1"])):
                r = subprocess.run([sys.executable, str(HERE / "score.py"), str(rows_path)] + extra,
                                   capture_output=True, text=True)
                (out / name).write_text(r.stdout + r.stderr, encoding="utf-8")
            # one line of json: the read job's file gate counts rows in this file
            (out / "DONE").write_text(json.dumps(summary) + "\n", encoding="utf-8")
        else:
            summary["reason"] = "dry run finished (limited items or samples)"
            (out / "DRY_RUN_OK").write_text(json.dumps(summary, indent=1), encoding="utf-8")
        say("end", json.dumps(summary))
    finally:
        pid_path.unlink(missing_ok=True)
        if a.release_lease:
            say("lease release:", *lease("release"))
    return 1 if reason else 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", required=True)
    r.add_argument("--hours", type=float, default=12.0)
    r.add_argument("--base-url", default="http://127.0.0.1:11433")
    r.add_argument("--model", default="qwen3.5:9b")
    r.add_argument("--snapshot", default=r"C:\Nascence\data\memory\nascence.db",
                   help="read-only source; a copy is made in --out and recall runs on the copy")
    r.add_argument("--limit-items", type=int, default=0, help="dry run: only the first N items")
    r.add_argument("--samples", type=int, default=None, help="dry run: only the first N samples")
    r.add_argument("--release-lease", action="store_true", help="release the J-5740 lab lease when the run ends")
    s = sub.add_parser("status")
    s.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "status":
        return status(Path(a.out).resolve())
    return run(a)


if __name__ == "__main__":
    sys.exit(main())
