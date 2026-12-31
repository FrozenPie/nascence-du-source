"""Hermetic test for J-4564 (D-0910): the completion_tension cup of the Dosed Coupling raised dose.

No LLM, no hub, no embedder, no memory DB. Every store the code under test reads or writes is pointed at a temp
directory OUTSIDE any data/ tree before anything runs (read side too): coupling_rides (_DATA, _LOG, _OUTCOMES),
pursuits (_DIR, _ACTIVE, _SHADOW, _SERIES), frontier, done_when, guidance injection log; memory_service.ask,
store._embed, goal_offer.offered_pursuit and pursuits._is_rested are stubbed.

Part A proves the flag-off identity: with COUPLING_RAISED_DOSE False the changed modules write the same bytes as the
base commit's modules for the same scripted sequence, the helper does nothing, and nodes/inner_monologue_node.py
differs from the base only by the fail-open import and one guarded line.
Part B exercises the cup with the flag on.

Run from the tree under test:  python scripts/_test_J-4564_climate_cup.py
"""
from __future__ import annotations
import importlib.util, json, random, subprocess, sys, tempfile, time, types
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
import core.coupling_rides as cpl
import core.pursuits as pu
import core.frontier as fr
import core.done_when as dw
import core.follow_line as fl
import core.guidance_learning as gl
import core.goal_offer as go
import core.memory_service as ms
import core.memory.store as mstore
from nodes.idle_thought import climate_cup as cc

BASE = "6ad20245"     # the commit this job was cut from
HOOK_COMMIT = "8ca09e13"   # the J-4564 commit that added the import and the hook (its parent is BASE)
TMP = Path(tempfile.mkdtemp(prefix="J-4564_"))
assert "data" not in [p.lower() for p in TMP.parts], TMP

ok_all = True
n_pass = n_fail = 0
def check(name, cond):
    global ok_all, n_pass, n_fail
    ok_all = ok_all and bool(cond)
    n_pass += bool(cond); n_fail += (not cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}")

# ── a settable clock (every module under test calls time.time()) ──
CLOCK = [1_800_000_000.0]
_real_time = time.time
time.time = lambda: CLOCK[0]

# ── isolation ──
def point_cpl(mod, sub):
    d = TMP / sub; d.mkdir(parents=True, exist_ok=True)
    mod._DATA = d; mod._LOG = d / "coupling_rides.jsonl"
    if hasattr(mod, "_OUTCOMES"):
        mod._OUTCOMES = d / "coupling_cup_outcomes.jsonl"
    return d
def point_pu(mod, sub):
    d = TMP / sub; d.mkdir(parents=True, exist_ok=True)
    mod._DIR = d; mod._ACTIVE = d / "a.json"; mod._SHADOW = d / "s.jsonl"; mod._SERIES = d / "ser.jsonl"
    mod._is_rested = lambda p: False
    return d
def reset_cpl(mod):
    mod._REG.clear(); mod._pub_stats.clear(); mod._last_seen.clear(); mod._last_pub_seen.clear(); mod._spring.clear()
    mod._probe_last.clear(); mod._climate_last_logged.update({"ts": 0.0, "coords": None})
    if hasattr(mod, "_CUP_CLIMATE"):
        mod._CUP_CLIMATE = None; mod._climate_cup_prev_fire = False
        mod._climate_cup_reads_since_take = mod.CLIMATE_CUP_MIN_READS; mod._climate_cup_seq = 0

fr._F = TMP / "frontier.json"; dw.STORE = TMP / "done_when.jsonl"
fr._SEM_SHADOW_LOG = TMP / "sem.jsonl"; fl.SHADOW_LOG = TMP / "fl.jsonl"
gl._INJECT_LOG = TMP / "inject.jsonl"
mstore.DB_PATH = TMP / "never_opened.db"
ms.ask = lambda *a, **k: []
ms.note_usage = lambda *a, **k: None
mstore._embed = lambda *a, **k: None
go.offered_pursuit = lambda pid: None
point_cpl(cpl, "cpl_new"); point_pu(pu, "pu_new")
for p in (cpl._LOG, cpl._OUTCOMES, pu._ACTIVE, pu._SHADOW, gl._INJECT_LOG, fr._F, dw.STORE):
    assert TMP in Path(p).parents, p

def rows(path, **match):
    if not Path(path).exists():
        return []
    out = [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
    return [r for r in out if all(r.get(k) == v for k, v in match.items())]

class Eng:
    """Just enough of ClimateEngine for publish_climate()."""
    def __init__(self):
        self.ct = 0.30
        self.field = types.SimpleNamespace(as_dict=lambda: {"completion_tension": self.ct, "identity_pressure": 0.2})
        self.dissonance = types.SimpleNamespace(value=0.1, explore_value=0.2)
    def ignition_level(self):
        return 0.5

def climate_script(mod, eng):
    """The same scripted sequence for the base and the new module: a quiet run, a spike, reads at the seed."""
    for i in range(30):
        eng.ct = 0.30 + (0.01 if i % 2 else 0.0)
        CLOCK[0] += 5; mod.publish_climate(eng)
    eng.ct = 0.90
    CLOCK[0] += 5; mod.publish_climate(eng)
    CLOCK[0] += 5; mod.publish_climate(eng)
    out = []
    CLOCK[0] += 40; out.append(mod.read("idle thought seed", "climate", keys=["completion_tension"], dose="cup"))
    CLOCK[0] += 40; mod.probe("idle thought seed")
    CLOCK[0] += 40; out.append(mod.read("idle thought seed", "climate", dose="cup"))
    CLOCK[0] += 40; out.append(mod.read("idle thought seed", "witness", keys=["verdict", "topic"], dose="cup"))
    return out

def load_base(relpath, modname):
    """The base commit's copy of a module, loaded under another name (read-only git show). None if unavailable."""
    try:
        src = subprocess.run(["git", "-C", str(ROOT), "show", f"{BASE}:{relpath}"], capture_output=True, check=True).stdout
        f = TMP / (modname + ".py"); f.write_bytes(src)
        spec = importlib.util.spec_from_file_location("core." + modname, f)
        m = importlib.util.module_from_spec(spec); sys.modules["core." + modname] = m; spec.loader.exec_module(m)
        return m, src.decode("utf-8")
    except Exception as exc:
        print(f"  (base module {relpath} unavailable: {type(exc).__name__}: {exc})")
        return None, None

def mk(pid, **kw):
    now = CLOCK[0]
    d = {"id": pid, "question": "Why does the pool nearest the wall stay full at low tide?", "about": "tide",
         "born": now - 7200, "standing": "The wall shelters it and the channel refills it " + pid, "thoughts": ["t"],
         "established": [], "open": "Does the channel run under the wall?", "centroid": [1.0, 0.0],
         "recent_vecs": [[1.0, 0.0]], "advances": 5, "restates": 0, "coheres": 0, "scatters": 0,
         "last_touched": now - 7200, "heat": 0.6, "status": "active", "cycle_id": "cyc" + pid}
    d.update(kw)
    return d

def node():
    return types.SimpleNamespace(_train_id="tr-1", _train_len=0, _train_kind="thought", _bored_streak=0, _goal_offered=None)
def state():
    return types.SimpleNamespace(cycle_id="cyc-test", recent_inner_thoughts=[])
def latch(v=0.9):
    cpl._climate_cup_seq += 1
    cpl._CUP_CLIMATE = {"cup_id": f"cc-test-{cpl._climate_cup_seq}", "completion_tension": v, "z": 7.5, "ema": 0.31,
                        "ts": CLOCK[0]}
    cpl._climate_cup_reads_since_take = cpl.CLIMATE_CUP_MIN_READS
    return cpl._CUP_CLIMATE["cup_id"]

# ═════════════════════════ PART A: flag off = identical ═════════════════════════
print("[A1] the flag is ON in the module since J-5239 (12-09); Part A forces it OFF to prove the flag-off identity")
check("COUPLING_RAISED_DOSE is True in the committed module (J-5239 flip)", cpl.COUPLING_RAISED_DOSE is True)
cpl.COUPLING_RAISED_DOSE = False

print("[A2] coupling_rides, flag off, writes the same bytes as the base commit")
base_cpl, _ = load_base("core/coupling_rides.py", "coupling_rides_base")
t0 = CLOCK[0]
reset_cpl(cpl); new_out = climate_script(cpl, Eng())
new_bytes = cpl._LOG.read_bytes()
if base_cpl is not None:
    point_cpl(base_cpl, "cpl_base"); CLOCK[0] = t0
    base_out = climate_script(base_cpl, Eng())
    check("ride log byte-identical to the base module's", new_bytes == base_cpl._LOG.read_bytes() and len(new_bytes) > 500)
    check("read() return values identical to the base module's", new_out == base_out)
else:
    check("base module available for the byte comparison", False)
check("no cup latched, no cup row, no outcome file", cpl._CUP_CLIMATE is None and b"climate_cup" not in new_bytes
      and b"cup_id" not in new_bytes and not cpl._OUTCOMES.exists())
cpl.log_cup_outcome({"kind": "gate_pass"})
check("log_cup_outcome is a no-op with the flag off", not cpl._OUTCOMES.exists())

print("[A3] the helper, flag off: returns '' and touches nothing")
calls = []
_read, _rs = cpl.read, pu.return_seed
cpl.read = lambda *a, **k: calls.append("read")
pu.return_seed = lambda *a, **k: calls.append("return_seed")
cpl._CUP_CLIMATE = {"cup_id": "x", "completion_tension": 0.9, "z": 9, "ts": CLOCK[0]}    # even with a cup present
st = state(); st.recent_inner_thoughts.append({"ts": CLOCK[0], "thought": "a thought", "about": "x"})
size_before = cpl._LOG.stat().st_size
r1 = cc.seed_part_climate_cup(node(), st, False, False, True)
r2 = cc.seed_part_climate_cup(node(), st, True, True, False)
cpl.read, pu.return_seed = _read, _rs
check("returns '' (falsy, so _think appends nothing)", r1 == "" and r2 == "")
check("no read, no pursuit call", calls == [])
check("no row written anywhere, nothing pending", cpl._LOG.stat().st_size == size_before and not cpl._OUTCOMES.exists()
      and cc._pending is None and cc._seq is None and not gl._INJECT_LOG.exists())
cpl._CUP_CLIMATE = None

print("[A4] pursuits.return_seed() with no arguments behaves as the base commit's")
base_pu, _ = load_base("core/pursuits.py", "pursuits_base")
def pu_script(mod):
    out = []
    mod._RETURN_COOLDOWN = 1500.0; mod._RETURN_P = 0.35; mod._last_return = 0.0
    mod._save([mk("p1"), mk("p2", heat=0.9), mk("self1", question="What is my own identity, my self?")])
    random.seed(4564)
    for _ in range(12):
        CLOCK[0] += 1600
        r = mod.return_seed()
        out.append(r)
    out.append(("rng", random.random()))
    return out
t1 = CLOCK[0]
new_pu_out = pu_script(pu)
new_shadow = pu._SHADOW.read_bytes() if pu._SHADOW.exists() else b""
if base_pu is not None:
    point_pu(base_pu, "pu_base"); CLOCK[0] = t1
    base_pu_out = pu_script(base_pu)
    check("same lines, same Nones, same random stream position", new_pu_out == base_pu_out
          and any(new_pu_out[:-1]) and not all(new_pu_out[:-1]))
    check("pursuits_shadow.jsonl byte-identical", new_shadow == base_pu._SHADOW.read_bytes() and len(new_shadow) > 50)
else:
    check("base module available for the pursuits comparison", False)
check("ordinary returns carry no door field", b'"door"' not in new_shadow)

print("[A5] nodes/inner_monologue_node.py differs from the base by the import and ONE guarded line")
try:
    import difflib
    old = subprocess.run(["git", "-C", str(ROOT), "show", f"{BASE}:nodes/inner_monologue_node.py"],
                         capture_output=True, check=True).stdout.decode("utf-8").splitlines()
    # J-5144: this pin used to diff the CURRENT file against BASE, so it went red as soon as any later job touched
    # inner_monologue_node.py. The property is about the J-4564 commit itself (8ca09e13, whose parent is BASE), so the
    # new side is that commit's file; the current file is checked separately below for the hook still being there.
    new = subprocess.run(["git", "-C", str(ROOT), "show", f"{HOOK_COMMIT}:nodes/inner_monologue_node.py"],
                         capture_output=True, check=True).stdout.decode("utf-8").splitlines()
    _cur = (ROOT / "nodes" / "inner_monologue_node.py").read_text(encoding="utf-8")
    added = [l[1:] for l in difflib.unified_diff(old, new, n=0, lineterm="") if l.startswith("+") and not l.startswith("+++")]
    removed = [l for l in difflib.unified_diff(old, new, n=0, lineterm="") if l.startswith("-") and not l.startswith("---")]
    hook = [l for l in added if "seed_part_climate_cup" in l]
    check("nothing removed, 5 lines added (4 import, 1 hook)", not removed and len(added) == 5 and len(hook) == 1)
    check("the J-4564 hook and import are still in the current file", "seed_part_climate_cup" in _cur and "climate_cup as _climate_cup" in _cur)
    check("the hook appends only what the helper returns, and only if truthy", hook and hook[0].strip().startswith(
        "if _climate_cup and (_cc := _climate_cup.seed_part_climate_cup(self, state, _holding, _hold_quiet, wandering)): "
        "seed_parts.append(_cc)"))
except Exception as exc:
    check(f"source comparison ran ({type(exc).__name__}: {exc})", False)

# ═════════════════════════ PART B: flag on ═════════════════════════
cpl.COUPLING_RAISED_DOSE = True
point_cpl(cpl, "cpl_on"); point_pu(pu, "pu_on"); gl._INJECT_LOG = TMP / "inject_on.jsonl"
reset_cpl(cpl); CLOCK[0] += 10_000

print("[B1] a rising spike places one cup; a sustained spike does not place a second")
eng = Eng()
for i in range(30):
    eng.ct = 0.30 + (0.01 if i % 2 else 0.0); CLOCK[0] += 5; cpl.publish_climate(eng)
check("quiet run: no cup", cpl._CUP_CLIMATE is None)
eng.ct = 0.90; CLOCK[0] += 5; cpl.publish_climate(eng)
first = dict(cpl._CUP_CLIMATE or {})
check("spike: cup latched with a number, z and id", first.get("completion_tension") == 0.9 and (first.get("z") or 0) >= cpl.SPIKE_Z
      and str(first.get("cup_id", "")).startswith("cc-"))
CLOCK[0] += 5; cpl.publish_climate(eng)
check("still spiking next tick: same cup (rising edge only)", (cpl._CUP_CLIMATE or {}).get("cup_id") == first.get("cup_id")
      and len(rows(cpl._LOG, kind="climate_cup_placed")) == 1)

print("[B2] read() is the door: consume-once, ride row carries the cup_id")
v = cpl.read("idle thought seed", "climate", keys=["cup_id", "completion_tension", "z", "ts"], dose="cup")
check("first read takes it", v and v["cup_id"] == first["cup_id"] and v["completion_tension"] == 0.9)
check("second read gets nothing", cpl.read("idle thought seed", "climate", dose="cup") is None)
rr = rows(cpl._LOG, kind="ride", line="climate", dose="cup")
check("two ride rows; the taking one has cup_id and a non-null what_changed_next", len(rr) == 2
      and rr[0]["cup_id"] == first["cup_id"] and rr[0]["what_changed_next"] and rr[1]["cup_id"] is None)

print("[B3] at most 1 cup per 5 seed reads; a capped cup stays latched")
cid = latch(); cpl._climate_cup_reads_since_take = 1       # one read since the last take
got = [cpl.read("idle thought seed", "climate", keys=["cup_id"], dose="cup") for _ in range(4)]
check("reads 2-4 since the take are capped, the 5th takes it", got[:3] == [None, None, None] and got[3] == {"cup_id": cid})
check("capped reads logged as capped", [r["cup_state"] for r in rows(cpl._LOG, kind="ride", line="climate")[-4:]]
      == ["capped", "capped", "capped", "taken"])

print("[B4] an untaken cup expires after 30 min and leaves a gate-pass row")
cid = latch(); CLOCK[0] += cpl.CLIMATE_CUP_TTL_S + 1
check("expired cup is not delivered", cpl.read("idle thought seed", "climate", dose="cup") is None and cpl._CUP_CLIMATE is None)
ex = rows(cpl._OUTCOMES, cup_id=cid)
check("outcome row: not_deliverable / expired", len(ex) == 1 and ex[0]["arm"] == "not_deliverable" and ex[0]["reason"] == "expired")

print("[B5] the helper: delivered, cooldown, held back, sequence, mid-thread, quiet hold")
pu._RETURN_COOLDOWN = 1500.0; pu._RETURN_P = 0.35; pu._last_return = 0.0
pu._save([mk("p1"), mk("p2", heat=0.9), mk("self1", question="What is my own identity, my self?")])
_rand = random.random
random.random = lambda: 0.99                              # the wandering coin would fail every time
nd, st = node(), state()
cid0 = latch(); CLOCK[0] += 30
line0 = cc.seed_part_climate_cup(nd, st, False, False, False)
g0 = rows(cpl._OUTCOMES, cup_id=cid0, kind="gate_pass")
check("pass 0 delivered on a non-wandering seed, coin not consulted", bool(line0) and len(g0) == 1 and g0[0]["arm"] == "delivered"
      and g0[0]["holdback_seq"] == 0 and g0[0]["pursuit_id"] == "p2" and g0[0]["latency_s"] == 30.0)
check("the line is the pursuit return's own template, nothing about the climate",
      any(line0.startswith(o.split("{")[0]) for o in pu._RETURN_OPENINGS) and "Does the channel run under the wall?" in line0
      and "0.9" not in line0 and "tension" not in line0.lower() and "completion" not in line0.lower())
check("the return is logged as an injection and marked door=cup", len(rows(gl._INJECT_LOG, cycle_id="pursuit_return:p2")) == 1
      and [r.get("door") for r in rows(pu._SHADOW, event="returned")] == ["cup"])
check("the return's cooldown was spent", pu._last_return == CLOCK[0])
st.recent_inner_thoughts.append({"ts": CLOCK[0] + 2, "thought": "The channel does run under the wall.", "about": "tide"})

cid1 = latch(); CLOCK[0] += 60
line1 = cc.seed_part_climate_cup(nd, st, False, False, True)
g1 = rows(cpl._OUTCOMES, cup_id=cid1, kind="gate_pass")
check("inside the 25 min cooldown: not deliverable (cooldown), nothing returned", line1 == "" and g1[0]["arm"] == "not_deliverable"
      and g1[0]["reason"] == "cooldown" and g1[0]["holdback_seq"] is None)
a0 = rows(cpl._OUTCOMES, cup_id=cid0, kind="after")
check("pass 0's after row: the thought that followed, no text copied", len(a0) == 1 and a0[0]["thought_followed"] is True
      and a0[0]["arm"] == "delivered" and len(a0[0]["thought_sha"]) == 12 and a0[0]["about"] == "tide"
      and "The channel" not in json.dumps(a0[0]))

CLOCK[0] += 1600; cid2 = latch(); CLOCK[0] += 5
line2 = cc.seed_part_climate_cup(nd, st, False, False, False)
check("pass 1 delivered", bool(line2) and rows(cpl._OUTCOMES, cup_id=cid2, kind="gate_pass")[0]["holdback_seq"] == 1)
a1 = rows(cpl._OUTCOMES, cup_id=cid1, kind="after")
check("a pass with no thought after it still gets an after row", len(a1) == 1 and a1[0]["thought_followed"] is False)

CLOCK[0] += 1600; cid3 = latch(); CLOCK[0] += 5
lr_before, n_ret = pu._last_return, len(rows(pu._SHADOW, event="returned"))
line3 = cc.seed_part_climate_cup(nd, st, False, False, False)
g3 = rows(cpl._OUTCOMES, cup_id=cid3, kind="gate_pass")
check("pass 2 is the held-back control: no line, the would-be pursuit recorded", line3 == "" and g3[0]["arm"] == "held_back"
      and g3[0]["holdback_seq"] == 2 and g3[0]["pursuit_id"] in ("p1", "p2"))
check("a held-back pass spends no cooldown and logs no return or injection", pu._last_return == lr_before
      and len(rows(pu._SHADOW, event="returned")) == n_ret and len(rows(gl._INJECT_LOG)) == 2)

cc._seq = None                                            # a restart: the sequence is re-counted from the log
cid4 = latch(); CLOCK[0] += 5
line4 = cc.seed_part_climate_cup(nd, st, False, False, False)
check("after a restart the sequence continues at 3 (delivered)", bool(line4)
      and rows(cpl._OUTCOMES, cup_id=cid4, kind="gate_pass")[0]["holdback_seq"] == 3)
check("holdback rule is one in three", [cc.holdback_for(i) for i in range(6)] == [False, False, True, False, False, True])

CLOCK[0] += 1600; cid5 = latch(); CLOCK[0] += 5
line5 = cc.seed_part_climate_cup(nd, st, True, False, False)
g5 = rows(cpl._OUTCOMES, cup_id=cid5, kind="gate_pass")
check("a train is held (mid-thread): nothing delivered, sequence untouched", line5 == "" and g5[0]["reason"] == "mid_thread"
      and g5[0]["mid_thread"] is True and cc._seq == 4)

cid6 = latch(); n_rides = len(rows(cpl._LOG, kind="ride", line="climate"))
line6 = cc.seed_part_climate_cup(nd, st, True, True, False)
check("quiet hold: no read at all, the cup stays latched", line6 == "" and (cpl._CUP_CLIMATE or {}).get("cup_id") == cid6
      and len(rows(cpl._LOG, kind="ride", line="climate")) == n_rides)

pu._save([mk("self1", question="What is my own identity, my self?"), mk("thin", advances=1)])
CLOCK[0] += 1600                                          # past the cooldown, still inside the cup's 30 min
line7 = cc.seed_part_climate_cup(nd, st, False, False, True)
g7 = rows(cpl._OUTCOMES, cup_id=cid6, kind="gate_pass")
check("no eligible pursuit (self-topic, too few advances): not deliverable", line7 == "" and g7[0]["reason"] == "no_eligible_pursuit")
random.random = _rand

allrows = rows(cpl._OUTCOMES)
check("every gate pass that reached a seed has a non-null arm; outcome kinds are gate_pass/after only",
      all(r.get("arm") for r in allrows) and {r["kind"] for r in allrows} == {"gate_pass", "after"})

print("[C] nothing leaked into a data/ directory")
for d in (ROOT / "data", Path("C:/Nascence/data")):
    f = d / "coupling_cup_outcomes.jsonl"
    check(f"no outcome file under {d}", not f.exists())
check("every path used sits under the temp dir", all(TMP in Path(p).parents for p in
      (cpl._LOG, cpl._OUTCOMES, pu._ACTIVE, pu._SHADOW, gl._INJECT_LOG)))

time.time = _real_time
print(f"\n{'ALL PASS' if ok_all else 'FAILURES'}: {n_pass} passed, {n_fail} failed   (temp dir {TMP})")
sys.exit(0 if ok_all else 1)
