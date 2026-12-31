"""J-4730 / J-4725 (prepared, D-1011): core/image_engine.py (queue, worker, atomic filing, arrival, discard), core/image_eye.py
(the eye) and their hooks (core/drawing_hand.consult, sensorium scene/desk). STUB RENDERER AND STUB MODEL CALL ONLY: no engine,
no torch, no diffusers, no lane is ever touched. Stores are redirected to a temp dir; the real data/ files are hashed before
and after. Run: python scripts/_test_image_engine_J4730.py"""
import ast
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["NASCENCE_DRAWING_HAND"] = "1"            # declares the `draw` row; the render flag below is separate and starts OFF
for k in ("NASCENCE_DRAWING_RENDER", "NASCENCE_EYE", "NASCENCE_IMAGE_MODEL_DIR", "NASCENCE_EYE_SEAT", "NASCENCE_EYE_MODEL",
          "NASCENCE_IMAGE_YIELD_FILE", "NASCENCE_DRAWING_DAILY_CAP", "NASCENCE_DRAWING_QUEUE_DEPTH"):
    os.environ.pop(k, None)
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import core  # noqa: E402,F401  (before anything that could repoint sys.path)
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import actions, drawing_hand, image_engine as ie, image_eye as eye  # noqa: E402

_REAL = [ROOT / "data" / n for n in ("drawing_log.jsonl", "image_engine_log.jsonl", "eye_log.jsonl", "nascence.log")]


def _snap():
    out = {}
    for p in _REAL:
        out[p.name] = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() and p.stat().st_size < 50_000_000 else (
            p.stat().st_size if p.exists() else None)
    a = ROOT / "data" / "art"
    out["art"] = sorted(str(f.relative_to(a)) for f in a.rglob("*")) if a.exists() else None
    return out


BEFORE = _snap()
_tmp = Path(tempfile.mkdtemp(prefix="image_engine_test_"))
ie._ART = _tmp / "art"
ie._LOG = _tmp / "image_engine_log.jsonl"
eye._ART = _tmp / "art"
eye._LOG = _tmp / "eye_log.jsonl"
drawing_hand._LOG = _tmp / "drawing_log.jsonl"
fails = []


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def rows(p):
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


GRADE_WORDS = ("good", "bad", "beautiful", "score", "grade", "rating", "caption", "well done", "nice")

# ── OFF (default): the 1a shadow behaviour, nothing queued, nothing written ──
check("render flag off by default", not ie.render_enabled())
check("enqueue refused when off", ie.enqueue("the tide", "in ink", "his", "the tide, in ink", 7) == {"ok": False, "reason": "render_off"})
check("consult off: declines (None)", drawing_hand.consult("I will paint a watercolour of the tide at dusk.") is None)
dr = rows(drawing_hand._LOG)
check("consult off: the 1a shadow row, outcome shadow_not_rendered", len(dr) == 1 and dr[0]["outcome"] == "shadow_not_rendered" and dr[0]["mode"] == "shadow")
check("off: no art dir, no engine log", not ie._ART.exists() and not ie._LOG.exists())
check("off: scene_clause/desk_tail are empty and touch nothing", ie.scene_clause() == "" and ie.desk_tail() == "" and not ie._ART.exists())

# ── ON: queue, caps, the world's one-line answer ──
os.environ["NASCENCE_DRAWING_RENDER"] = "1"
os.environ["NASCENCE_DRAWING_DAILY_CAP"] = "5"
spawned = []
ie._POPEN = lambda cmd, **kw: spawned.append((cmd, kw))          # no real worker is ever started by this test
ans0, out0 = ie.attempt_render_request("no model yet", "t", "default", "no model yet, t", 1, "c")
check("render on but no model configured: no promise, nothing queued", ans0 is None and out0 == "render_no_model" and ie.queue_depth() == 0)
os.environ["NASCENCE_IMAGE_MODEL_DIR"] = "some/model/dir"
r1 = ie.enqueue("the swallow's flight", "soft watercolour", "default", "the swallow's flight, soft watercolour", 1234, "cyc1")
r2 = ie.enqueue("the old oak", "in charcoal", "his", "the old oak, in charcoal", 99, "cyc2")
check("two jobs queued as job files", r1["ok"] and r2["ok"] and len(list(ie._q().glob("*.json"))) == 2 and ie.queue_depth() == 2)
r3 = ie.enqueue("a third", "t", "default", "a third, t", 5)
check("queue depth cap (default 2) refuses a third", r3 == {"ok": False, "reason": "queue_full"})
job = json.loads((ie._q() / (r1["id"] + ".json")).read_text(encoding="utf-8"))
check("job holds his words, tail, seed, cycle; no grade/caption keys",
      job["subject"] == "the swallow's flight" and job["tail_source"] == "default" and job["seed"] == 1234 and job["cycle"] == "cyc1"
      and not any(k in job for k in ("grade", "score", "caption", "rating")))
os.environ["NASCENCE_DRAWING_DAILY_CAP"] = "2"
for p in ie._q().glob("*.json"):
    p.unlink()
check("daily cap (counted from the log) refuses once reached", ie.enqueue("x y z", "t", "default", "x y z, t", 1) == {"ok": False, "reason": "daily_cap"})
os.environ["NASCENCE_DRAWING_DAILY_CAP"] = "10"
ans, outcome = ie.attempt_render_request("the gulls", "in ink", "his", "the gulls, in ink", 5, "cyc3")
check("attempt_render_request: plain answer, no grade or offer", ans == "You begin to draw." and outcome == "queued")
for p in ie._q().glob("*.json"):
    p.unlink()
ans2, out2 = ie.attempt_render_request("zz", "t", "default", "zz, t", 1, "c")   # still under the cap, queue empty -> queues
for p in ie._q().glob("*.json"):
    p.unlink()
os.environ["NASCENCE_DRAWING_DAILY_CAP"] = "1"
ans3, out3 = ie.attempt_render_request("over cap here", "t", "default", "over cap here, t", 1, "c")
check("over the cap: no answer, outcome says why", ans3 is None and out3 == "render_daily_cap")
os.environ["NASCENCE_DRAWING_DAILY_CAP"] = "50"

# the hand through consult
drawing_hand._LOG.unlink()
ans4 = drawing_hand.consult("I will draw a picture of the old oak in charcoal.")
dr = rows(drawing_hand._LOG)
check("consult on: he is told only that he begins", ans4 == "You begin to draw." and not any(w in ans4.lower() for w in GRADE_WORDS))
check("consult on: row records outcome queued with subject/tail/seed", dr and dr[-1]["outcome"] == "queued" and dr[-1]["tail_source"] == "his"
      and dr[-1]["subject"] == "the old oak" and dr[-1]["mode"] == "render")
for p in ie._q().glob("*.json"):
    p.unlink()

# ── claim + render with the STUB: atomic filing, sidecar, no grade ──
ie._log({"event": "reset"})
ie.enqueue("the tide at dusk", "in ink", "his", "the tide at dusk, in ink", 4242, "cycA")
time.sleep(0.01)
ie.enqueue("a lamp", "soft watercolour", "default", "a lamp, soft watercolour", 11, "cycB")
got = ie.claim_next()
check("claim_next takes the oldest and renames it .running", got and got[1]["subject"] == "the tide at dusk" and got[0].suffix == ".running"
      and not (ie._q() / (got[1]["id"] + ".json")).exists())
os.replace(got[0], got[0].with_suffix(".json"))          # put it back for run_next
res = ie.run_next(ie.StubRenderer())
check("run_next rendered the oldest job", res["outcome"] == "rendered")
stem = res["stem"]
webp, side = ie._ART / f"{stem}.webp", ie._ART / f"{stem}.json"
check("picture and sidecar exist; the picture is a real WEBP", webp.exists() and side.exists()
      and webp.read_bytes()[:4] == b"RIFF" and webp.read_bytes()[8:12] == b"WEBP")
sd = json.loads(side.read_text(encoding="utf-8"))
check("sidecar: his words, time, cycle id, seed, tail, source 'generated'", sd["subject"] == "the tide at dusk" and sd["seed"] == 4242
      and sd["cycle"] == "cycA" and sd["tail"] == "in ink" and sd["source"] == "generated" and sd["rendered_ts"] and sd["requested_ts"])
check("sidecar has no grade, score, caption or rating", not any(k in sd for k in ("grade", "score", "caption", "rating", "quality")))
check("name is <date>_<slug>.webp", stem.startswith(time.strftime("%Y-%m-%d") + "_the-tide-at-dusk"))
check("no .tmp left, job file consumed", not list(ie._ART.glob("*.tmp")) and not list(ie._q().glob("*.running")))
check("log has queued and rendered rows", any(r.get("event") == "rendered" for r in rows(ie._LOG)))
# a second picture with the same subject on the same day gets a free name
ie.enqueue("the tide at dusk", "in ink", "his", "the tide at dusk, in ink", 4243, "cycC")
res2 = ie.run_next(ie.StubRenderer())
check("same slug same day: a free name, nothing overwritten", res2["stem"] != stem and (ie._ART / f"{stem}.webp").exists())

# a failing renderer: a .failed job file and a log row, no picture
class Boom:
    name = "boom"

    def render(self, job):
        raise RuntimeError("out of memory")


for p in ie._q().glob("*.json"):
    p.unlink()
ie.enqueue("never drawn", "t", "default", "never drawn, t", 9, "cycD")
n_before = len(ie.pictures())
rf = ie.run_next(Boom())
check("failed render: outcome failed, .failed file, no picture, log row",
      rf["outcome"] == "failed" and list(ie._q().glob("*.failed")) and len(ie.pictures()) == n_before
      and any(r.get("event") == "failed" for r in rows(ie._LOG)))
check("idle queue: run_next says idle", ie.run_next(ie.StubRenderer())["outcome"] == "idle")

# ── the worker: one at a time, lock, yield, spawn ──
for p in ie._q().glob("*"):
    p.unlink()
os.environ["NASCENCE_DRAWING_DAILY_CAP"] = "99"
os.environ["NASCENCE_DRAWING_QUEUE_DEPTH"] = "3"
for i, w in enumerate(("one", "two", "three")):
    ie.enqueue(f"worker {w}", "t", "default", f"worker {w}, t", 100 + i, "c")
check("worker_main renders every queued job, then exits and drops its lock", ie.worker_main(ie.StubRenderer()) == 3
      and ie.queue_depth() == 0 and not (ie._q() / "worker.lock").exists())
ie._q().mkdir(parents=True, exist_ok=True)
(ie._q() / "worker.lock").write_text(json.dumps({"pid": os.getppid(), "ts": time.time()}), encoding="utf-8")
ie.enqueue("blocked", "t", "default", "blocked, t", 1, "c")
check("a live worker's lock stops a second worker", ie.worker_main(ie.StubRenderer()) == 0 and ie.queue_depth() == 1)
(ie._q() / "worker.lock").unlink()
os.environ["NASCENCE_IMAGE_YIELD_FILE"] = str(_tmp / "busy.flag")
check("yield: no file -> go; file present -> wait", not ie._should_yield() and (_tmp / "busy.flag").write_text("x") and ie._should_yield())
os.environ.pop("NASCENCE_IMAGE_YIELD_FILE")
spawned.clear()
os.environ.pop("NASCENCE_IMAGE_MODEL_DIR")


def fake_popen(cmd, **kw):
    spawned.append((cmd, kw))


check("ensure_worker: no model configured -> never spawns", ie.ensure_worker(fake_popen) is False and not spawned)
os.environ["NASCENCE_IMAGE_MODEL_DIR"] = "some/model/dir"
check("ensure_worker: model + queued work -> spawns exactly one low-priority worker",
      ie.ensure_worker(fake_popen) is True and len(spawned) == 1 and spawned[0][0][-2:] == ["core.image_engine", "--worker"]
      and spawned[0][0][-3] == "-m" and (os.name != "nt" or spawned[0][1]["creationflags"] & 0x4000))
(ie._q() / "worker.lock").write_text(json.dumps({"pid": os.getppid(), "ts": time.time()}), encoding="utf-8")
check("ensure_worker: a live lock -> no second worker", ie.ensure_worker(fake_popen) is False and len(spawned) == 1)
(ie._q() / "worker.lock").unlink()
os.environ.pop("NASCENCE_IMAGE_MODEL_DIR")
check("get_renderer: None with no model configured", ie.get_renderer() is None)
r = ie.FluxKleinRenderer("m")
check("FluxKleinRenderer builds without importing torch/diffusers", "torch" not in sys.modules and "diffusers" not in sys.modules and r.name)
for p in ie._q().glob("*"):
    p.unlink()
os.environ["NASCENCE_DRAWING_QUEUE_DEPTH"] = "2"

# ── review fixes (second pass) ──
for p_ in ie._q().glob("*"):
    p_.unlink()
os.environ["NASCENCE_DRAWING_DAILY_CAP"] = "99"
(ie._q() / "dead.running").write_text(json.dumps({"id": "dead", "subject": "orphan", "tail": "t", "tail_source": "default",
                                                   "prompt": "orphan, t", "seed": 1, "cycle": "c", "requested_ts": 1}), encoding="utf-8")
check("an orphan .running (killed worker) does not count against the queue depth", ie.queue_depth() == 0)
check("worker_main requeues the orphan and renders it", ie.worker_main(ie.StubRenderer()) == 1 and not list(ie._q().glob("*.running")))
ie.enqueue("same words", "t", "default", "same words, t", 1, "c")
check("an identical subject already queued is a duplicate", ie.enqueue("same words", "t", "default", "same words, t", 2, "c") == {"ok": False, "reason": "duplicate"})
for p_ in ie._q().glob("*"):
    p_.unlink()
# lock: atomic, stale locks (dead pid, too old) are taken over, a live one is respected
(ie._q() / "worker.lock").write_text(json.dumps({"pid": 2 ** 22 + 12345, "ts": time.time()}), encoding="utf-8")
check("a lock whose process is gone is not alive and is taken over", not ie.worker_alive() and ie._acquire_lock()
      and json.loads((ie._q() / "worker.lock").read_text())["pid"] == os.getpid())
(ie._q() / "worker.lock").write_text(json.dumps({"pid": os.getppid(), "ts": time.time() - ie.LOCK_MAX_AGE_S - 5}), encoding="utf-8")
check("a lock older than the max age is stale even if the pid exists", not ie.worker_alive())
(ie._q() / "worker.lock").write_text(json.dumps({"pid": os.getppid(), "ts": time.time()}), encoding="utf-8")
check("a fresh lock of a live process is respected", ie.worker_alive() and not ie._acquire_lock())
(ie._q() / "worker.lock").unlink()
_ch = subprocess.Popen([sys.executable, "-c", "pass"])
_ch.wait()
check("_pid_alive: an exited child whose handle is still open is not alive; this process is", not ie._pid_alive(_ch.pid) and ie._pid_alive(os.getpid()))
# an archived picture is never overwritten by a later one with the same stem
ie.enqueue("the tide at dawn", "t", "default", "the tide at dawn, t", 1, "c")
a1 = ie.run_next(ie.StubRenderer())["stem"]
ie.discard(a1)
ie.enqueue("the tide at dawn", "t", "default", "the tide at dawn, t", 2, "c")
a2 = ie.run_next(ie.StubRenderer())["stem"]
ie.discard(a2)
check("same subject, same day, discarded twice: two different archived pictures", a1 != a2
      and (ie._arch() / f"{a1}.webp").exists() and (ie._arch() / f"{a2}.webp").exists())

# ── arrival and the desk ──
for p in ie._ART.glob("*.json"):
    p.unlink()
for p in ie._ART.glob("*.webp"):
    p.unlink()
for p in ie._ART.glob("*.eye.json"):
    p.unlink()
ie.enqueue("the swallow's flight", "t", "default", "the swallow's flight, t", 5, "c")
rs = ie.run_next(ie.StubRenderer())
c1 = ie.scene_clause()
check("arrival: one sentence in his own words, no caption or grade",
      c1 == "A picture you made lies on the desk: the swallow's flight." and not any(w in c1.lower() for w in GRADE_WORDS))
check("arrival stays for the pulse", ie.scene_clause() == c1)
d = json.loads((ie._ART / f"{rs['stem']}.json").read_text(encoding="utf-8"))
d["announced_ts"] = time.time() - 200
(ie._ART / f"{rs['stem']}.json").write_text(json.dumps(d), encoding="utf-8")
check("after the pulse the scene line is quiet", ie.scene_clause() == "")
dt = ie.desk_tail()
check("a look at the desk lists the picture in his words", "the swallow's flight" in dt and "lies there" in dt)
from core import sensorium  # noqa: E402
check("sensorium desk hook carries it", "the swallow's flight" in sensorium._desk_parcel_tail())
# non-live process on the real data/: fenced
_a, _l = ie._ART, ie._LOG
ie._ART, ie._LOG = ROOT / "data" / "art", ROOT / "data" / "image_engine_log.jsonl"
check("non-live on real data/: enqueue refused, scene_clause '', nothing created",
      ie.enqueue("fenced", "t", "default", "fenced, t", 1)["reason"] == "not_writable" and ie.scene_clause() == "")
ie._ART, ie._LOG = _a, _l

# ── discard: archive, never unlink ──
ie.enqueue("to be given up", "t", "default", "to be given up, t", 3, "c")
rd = ie.run_next(ie.StubRenderer())
ds = ie.discard(rd["stem"])
check("discard: ok, moved to _archive, sidecar says deleted_at, nothing unlinked",
      ds["ok"] and (ie._arch() / f"{rd['stem']}.webp").exists() and (ie._arch() / f"{rd['stem']}.json").exists()
      and json.loads((ie._arch() / f"{rd['stem']}.json").read_text(encoding="utf-8"))["deleted_at"]
      and not (ie._ART / f"{rd['stem']}.webp").exists())
check("discarded picture is gone from the desk", "to be given up" not in ie.desk_tail())
check("discard refuses a bad name and a missing picture", ie.discard("../x")["ok"] is False and ie.discard("nope")["ok"] is False
      and ie.discard(rd["stem"])["ok"] is False)

# ── the eye ──
stem = rs["stem"]
img = ie._ART / f"{stem}.webp"
calls = []


async def stub_post(b64, source, url, model, timeout=120):
    calls.append((len(b64), source, url, model))
    return "<think>hmm</think> A flat patch of colour, a little darker at one corner, like paper stained by tea."


check("eye off: nothing called, stored or logged", eye.look_at(img) is None and not calls and not eye._LOG.exists()
      and eye.impression(ie._ART, stem) == "")
os.environ["NASCENCE_EYE"] = "shadow"
check("eye shadow: logs the would-be call with the prompt, sends nothing, stores nothing",
      eye.look_at(img, post=stub_post) is None and not calls and rows(eye._LOG)[-1]["event"] == "would_look"
      and "judge" in rows(eye._LOG)[-1]["prompt"] and not (ie._ART / f"{stem}.eye.json").exists())
check("eye prompts ask for a description and never a score", not any(w in (eye.PROMPT_GENERATED + eye.PROMPT_PHOTOGRAPH).lower()
      for w in ("rate", "score", "grade", "how good", "out of")))
os.environ["NASCENCE_EYE"] = "live"
os.environ["NASCENCE_EYE_SEAT"] = "http://127.0.0.1:9"
os.environ["NASCENCE_EYE_MODEL"] = "stub-vision:1b"
rec = eye.look_at(img, "generated", post=stub_post)
check("eye live: one call to the configured seat with the image", rec and len(calls) == 1 and calls[0][1:] == ("generated", "http://127.0.0.1:9", "stub-vision:1b") and calls[0][0] > 10)
ej = json.loads((ie._ART / f"{stem}.eye.json").read_text(encoding="utf-8"))
check("eye record: three layers stored separately; interpretation left empty for him",
      set(ej) == {"observation", "perceptual_record", "interpretation"} and ej["observation"]["source"] == "generated"
      and ej["observation"]["sha256"] == hashlib.sha256(img.read_bytes()).hexdigest()
      and ej["perceptual_record"]["observer"] == "stub-vision:1b" and ej["interpretation"]["text"] == "")
check("eye text is cleaned (think tags removed) and carries no grade key", "<think>" not in ej["perceptual_record"]["text"]
      and not any(k in ej["perceptual_record"] for k in ("grade", "score")))
check("the impression reaches him only through the desk look", "Looking at it, you see: A flat patch of colour" in ie.desk_tail()
      and "A flat patch of colour" not in ie.scene_clause())
os.environ["NASCENCE_EYE"] = "shadow"
check("eye not live: the desk look does not carry the impression", "you see" not in ie.desk_tail())
os.environ["NASCENCE_EYE"] = "live"


async def short_post(*a, **k):
    return "ok"


async def raising_post(*a, **k):
    raise RuntimeError("lane down")


check("unusable (too short) reply: None and logged", eye.look_at(img, post=short_post) is None and rows(eye._LOG)[-1]["event"] == "unusable")
check("a failing call: None, logged, no raise", eye.look_at(img, post=raising_post) is None and rows(eye._LOG)[-1]["event"] == "failed")
os.environ["NASCENCE_EYE_SEAT"] = "no-such-lane"
check("no seat: skipped and logged, no call", eye.look_at(img, post=stub_post) is None and rows(eye._LOG)[-1]["event"] == "skipped" and len(calls) == 1)
os.environ.pop("NASCENCE_EYE_SEAT")
from core.schema import SERVE_CHAINS  # noqa: E402
check("default eye seat is the hot lane", eye.seat()[0] == SERVE_CHAINS["hot"][0])
# the worker's after_render hook: a render is looked at when the eye is on, and a failure never reaches the worker
calls.clear()
ie.enqueue("looked at", "t", "default", "looked at, t", 8, "c")
os.environ["NASCENCE_EYE"] = "shadow"
rr = ie.run_next(ie.StubRenderer())
check("worker hook: shadow eye logs would_look for the new render", rr["outcome"] == "rendered" and rows(eye._LOG)[-1]["event"] == "would_look")
os.environ.pop("NASCENCE_EYE")

# ── no engine, no torch, no other project ──
check("torch/diffusers were never imported by any of this", "torch" not in sys.modules and "diffusers" not in sys.modules)
for fn in ("core/image_engine.py", "core/image_eye.py"):
    tree = ast.parse((ROOT / fn).read_text(encoding="utf-8"))
    doc = {id(n.body[0].value) for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef))
           and n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant)}
    bad = [n for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in doc
           and "pantry" in n.value.lower()]
    imps = [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names] + \
           [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
    check(f"{fn}: no path to or import of another project", not bad and not any("pantry" in i.lower() for i in imps))

# ── flag-OFF / render-flag table: the registry never changes ──
def table_hash(env):
    code = ("import sys,os,hashlib;sys.path.insert(0,r'%s');from core import actions;"
            "print(actions.ACTIONS[-1].family, hashlib.sha256(repr(actions.ACTIONS).encode()).hexdigest()[:16])" % str(ROOT).replace("\\", "/"))
    e = {k: v for k, v in os.environ.items() if not k.startswith("NASCENCE_")}
    e.update(env)
    return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=str(_tmp), env=e).stdout.strip().splitlines()[-1]


h_off = table_hash({})
h_draw = table_hash({"NASCENCE_DRAWING_HAND": "1"})
h_draw_render = table_hash({"NASCENCE_DRAWING_HAND": "1", "NASCENCE_DRAWING_RENDER": "1", "NASCENCE_EYE": "live"})
check("all flags off: draw absent", not h_off.startswith("draw"))
check("the render and eye flags do not change the registry table at all", h_draw == h_draw_render and h_draw.startswith("draw "))
par = subprocess.run(["git", "show", "HEAD:core/actions.py"], capture_output=True, text=True, cwd=str(ROOT), encoding="utf-8")
check("core/actions.py is untouched by this work", par.returncode == 0 and par.stdout.replace("\r\n", "\n") == (ROOT / "core" / "actions.py").read_text(encoding="utf-8").replace("\r\n", "\n"))

# ── the real data files are untouched ──
check("real data/ files and data/art listing unchanged", _snap() == BEFORE)

print("\nFAILED: %d" % len(fails) if fails else "\nALL OK")
sys.exit(1 if fails else 0)
