"""Pending-restart manifest (D-0998, plan docs/staged/pending_restart_manifest.md).

READ-ONLY. One report of everything built but not live until Du's next boot:
  1. commits touching core/ or nodes/ since the last boot, grouped by the J-id in the commit message;
  2. gating flags (module-level NAME = True/False, found by AST so docstrings and comments never match):
     currently off, or flipped since the boot and so not live yet, matched to the open jobs/decisions that
     name them (no owner -> ORPHANED). J-5051 (D-0998 filter): a flag whose hot key in data/life_flags.json
     is true is LIVE, a flag built from an env var takes the value config/du_switches.env sets, and
     rollback/pause switches, run-time switches (mark_live), declared-only names and flags whose own
     comment says they are off on purpose are set aside in their own table, never counted ORPHANED;
     2b lists the hot keys and 2c the env flags the switches file sets. J-5621: a constant that its own module
     ORs with an env var (`NAME or os.environ.get(...)`) is LIVE when the panel turns that var on, and a flag in
     RULED_OFF whose decision is closed and not superseded prints that id instead of ORPHANED. J-6149: a flag in
     AUDITED_OFF (looked at by an audit, no decision) prints the finding id, marked as not a ruling, while that
     finding is in docs/findings.jsonl;
  3. open gated jobs: READY (evidence gate met, job still open), WAITING ON BOOT, or ACCRUING.

Boot time = the last 'Identity loaded' line of data/nascence.log (D-0998 ruling 3). ORPHANED only prints,
it never files a job (ruling 2). Stdlib + git only, plus job-queue's job_gate.py for gate counting (J-6114); never imports core; writes only the --out file.

    python scripts/pending_restart_manifest.py [--root C:/Nascence] [--out docs/reviews/pending_restart.md]
"""
from __future__ import annotations

import argparse
import ast
import importlib.util
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

BOOT_RE = re.compile(r"Identity loaded")
STOP_RE = re.compile(r"Nascence shutting down")
LOG_TS = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)")
JID = re.compile(r"\bJ-\d{3,5}\b")
FLAG = re.compile(r"^([A-Z][A-Z0-9_]{3,})\s*(?::\s*bool\s*)?=\s*(True|False)\b(.*)$")
# a flag is a gate, not any boolean constant, when its name or trailing comment says so
GATE_NAME = re.compile(r"SHADOW|CONSEQUENCE|ENABLED|_ON$|_LIVE$|^LIVE$|^ENABLE|FLAG|ACTIVE|^RENDER$")
GATE_NOTE = re.compile(r"restart|shadow|default off|flag off|\bOFF\b|founder", re.I)
# J-5051: False is the normal state of a rollback or pause switch, so "off" is not "built and waiting"
PAUSE_NAME = re.compile(r"PAUSED?$|_PAUSE_|ROLLBACK|KILL_?SWITCH|DISABLED?$")
# the flag's own comment says the off state is on purpose (a superseded or founder-switched-off path)
DELIBERATE_OFF = re.compile(r"superseded|switched off|deliberate(?:ly)? off|retired|restore (?:the |exact )?prior behaviou?r"
                            r"|\bOFF \d{4}-\d\d-\d\d", re.I)
HOT_FILE = "data/life_flags.json"
HOT_NOTE = re.compile(r"life_flags(?:\.json)?[\s\"'{:]*([a-z][a-z0-9_]+)")
SWITCHES = "config/du_switches.env"
PANEL = "Nascence_Control_Panel.ps1"      # where the switches lived before; read from git history only
# one switch line: `NAME=value` in the switches file, `$env:NAME = "value"` in the old panel
SWITCH_LINE = re.compile(r"^\s*(?:\$env:)?(NASCENCE_[A-Z0-9_]+)\s*=\s*[\"']?([^\"'#\r\n]*)")
ENV_GET = re.compile(r"environ\.get\(\s*[\"']([A-Z0-9_]+)[\"']\s*(?:,\s*[\"']([^\"']*)[\"'])?\s*\)(.*)$")
ENV_OFF = ("", "0", "off", "false", "no", "none")
# J-5621: flags a closed ruling holds off. Listed by hand: a ruling's polarity cannot be read from its text (D-1266
# keeps some flags off and lets another be turned on). A row counts only while its decision is ruled and not superseded.
RULED_OFF = {
    ("core/done_when.py", "DONE_WHEN_SECOND_CALL_LIVE"): "D-0915",
    ("core/felt_recall.py", "FELT_RECALL_LIVE"): "D-0908",
    ("core/tag_capture_shadow.py", "TAG_CAPTURE_SHADOW"): "D-0525",
    ("core/transport_manager.py", "TRANSPORT_LIVE"): "D-0294",
    ("core/weather_climatology.py", "WEATHER_CLIMATOLOGY_ENABLED"): "D-1266",
    ("core/shore_tideline_term.py", "TIDELINE_FIELD_TERM"): "D-1266",
    ("core/world_objects.py", "KING_TIDE_GATE_ENABLED"): "D-1266",
    ("core/schema.py", "TENSION_JUDGE_RESOLVES_SHADOW"): "D-1505",
    ("core/chapter_descent_shadow.py", "CHAPTER_DESCENT_SHADOW"): "D-1277",
    ("core/memory/store.py", "LOD_RETRIEVAL_SHADOW"): "D-1294",
    ("core/schema.py", "EMOTION_CURIOSITY_SHADOW"): "D-1394",
}
# J-6149: flags an audit looked at and left off, with no decision behind them. This is an agent's disposition, never a
# ruling: it prints the finding id and says so. A decision, once there is one, belongs in RULED_OFF instead.
AUDITED_OFF = {
    ("core/curiosity_writeahead.py", "WRITE_AHEAD_LIVE"): ("F-6870", "shadow stays off"),
    ("core/schema.py", "CRITIC_INTERNAL_SHADOW_ALONGSIDE"): ("F-6870", "shadow stays off"),
    ("core/schema.py", "DECOMPOSED_CRITIC_INTERNAL_FRAMING_ON"): ("F-6870", "shadow stays off"),
    ("core/transport_nudge_shadow.py", "NUDGE_LIVE"): ("F-6870", "shadow stays off"),
    ("core/unified_inference.py", "ENABLE_UNIFIED_INFERENCE"): ("F-6870", "shadow stays off"),
}
HEARTBEAT = "data/sleep_pressure_log.jsonl"
JOB_GATE = Path.home() / ".claude" / "skills" / "job-queue" / "job_gate.py"


def git(root: Path, *args: str) -> str:
    try:
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, timeout=120)
        return r.stdout.decode("utf-8", "replace")
    except Exception:
        return ""


def jsonl(path: Path) -> list[dict]:
    out = []
    try:
        for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                row = json.loads(ln)
                if isinstance(row, dict):
                    out.append(row)
            except Exception:
                continue
    except OSError:
        pass
    return out


# ---------------------------------------------------------------- boot time from the log
def read_boots(log: Path):
    """(boot epochs oldest-first, last boot line text, du_running). Local-time log stamps."""
    boots, last_stop, last_line, cur = [], None, "", None
    if not log.exists():
        return boots, "", False
    with open(log, "rb") as f:
        for raw in f:
            if b"Identity loaded" not in raw and b"shutting down" not in raw:
                continue
            ln = raw.decode("utf-8", "replace")
            m = LOG_TS.match(ln)
            if not m:
                continue
            t = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S").timestamp()
            if BOOT_RE.search(ln):
                boots.append(t)
                last_line = ln.strip()[:120]
                cur = t
            elif STOP_RE.search(ln) and cur is not None and t >= cur:
                last_stop = t
    running = bool(boots) and (last_stop is None or last_stop < boots[-1])
    return boots, last_line, running


# ---------------------------------------------------------------- section 1 + flag flips
def commits_since(root: Path, since: float):
    """[(sha, epoch, subject, body, [files], [(file, name, old, new)])] oldest-first, core/nodes only."""
    pre = datetime.fromtimestamp(since - 86400).strftime("%Y-%m-%d %H:%M:%S")
    out = git(root, "log", "--reverse", "--no-color", "-p", "--unified=0", f"--since={pre}",
              "--format=@@C@@%H\x1f%ct\x1f%s\x1f%b\x1e", "--", "core", "nodes")
    res = []
    for chunk in out.split("@@C@@")[1:]:
        head, _, diff = chunk.partition("\x1e")
        parts = head.split("\x1f")
        if len(parts) < 4 or not parts[1].strip().isdigit() or int(parts[1]) < since:
            continue
        files, flips, cur = [], [], None
        for ln in diff.splitlines():
            if ln.startswith("diff --git"):
                cur = ln.rsplit(" b/", 1)[-1]
                files.append(cur)
            elif cur and ln[:1] in "+-" and ln[:3] not in ("+++", "---"):
                m = FLAG.match(ln[1:])
                if m:
                    flips.append((cur, m.group(1), ln[0], m.group(2)))
        res.append((parts[0][:8], int(parts[1]), parts[2], parts[3], files, flips))
    return res


def net_flips(commits):
    """{(file, name): [old, new]} over the window; old None => flag is new."""
    net = {}
    for _sha, _t, _s, _b, _f, flips in commits:
        for fn, name, sign, val in flips:
            e = net.setdefault((fn, name), [None, None])
            if sign == "-" and e[0] is None:
                e[0] = val
            if sign == "+":
                e[1] = val
    return {k: v for k, v in net.items() if v[1] is not None and v[0] != v[1]}


def _env_truth(var_default, tail: str, env: dict, var: str):
    """Value of `os.environ.get(VAR, default)<tail>` under the switches file's env. None = not a recognised form."""
    v = env.get(var, var_default or "")
    t = tail
    for meth in (".strip()", ".lower()"):
        if meth in t:
            v = v.strip() if meth == ".strip()" else v.lower()
            t = t.replace(meth, "")
    t = t.split("#", 1)[0].strip()
    m = re.match(r"^(!=|==)\s*[\"']([^\"']*)[\"']$", t)
    if m:
        return (v != m.group(2)) if m.group(1) == "!=" else (v == m.group(2))
    m = re.match(r"^(not\s+in|in)\s*\(([^)]*)\)$", t)
    if m:
        inside = v in re.findall(r"[\"']([^\"']*)[\"']", m.group(2))
        return (not inside) if m.group(1).startswith("not") else inside
    return None


def _comment_block(lines: list[str], i: int) -> str:
    """The flag's own comment: its trailing comment, the comment lines directly above it, and the indented
    continuation comment lines directly below it. i is the 1-based line of the assignment."""
    out = [lines[i - 1].partition("#")[2]]
    j = i - 2
    while j >= 0 and i - 2 - j < 6 and lines[j].startswith("#"):
        out.append(lines[j])
        j -= 1
    j = i
    while j < len(lines) and j - i < 6 and lines[j][:1] in (" ", "\t") and lines[j].lstrip().startswith("#"):
        out.append(lines[j])
        j += 1
    return " ".join(out)


def read_panel_env(root: Path) -> dict:
    """{VAR: (value, line)} for every uncommented `NASCENCE_X=v` line of the switches file."""
    env = {}
    try:
        for i, ln in enumerate((root / SWITCHES).read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            m = SWITCH_LINE.match(ln)
            if m:
                env[m.group(1)] = (m.group(2).strip(), i)
    except OSError:
        pass
    return env


def panel_env_since(root: Path, since) -> set:
    """Env var names whose switch line was added or changed by a commit after the boot. A line a commit only moved (out
    of the panel into the switches file, same value) is not a change."""
    if since is None:
        return set()
    pre = datetime.fromtimestamp(since - 86400).strftime("%Y-%m-%d %H:%M:%S")
    out = git(root, "log", "--no-color", "-p", "--unified=0", f"--since={pre}", "--format=@@C@@%ct", "--", SWITCHES, PANEL)
    names = set()
    for chunk in out.split("@@C@@")[1:]:
        head, _, diff = chunk.partition("\n")
        if not head.strip().isdigit() or int(head) < since:
            continue
        pairs = {"+": set(), "-": set()}
        for ln in diff.splitlines():
            m = SWITCH_LINE.match(ln[1:]) if ln[:1] in pairs and ln[:3] not in ("+++", "---") else None
            if m:
                pairs[ln[:1]].add((m.group(1), m.group(2).strip()))
        names.update(name for name, _value in pairs["+"] - pairs["-"])
    return names


def read_hot(root: Path) -> dict:
    try:
        d = json.loads((root / HOT_FILE).read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def env_overrides(tree, names, env: dict) -> dict:
    """{NAME: (VAR, on under the panel env)} for `NAME or os.environ.get("NASCENCE_X", d) ...` (bool(NAME) too)."""
    out = {}
    for node in ast.walk(tree):
        if not (isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or)):
            continue
        consts, envs = [], []
        for v in node.values:
            if isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "bool" and len(v.args) == 1:
                v = v.args[0]
            if isinstance(v, ast.Name):
                consts += [v.id] if v.id in names else []
                continue
            m = ENV_GET.search(ast.unparse(v))
            if m and m.group(1).startswith("NASCENCE_"):
                truth = _env_truth(m.group(2), m.group(3), env, m.group(1))
                if truth is not None:
                    envs.append((m.group(1), truth))
        for name in consts:
            for var, truth in envs:
                if truth or name not in out:
                    out[name] = (var, truth)
    return out


def ruled_off(rel: str, name: str, decisions: list[dict]):
    did = RULED_OFF.get((rel, name))
    for r in decisions:
        if did and r.get("id") == did and r.get("ruling") and not r.get("superseded_by") and r.get("status") != "superseded":
            return did
    return None


def audited_off(rel: str, name: str, findings: set):
    fid, what = AUDITED_OFF.get((rel, name), (None, None))
    return f"audit {fid}, not a ruling: {what}" if fid in findings else None


def scan_flags(root: Path, env: dict | None = None):
    """Gating flags in core/ and nodes/ (working tree), found by AST so a docstring or comment never matches.

    Returns (found, info):
      found {(relfile, name): (value, line, note)}   value is the code default, or for a flag built from
                                                     os.environ.get(...) its value under the switches file's env
      info  {"bools": every module-level bool/env constant (relfile, name), "hot": {(rel, name): key},
             "runtime": {(rel, name): func}, "block": {(rel, name): comment text}, "reads": {name: count},
             "env_flag": {(rel, name): VAR}, "env_readers": {VAR: [rel:line]}, "key_files": {hot key: [rel]}}
    """
    env = {k: v[0] for k, v in (env or {}).items()}
    hot_keys = set(read_hot(root))
    found, info = {}, {"bools": set(), "hot": {}, "runtime": {}, "block": {}, "reads": {}, "env_flag": {},
                       "env_readers": {}, "key_files": {}, "paused": {}, "env_override": {}}
    for d in ("core", "nodes"):
        for p in sorted((root / d).rglob("*.py")):
            try:
                text = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            rel = p.relative_to(root).as_posix()
            lines = text.splitlines()
            for i, ln in enumerate(lines, 1):
                if "NASCENCE_" in ln and ("environ" in ln or "_flag(" in ln):
                    for m in re.finditer(r"[\"'](NASCENCE_[A-Z0-9_]+)[\"']", ln):
                        info["env_readers"].setdefault(m.group(1), []).append(f"{rel}:{i}")
            for k in hot_keys:
                if f'"{k}"' in text or f"'{k}'" in text:
                    info["key_files"].setdefault(k, []).append(rel)
            try:
                tree = ast.parse(text)
            except (SyntaxError, ValueError):
                tree = None
            local = {}
            if tree is None:           # unparseable file: fall back to the old line match (fail-open)
                for i, ln in enumerate(lines, 1):
                    m = FLAG.match(ln)
                    if m:
                        local[m.group(1)] = (m.group(2), i)
                        info["reads"][m.group(1)] = info["reads"].get(m.group(1), 0) + 1
            else:
                for node in tree.body:
                    tgt = val = None
                    if isinstance(node, ast.Assign) and len(node.targets) == 1:
                        tgt, val = node.targets[0], node.value
                    elif isinstance(node, ast.AnnAssign) and node.value is not None:
                        tgt, val = node.target, node.value
                    if not isinstance(tgt, ast.Name) or not re.fullmatch(r"[A-Z][A-Z0-9_]{3,}", tgt.id):
                        continue
                    if isinstance(val, ast.Constant) and isinstance(val.value, bool):
                        local[tgt.id] = (str(val.value), node.lineno)
                    else:
                        m = ENV_GET.search(lines[node.lineno - 1]) if node.lineno == node.end_lineno else None
                        truth = _env_truth(m.group(2), m.group(3), env, m.group(1)) if m else None
                        if truth is not None:
                            local[tgt.id] = (str(truth), node.lineno)
                            info["env_flag"][(rel, tgt.id)] = m.group(1)
                for name, ov in env_overrides(tree, local, env).items():
                    info["env_override"][(rel, name)] = ov
                for node in ast.walk(tree):
                    if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                        info["reads"][node.id] = info["reads"].get(node.id, 0) + 1
                    elif isinstance(node, ast.Attribute):
                        info["reads"][node.attr] = info["reads"].get(node.attr, 0) + 1
                    elif isinstance(node, ast.Constant) and isinstance(node.value, str) \
                            and re.fullmatch(r"[A-Z][A-Z0-9_]{3,}", node.value):
                        info["reads"][node.value] = info["reads"].get(node.value, 0) + 1   # getattr(mod, "NAME")
                    elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        glob = {n for g in ast.walk(node) if isinstance(g, ast.Global) for n in g.names}
                        stored = {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
                        loaded = {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
                        gets = {c.args[0].value for c in ast.walk(node)
                                if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr == "get"
                                and c.args and isinstance(c.args[0], ast.Constant) and isinstance(c.args[0].value, str)}
                        for name in local:
                            if name in glob and name in stored:
                                info["runtime"][(rel, name)] = node.name
                            if name in loaded and len(gets) == 1 and "life_flags" in text:
                                info["hot"].setdefault((rel, name), next(iter(gets)))
            for name, (val, i) in local.items():
                info["bools"].add((rel, name))
                if name.endswith("_PAUSED") and val == "True":      # a pause that is ON covers its sibling flags
                    info["paused"][(rel, name[:-len("_PAUSED")])] = name
                raw = lines[i - 1].partition("#")[2]
                hm = HOT_NOTE.search(raw)
                if hm:
                    info["hot"][(rel, name)] = hm.group(1)
                if GATE_NAME.search(name) or GATE_NOTE.search(raw):
                    found[(rel, name)] = (val, i, raw.strip()[:90])
                    info["block"][(rel, name)] = _comment_block(lines, i)
    return found, info


def set_aside(rel: str, name: str, info: dict, owned: bool = False):
    """Why an OFF flag is not a 'built and waiting' item, or None. J-5051 (D-0998 filter)."""
    if (rel, name) in info["runtime"]:
        return f"run-time switch: {info['runtime'][(rel, name)]}() sets it, the constant is only the start value"
    if PAUSE_NAME.search(name):
        return "rollback or pause switch: False is the normal state"
    for (prel, prefix), pname in info["paused"].items():
        if prel == rel and name.startswith(prefix + "_") and name != pname:
            return f"paused: {pname} is True in the same module"
    if owned:                      # someone is on it: the two softer reasons below do not hide an owned flag
        return None
    if info["reads"].get(name, 0) == 0:
        return "declared only: no code in core/ or nodes/ reads it"
    m = DELIBERATE_OFF.search(info["block"].get((rel, name), ""))
    if m:
        return f"off on purpose: its comment says '{m.group(0)}'"
    return None


def owners(name: str, rel: str, jobs: list[dict], decisions: list[dict]):
    stem = Path(rel).stem
    pat = re.compile(r"\b" + re.escape(name) + r"\b")
    hits = []
    for r in jobs:
        if r.get("status") not in ("open", "in_progress"):
            continue
        txt = f"{r.get('title', '')} {r.get('briefing', '')}"
        if pat.search(txt) and ("_" in name or stem in txt):
            hits.append(r["id"])
    for r in decisions:
        if not r.get("ruling") and pat.search(f"{r.get('question', '')} {r.get('plan', '')}"):
            hits.append(r["id"])
    return hits


# ---------------------------------------------------------------- section 3: gates
_JG: list = []


def job_gate():
    """job-queue's own gate reader (stdlib only, outside the repo), so the manifest and the queue count a gate the same way."""
    if not _JG:
        spec = importlib.util.spec_from_file_location("job_gate", JOB_GATE)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _JG.append(mod)
    return _JG[0]


def count_rows(root: Path, gate: dict, since) -> int:
    """Rows (or distinct units) `gate` has from `since` on: match operators, plain logs, unit and distinct are job_gate's."""
    jg = job_gate()
    jg.ROOT = Path(root)
    return jg.count_rows(dict(gate, file=str(Path(root) / gate["file"]), since_ts=since), None)[0]


def commit_epoch(root: Path, pattern: str):
    out = git(root, "log", "-1", "--format=%ct", "-F", "--grep", pattern).strip()
    return float(out) if out else None


def classify_gate(root: Path, job: dict, boots: list[float], running: bool):
    """(verdict, have, need, why). verdict in READY / WAITING ON BOOT / ACCRUING."""
    g = job["gate"]
    last = boots[-1] if boots else None
    since = g.get("since_ts")
    if g.get("boot_after") or g.get("after_commit"):
        pat = g.get("boot_after") or g.get("after_commit")
        t = commit_epoch(root, pat) if not re.fullmatch(r"[0-9a-f]{7,40}", str(pat)) else \
            float(git(root, "log", "-1", "--format=%ct", pat).strip() or 0) or None
        if t is None:
            return "WAITING ON BOOT", 0, g.get("hours", g.get("rows", 1)), f"no commit matching {pat} yet"
        later = [b for b in boots if b >= t]
        if not later:
            return "WAITING ON BOOT", 0, g.get("hours", g.get("rows", 1)), f"no boot since commit {pat}"
        since = max(since or 0.0, later[0] if g.get("boot_after") else t)
    if g.get("kind") == "live_hours":
        need = float(g["hours"])
        have = round(count_rows(root, {"file": HEARTBEAT}, since) * 65.0 / 3600.0, 1)
        why = "live hours since " + (datetime.fromtimestamp(since).strftime("%m-%d %H:%M") if since else "ever")
    else:
        need = int(g.get("rows", 1))
        if g.get("since_boot") and since is None:
            if not running:
                return "WAITING ON BOOT", 0, need, "since_boot gate and Du is down"
            since = last
        have = count_rows(root, g, since)
        why = f"rows of {g['file']}"
    if have >= need:
        return "READY", have, need, "gate met, job still open: " + why
    if since and last and since > last + 5:
        return "WAITING ON BOOT", have, need, "gate anchored on a boot that has not happened"
    return "ACCRUING", have, need, why


def not_before_state(job: dict):
    nb = job.get("not_before")
    try:
        dt = datetime.fromisoformat(str(nb).replace("Z", "+00:00"))
        dt = dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
        return ("READY" if dt.timestamp() <= time.time() else "WAITING ON DATE"), str(nb)[:10]
    except ValueError:
        return "WAITING ON DATE", str(nb)


# ---------------------------------------------------------------- report
def build(root: Path, boot_override: float | None = None):
    boots, boot_line, running = read_boots(root / "data" / "nascence.log")
    if boot_override is not None:      # what-if: pretend the last boot was then (validation against history)
        boots = [b for b in boots if b < boot_override] + [boot_override]
        boot_line = "OVERRIDE --boot"
    jobs = jsonl(root / "docs" / "job_queue.jsonl")
    for _cold in sorted((root / "docs" / "archive" / "ledgers").glob("job_queue_[0-9]*.jsonl")):   # Estate Phase 3 (J-5056)
        jobs += jsonl(_cold)
    decisions = jsonl(root / "docs" / "decisions.jsonl")
    findings = {r.get("id") for r in jsonl(root / "docs" / "findings.jsonl")}
    by_id = {r["id"]: r for r in jobs if "id" in r}
    L = ["# Pending restart (generated by scripts/pending_restart_manifest.py; do not hand-edit)", ""]
    if not boots:
        L += ["**Boot time:** UNKNOWN. `data/nascence.log` has no readable `Identity loaded` line, so section 1 is empty.", ""]
        commits, since = [], None
    else:
        since = boots[-1]
        L += [f"**Last boot:** {datetime.fromtimestamp(since):%Y-%m-%d %H:%M:%S} (`{boot_line[:100]}`). "
              f"Du is {'RUNNING' if running else 'DOWN'}. Boots in log: {len(boots)}.", ""]
        commits = commits_since(root, since)
    net = net_flips(commits)

    L += ["## 1. Merged since the last boot (core/ and nodes/)", ""]
    groups: dict[str, list] = {}
    for c in commits:
        ids = sorted(set(JID.findall(c[2] + "\n" + c[3]))) or ["(no job id)"]
        for j in ids:
            groups.setdefault(j, []).append(c)
    L.append(f"{len(commits)} commits, {len(groups)} groups." if commits else "No commits touching core/ or nodes/ since the boot.")
    L.append("")
    for j in sorted(groups, key=lambda k: (k.startswith("("), k)):
        cs = groups[j]
        job = by_id.get(j, {})
        files = sorted({f for c in cs for f in c[4]})
        fl = sorted({f"{n} {'+' if s == '+' else '-'}{v}" for c in cs for (_f, n, s, v) in c[5]})
        L.append(f"- **{j}** ({len(cs)} commit(s), plan `{job.get('plan') or '-'}`, {len(files)} file(s)): "
                 f"{cs[-1][2][:90]}" + (f" | flag lines: {', '.join(fl)}" if fl else ""))
    L.append("")

    L += ["## 2. Built but switched off, or flipped and not yet booted", ""]
    panel = read_panel_env(root)
    hot = read_hot(root)
    flags, info = scan_flags(root, panel)
    rows, aside, orphaned, hot_live, env_live = [], [], 0, {}, {}
    for (rel, name) in net:       # a flip since the boot is listed whatever the flag is called
        if (rel, name) not in flags and ((rel, name) in info["bools"] or not (root / rel).exists()):
            flags[(rel, name)] = (net[(rel, name)][1], 0, "")
    for (rel, name), (val, line, note) in sorted(flags.items()):
        flipped = net.get((rel, name))
        where = f"`{rel}{f':{line}' if line else ''}`"
        key = info["hot"].get((rel, name))
        if key in hot and isinstance(hot[key], bool):      # the hot key wins over the code default, no restart
            hot_live[key] = (rel, name, val)
            if hot[key]:
                continue
            val, flipped, note = "False", None, f"hot key {key} is false"
        var, env_on = info["env_override"].get((rel, name), (None, False))
        if env_on and val == "False":                      # the panel env turns it on: LIVE, shown in 2c
            env_live.setdefault(var, []).append(f"`{name}` (code default False)")
            continue
        if val == "True" and not flipped:
            continue
        own = owners(name, rel, jobs, decisions)
        if (rel, name) in info["env_flag"]:
            own += [j for j in owners(info["env_flag"][(rel, name)], rel, jobs, decisions) if j not in own]
        if var:
            own += [j for j in owners(var, rel, jobs, decisions) if j not in own]
        if flipped and val == "True":
            state = "FLIPPED ON, awaiting boot" if flipped[0] else "NEW, ON, awaiting boot"
            verdict = "owned: " + ", ".join(own[:3]) if own else "UNREAD (no open job names it)"
        elif flipped and flipped[0]:
            state, verdict = "FLIPPED OFF, awaiting boot", "owned: " + ", ".join(own[:3]) if own else "no open job"
        else:
            # a flag that was added already off was never on: it is an ordinary OFF item, not a flip
            state = "NEW, OFF" if flipped else ("OFF (env default)" if (rel, name) in info["env_flag"] else
                                                 ("OFF (hot key)" if note.startswith("hot key ") else "OFF"))
            ruled = ruled_off(rel, name, decisions)
            audit = None if ruled else audited_off(rel, name, findings)
            why = set_aside(rel, name, info, bool(own or ruled or audit))
            if why:
                aside.append(f"| `{name}` | {where} | {why} |")
                continue
            verdict = "owned: " + ", ".join(own[:3]) if own else "ORPHANED (no open job or decision names it)"
            if ruled or audit:
                verdict = (f"ruled off: {ruled}" if ruled else audit) + (f"; owned: {', '.join(own[:3])}" if own else "")
        orphaned += verdict.startswith("ORPHANED")
        rows.append(f"| `{name}` | {where} | {state} | {verdict} |")
    L += ["| flag | where | state | owner |", "|---|---|---|---|", *rows, ""]
    L.append(f"{len(rows)} listed, {orphaned} ORPHANED. Gating flags are found by name or comment; the list is a lead, "
             "not a census (no owner found is not a conclusion).")
    L.append("")
    if aside:
        L += [f"### 2a. Set aside, not counted ({len(aside)})", "",
              "Off and not waiting on anyone. The reason is printed so the filter can be checked.", "",
              "| flag | where | why it is not a pending item |", "|---|---|---|", *aside, ""]

    hot_rows = []
    for key in sorted(hot):
        over = hot_live.get(key)
        files = info["key_files"].get(key, [])
        target = (f"`{over[1]}` in `{over[0]}` (code default {over[2]})" if over
                  else ("read in " + ", ".join(f"`{f}`" for f in files[:3]) if files else "no reader found in core/ or nodes/"))
        hot_rows.append(f"| `{key}` | {'ON' if hot[key] is True else ('OFF' if hot[key] is False else hot[key])} | {target} |")
    L += [f"### 2b. Hot flags in `{HOT_FILE}` ({len(hot_rows)})", ""]
    if hot_rows:
        L += ["These override the code default without a restart, so a flag that is on here is LIVE and is not listed above.", "",
              "| key | value | overrides |", "|---|---|---|", *hot_rows, ""]
        try:
            if since and (root / HOT_FILE).stat().st_mtime > since:
                L += ["The file changed after the last boot. A key that is read once at start-up (the bestiary keys) "
                      "is not live until the next boot.", ""]
        except OSError:
            pass
    else:
        L += ["No hot-flag file, or it is empty.", ""]

    changed = panel_env_since(root, since)
    env_rows = []
    for var in sorted(panel):
        value, pline = panel[var]
        readers = info["env_readers"].get(var, [])
        low = value.strip().lower()
        if low not in ENV_OFF + ("1", "on", "true", "yes", "live", "shadow"):
            shown, state, verdict = f"`{value}`", "setting (a path or name, not a switch)", "-"
        else:
            shown = "OFF" if low in ENV_OFF else f"ON ({value})"
            state = ("SET since the boot, awaiting boot" if var in changed
                     else "LIVE at the last boot if that boot loaded the switches file")
            own = owners(var, SWITCHES, jobs, decisions)
            verdict = "owned: " + ", ".join(own[:3]) if own else ("UNREAD (no open job names it)" if shown != "OFF" else "no open job")
        if var in env_live:
            state += "; turns on " + ", ".join(env_live[var])
        env_rows.append(f"| `{var}` | {shown} | `{SWITCHES}:{pline}` | "
                        f"{', '.join('`' + r + '`' for r in readers[:2]) or 'no reader found'}"
                        f"{f' (+{len(readers) - 2})' if len(readers) > 2 else ''} | {state} | {verdict} |")
    L += [f"### 2c. Env flags set by the switches file ({len(env_rows)})", ""]
    if env_rows:
        L += ["These are not module constants, so the table above cannot see them. UNREAD means no open job names the "
              "variable; a job may still read the feature under another name.", "",
              "| variable | value | set at | read at | state | owner |", "|---|---|---|---|---|---|", *env_rows, ""]
    else:
        L += [f"No `NASCENCE_*` line found in `{SWITCHES}`.", ""]

    L += ["## 3. Open gated jobs", ""]
    buckets: dict[str, list[str]] = {"READY": [], "WAITING ON BOOT": [], "WAITING ON DATE": [], "ACCRUING": []}
    for r in jobs:
        if r.get("status") not in ("open", "in_progress"):
            continue
        if r.get("gate"):
            v, have, need, why = classify_gate(root, r, boots, running)
            buckets[v].append(f"- {r['id']} {have}/{need} [{r.get('plan') or '-'}] {r['title'][:80]} ({why})")
        elif r.get("not_before"):
            v, d = not_before_state(r)
            buckets[v].append(f"- {r['id']} not_before {d} [{r.get('plan') or '-'}] {r['title'][:80]}")
    for v in ("READY", "WAITING ON BOOT", "WAITING ON DATE", "ACCRUING"):
        L += [f"### {v} ({len(buckets[v])})", *(buckets[v] or ["- none"]), ""]
    summary = (f"boot={datetime.fromtimestamp(since):%m-%d %H:%M}" if since else "boot=unknown") + \
              f" du={'up' if running else 'down'} commits={len(commits)} groups={len(groups)} flags={len(rows)} " \
              f"orphaned={orphaned} set_aside={len(aside)} hot_keys={len(hot_rows)} env_flags={len(env_rows)} ready={len(buckets['READY'])} waiting_on_boot={len(buckets['WAITING ON BOOT'])} " \
              f"accruing={len(buckets['ACCRUING'])}"
    return "\n".join(L) + "\n", summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--boot", default=None, help="what-if boot time 'YYYY-MM-DD HH:MM:SS' (local) instead of the log's last")
    ap.add_argument("--out", default=None, help="report path (default <root>/docs/reviews/pending_restart.md)")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    out = Path(a.out) if a.out else root / "docs" / "reviews" / "pending_restart.md"
    ov = datetime.strptime(a.boot, "%Y-%m-%d %H:%M:%S").timestamp() if a.boot else None
    text, summary = build(root, ov)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(summary)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
