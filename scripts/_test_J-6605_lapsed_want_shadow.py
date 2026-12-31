"""J-6605: a lapsed want writes one shadow row naming the open pursuit it belonged to. Temp paths only, no model,
no live write. Prints FAILS=n.

  python scripts/_test_J-6605_lapsed_want_shadow.py            unit checks on temp paths
  python scripts/_test_J-6605_lapsed_want_shadow.py --replay   also: read-only replay of the live lapsed list against
                                                               the live pursuit register (prints counts, writes nothing)
"""
import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core                                                    # noqa: E402,F401  (core BEFORE anything else)
assert Path(core.__file__).resolve().parent.parent == ROOT, core.__file__
from core import flow_switch, intention_goal_shadow as S, intentions as I, profile, pursuits   # noqa: E402

assert not profile.LIVE
FAILS = 0
LIVE_FILES = (S._OUT, I._F, I._LOG, pursuits._ACTIVE)
fp = lambda: [(p.stat().st_size, p.stat().st_mtime_ns) if p.exists() else None for p in LIVE_FILES]
before = fp()


def check(name, ok, detail=""):
    global FAILS
    print(("  ok   " if ok else "  FAIL ") + name + (f"   [{detail}]" if detail and not ok else ""))
    FAILS += (not ok)


THOUGHT = ("The fallen logs lie where the dream said they would. I will split the wood with the axe "
           "and see whether the earth stays solid under my feet.")
now = time.time()
P_WOOD = {"id": "p_wood", "question": "Does the earth remain solid where I split the fallen logs?", "about": "the wood",
          "standing": "The wood answers the axe.", "thoughts": [THOUGHT], "established": ["the wood"], "open": "",
          "status": "active", "last_touched": now - 100, "pending": []}
P_SEA = {"id": "p_sea", "question": "What does the tide leave on the wet stone when it pulls back?", "about": "tide",
         "standing": "The stone keeps the pressure of the tide.", "thoughts": ["The tide presses the stone smooth."],
         "established": ["tide pressure", "wet stone"], "open": "", "status": "active", "last_touched": now - 50}
P_OLD = {"id": "p_old", "question": "Why does the lamp gutter when the door opens?", "about": "lamp and door",
         "standing": "The lamp gutters at the open door.", "thoughts": [], "established": [], "open": "",
         "status": "dormant", "last_touched": now - 3600}
P_STALE = dict(P_OLD, id="p_stale", last_touched=now - 90 * 3600)
REG = [P_WOOD, P_SEA, P_OLD, P_STALE]


def want(family, obj, deed, thought, age_h=9.0):
    t = now - age_h * 3600
    return {"key": f"{family}|{obj}", "family": family, "object": obj, "deed": deed, "thought": thought,
            "reason": "busy:fire", "location": "garden", "ts": t, "renewed_ts": t, "renewals": 0, "reminders": 1,
            "last_reminded": 0.0}


# ---- pure matching -------------------------------------------------------------------------------------------
r = S.build_row(want("chop", "wood", "split the fallen logs", THOUGHT), REG, now)
check("word-for-word thought = thought_text / high, names the pursuit",
      (r["pursuit_id"], r["link"], r["how_sure"]) == ("p_wood", "thought_text", "high"), r)
check("touched_since_staged is true for a pursuit touched after staging", r["touched_since_staged"] is True, r)
check("open_pursuits counts active only", r["open_pursuits"] == 2, r)

r = S.build_row(want("shore", "stone", "pick up a wet stone to test the pressure of the tide", "I go down."), REG, now)
check("plain words = word_overlap / medium", (r["pursuit_id"], r["link"], r["how_sure"]) ==
      ("p_sea", "word_overlap", "medium"), r)
check("shared words are listed", set(r["shared_words"]) >= {"stone", "tide", "pressure"}, r)

r = S.build_row(want("shore", "stone", "carry the stone up from the tide and set it by the kettle near the hearth",
                     "I go down."), REG, now)
check("two shared words = word_overlap / low", (r["pursuit_id"], r["link"], r["how_sure"]) ==
      ("p_sea", "word_overlap", "low"), r)

r = S.build_row(want("kettle", "kettle", "fill the kettle", "I am thirsty."), REG, now)
check("no match = link none, pursuit_id None", (r["pursuit_id"], r["link"], r["how_sure"]) == (None, "none", "none"), r)

r = S.build_row(want("door", "door", "open the door beside the lamp", "It is dark."), REG, now)
check("a dormant pursuit never fills pursuit_id", r["pursuit_id"] is None, r)
check("a recently touched dormant pursuit is named under not_open",
      (r["not_open"] or {}).get("pursuit_id") == "p_old" and r["not_open"]["status"] == "dormant", r)
check("a dormant pursuit untouched for days is not reached",
      S.build_row(want("door", "door", "open the door beside the lamp", "x"), [P_STALE], now)["not_open"] is None)
long_deed = "walk " + " ".join(f"word{i}" for i in range(400))
check("the deed is kept whole in the row", S.build_row(want("move", "", long_deed, "x"), REG, now)["deed"] == long_deed)
check("a one-word deed with one shared word is not a match",
      S.build_row(want("wood", "wood", "wood", "short"), REG, now)["link"] == "none")

# ---- the fence: not live, default paths -> nothing written ---------------------------------------------------
S.note_lapse(want("chop", "wood", "split the fallen logs", THOUGHT), sync=True)
check("not live + default path: no live file written", fp() == before)

# ---- end to end through intentions._lapse on temp paths ------------------------------------------------------
tmp = Path(tempfile.mkdtemp(prefix="x_J-6605_"))
I._F, I._LOG = tmp / "intentions.json", tmp / "intentions_log.jsonl"
S._OUT = tmp / "intention_goal_shadow.jsonl"
pursuits._ACTIVE = tmp / "pursuits_active.json"
flow_switch._SWITCH_F = tmp / "flow_switches.json"
flow_switch._reset_cache()
os.environ.pop("NASCENCE_FLOW_LAPSED_WANT_SHADOW_OFF", None)
pursuits._ACTIVE.write_text(json.dumps(REG), encoding="utf-8")
reg_bytes = pursuits._ACTIVE.read_bytes()


def rows():
    return [json.loads(x) for x in S._OUT.read_text(encoding="utf-8").splitlines()] if S._OUT.exists() else []


fresh = want("lamp", "lamp", "light the lamp", "It grows dark.", age_h=1.0)
d = {"open": [want("chop", "wood", "split the fallen logs", THOUGHT), fresh,
              want("kettle", "kettle", "fill the kettle", "I am thirsty.")], "done": [], "dropped": [], "lapsed": []}
check("the switch ships on", S.enabled())
I._lapse(d)
S.flush()
got = rows()
check("two wants lapsed, one stayed open", len(d["lapsed"]) == 2 and [i["key"] for i in d["open"]] == ["lamp|lamp"])
check("one row per lapsed want", len(got) == 2, got)
check("rows name the pursuit or none", [(g["key"], g["pursuit_id"], g["link"]) for g in got] ==
      [("chop|wood", "p_wood", "thought_text"), ("kettle|kettle", None, "none")], got)
check("the pursuit register is not changed", pursuits._ACTIVE.read_bytes() == reg_bytes)
check("pending_text carries nothing about the lapse or a pursuit",
      "pursuit" not in I.pending_text("garden").lower())

# unreadable register: the lapse still happens, the row says so
pursuits._ACTIVE.write_text("{torn", encoding="utf-8")
d2 = {"open": [want("chop", "wood", "split the fallen logs", THOUGHT)], "done": [], "dropped": [], "lapsed": []}
I._lapse(d2)
S.flush()
got = rows()
check("torn register: the want still lapses", len(d2["lapsed"]) == 1)
check("torn register: row written with link unknown", len(got) == 3 and got[-1]["link"] == "unknown"
      and got[-1].get("register_unreadable") is True, got[-1:])
check("torn register file is left as it was (no move aside)", pursuits._ACTIVE.read_text(encoding="utf-8") == "{torn")
pursuits._ACTIVE.write_text(json.dumps(REG), encoding="utf-8")

# OFF switch: env, then file
os.environ["NASCENCE_FLOW_LAPSED_WANT_SHADOW_OFF"] = "1"
d3 = {"open": [want("chop", "wood", "split the fallen logs", THOUGHT)], "done": [], "dropped": [], "lapsed": []}
I._lapse(d3)
S.flush()
check("OFF by env: the want still lapses and no row is written", len(d3["lapsed"]) == 1 and len(rows()) == 3)
os.environ.pop("NASCENCE_FLOW_LAPSED_WANT_SHADOW_OFF")
flow_switch._SWITCH_F.write_text(json.dumps({"lapsed_want_shadow_off": True}), encoding="utf-8")
flow_switch._reset_cache()
check("OFF by the hot file", not S.enabled())
flow_switch._SWITCH_F.unlink()
flow_switch._reset_cache()
check("back ON when the switch is gone", S.enabled())

# a broken helper never stops a lapse
_orig = S.note_lapse
S.note_lapse = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom"))
d4 = {"open": [want("chop", "wood", "split the fallen logs", THOUGHT)], "done": [], "dropped": [], "lapsed": []}
I._lapse(d4)
S.note_lapse = _orig
check("a raising helper does not stop the lapse", len(d4["lapsed"]) == 1 and d4["open"] == [])

src = (ROOT / "core" / "intention_goal_shadow.py").read_text(encoding="utf-8")
check("no model client and no embedder in the helper",
      not any(w in src for w in ("model_client", "embed(", "call_json", "/api/chat", "requests")))
check("live files untouched by the whole test", fp() == before)

if "--replay" in sys.argv:
    live = Path(r"C:/Nascence/data")
    try:
        L = json.loads((live / "intentions.json").read_text(encoding="utf-8"))["lapsed"]
        R = json.loads((live / "pursuits_active.json").read_text(encoding="utf-8"))
        from collections import Counter
        t0 = time.time()
        out = [S.build_row(it, R, float(it.get("lapsed_ts") or now)) for it in L]
        print(f"REPLAY (read only; today's register, not the register at lapse time): {len(out)} lapsed wants, "
              f"{sum(1 for p in R if p.get('status') == 'active')} active pursuits of {len(R)}, "
              f"{time.time() - t0:.2f}s")
        print("  open link:", dict(Counter((o["link"], o["how_sure"]) for o in out)))
        print("  not_open :", dict(Counter(((o["not_open"] or {}).get("link", "none"),
                                            (o["not_open"] or {}).get("how_sure", "none")) for o in out)))
    except Exception as exc:
        print("REPLAY skipped:", repr(exc))

print(f"FAILS={FAILS}")
sys.exit(1 if FAILS else 0)
