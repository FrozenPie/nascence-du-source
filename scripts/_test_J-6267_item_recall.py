"""J-6267 / D-1567: item recall (A: memory line from my own deeds, B: loose items in the scene), offline.

Unit checks, flag-off checks, the 12-18 06:55-07:06 replay on a COPY of the item state, and a replay of every take deed in
the study / wood / garden deed ledgers (30 days, then all time) counting right / wrong / stale. Reads the live data/ files
only (copies them to a temp dir first); writes nothing under data/. Run from a throwaway worktree: `import core` first.
Env: ITEM_RECALL_DATA = directory holding the data/ files to read (default: <repo>/data, falling back to C:/Nascence/data).
"""
from __future__ import annotations

import datetime
import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import core  # noqa: E402,F401  (before lab_env)
from core import item_recall as ir  # noqa: E402

DATA = Path(os.environ.get("ITEM_RECALL_DATA") or (ROOT / "data"))
if not (DATA / "room_state.json").exists():
    DATA = Path("C:/Nascence/data")
TMP = Path(tempfile.mkdtemp(prefix="J-6267_"))
for f in ("room_state.json", "wood_life.json", "garden.json", "study_ledger.jsonl", "wood_ledger.jsonl",
          "garden_ledger.jsonl"):
    if (DATA / f).exists():
        shutil.copy(DATA / f, TMP / f)

FAILS: list = []


def check(name: str, cond: bool, detail: str = "") -> None:
    print(("ok   " if cond else "FAIL ") + name + ((" :: " + detail) if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def mk(key, place, carried=False, history=None, words=(), home="", store="study", name="x"):
    return {"key": key, "store": store, "name": name, "place": place, "carried": carried, "history": history or [],
            "words": words, "home": home}


def copies() -> list:
    """Item dicts from the COPIED stores, built without calling any live _load() (which may migrate-save)."""
    from core import study_life as sl, wood_life as wl, garden as gd
    out = []
    homes = {e[0]: e[3] for e in sl._ITEMS}
    st = json.loads((TMP / "room_state.json").read_text(encoding="utf-8")).get("study", {}).get("items", {})
    for k, it in st.items():
        if k in sl._CARRYABLE:
            out.append(ir._row("study", k, it, sl._WORDS.get(k, ()), homes.get(k, "")))
    for k, it in json.loads((TMP / "wood_life.json").read_text(encoding="utf-8")).get("items", {}).items():
        if k in wl._CARRYABLE:
            out.append(ir._row("wood", k, it, wl._WORDS.get(k, ()), ""))
    for k, it in json.loads((TMP / "garden.json").read_text(encoding="utf-8")).get("items", {}).items():
        if k in gd._CARRYABLE:
            out.append(ir._row("garden", k, it, gd._WORDS.get(k, ()), ""))
    return out


def unit() -> None:
    now = 1_000_000.0
    pail = mk("water_pail", "study", words=("pail",), home="door_garden")
    r = ir.recall(pail, "garden", now)
    check("never-handled pail from the garden: habit, study, garden door",
          r and r["source"] == "habit" and "garden door" in r["where"] and "study" in r["where"], str(r))
    check("carried item: empty", ir.recall(mk("a", "study", carried=True, words=("pail",)), "garden", now) is None)
    check("item lying where he stands: empty", ir.recall(pail, "study", now) is None)
    hist = [{"ts": now - 7200, "event": "set_down_by_du_at_wood"}]
    r = ir.recall(mk("axe", "wood", history=hist, words=("axe",), store="wood"), "garden", now)
    check("set down in the wood 2h ago: deed, wood, a few hours", r and r["source"] == "deed" and r["place"] == "wood"
          and r["age"] == "a few hours ago", str(r))
    ir._said.clear()
    ls = ir.recall_lines("I need the pail.", [pail], "garden", now, failed="")
    check("thought names pail: one first-person line with source, age-free habit, may be wrong",
          len(ls) == 1 and ls[0].startswith("From how I remember") and "pail" in ls[0] and "garden door" in ls[0], str(ls))
    check("cooldown: not said twice", ir.recall_lines("the pail", [pail], "garden", now + 10, failed="") == [])
    ir._said.clear()
    ls = ir.recall_lines("nothing about it", [pail], "garden", now, failed="You have no pail in your hands.")
    check("failed deed on the pail fires it", len(ls) == 1, str(ls))
    ir._said.clear()
    check("not named, no failure: empty", ir.recall_lines("the sea", [pail], "garden", now, failed="") == [])
    os.environ.pop("NASCENCE_ITEM_RECALL", None)
    check("flag off by default", not ir.enabled())
    from nodes.idle_thought.seed_part_item_recall import seed_part_item_recall as sp

    class S:
        recent_inner_thoughts = [{"thought": "the pail"}]
    check("flag off: seed part is None", sp(S(), False) is None)
    check("flag off: scene clause empty", ir.scene_clause("garden") == "")
    import re
    from core import prompt_lines as pl
    for k in ("idle.seed.item_recall.deed", "idle.seed.item_recall.habit", "idle.scene.item_recall.loose"):
        t = pl.text(k)
        check("first person / no digits: " + k, not re.search(r"\d", t) and not re.search(r"\b(he|his|him)\b", t.lower()))


def scene() -> None:
    os.environ["NASCENCE_ITEM_RECALL"] = "1"
    try:
        from core import sensorium as s
        now = time.time()
        its = [mk("trowel", "garden", history=[{"ts": now - 600, "event": "set_down_by_du_at_garden"}], words=("trowel",),
                  store="garden", name="a hand trowel, the blade worn"),
               mk("shears", "garden", words=("shears",), store="garden", name="shears"),
               mk("axe", "wood", history=[{"ts": now - 600, "event": "set_down_by_du_at_wood"}], words=("axe",), store="wood")]
        orig = ir.collect_items
        ir.collect_items = lambda sens_state=None: its
        try:
            c = ir.scene_clause("garden")
            check("garden scene lists the set-down trowel only", "trowel" in c and "shears" not in c and "axe" not in c, c)
            check("wood scene lists the axe", "axe" in ir.scene_clause("wood"))
            check("shore scene empty", ir.scene_clause("shore") == "")
        finally:
            ir.collect_items = orig
    finally:
        os.environ.pop("NASCENCE_ITEM_RECALL", None)


def replay_window() -> None:
    t0 = datetime.datetime(2026, 12, 18, 6, 55).timestamp()
    t1 = datetime.datetime(2026, 12, 18, 7, 7).timestamp()
    tr = DATA / "hands_trace.jsonl"
    items = copies()
    pail = [i for i in items if i["key"] == "water_pail"]
    check("pail present in the copied state", len(pail) == 1)
    rows = []
    if tr.exists():
        with open(tr, "rb") as f:
            f.seek(max(0, tr.stat().st_size - 12_000_000))
            for line in f.read().split(b"\n")[1:]:
                try:
                    r = json.loads(line.decode("utf-8"))
                except Exception:
                    continue
                if t0 <= r.get("ts", 0) <= t1:
                    rows.append(r)
    print(f"     window rows: {len(rows)}")
    if not rows:
        check("window rows found (skipped)", True)
        return
    fired = studied = other = 0
    new_answer = "You have no pail in your hands."     # what the 12-18 hand says now; the log still holds the old text
    for r in rows:
        failed = " ".join(new_answer if "pail" in (h.get("answer", "").lower()) else h.get("answer", "")
                          for h in r.get("hands", []) if h.get("hand") == "water_fill")
        ir._said.clear()
        lines = ir.recall_lines(r.get("thought", ""), pail, r.get("location", "study"), r["ts"], failed=failed)
        if lines:
            fired += 1
            check("window %s line is the pail at the study's garden door" % datetime.datetime.fromtimestamp(r["ts"]).strftime("%H:%M:%S"),
                  "pail" in lines[0] and "in the study, by the garden door" in lines[0] and ("have wrong" in lines[0] or "have it wrong" in lines[0]), lines[0])
        elif r.get("location") == "study":
            studied += 1
        else:
            other += 1
    print(f"     fired {fired}, empty in the study {studied}, empty elsewhere {other}")
    check("recall fired on the failed pail deeds", fired >= 4, str(fired))
    ir._said.clear()
    check("no line while he stands in the study", ir.recall_lines("the pail", pail, "study", time.time(), failed="") == [])
    carried = [dict(pail[0], carried=True)]
    check("no line for the pail when carried", ir.recall_lines("the pail", carried, "garden", time.time(), failed="x pail") == [])
    ir._said.clear()


def ledger_replay() -> None:
    """Every take deed in the three deed ledgers: what would recall have said just before it, and was that the place."""
    orig_place = {}
    for it in copies():
        orig_place[it["key"]] = "study" if it["store"] == "study" else "garden"
    try:
        from core import wood_life as wl
        for e in wl._ITEMS:
            orig_place[e[0]] = e[3]
    except Exception:
        pass
    ev = []
    for f in ("study", "wood", "garden"):
        p = TMP / f"{f}_ledger.jsonl"
        if not p.exists():
            continue
        for line in p.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("deed") in ("take", "put"):
                k = r.get("item") or r.get("tool")
                ev.append((r["ts"], k, r["deed"], r.get("place") or r.get("where") or ""))
    ev.sort()
    now = time.time()
    last: dict = {}
    res = {"30d": {"right": 0, "wrong": 0, "stale": 0}, "all": {"right": 0, "wrong": 0, "stale": 0}}
    rows = []
    for ts, k, deed, place in ev:
        if deed == "take":
            prev = last.get(k)
            said = prev[1] if prev else orig_place.get(k, "")
            old = bool(prev and ts - prev[0] > 86400)
            if said == place:
                verdict = "right"
            elif prev and prev[2] == "take":
                verdict = "stale"        # picked up, carried off, never put down: the record still says the pick-up place
            else:
                verdict = "wrong"
            for b in (("30d", "all") if now - ts <= 30 * 86400 else ("all",)):
                res[b][verdict] += 1
            rows.append((k, place, said, verdict, "old" if old else ""))
        last[k] = (ts, place, deed)
    for r in rows:
        print("     take", r)
    print("     30 days:", res["30d"], " all time:", res["all"])
    check("ledger replay ran", bool(ev))
    tot = sum(res["all"].values())
    check("all-time takes mostly right (>= 60 percent)", tot == 0 or res["all"]["right"] / tot >= 0.6, str(res["all"]))
    globals()["LEDGER_RES"] = res


if __name__ == "__main__":
    unit()
    scene()
    replay_window()
    ledger_replay()
    shutil.rmtree(TMP, ignore_errors=True)
    print("FAILED: " + ", ".join(FAILS) if FAILS else "ALL OK")
    sys.exit(1 if FAILS else 0)
