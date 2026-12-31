"""Hermetic test for scripts/pending_restart_manifest.py: temp git repo + fake log + fake ledgers.
Never touches the live tree; the report goes to a temp path."""
from __future__ import annotations
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); import _hermetic_data; _hermetic_data.install()  # J-3789

import json
import os
import subprocess
import tempfile
import time
from datetime import datetime
from pathlib import Path

sys_path = str(Path(__file__).resolve().parent)
if sys_path not in _s.path:
    _s.path.insert(0, sys_path)
import pending_restart_manifest as pm  # noqa: E402

fails = []


def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c:
        fails.append(n)


tmp = Path(tempfile.mkdtemp(prefix="prm_"))
repo = tmp / "repo"
(repo / "core").mkdir(parents=True)
(repo / "nodes").mkdir()
(repo / "data").mkdir()
(repo / "docs").mkdir()
now = time.time()
boot = now - 3 * 86400


def sh(*args, when=None):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    if when:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = f"{int(when)} +0000"
    subprocess.run(["git", "-C", str(repo), *args], env=env, check=True, capture_output=True)


def commit(msg, when):
    sh("add", "-A")
    sh("commit", "-q", "-m", msg, when=when)


def stamp(t):
    return datetime.fromtimestamp(t).strftime("%Y-%m-%d %H:%M:%S,000")


sh("init", "-q")
flags = ("ORPHANED_SHADOW = False   # shadow, restart-gated\nOWNED_SHADOW = False\nFOO_SHADOW = False\n"
         "PLAIN_LIMIT = False\n"
         # J-5051 fixture: every false-ORPHANED class the D-0998 filter has to cut
         '"""Module text. Kill switch:\nDOCSTRING_SHADOW = False or the env var.\n"""\n'
         "import os, json\n"
         "LANE_PAUSED = False   # rollback switch, restart-gated\n"
         "LIVE = False\n"
         "UNREAD_LIVE = False\n"
         "# Flip True to restore prior behaviour.\n"
         "OLDWAY_ENABLED = False\n"
         "HOT_RENDER = False   # shadow. Hot override: life_flags.json hot_render\n"
         "COLD_RENDER = False   # shadow. Hot override: life_flags.json cold_render\n"
         'ENVON_SHADOW = os.environ.get("NASCENCE_ENVON_SHADOW", "0") == "1"\n'
         'ENVOFF_SHADOW = os.environ.get("NASCENCE_ENVOFF_SHADOW", "0") == "1"\n'
         'DEFAULTON_SHADOW = os.environ.get("NASCENCE_DEFAULTON_SHADOW", "1") != "0"\n'
         "def mark_live():\n    global LIVE\n    LIVE = True\n"
         "def use():\n    return (ORPHANED_SHADOW, OWNED_SHADOW, FOO_SHADOW, LANE_PAUSED, LIVE, OLDWAY_ENABLED, HOT_RENDER,\n"
         "            COLD_RENDER, ENVON_SHADOW, ENVOFF_SHADOW, DEFAULTON_SHADOW)\n"
         "def hand():\n    return os.environ.get('NASCENCE_HAND', '') == 'live'\n")
(repo / "data" / "life_flags.json").write_text(json.dumps({"hot_render": True, "cold_render": False, "loose_key": True}), encoding="utf-8")
(repo / "Panel.ps1").write_text("x\n", encoding="utf-8")
(repo / "config").mkdir(exist_ok=True)
(repo / pm.SWITCHES).write_text('NASCENCE_ENVON_SHADOW=1\nNASCENCE_HAND=live\n'
                             '# NASCENCE_COMMENTED=1\nNASCENCE_MODEL_DIR=some/dir\n', encoding="utf-8")
(repo / "core" / "a.py").write_text(flags, encoding="utf-8")
commit("J-1001 old work before the boot", boot - 86400)
(repo / "nodes" / "n.py").write_text("X = 1\n", encoding="utf-8")
commit("J-2002 first change after boot", boot + 3600)
(repo / "nodes" / "n.py").write_text("X = 2\n", encoding="utf-8")
commit("J-2002 second change after boot", boot + 7200)
(repo / "core" / "a.py").write_text(flags.replace("FOO_SHADOW = False", "FOO_SHADOW = True"), encoding="utf-8")
commit("J-3003 flip FOO_SHADOW on", boot + 9000)
(repo / "core" / "b.py").write_text("Y = 1\n", encoding="utf-8")
commit("no job id here", boot + 9500)
(repo / "core" / "c.py").write_text("def use():\n    return BORN_OFF_SHADOW, RELATE_ENABLED, RELATE_PAUSED\nBORN_OFF_SHADOW = False\n"
                                    "RELATE_ENABLED = False\nRELATE_PAUSED = True\n", encoding="utf-8")
commit("J-4004 add a flag that ships off", boot + 9600)
(repo / pm.SWITCHES).write_text((repo / pm.SWITCHES).read_text(encoding="utf-8") + 'NASCENCE_LATE=1\n', encoding="utf-8")
commit("J-4005 set a new env flag in the panel", boot + 9700)

(repo / "data" / "nascence.log").write_text(
    f"{stamp(boot - 5*86400)} [nascence.main] Identity loaded: OLD\n"
    f"{stamp(boot)} [nascence.main] Identity loaded: NEW\n"
    f"{stamp(now - 3600)} [nascence.main] Nascence shutting down.\n", encoding="utf-8")

(repo / "data" / "ev.jsonl").write_text(
    "".join(json.dumps({"ts": boot + 100 * i}) + "\n" for i in range(1, 4)) + json.dumps({"ts": boot - 99999}) + "\n",
    encoding="utf-8")


def job(i, status="open", plan="p", title="t", gate=None, nb=None, briefing=""):
    return {"id": i, "title": title, "briefing": briefing, "plan": plan, "status": status, "gate": gate, "not_before": nb}


jobs = [
    job("J-10", title="read FOO_SHADOW rows", gate={"file": "data/ev.jsonl", "rows": 3, "since_boot": True, "since_ts": boot}),
    job("J-11", title="wait for restart", gate={"file": "data/ev.jsonl", "rows": 3, "since_boot": True}),
    job("J-12", title="slow accrual", gate={"file": "data/ev.jsonl", "rows": 50, "since_boot": True, "since_ts": boot}),
    job("J-13", title="turn on OWNED_SHADOW", briefing="flip it at the restart"),
    job("J-14", status="done", title="FOO_SHADOW done job ignored"),
    job("J-15", title="future dated", nb="2999-01-01T00:00:00+00:00"),
]
(repo / "docs" / "job_queue.jsonl").write_text("".join(json.dumps(j) + "\n" for j in jobs), encoding="utf-8")
(repo / "docs" / "decisions.jsonl").write_text("", encoding="utf-8")

out = tmp / "report.md"
rc = pm.main(["--root", str(repo), "--out", str(out)])
rep = out.read_text(encoding="utf-8")
print(rep)

check("exit 0 and report written to the redirected path", rc == 0 and out.exists())
check("boot is the LAST Identity loaded line", "Identity loaded: NEW" in rep and "Boots in log: 2" in rep)
check("Du shown DOWN (shutdown line after boot)", "Du is DOWN" in rep)
check("pre-boot commit J-1001 excluded", "**J-1001**" not in rep)
check("J-2002 grouped into one entry with 2 commits", "**J-2002** (2 commit(s)" in rep)
check("J-3003 group carries its flag flip", "**J-3003**" in rep and "FOO_SHADOW +True" in rep)
check("commit with no job id grouped under (no job id)", "**(no job id)**" in rep)
check("ORPHANED_SHADOW flagged ORPHANED", "| `ORPHANED_SHADOW` |" in rep and
      [l for l in rep.splitlines() if "`ORPHANED_SHADOW`" in l][0].endswith("ORPHANED (no open job or decision names it) |"))
check("OWNED_SHADOW owned by J-13, not orphaned", "owned: J-13" in [l for l in rep.splitlines() if "`OWNED_SHADOW`" in l][0])
check("FOO_SHADOW listed as flipped on, awaiting boot, owned by J-10 only (done job ignored)",
      "FLIPPED ON, awaiting boot | owned: J-10 |" in rep)
check("non-gate boolean PLAIN_LIMIT not listed", "PLAIN_LIMIT" not in rep)
sec3 = rep.split("## 3.")[1]
ready = sec3.split("### READY")[1].split("###")[0]
wait = sec3.split("### WAITING ON BOOT")[1].split("###")[0]
accr = sec3.split("### ACCRUING")[1]
check("J-10 READY (3 of 3 rows since boot)", "J-10 3/3" in ready)
check("J-11 WAITING ON BOOT (since_boot gate, Du down)", "J-11" in wait)
check("J-12 ACCRUING", "J-12 3/50" in accr)
sec_date = sec3.split("### WAITING ON DATE")[1].split("###")[0]
check("not_before in the future -> WAITING ON DATE", "J-15" in sec_date)
check("summary counts", "orphaned=4" in pm.build(repo)[1] and "ready=1" in pm.build(repo)[1])

# ---- J-5051: the D-0998 filter
def row(name):
    hit = [l for l in rep.splitlines() if l.startswith(f"| `{name}` |")]
    return hit[0] if hit else ""


sec2 = rep.split("## 2.")[1].split("### 2a.")[0]
sec2a = rep.split("### 2a.")[1].split("### 2b.")[0]
sec2b = rep.split("### 2b.")[1].split("### 2c.")[0]
sec2c = rep.split("### 2c.")[1].split("## 3.")[0]
check("a flag named only inside a docstring is not listed anywhere", "DOCSTRING_SHADOW" not in rep)
check("hot key true -> the flag is LIVE: absent from the OFF table, shown in 2b", "HOT_RENDER" not in sec2 and "HOT_RENDER" not in sec2a
      and "| `hot_render` | ON | `HOT_RENDER` in `core/a.py` (code default False) |" in sec2b)
check("hot key false -> still listed OFF and ORPHANED", "OFF (hot key) | ORPHANED" in row("COLD_RENDER"))
check("hot key with no constant is still shown in 2b", "| `loose_key` | ON |" in sec2b)
check("env flag the panel sets on is not listed OFF", "ENVON_SHADOW` | `core" not in sec2 + sec2a)
check("env flag left at an off default is listed OFF (env default)", "OFF (env default) | ORPHANED" in row("ENVOFF_SHADOW"))
check("env flag whose default is on is not listed", "DEFAULTON_SHADOW" not in rep)
check("pause switch set aside, not ORPHANED", "LANE_PAUSED" not in sec2 and "rollback or pause switch" in row("LANE_PAUSED"))
check("mark_live run-time switch set aside", "`LIVE`" not in sec2 and "run-time switch: mark_live()" in row("LIVE"))
check("declared-only flag set aside", "UNREAD_LIVE" not in sec2 and "declared only" in row("UNREAD_LIVE"))
check("flag whose comment says off on purpose set aside", "OLDWAY_ENABLED" not in sec2 and "off on purpose" in row("OLDWAY_ENABLED"))
check("flag covered by a sibling pause that is on is set aside",
      "RELATE_ENABLED" not in sec2 and "paused: RELATE_PAUSED" in row("RELATE_ENABLED"))
check("a flag committed off is NEW, OFF and ORPHANED, never FLIPPED OFF",
      "NEW, OFF | ORPHANED" in row("BORN_OFF_SHADOW") and "FLIPPED OFF" not in rep)
check("panel env flag listed in 2c with its reader, unread", "`NASCENCE_HAND` | ON (live)" in sec2c and "core/a.py:" in row("NASCENCE_HAND")
      and row("NASCENCE_HAND").endswith("UNREAD (no open job names it) |"))
check("panel env line added after the boot is awaiting boot", "SET since the boot, awaiting boot" in row("NASCENCE_LATE"))
check("panel env line from before the boot reads as live at the last boot", "LIVE at the last boot" in row("NASCENCE_HAND"))
check("commented-out panel line ignored; a path value is a setting", "NASCENCE_COMMENTED" not in rep and "setting (a path" in row("NASCENCE_MODEL_DIR"))
check("summary carries the new counts", "set_aside=5" in pm.build(repo)[1] and "hot_keys=3" in pm.build(repo)[1] and "env_flags=4" in pm.build(repo)[1])
check("nothing but the report was written into the repo", not (repo / "docs" / "reviews").exists())

# ---- J-5621: env override of a False constant, and a flag a closed ruling holds off
(repo / "core" / "d.py").write_text(
    "import os\nBACK_ON = False\nCAP_ON = False\n"
    "def a():\n    return bool(BACK_ON) or os.environ.get('NASCENCE_ENVON_SHADOW', '0').strip().lower() in ('1', 'true')\n"
    "def b():\n    return CAP_ON or os.environ.get('NASCENCE_UNSET', '0') == '1'\n", encoding="utf-8")
(repo / "core" / "felt_recall.py").write_text("FELT_RECALL_LIVE = False\ndef f():\n    return FELT_RECALL_LIVE\n", encoding="utf-8")


def j5621(decision):
    (repo / "docs" / "decisions.jsonl").write_text(json.dumps(decision) + "\n", encoding="utf-8")
    txt = pm.build(repo)[0]
    main_tbl = txt.split("## 2.")[1].split("### 2a.")[0]
    return txt, {n: next((l for l in main_tbl.splitlines() if l.startswith(f"| `{n}` |")), "")
                 for n in ("BACK_ON", "CAP_ON", "FELT_RECALL_LIVE")}


txt, r = j5621({"id": "D-0908", "ruling": "stays off", "question": "q"})
check("env override the panel turns on is not listed OFF", r["BACK_ON"] == "")
check("env override shown LIVE in 2c", "LIVE at the last boot" in
      (line := next(l for l in txt.split("### 2c.")[1].splitlines() if l.startswith("| `NASCENCE_ENVON_SHADOW`")))
      and "turns on `BACK_ON`" in line)
check("env override the panel does not set stays OFF and ORPHANED", "ORPHANED" in r["CAP_ON"])
check("ruled-off flag shows its decision id", r["FELT_RECALL_LIVE"].endswith("| ruled off: D-0908 |"))
check("superseded ruling does not cover the flag",
      "ORPHANED" in j5621({"id": "D-0908", "ruling": "off", "superseded_by": "D-1"})[1]["FELT_RECALL_LIVE"])
check("unruled decision does not cover the flag",
      "ruled off" not in j5621({"id": "D-0908", "question": "q"})[1]["FELT_RECALL_LIVE"])

# J-6149: an audit disposition with no decision prints its finding id, marked as not a ruling
(repo / "core" / "curiosity_writeahead.py").write_text("WRITE_AHEAD_LIVE = False\ndef f():\n    return WRITE_AHEAD_LIVE\n",
                                                      encoding="utf-8")


def j6149():
    txt, summ = pm.build(repo)
    main_tbl = txt.split("## 2.")[1].split("### 2a.")[0]
    return next((l for l in main_tbl.splitlines() if l.startswith("| `WRITE_AHEAD_LIVE` |")), ""), summ


line, before = j6149()
check("audited flag with no finding in the ledger stays ORPHANED", "ORPHANED" in line)
(repo / "docs" / "findings.jsonl").write_text(json.dumps({"id": "F-6870", "claim": "c"}) + "\n", encoding="utf-8")
line, after = j6149()
check("audited flag shows its finding id and says it is not a ruling",
      line.endswith("| audit F-6870, not a ruling: shadow stays off |") and "ruled off" not in line)
n_orphaned = lambda s: int(s.split("orphaned=")[1].split()[0])
check("audited flag leaves the ORPHANED count", n_orphaned(after) == n_orphaned(before) - 1)

# missing log: honest, fail-open
(repo / "data" / "nascence.log").unlink()
txt, summ = pm.build(repo)
check("no log -> boot UNKNOWN and section 1 empty", "Boot time:** UNKNOWN" in txt and "commits=0" in summ)

# J-6114: gates are counted by job-queue's job_gate, so its operators, plain logs and units count here too
jroot = tmp / "jg"
(jroot / "data").mkdir(parents=True)
(jroot / "data" / "ops.jsonl").write_text(
    "".join(json.dumps(r) + "\n" for r in [{"ts": 100, "k": "alpha-1", "n": 5, "a": {"b": "x"}},
                                          {"ts": 101, "k": "alpha-2", "n": 1, "a": {"b": "x"}},
                                          {"ts": 102, "k": "beta", "n": 9, "a": {"b": "y"}}]), encoding="utf-8")
(jroot / "data" / "plain.log").write_text("2026-12-01 10:00:00 hit one\n2026-12-01 10:00:01 miss\n2026-12-01 10:00:02 hit two\n",
                                          encoding="utf-8")


def have(since=None, file="data/ops.jsonl", **g):
    return pm.count_rows(jroot, dict(g, file=file), since)


check("J-6114 key~=substr", have(match=["k~=alpha"]) == 2)
check("J-6114 key>=N", have(match=["n>=5"]) == 2)
check("J-6114 dotted path", have(match=["a.b=x"]) == 2)
check("J-6114 key=value and since", have(101, match=["k!=None"]) == 2)
check("J-6114 plain log with ~=", have(file="data/plain.log", match=["~=hit"]) == 2)
check("J-6114 declared unit counts distinct values", have(unit="a.b") == 2)
check("J-6114 missing file is 0", have(file="data/none.jsonl") == 0)

print("\nFAILED: " + ", ".join(fails) if fails else "\nALL PASSED")
raise SystemExit(1 if fails else 0)
