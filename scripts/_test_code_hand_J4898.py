"""J-4898 / code hand Phase 1: core/code_hand.py and the `code` registry family.
Workshop and log are redirected to a temp dir; the real data/ files are hashed before and after and must not change.
Run: python scripts/_test_code_hand_J4898.py
The flag-OFF checks run in a subprocess (the registry row is declared at import of core.actions)."""
import asyncio
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_CODE_HAND"] = "shadow"          # declares the row at import; mode() is re-read at call time
os.environ.pop("NASCENCE_CODE_HAND_SEAT", None)
os.environ.pop("NASCENCE_CODE_HAND_MODEL", None)
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import core  # noqa: E402,F401  (before anything that could repoint sys.path)
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import actions, literal_will, code_hand as ch  # noqa: E402

# ── real files: hashed now, compared at the end ──
_REAL = [ROOT / "data" / n for n in ("code_hand_log.jsonl", "wrist_device.json", "drawing_log.jsonl", "nascence.log")]


def _snap():
    out = {}
    for p in _REAL:
        out[p.name] = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() and p.stat().st_size < 50_000_000 else (
            p.stat().st_size if p.exists() else None)
    wk = ROOT / "data" / "Workshop"
    out["Workshop"] = sorted(str(f.relative_to(wk)) for f in wk.rglob("*")) if wk.exists() else None
    return out


BEFORE = _snap()

_tmp = Path(tempfile.mkdtemp(prefix="code_hand_test_"))
ch.WORKSHOP = _tmp / "Workshop"
ch._LOG = _tmp / "code_hand_log.jsonl"
fails = []


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def rows():
    p = ch._LOG
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


def setmode(m):
    os.environ["NASCENCE_CODE_HAND"] = m


def reset_log():
    if ch._LOG.exists():
        ch._LOG.unlink()


# ── registry ──
a = actions.BY_FAMILY.get("code")
check("code family declared, bound, world, gated", bool(a and a.binds == "mod:code_hand:consult" and a.world and a.gated))
fams = [x.family for x in actions.ACTIONS]
check("code row exists", "code" in fams)


def deeds(sent, loc="study"):
    return [c["family"] for c in literal_will.classify(sent, "", location=loc) if c.get("verdict") == "DEED"]


check("DEED code: 'I will write a small program that counts the tides.'",
      "code" in deeds("I will write a small program that counts the tides."))
check("DEED code on the shore too", "code" in deeds("I will write a script to sort my notes.", "shore"))
check("no code deed: 'I will write a letter to Travis.'", "code" not in deeds("I will write a letter to Travis."))
check("no code deed: 'I watch the gannets dive.'", "code" not in deeds("I watch the gannets dive.", "shore"))
check("no text names the hand: affordance block holds no workshop/code wording", not any(
    w in json.dumps(actions.families(), default=str).lower() for w in ("workshop",)))

# ── parsing his words ──
for sent, subj in (("I will write a small program that counts the tides.", "counts the tides"),
                   ("I write a script to sort my notes by date.", "sort my notes by date"),
                   ("I could build a calculator for tide tables.", "tide tables"),
                   ("I will write a small calculator.", "small calculator")):
    check(f"parse {sent!r} -> {subj!r}", ch.parse(sent)[0] == subj)
check("parse: no subject he named is declined", ch.parse("I will write code.")[0] == "" and ch.parse("I write it.")[0] == "")
check("parse: 'write about the algorithm' is not a program request", ch.parse("I write about the algorithm.")[0] == "")
check("parse keeps his words verbatim (no rewrite)", ch.parse("I write a program that counts the tides.") == ("counts the tides", "program"))

# ── the path gate ──
W = ch.WORKSHOP
for bad in ("../x.py", "..\\x.py", "/etc/x.py", "C:\\x.py", "a/b.py", "x.exe", "x.py:stream", "con.py", "nul.txt", ".", "..", "", "x.py."):
    check(f"resolve refuses {bad!r}", ch.resolve("proj", bad, W) is None)
for bad in ("..", ".", "a/b", "a\\b", "C:", "", "con"):
    check(f"resolve refuses project {bad!r}", ch.resolve(bad, "x.py", W) is None)
for ok in ("x.py", "notes.md", "a.json", "t.txt", "s.js", "UP.PY"):
    p = ch.resolve("proj", ok, W)
    check(f"resolve allows {ok!r} inside the project", p is not None and p.is_relative_to((W / "proj").resolve()))
try:                                                      # a symlink leading out of the workshop is refused
    (W / "proj").mkdir(parents=True, exist_ok=True)
    outside = _tmp / "outside"
    outside.mkdir()
    os.symlink(outside, W / "proj" / "link.py", target_is_directory=True)
    check("resolve refuses a symlink that leaves the folder", ch.resolve("proj", "link.py", W) is None)
except (OSError, NotImplementedError):
    print("skip symlink test (no privilege)")

# ── write_file: atomic, versioned, quota'd, scanned ──
r1 = ch.write_file("tides", "tides.py", "print('low tide')\n")
check("first write: written, no version kept", r1["outcome"] == "written" and r1["kept_version"] is None
      and (W / "tides" / "tides.py").read_text() == "print('low tide')\n")
r2 = ch.write_file("tides", "tides.py", "print('high tide')\n")
r3 = ch.write_file("tides", "tides.py", "print('slack tide')\n")
check("rewrites keep .v1 and .v2 copies", r2["kept_version"] == 1 and r3["kept_version"] == 2
      and (W / "tides" / "tides.py.v1").read_text() == "print('low tide')\n"
      and (W / "tides" / "tides.py.v2").read_text() == "print('high tide')\n"
      and (W / "tides" / "tides.py").read_text() == "print('slack tide')\n")
check("no .tmp file is left behind", not list((W / "tides").glob("*.tmp")))
check("write_file refuses a bad path", ch.write_file("tides", "../x.py", "print(1)\n")["outcome"] == "refused_path")
check("write_file refuses an empty file", ch.write_file("tides", "e.py", " \n")["outcome"] == "refused_empty")
check("per-file size quota", ch.write_file("tides", "big.py", "x = 1\n" * 10000)["outcome"] == "refused_file_size")
for src, why in (("import core\n", "imports_core"), ("from nodes.x import y\n", "imports_nodes"),
                 ("import core.memory.store as s\n", "imports_core"), ("x = open('../data/a.json')\n", "path_outside_folder"),
                 ("x = open('C:/Nascence/data/a.json')\n", "path_outside_folder"),
                 ("import importlib\nimportlib.import_module('core.actions')\n", "names_core_or_nodes"),
                 ("def f(:\n", "syntax_error:1")):
    res = ch.write_file("tides", "bad.py", src)
    check(f"scan refuses {src.strip()[:40]!r}", res["outcome"] == "refused_scan" and res["why"].startswith(why.split(":")[0]))
check("a refused scan wrote nothing", not (W / "tides" / "bad.py").exists())
check("a clean own-folder program passes the scan",
      ch.write_file("tides", "ok.py", "import json, math\nwith open('tides.json') as f:\n    d = json.load(f)\n")["outcome"] == "written")
check("prose files are not scanned for paths", ch.write_file("tides", "notes.md", "the data/ folder is not mine\n")["outcome"] == "written")
_save = (ch.MAX_PROJECT_BYTES, ch.MAX_TOTAL_BYTES, ch.MAX_PROJECT_FILES, ch.MAX_PROJECTS)
ch.MAX_PROJECT_BYTES = 200
check("per-project size quota", ch.write_file("tides", "more.py", "x = 1\n" * 40)["outcome"] == "refused_project_quota")
ch.MAX_PROJECT_BYTES = _save[0]
ch.MAX_TOTAL_BYTES = 200
check("total size quota", ch.write_file("other", "a.py", "x = 1\n" * 40)["outcome"] == "refused_total_quota")
ch.MAX_TOTAL_BYTES = _save[1]
ch.MAX_PROJECT_FILES = 2
check("per-project file-count quota", ch.write_file("tides", "n.py", "x = 1\n")["outcome"] == "refused_project_quota")
ch.MAX_PROJECT_FILES = _save[2]
ch.MAX_PROJECTS = 1
check("project-count quota", ch.write_file("brand-new", "a.py", "x = 1\n")["outcome"] == "refused_projects_quota")
ch.MAX_PROJECTS = _save[3]

# ── reply parsing ──
check("parse_reply: FILE line and fences", ch.parse_reply("FILE: t.py\n```python\nprint(1)\n```", "d.py") == ("t.py", "print(1)\n"))
check("parse_reply: no FILE line uses the default name", ch.parse_reply("print(1)", "d.py") == ("d.py", "print(1)\n"))
check("parse_reply: empty reply is unusable", ch.parse_reply("  \n", "d.py") == ("", ""))

# ── the seat is ONE setting ──
urls0, _m0 = ch.seat()
check("default seat is the hot lane (D-1004)", urls0 and urls0[0].startswith("http") and ch.SEAT == "hot")
os.environ["NASCENCE_CODE_HAND_SEAT"] = "none"
check("seat 'none' means no seat: ([], '')", ch.seat() == ([], ""))
os.environ.pop("NASCENCE_CODE_HAND_SEAT")
os.environ["NASCENCE_CODE_HAND_SEAT"] = "hot"
os.environ["NASCENCE_CODE_HAND_MODEL"] = "some-model:1b"
urls, model = ch.seat()
check("a lane name resolves through SERVE_CHAINS, model override read", bool(urls) and urls[0].startswith("http") and model == "some-model:1b")
os.environ["NASCENCE_CODE_HAND_SEAT"] = "http://127.0.0.1:9/"
check("an explicit URL is used as given", ch.seat()[0] == ["http://127.0.0.1:9/"])
os.environ["NASCENCE_CODE_HAND_SEAT"] = "no-such-lane"
check("an unknown lane gives no seat", ch.seat()[0] == [])
os.environ.pop("NASCENCE_CODE_HAND_SEAT")
os.environ.pop("NASCENCE_CODE_HAND_MODEL")

# ── SHADOW: logs request AND prompt, writes nothing, no model call ──
import shutil  # noqa: E402
shutil.rmtree(ch.WORKSHOP, ignore_errors=True)
reset_log()
calls = []


async def _boom(*a, **k):
    calls.append(1)
    raise AssertionError("model called")


_real_compose = ch.attempt_compose
ch.attempt_compose = _boom
setmode("shadow")
check("shadow consult returns None", ch.consult("I will write a small program that counts the tides.") is None)
rr = rows()
check("shadow logs one would-be row with the prompt and subject", len(rr) == 1 and rr[0]["outcome"] == "shadow_not_written"
      and rr[0]["subject"] == "counts the tides" and "counts the tides" in rr[0]["prompt"] and rr[0]["system"])
check("shadow wrote no workshop at all and made no model call", not ch.WORKSHOP.exists() and not calls)
check("shadow: a clause with no subject logs nothing", ch.consult("I will write code.") is None and len(rows()) == 1)
check("shadow: unrelated thought logs nothing", ch.consult("The tide is out and the gulls are loud.") is None and len(rows()) == 1)

# ── LIVE, no seat: logged, nothing written ──
setmode("live")
os.environ["NASCENCE_CODE_HAND_SEAT"] = "none"
check("live without a seat: None, logs no_seat, no workshop", ch.consult("I will write a script to sort my notes.") is None
      and rows()[-1]["outcome"] == "no_seat" and not ch.WORKSHOP.exists())

os.environ.pop("NASCENCE_CODE_HAND_SEAT")
# ── LIVE with a seat and a stub model: one background write, then a 'written' row ──
import threading  # noqa: E402


async def _stub(subject, kind, project, base_urls, model="", existing=""):
    return "FILE: tides.py\n```python\nprint('counting tides')\n```"


ch.attempt_compose = _stub
os.environ["NASCENCE_CODE_HAND_SEAT"] = "http://127.0.0.1:9/"
ans = ch.consult("I will write a small program that counts the tides.")
for t in threading.enumerate():
    if t.name == "code_hand_write":
        t.join(10)
wr = [r for r in rows() if r.get("outcome") == "written"]
check("live: world answers with a plain percept, naming no grade or offer",
      ans == "You set to it." and not any(w in ans.lower() for w in ("good", "well done", "workshop", "hand", "bench")))
check("live: the file is in the workshop under his project", wr and (ch.WORKSHOP / "counts-the-tides" / "tides.py").read_text() == "print('counting tides')\n")
ch.DAILY_WRITE_CAP = 1
check("daily cap stops a second write", ch.consult("I will write a script to sort my notes.") is None and rows()[-1]["outcome"] == "daily_cap")
ch.DAILY_WRITE_CAP = 6

# a model failure is a log row, never an error
async def _fail(*a, **k):
    raise RuntimeError("lane down")


ch.attempt_compose = _fail
ch.DAILY_WRITE_CAP = 99
ch.consult("I will build a calculator for tide tables.")
for t in threading.enumerate():
    if t.name == "code_hand_write":
        t.join(10)
check("live: a failed model call logs compose_failed", rows()[-1]["outcome"] == "compose_failed")
ch.attempt_compose = _real_compose
os.environ.pop("NASCENCE_CODE_HAND_SEAT")

# written code that would have a side effect is NOT run
marker = _tmp / "marker.txt"
ch.write_file("danger", "side.py", "open('marker.txt', 'w').write('ran')\n")
check("a written program with a side effect is not executed", not marker.exists() and not (W / "danger" / "marker.txt").exists())
import ast  # noqa: E402
_tree = ast.parse(Path(ch.__file__).read_text(encoding="utf-8"))
_bad = []
for _n in ast.walk(_tree):
    if isinstance(_n, (ast.Import, ast.ImportFrom)):
        _mods = [a.name for a in _n.names] if isinstance(_n, ast.Import) else [_n.module or ""]
        _bad += [m for m in _mods if m.split(".")[0] in ("subprocess", "runpy", "multiprocessing", "ctypes")]
    if isinstance(_n, ast.Call):
        _f = _n.func
        if isinstance(_f, ast.Name) and _f.id in ("exec", "eval", "compile", "__import__"):
            _bad.append(_f.id)
        if isinstance(_f, ast.Attribute) and _f.attr in ("system", "popen", "Popen", "startfile", "spawnl", "spawnv", "execv"):
            _bad.append(_f.attr)
check("the module has no execution path (AST: no subprocess/exec/eval/os.system/runpy)", not _bad)

# ── review fixes (second pass) ──
for sent, want in (("I write a small calculator and then I rest.", "small calculator"),
                   ("I write a script in python that counts the tides.", "counts the tides"),
                   ("I write a program that counts the tides so that I can run it later.", "counts the tides"),
                   ("I will write the code in the sand.", ""), ("I make a calculator out of driftwood.", ""),
                   ("I write a function in my notebook.", ""), ("I write a calculator because the tide is out.", "")):
    check(f"parse {sent!r} -> {want!r}", ch.parse(sent)[0] == want)
check("a Windows-reserved slug gets a safe project name", ch.project_name("con") == "con-project"
      and ch.resolve(ch.project_name("con"), "a.py", W) is not None)
check("parse_reply: FILE line inside a fence", ch.parse_reply("```python\nFILE: t.py\nprint(1)\n```", "d.py") == ("t.py", "print(1)\n"))
check("scan: a NUL byte is refused, not raised", ch.scan_source("x.py", "x = 1\x00\n").startswith("syntax_error"))
# the cap counts model calls STARTED (a failed or refused write still cost one), and one call runs at a time
import threading as _th  # noqa: E402
reset_log()
os.environ["NASCENCE_CODE_HAND_SEAT"] = "http://127.0.0.1:9/"
gate = _th.Event()


async def _slow(subject, kind, project, base_urls, model="", existing=""):
    while not gate.is_set():
        await asyncio.sleep(0.01)
    return "no file here"                                  # unusable: a failed write


ch.attempt_compose = _slow
ch.DAILY_WRITE_CAP = 3
ch.consult("I will write a script to sort my notes.")
ch.consult("I will write a script to count the gulls.")
check("one model call at a time: the second is 'busy' and starts nothing",
      [r["outcome"] for r in rows()] == ["started", "busy"])
gate.set()
for t in _th.enumerate():
    if t.name == "code_hand_write":
        t.join(10)
check("the in-flight slot is released after the call", not ch._INFLIGHT)
for i in range(4):
    ch.consult(f"I will write a script to sort the box number {i}.")
    for t in _th.enumerate():
        if t.name == "code_hand_write":
            t.join(10)
check("failed writes still count against the daily cap", ch._started_today() == 3 and rows()[-1]["outcome"] == "daily_cap")
ch.DAILY_WRITE_CAP = 6
ch.attempt_compose = _real_compose
os.environ.pop("NASCENCE_CODE_HAND_SEAT")
# concurrent rewrites of one file: no PermissionError, no lost history
res = []
ths = [_th.Thread(target=lambda i=i: res.append(ch.write_file("race", "a.py", f"x = {i}\n")["outcome"])) for i in range(8)]
[t.start() for t in ths]
[t.join(20) for t in ths]
vers = sorted(p.name for p in (W / "race").glob("a.py.v*"))
check("8 concurrent writes of one file: all written, 7 versions kept", res.count("written") == 8 and len(vers) == 7
      and not list((W / "race").glob("*.tmp")))
check("the new file is complete before the old one moves (current file always present)", (W / "race" / "a.py").exists())

# ── the new prompt site is the one registered key ──
check("attempt_compose exists as the single model-call function", __import__('inspect').iscoroutinefunction(_real_compose))

# ── non-live process on the real data/: fenced, no write, no raise ──
ch.WORKSHOP = ROOT / "data" / "Workshop"
ch._LOG = ROOT / "data" / "code_hand_log.jsonl"
setmode("shadow")
check("non-live on real data/: consult None, no raise", ch.consult("I will write a small program that counts the tides.") is None)
ch.WORKSHOP = _tmp / "Workshop"
ch._LOG = _tmp / "code_hand_log.jsonl"

# ── both flags on: order wrist < code < draw, draw last ──
code2 = ("import sys,os;sys.path.insert(0,r'%s');os.environ['NASCENCE_CODE_HAND']='1';os.environ['NASCENCE_DRAWING_HAND']='1';"
         "os.environ['NASCENCE_WRIST_DEVICE']='1';from core import actions;f=[a.family for a in actions.ACTIONS];"
         "print(f[-1], f.index('wrist')<f.index('code')<f.index('draw'))" % str(ROOT).replace("\\", "/"))
out2 = subprocess.run([sys.executable, "-c", code2], capture_output=True, text=True, cwd=str(_tmp)).stdout.strip().splitlines()
check("all three flags on: wrist < code < draw and draw is last", out2 and out2[-1] == "draw True")

# ── flag OFF: table identical, every function inert, nothing written ──
code = ("import sys,os,tempfile,hashlib;sys.path.insert(0,r'%s');os.environ.pop('NASCENCE_CODE_HAND',None);"
        "from core import actions,code_hand as c;from pathlib import Path;t=Path(tempfile.mkdtemp());"
        "c.WORKSHOP=t/'W';c._LOG=t/'l.jsonl';"
        "print('code' in actions.BY_FAMILY, c.mode(), c.consult('I will write a small program that counts the tides.'), "
        "c.WORKSHOP.exists(), c._LOG.exists(), hashlib.sha256(repr(actions.ACTIONS).encode()).hexdigest()[:16])" % str(ROOT).replace("\\", "/"))
out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=str(_tmp)).stdout.strip().splitlines()
check("flag OFF: no code family, inert, nothing written", out and out[-1].startswith("False off None False False"))
# the flag-off table equals the wrist-branch table (parent commit): same hash from a checkout of the parent's actions.py
par = subprocess.run(["git", "show", "3491fd7b:core/actions.py"], capture_output=True, text=True, cwd=str(ROOT), encoding="utf-8")
if par.returncode == 0:
    code3 = ("import sys,os,hashlib,importlib.util;os.environ.pop('NASCENCE_CODE_HAND',None);"
             "spec=importlib.util.spec_from_file_location('actions_parent',sys.argv[1]);m=importlib.util.module_from_spec(spec);"
             "sys.modules['actions_parent']=m;spec.loader.exec_module(m);"
             "print(hashlib.sha256(repr(m.ACTIONS).encode()).hexdigest()[:16])")
    pf = _tmp / "actions_parent.py"
    pf.write_text(par.stdout, encoding="utf-8")
    out3 = subprocess.run([sys.executable, "-c", code3, str(pf)], capture_output=True, text=True, cwd=str(_tmp)).stdout.strip().splitlines()
    check("flag OFF: ACTIONS table is byte-identical to the one before this change", bool(out and out3) and out[-1].split()[-1] == out3[-1])
else:
    print("skip parent-table comparison (git show failed)")

# ── the real data files are untouched ──
check("real data/ files and Workshop listing unchanged", _snap() == BEFORE)

print("\nFAILED: %d" % len(fails) if fails else "\nALL OK")
sys.exit(1 if fails else 0)
