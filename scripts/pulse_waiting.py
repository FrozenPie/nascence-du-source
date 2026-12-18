"""Waiting-on-evidence reader for du_pulse.py (F-5642 / S-0338). READ-ONLY.

The pulse used to read live logs but not the things we are WAITING on. This gathers them in one place:
  1. open jobs whose evidence gate is MET but the job is still open  (READY, unread: the headline)
  2. open jobs whose gate is not met: nearest to met first, with have/need
  3. open jobs with a not_before date that is now due
  4. pending-restart manifest: header counts (flags awaiting boot, orphaned flags) read from
     docs/reviews/pending_restart.md, with its age so a stale manifest is visible
  5. liveness_audit.py STALE / NEVER streams (one subprocess, bounded)

Never raises: every part is wrapped; a failed part says so in its own line (INCONCLUSIVE is not an all-clear).
Uses the job-queue skill's own job_gate.gate_status, so the met/unmet verdict is the one the queue itself gives.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(r"C:\Nascence")
JOBQ = ROOT / "docs" / "job_queue.jsonl"
MANIFEST = ROOT / "docs" / "reviews" / "pending_restart.md"
GATE_LIB = Path(r"C:\Users\USER\.claude\skills\job-queue")


def _jobs():
    out = []
    with open(JOBQ, encoding="utf-8") as f:
        for ln in f:
            if ln.strip():
                try:
                    out.append(json.loads(ln))
                except Exception:
                    pass
    return [r for r in out if r.get("status") in ("open", "in_progress")]


def _nb_ts(v):
    if not v:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return datetime.fromisoformat(str(v).replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


def jobs_waiting(now: float) -> dict:
    sys.path.insert(0, str(GATE_LIB))
    import job_gate as G  # the queue's own evaluator
    ready, accruing, due, errs, ungated = [], [], [], 0, 0
    on_boot, later = [], []     # J-6374: reads that need a restart, and dates not reached
    for r in _jobs():
        g = r.get("gate")
        nb = _nb_ts(r.get("not_before"))
        if g:
            try:
                s = G.gate_status(r)
            except Exception:
                errs += 1
                continue
            if s is None:
                continue
            row = (r["id"], (r.get("title") or "")[:70], s.get("have"), s.get("need"), (s.get("note") or "")[:50],
                   r.get("status"))
            # a met gate is not READY while its own not_before date is still in the future (F-5646/F-5648: the
            # live-hours gate counted met, but the real window/event count was not)
            met = bool(s.get("met")) and not (nb and nb > now)
            (ready if met else accruing).append(row)
            if not met and any(g.get(k) for k in ("after_commit", "boot_after", "since_boot")):
                on_boot.append(row)
        else:
            ungated += 1
        if nb and nb <= now:
            due.append((r["id"], (r.get("title") or "")[:70], r.get("status")))
        elif nb and not g:                  # with a gate, the gate decides and not_before is only information
            later.append((r["id"], (r.get("title") or "")[:70], datetime.fromtimestamp(nb).strftime("%m-%d")))

    def frac(x):
        try:
            return float(x[2] or 0) / float(x[3] or 1)
        except Exception:
            return 0.0
    accruing.sort(key=frac, reverse=True)
    return {"ready": ready, "accruing": accruing, "due": due, "gate_errors": errs,
            "on_boot": on_boot, "later": sorted(later, key=lambda x: x[2])}


def manifest_head() -> dict:
    try:
        txt = MANIFEST.read_text(encoding="utf-8")
        age_h = (time.time() - MANIFEST.stat().st_mtime) / 3600
        m = re.search(r"(\d+) listed, (\d+) ORPHANED", txt)
        awaiting = len(re.findall(r"NEW, ON, awaiting boot", txt))
        boot = re.search(r"\*\*Last boot:\*\* ([\d\- :]+)", txt)
        merged = re.search(r"(\d+) commits?, (\d+) groups?", txt)
        return {"age_h": round(age_h, 1), "flags_listed": int(m.group(1)) if m else None,
                "orphaned": int(m.group(2)) if m else None, "awaiting_boot": awaiting,
                "last_boot": boot.group(1).strip() if boot else None,
                "merged_commits": int(merged.group(1)) if merged else None}
    except Exception as e:
        return {"error": repr(e)}


def liveness_bad() -> dict:
    try:
        p = subprocess.run([sys.executable, str(ROOT / "scripts" / "liveness_audit.py")], capture_output=True,
                           timeout=90, cwd=str(ROOT))
        lines = p.stdout.decode("utf-8", "replace").splitlines()
        bad = [l.strip() for l in lines if l.strip().startswith("✗") and "Every NEVER" not in l]
        return {"bad": bad}
    except Exception as e:
        return {"error": repr(e)}


def gather(now: float | None = None) -> dict:
    now = now or time.time()
    d = {}
    for k, fn in (("jobs", lambda: jobs_waiting(now)), ("manifest", manifest_head), ("liveness", liveness_bad)):
        try:
            d[k] = fn()
        except Exception as e:
            d[k] = {"error": repr(e)}
    return d


def render(d: dict) -> tuple[list, list]:
    """(printed lines, flag strings)."""
    L, F = [], []
    j = d.get("jobs", {})
    if "error" in j:
        L.append(f"  jobs: INCONCLUSIVE ({j['error']}) — NOT an all-clear")
        F.append("waiting-on-evidence: job gate check failed — NOT an all-clear")
    else:
        rd, ac, du = j["ready"], j["accruing"], j["due"]
        L.append(f"  gate MET, job still open (READ THESE): {len(rd)}")
        for x in rd[:12]:
            L.append(f"     {x[0]:7} {x[5]:11} {x[1]}  [{x[2]}/{x[3]} {x[4]}]")
        if len(rd) > 12:
            L.append(f"     ... {len(rd) - 12} more (job_queue.py list --ready)")
        L.append(f"  gate not yet met: {len(ac)} (nearest first)")
        for x in ac[:6]:
            L.append(f"     {x[0]:7} {x[2]}/{x[3]}  {x[1]}  [{x[4]}]")
        L.append(f"  not_before due: {len(du)}" + ("" if not du else "  " + ", ".join(x[0] for x in du[:10])))
        ob, lt = j.get("on_boot", []), j.get("later", [])
        L.append(f"  reads that count only from a restart (unmet): {len(ob)}")
        for x in ob:
            L.append(f"     {x[0]:7} {x[2]}/{x[3]}  {x[1]}  [{x[4]}]")
        L.append(f"  not_before still ahead: {len(lt)}")
        for x in lt:
            L.append(f"     {x[0]:7} {x[2]}  {x[1]}")
        if j["gate_errors"]:
            L.append(f"  gate evaluation errors: {j['gate_errors']}")
        if rd:
            F.append(f"evidence waiting: {len(rd)} job(s) have a MET gate and are still open (unread evidence)")
        if du:
            F.append(f"not_before due: {len(du)} job(s) past their date")
    m = d.get("manifest", {})
    if "error" in m:
        L.append(f"  pending-restart manifest: INCONCLUSIVE ({m['error']})")
    else:
        L.append(f"  pending-restart manifest: last boot {m.get('last_boot')} · {m.get('merged_commits')} commit(s) merged since · "
                 f"{m.get('awaiting_boot')} flag(s) flipped ON awaiting boot · {m.get('orphaned')}/{m.get('flags_listed')} "
                 f"flags ORPHANED · manifest age {m.get('age_h')}h (regen: scripts/pending_restart_manifest.py)")
        if (m.get("age_h") or 0) > 24:
            F.append(f"pending-restart manifest is {m['age_h']}h old — regenerate before trusting its boot state")
    lv = d.get("liveness", {})
    if "error" in lv:
        L.append(f"  liveness_audit: INCONCLUSIVE ({lv['error']})")
    else:
        L.append(f"  liveness_audit STALE/NEVER-looking streams: {len(lv['bad'])}")
        for b in lv["bad"][:8]:
            L.append(f"     {b[:120]}")
    return L, F
