"""Replay harness for the world's refusals (J-6502, plan docs/staged/world_answers_the_act.md sections 6 and 7,
ruling D-1638). Build step 1: measure the baseline before any hand changes.

What it does
  1. Reads, READ-ONLY, data/procedures_log.jsonl, data/deed_records.jsonl and data/hands_trace.jsonl and rebuilds
     the 60 linked refusals R1..R60 of the 14 days to 2026-12-24 19:41 UTC, the same join as
     docs/lab/J-6476_data/pairs.py (world row -> nearest deed record of that hand within 300 s). The kind of each
     refusal is the judgement label of docs/reviews/refusal_hand_routing_2026-12-25.md (J-6480), kept here as a table.
  2. Builds a sandbox in a temp directory: every module-level data path of the loaded core modules is pointed into
     it, and a write fence turns any other write aimed at <tree>/data into the same temp directory and counts it.
     Network connects and child processes are refused while a hand runs, so no model can be called.
  3. For each refusal in scope it resets the sandbox, sets the garden / study / wood / shore state the recorded
     answer proves (the fields the answering branch reads: wet bed, dry barrel, no pail in hand, ...), stands me in
     the recorded place, and calls the hand the way core/dispatch.py does: hand.fn(text, intention).
  4. Prints counts for pass rules 1, 2 and 5 of the plan:
       rule 1  changed acts R9 (test hole), R16 (drain trench), R7 (dead lettuce stems), R21 (fill the can):
               does the answer differ from that hand's stock line, and from each other. Baseline 0 of 4.
       rule 2  the 21 blind repeats, each replayed in the state of its first refusal: byte-identical to it.
       rule 5  the 14 true world-state refusals: the sentence, pinned against the recorded one.

What it is not
  The state is NOT a snapshot of the world at the refusal: none was kept. It is the smallest state that makes the
  recorded branch true, set on top of a temp copy of today's state files (or a fresh world with --seed fresh). A
  replay that does not return the recorded sentence is counted as "state not reproduced", never hidden.

Safety (all binding; the script refuses to run otherwise)
  - `import core` comes first and core.__file__ must sit in this tree. lab_env is not used.
  - The garden, room, wood, fieldcraft and shore state paths must resolve OUTSIDE <tree>/data and outside
    C:/Nascence/data after the rebase, or the script exits 2 before any hand is called.
  - profile.LIVE must be False. Nothing here calls mark_live().

Usage
  python scripts/replay_refusal_pairs.py            counts only
  python scripts/replay_refusal_pairs.py --rows     one line per replayed refusal as well
  python scripts/replay_refusal_pairs.py --json-out PATH   (PATH must be outside data/)
"""
from __future__ import annotations

import argparse
import builtins
import collections
import copy
import datetime
import hashlib
import io
import json
import os
import random
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
CANONICAL_DATA = Path(r"C:\Nascence") / "data"
TREE_DATA = ROOT / "data"

# The window J-6476 / J-6480 read: 14 days to the last world row they saw (2026-12-24 19:41:17.8 UTC).
WINDOW_END = 1798141277.8
WINDOW_DAYS = 14
LINK_S = 300          # world row -> deed record, as pairs.py
TRACE_S = 8           # deed record -> hands_trace row
EXPECT_LINKED = 60

# ── judgement labels (docs/reviews/refusal_hand_routing_2026-12-25.md, section 2) ─────────────────────────────
WRONG_HAND = (29, 30, 39, 46, 47, 50, 51, 52, 2, 22, 24, 38, 44, 56, 57, 58, 59)
CHANGED_ACT = (8, 9, 11, 16, 7, 21, 36, 45)
TRUE_NO = (6, 18, 42, 41, 3, 40, 53, 48, 31, 1, 5, 14, 54, 60)
# everything else of the 60 is a blind repeat (21)
RULE1 = {9: "test hole", 16: "drain trench", 7: "dead lettuce stems", 21: "fill the watering can"}

# numbering check: (R number, hand, start of the recorded deed). If these do not hold, the logs are not the ones
# the labels were made on, and every label above would be on the wrong row.
ANCHORS = ((7, "weed", "weed the dead lettuce stems"), (9, "dig", "dig a small hole to feel"),
           (16, "dig", "dig a small trench"), (21, "water_fill", "fill the watering can"),
           (40, "lamp", "light the lamp"), (41, "shore", "climb the cliff path"),
           (60, "water", "water the bed where the worms"))

# The plain act of a hand: what its one stock answer is measured from, in the same state.
PLAIN_ACT = {"dig": "I will dig the bed", "weed": "I will weed the bed",
             "water_fill": "I will fill the pail at the barrel"}

# A hand line reworded on purpose since the refusals were recorded: (recorded sentence, today's sentence, why).
# A replay that returns the new wording for an old recorded sentence is the same answer, not a changed one. The
# builder of a later step adds his own rewording here (plan section 3.3 rewords the waterlogged line).
KNOWN_REWORDINGS = (
    ("You go to the barrel and turn the tap: a trickle, then nothing. The barrel is dry. It needs rain.",
     "You go to the barrel and turn the tap: a trickle, then nothing. The barrel is dry.",
     "commit 1b7dfbd3, 2026-12-20: the dry barrel no longer says it needs rain"),
)


# J-6504 (plan case 3.3): with the switch `garden_earthworks` ON, the plain dig on a waterlogged bed says only what
# happened. The recipe puts the fork and the trowel at the bed, and the dig hand names the fork first.
EARTHWORKS_REWORDINGS = (
    ("The bed is waterlogged; digging now would only make a puddled mess of it. Let it drain.",
     "You push the fork in and the bed closes over it like porridge; water fills the cut. Nothing turns.",
     "J-6504, switch garden_earthworks on: the waterlogged refusal no longer says Let it drain"),
)
EARTHWORKS_ON = False     # set by run() from core.garden_earthworks.on(), after the sandbox is built

# J-6504: blind repeats that, with the switch on, are repeats of a NEW act (labelled when every dig got one line):
# repeat -> the first refusal of that same act. R10 and R23 are the test hole again (first R9), R17 the trench (R16).
NEW_ACT_REPEATS = {10: 9, 23: 9, 17: 16}


def todays_wording(sentence: str) -> str:
    if EARTHWORKS_ON:
        for old, new, _why in EARTHWORKS_REWORDINGS:
            if sentence == old:
                return new
    for old, new, _why in KNOWN_REWORDINGS:
        if sentence == old:
            return new
    return sentence


# recorded answer (start) -> name of the state recipe that makes that branch true
RECIPE_BY_ANSWER = (
    ("The bed is waterlogged", "bed_waterlogged"),
    ("You go over the bed, but it is clean", "bed_clean"),
    ("You go to the barrel and turn the tap", "barrel_dry"),
    ("You water the bed, but the soil was already wet through", "bed_wet_barrel_full"),
    ("You already have a pair of long-handled grass shears", "shears_in_hand"),
    ("The netting is already stretched over the bed", "bed_netted"),
    ("You have no pail in your hands", "no_pail"),
    ("There are no dry logs to split", "no_dry_logs"),
    ("There is nothing here to saw", "nothing_to_saw"),
    ("You would need the water pail, filled, or a scoop of sand", "fire_and_no_pail"),
    ("There is nothing in the grate to bank", "grate_cold"),
    ("You turn up the wick and strike a match", "lamp_dry"),
    ("Not in the dark.", "night_on_the_shore"),
)


# ── read-only inputs ──────────────────────────────────────────────────────────────────────────────────────────
def _read_jsonl(path: Path) -> list:
    out = []
    with open(path, "r", encoding="utf-8") as f:      # read mode only; this script never opens these for write
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except Exception:
                continue
    return out


def build_refusals(data_dir: Path, window_end: float = WINDOW_END, days: int = WINDOW_DAYS) -> dict:
    """The linked refusals of the window, numbered R1.. by time, each with its deed record and hands_trace row."""
    P = _read_jsonl(Path(data_dir) / "procedures_log.jsonl")
    D = _read_jsonl(Path(data_dir) / "deed_records.jsonl")
    world_all = [p for p in P if p.get("event") == "world" and p.get("ts", 0) <= window_end + 0.05]
    if not world_all:
        return {"world": 0, "refused": 0, "rows": []}
    now = max(p["ts"] for p in world_all)
    W = [p for p in world_all if p["ts"] >= now - days * 86400]
    by_hand = collections.defaultdict(list)
    for d in D:
        by_hand[d.get("hand")].append(d)
    rows = []
    refused = [p for p in W if p.get("outcome") == "refused"]
    for p in sorted(refused, key=lambda p: p["ts"]):
        fam = p["key"].split(":", 1)[1]
        cands = by_hand.get(fam) or []
        if not cands:
            continue
        d = min(cands, key=lambda d: abs(d["ts"] - p["ts"]))
        if abs(d["ts"] - p["ts"]) >= LINK_S:
            continue
        rows.append({"ts": p["ts"], "family": fam, "where": p.get("where") or d.get("place") or "study",
                     "deed": d.get("deed") or "", "answer": d.get("answer") or "", "deed_ts": d["ts"],
                     "thought": d.get("thought") or "", "intention": "", "act_kind": "", "act_object": "",
                     "traced": False})
    for i, r in enumerate(rows, 1):
        r["n"] = i
    # hands_trace carries what the dispatcher was really handed: thought, intention and my structured act
    trace_path = Path(data_dir) / "hands_trace.jsonl"
    if rows and trace_path.exists():
        lo = min(r["deed_ts"] for r in rows) - 60
        hi = max(r["deed_ts"] for r in rows) + 60
        want = sorted(rows, key=lambda r: r["deed_ts"])
        with open(trace_path, "r", encoding="utf-8") as f:
            for line in f:
                if '"hands": []' in line:
                    continue
                try:
                    t = json.loads(line)
                except Exception:
                    continue
                ts = t.get("ts", 0)
                if ts < lo or ts > hi:
                    continue
                for r in want:
                    if r["traced"] or abs(ts - r["deed_ts"]) > TRACE_S:
                        continue
                    if any(h.get("hand") == r["family"] and (h.get("answer") or "") == r["answer"]
                           for h in t.get("hands") or []):
                        r.update(thought=t.get("thought") or r["thought"], intention=t.get("intention") or "",
                                 act_kind=t.get("act_kind") or "", act_object=t.get("act_object") or "",
                                 where=t.get("location") or r["where"], traced=True)
                        break
    return {"world": len(W), "refused": len(refused), "rows": rows, "window_end": now}


def kind_of(n: int) -> str:
    if n in WRONG_HAND:
        return "wrong_hand"
    if n in CHANGED_ACT:
        return "changed_act"
    if n in TRUE_NO:
        return "true_no"
    return "blind_repeat"


def first_refusal(rows: list, r: dict) -> dict | None:
    """The first refusal a blind repeat repeats: the earliest refusal of the same hand with the same recorded
    sentence, walking back in steps of at most 24 hours."""
    same = [x for x in rows if x["family"] == r["family"] and x["answer"] == r["answer"] and x["ts"] < r["ts"]]
    cur, found = r, None
    for x in sorted(same, key=lambda x: -x["ts"]):
        if cur["ts"] - x["ts"] <= 86400:
            found, cur = x, x
        else:
            break
    return found


def check_numbering(rows: list) -> list:
    """Problems that mean the R numbers no longer point at the rows the labels were made on."""
    bad = []
    if len(rows) != EXPECT_LINKED:
        bad.append(f"linked refusals {len(rows)}, expected {EXPECT_LINKED}")
    by_n = {r["n"]: r for r in rows}
    for n, fam, start in ANCHORS:
        r = by_n.get(n)
        if not r or r["family"] != fam or not r["deed"].startswith(start):
            bad.append(f"R{n} is not the {fam} deed that starts '{start}'")
    return bad


# ── the sandbox ───────────────────────────────────────────────────────────────────────────────────────────────
def _under(path, root: Path):
    try:
        return Path(os.path.normpath(os.path.abspath(os.fspath(path)))).relative_to(root)
    except (ValueError, TypeError):
        return None


def _data_rel(path):
    """`path` relative to this tree's data/ or to C:/Nascence/data, else None."""
    if isinstance(path, int) or path is None:
        return None
    for root in (TREE_DATA, CANONICAL_DATA):
        rel = _under(path, root)
        if rel is not None:
            return rel
    return None


class Sandbox:
    """A temp-directory world. Nothing under <tree>/data or C:/Nascence/data is written while it is installed."""

    STATE_MODULES = (("garden", "_F"), ("sensorium", "_STATE_F"), ("wood_life", "_F"), ("fieldcraft", "_F"),
                     ("shore_life", "_F"))

    def __init__(self, seed: str = "copy", tmp: Path | None = None):
        self.seed_mode = seed
        self.tmp = Path(tmp) if tmp else Path(tempfile.mkdtemp(prefix="J-6502_replay_"))
        if _data_rel(self.tmp) is not None:
            raise SystemExit("REFUSED: the sandbox directory itself is under data/")
        self.world = self.tmp / "world"
        self.seed_dir = self.tmp / "seed"
        self.world.mkdir(parents=True, exist_ok=True)
        self.seed_dir.mkdir(parents=True, exist_ok=True)
        self.fence_hits = collections.Counter()      # writes aimed at live data, turned into the sandbox
        self.net_refused = 0
        self.proc_refused = 0
        self.rebased = 0
        self._hand_running = False
        self._twin_dbs = []
        self._installed = False
        self._real = {}

    # -- the write fence ---------------------------------------------------------------------------------------
    def _map(self, path, for_write: bool):
        rel = _data_rel(path)
        if rel is None:
            return path
        twin = self.world / rel
        if for_write:
            self.fence_hits[str(rel).replace("\\", "/")] += 1
            twin.parent.mkdir(parents=True, exist_ok=True)
            return str(twin)
        return str(twin) if twin.exists() else path

    def install_fence(self) -> None:
        if self._installed:
            return
        self._installed = True
        sb = self
        R = self._real
        R["open"], R["io_open"], R["connect"] = builtins.open, io.open, sqlite3.connect
        for n in ("replace", "rename", "remove", "unlink", "mkdir", "makedirs", "rmdir"):
            R[n] = getattr(os, n)
        R["sock_connect"], R["sock_connect_ex"] = socket.socket.connect, socket.socket.connect_ex
        R["popen_init"] = subprocess.Popen.__init__

        def _is_write(mode) -> bool:
            return any(c in str(mode) for c in "wax+")

        def _open(file, mode="r", *a, **kw):
            return R["open"](sb._map(file, _is_write(mode)), mode, *a, **kw)

        def _io_open(file, mode="r", *a, **kw):
            return R["io_open"](sb._map(file, _is_write(mode)), mode, *a, **kw)

        def _two(name):
            def f(src, dst, *a, **kw):
                return R[name](sb._map(src, True), sb._map(dst, True), *a, **kw)
            return f

        def _one(name):
            def f(path, *a, **kw):
                return R[name](sb._map(path, True), *a, **kw)
            return f

        def _connect(database, *a, **kw):
            twin = False
            if isinstance(database, (str, os.PathLike)) and not str(database).startswith((":", "file:")):
                mapped = sb._map(database, True)         # an empty twin; the live database is never opened
                database = mapped
                twin = _under(mapped, sb.tmp) is not None
            elif str(database).startswith("file:") and _data_rel(str(database)[5:].split("?")[0]) is not None:
                raise sqlite3.OperationalError("J-6502 sandbox: live database refused")
            con = R["connect"](database, *a, **kw)
            if twin:
                sb._twin_dbs.append(con)
            return con

        def _sock_connect(self_, *a, **kw):
            if sb._hand_running:
                sb.net_refused += 1
                raise ConnectionRefusedError("J-6502 sandbox: no network while a hand runs")
            return R["sock_connect"](self_, *a, **kw)

        def _sock_connect_ex(self_, *a, **kw):
            if sb._hand_running:
                sb.net_refused += 1
                return 10061
            return R["sock_connect_ex"](self_, *a, **kw)

        def _popen_init(self_, *a, **kw):
            if sb._hand_running:
                sb.proc_refused += 1
                raise OSError("J-6502 sandbox: no child process while a hand runs")
            return R["popen_init"](self_, *a, **kw)

        builtins.open, io.open, sqlite3.connect = _open, _io_open, _connect
        os.replace, os.rename = _two("replace"), _two("rename")
        for n in ("remove", "unlink", "mkdir", "makedirs", "rmdir"):
            setattr(os, n, _one(n))
        socket.socket.connect, socket.socket.connect_ex = _sock_connect, _sock_connect_ex
        subprocess.Popen.__init__ = _popen_init

    def uninstall_fence(self) -> None:
        if not self._installed:
            return
        R = self._real
        builtins.open, io.open, sqlite3.connect = R["open"], R["io_open"], R["connect"]
        for n in ("replace", "rename", "remove", "unlink", "mkdir", "makedirs", "rmdir"):
            setattr(os, n, R[n])
        socket.socket.connect, socket.socket.connect_ex = R["sock_connect"], R["sock_connect_ex"]
        subprocess.Popen.__init__ = R["popen_init"]
        self._installed = False

    # -- path rebase -------------------------------------------------------------------------------------------
    def rebase_modules(self) -> int:
        """Point every module-level Path constant that sits under data/ into the sandbox. Run again after each hand
        call, because hands import their helpers lazily."""
        n = 0
        for name, mod in list(sys.modules.items()):
            if mod is None or not (name == "core" or name.startswith(("core.", "nodes.", "scripts."))):
                continue
            try:
                items = list(vars(mod).items())
            except Exception:
                continue
            for attr, v in items:
                if not isinstance(v, Path):
                    continue
                if name == "core.profile":
                    continue                    # the write fence's own anchors: they must keep naming the real data/
                rel = _data_rel(v)
                if rel is None:
                    continue
                try:
                    setattr(mod, attr, self.world / rel)
                    n += 1
                except Exception:
                    pass
        self.rebased += n
        return n

    # -- build -------------------------------------------------------------------------------------------------
    def build(self) -> "Sandbox":
        import core                                    # FIRST: the tree under test
        core_file = Path(core.__file__).resolve()
        if _under(core_file, ROOT) is None:
            raise SystemExit(f"REFUSED: core was imported from {core_file}, not from {ROOT}")
        self.install_fence()
        from core import profile
        if profile.LIVE:
            raise SystemExit("REFUSED: profile.LIVE is True in this process")
        from core import sensorium, garden, study_life, wood_life, fieldcraft, shore_life, dispatch  # noqa: F401
        from core import hands, supply, garden_soil, garden_life, inventory, world_objects, world_substrate  # noqa: F401
        from core import activity_memory, procedures, life  # noqa: F401
        from core import provisions  # noqa: F401  (J-6505: in a tree with no data/ its first load writes; it must be rebased first)
        self.m = {"profile": profile, "sensorium": sensorium, "garden": garden, "study_life": study_life,
                  "wood_life": wood_life, "fieldcraft": fieldcraft, "shore_life": shore_life, "dispatch": dispatch}
        # seed: a temp copy of today's state files, taken before the rebase moves the constants
        if self.seed_mode == "copy":
            for modname, attr in self.STATE_MODULES:
                src = getattr(self.m[modname], attr)
                rel = _data_rel(src)
                if rel is None:
                    continue
                try:
                    if Path(src).is_file():
                        dst = self.seed_dir / rel
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(src, dst)          # opens the live file for READ only
                except Exception:
                    pass
        self.rebase_modules()
        self.assert_safe()
        self._restore_files()
        sensorium.state = {}
        sensorium._load()
        garden._state = None
        garden._load()
        study_life._st()
        self.rebase_modules()
        self.assert_safe()
        self._pristine_sens = copy.deepcopy(sensorium.state)
        self._pristine_garden = copy.deepcopy(garden._state)
        # whatever the loaders wrote on first load (a bootstrap, an item migration) is part of the seed
        for modname, attr in self.STATE_MODULES:
            p = Path(getattr(self.m[modname], attr))
            if p.is_file():
                dst = self.seed_dir / p.relative_to(self.world)
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p, dst)
        return self

    def assert_safe(self) -> None:
        """The check the briefing asks for: refuse to run if a world state path resolves under data/."""
        for modname, attr in self.STATE_MODULES:
            p = Path(getattr(self.m[modname], attr)).resolve()
            if _under(p, CANONICAL_DATA.resolve()) is not None or _under(p, TREE_DATA.resolve()) is not None:
                raise SystemExit(f"REFUSED: core.{modname}.{attr} resolves to {p}, which is under data/. "
                                 f"No hand was called.")
            if _under(p, self.world.resolve()) is None:
                raise SystemExit(f"REFUSED: core.{modname}.{attr} resolves to {p}, outside the sandbox.")
        if self.m["profile"].LIVE:
            raise SystemExit("REFUSED: profile.LIVE is True in this process")

    def _restore_files(self) -> None:
        for modname, attr in self.STATE_MODULES:
            p = Path(getattr(self.m[modname], attr))
            src = self.seed_dir / p.relative_to(self.world)
            try:
                if src.is_file():
                    p.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(src, p)
                elif p.exists():
                    p.unlink()
                prev = p.with_name(p.name + ".prev")
                if prev.exists():
                    prev.unlink()
            except Exception:
                pass

    def reset(self) -> None:
        self._restore_files()
        self.m["sensorium"].state = copy.deepcopy(self._pristine_sens)
        self.m["garden"]._state = copy.deepcopy(self._pristine_garden)
        self.m["garden"]._last_save = 0.0
        self._daylight = None

    # -- state recipes: the fields the answering branch reads ---------------------------------------------------
    def _g(self) -> dict:
        return self.m["garden"]._load()

    def _study(self) -> dict:
        return self.m["study_life"]._st()

    def _garden_item(self, key: str, here: bool = True, carried: bool = False) -> None:
        it = self._g()["items"].setdefault(key, {"id": f"garden_item_{key}", "key": key, "name": key, "pos": [5, 5, 0],
                                                 "bio": "", "history": []})
        it["carried"] = carried
        it["place"] = "garden" if here else "study"

    def _wood(self, **kv) -> None:
        wl = self.m["wood_life"]
        d = wl._load()
        for k, v in kv.items():
            if k.startswith("item_"):
                d["items"][k[5:]]["place"] = v
                d["items"][k[5:]]["carried"] = False
            else:
                d[k] = v
        wl._save(d)

    def recipe_bed_waterlogged(self) -> None:
        g = self._g(); g["moisture"] = 0.95
        self._garden_item("trowel"); self._garden_item("hand_fork")

    def recipe_bed_clean(self) -> None:
        g = self._g(); g["weeds"] = 0.0
        gm = self.m["garden"]
        for p in g["plants"].values():
            if gm.CATALOGUE[p["species"]]["kind"] == "weed" and p.get("slot") is not None and p["stage"] != "dead":
                p["slot"] = None                     # a weed by the wall is not a weed in the bed

    def recipe_bed_clean_dead_lettuce(self) -> None:
        """R7: the bed has no live weed, and dead lettuce stands in it."""
        self.recipe_bed_clean()
        g = self._g(); gm = self.m["garden"]
        dead = [p for p in g["plants"].values() if p["species"] == "lettuce" and p["stage"] == "dead"
                and p.get("slot") is not None]
        used = {p.get("slot") for p in g["plants"].values()}
        free = [s for s in range(len(gm._BED_SLOTS)) if s not in used]
        import time as _t
        now = _t.time()
        for i in range(max(0, 4 - len(dead))):
            if not free:
                break
            slot = free.pop(0)
            pid = f"garden_plant_lettuce_j6502_{i}"
            g["plants"][pid] = {"id": pid, "species": "lettuce", "slot": slot, "pos": gm._BED_SLOTS[slot],
                                "stage": "dead", "vigour": 0.0, "height": 9, "moisture": 0.9, "age_days": 40,
                                "sown_ts": now - 40 * 86400, "germ_ts": now - 33 * 86400, "stage_ts": now - 2 * 86400,
                                "last_cut_ts": 0, "cuts": 0, "pests": 0.0, "frost_burn": 0.0, "origin": "sown_by_du",
                                "died_ts": now - 2 * 86400, "cause": "rot",
                                "history": [{"ts": now - 40 * 86400, "event": "sown"},
                                            {"ts": now - 2 * 86400, "event": "died"}]}

    def recipe_barrel_dry(self) -> None:
        g = self._g(); g["barrel"] = 0.0
        self._garden_item("watering_can")

    def recipe_bed_wet_barrel_full(self) -> None:
        g = self._g(); g["barrel"] = 0.7; g["moisture"] = 0.9
        self._garden_item("watering_can")

    def recipe_shears_in_hand(self) -> None:
        self._garden_item("shears", carried=True)

    def recipe_bed_netted(self) -> None:
        g = self._g(); g["netted"] = True
        self._garden_item("netting")

    def recipe_no_pail(self) -> None:
        it = self._study()["items"]["water_pail"]
        it["carried"] = False; it["place"] = "study"
        self._g()["barrel"] = 0.0                    # 12-19: the barrel was dry that day
        self._garden_item("watering_can")

    def recipe_no_dry_logs(self) -> None:
        self._wood(logs_dry=0, rounds=0, item_axe="garden")

    def recipe_nothing_to_saw(self) -> None:
        self._wood(limbs_home=0, item_bow_saw="garden")

    def recipe_fire_and_no_pail(self) -> None:
        self.m["sensorium"].state["fire"] = "embers"
        it = self._study()["items"]["water_pail"]
        it["carried"] = False; it["place"] = "study"

    def recipe_grate_cold(self) -> None:
        self.m["sensorium"].state["fire"] = "out"

    def recipe_lamp_dry(self) -> None:
        st = self._study()
        st["lamp_lit"] = False; st["lamp_oil"] = 0.0; st["matches"] = 20

    def recipe_night_on_the_shore(self) -> None:
        s = self.m["sensorium"]
        s.state["weather"] = "high cloud"; s.state["wind"] = "light air"
        self._daylight = "night"

    def recipe_for(self, r: dict) -> str | None:
        if r.get("n") == 7 and r["answer"].startswith("You go over the bed, but it is clean"):
            return "bed_clean_dead_lettuce"
        for start, name in RECIPE_BY_ANSWER:
            if r["answer"].startswith(start):
                return name
        return None

    # -- one replay --------------------------------------------------------------------------------------------
    def texts_for(self, r: dict) -> list:
        """What core/dispatch.py hands a hand: my structured act first ('I will ' + act_object, no intention), then
        the thought with its intention. The deed phrase of the record is the last resort for an untraced row."""
        out = []
        if (r.get("act_kind") or "").lower() == "world" and r.get("act_object"):
            out.append(("act_object", "I will " + r["act_object"].strip().rstrip("."), ""))
        if r.get("thought"):
            out.append(("thought", r["thought"], r.get("intention") or ""))
        if r.get("deed"):
            out.append(("deed", "I will " + r["deed"].strip().rstrip("."), ""))
        return out

    def call_hand(self, family: str, text: str, intention: str, where: str) -> str | None:
        hand = self.m["dispatch"]._BY_FAMILY.get(family)
        if hand is None:
            return None
        s = self.m["sensorium"]
        s.state["location"] = where
        real_daylight = s._daylight
        if self._daylight:
            phase = self._daylight
            s._daylight = lambda: phase
        self._hand_running = True
        try:
            return hand.fn(text, intention)
        finally:
            self._hand_running = False
            s._daylight = real_daylight
            self.rebase_modules()

    def replay(self, r: dict, state_of: dict | None = None, texts: list | None = None) -> dict:
        """Replay refusal `r` in the state of `state_of` (itself when None). Returns the answer and how it came."""
        src = state_of or r
        recipe = self.recipe_for(src)
        if recipe is None:
            return {"answer": None, "route": "", "recipe": None}
        for route, text, intention in (texts or self.texts_for(r)):
            self.reset()
            random.seed(1000 + int(r.get("n") or 0))
            getattr(self, "recipe_" + recipe)()
            ans = self.call_hand(r["family"], text, intention, src["where"])
            if ans:
                return {"answer": ans, "route": route, "recipe": recipe}
        return {"answer": None, "route": "", "recipe": recipe}

    def replay_sequence(self, state_of: dict, steps: list) -> list:
        """J-6504: several refusals replayed one after another in ONE world (no reset between them), starting from
        the state of `state_of`. Returns one answer per step. Used to read what a repeated new act gets after the
        first one changed the state."""
        recipe = self.recipe_for(state_of)
        if recipe is None:
            return [None for _ in steps]
        self.reset()
        random.seed(1000 + int(state_of.get("n") or 0))
        getattr(self, "recipe_" + recipe)()
        out = []
        for r in steps:
            ans = None
            for _route, text, intention in self.texts_for(r):
                ans = self.call_hand(r["family"], text, intention, state_of["where"])
                if ans:
                    break
            out.append(ans)
        return out

    def close(self) -> None:
        """Take the fence off and remove the temp world. The module path constants stay pointed into the removed
        directory, so this process still cannot reach the live stores through them afterwards."""
        for con in self._twin_dbs:
            try:
                con.close()
            except Exception:
                pass
        self._twin_dbs = []
        self.uninstall_fence()
        shutil.rmtree(self.tmp, ignore_errors=True)
        if self.tmp.exists():
            import atexit
            atexit.register(shutil.rmtree, str(self.tmp), True)


# ── the three reads ───────────────────────────────────────────────────────────────────────────────────────────
def run(rows: list, sb: Sandbox) -> dict:
    global EARTHWORKS_ON
    by_n = {r["n"]: r for r in rows}
    res = {"rows": []}
    try:
        from core import garden_earthworks as _ew, actions as _ac
        EARTHWORKS_ON = bool(_ew.on())
        res["earthworks"] = {"on": EARTHWORKS_ON, "table_words": bool(_ac.DIG_EARTHWORKS_ON)}
    except Exception:
        EARTHWORKS_ON = False
        res["earthworks"] = {"on": False, "table_words": False}

    # rule 1: the changed acts
    r1 = []
    for n, name in RULE1.items():
        r = by_n.get(n)
        if not r:
            continue
        got = sb.replay(r)
        plain = sb.replay(r, texts=[("plain", PLAIN_ACT[r["family"]], "")])
        stock = plain["answer"]
        differs = bool(got["answer"]) and got["answer"] != stock and got["answer"] != todays_wording(r["answer"])
        r1.append({"n": n, "act": name, "family": r["family"], "answer": got["answer"], "stock": stock,
                   "recorded": r["answer"], "route": got["route"], "differs": differs,
                   "reproduced": got["answer"] == todays_wording(r["answer"])})
    answers = [x["answer"] for x in r1 if x["answer"]]
    res["rule1"] = {"of": len(r1), "differ_from_stock": sum(x["differs"] for x in r1),
                    "distinct_answers": len(set(answers)), "reproduced": sum(x["reproduced"] for x in r1),
                    "stock_found": sum(1 for x in r1 if x["stock"]), "rows": r1}

    # J-6504: every changed act with what it gets today (for a reader; no pass rule counts R8, R11, R36, R45)
    res["changed_acts"] = [{"n": n, "family": by_n[n]["family"], "recorded": by_n[n]["answer"],
                            "answer": sb.replay(by_n[n])["answer"]} for n in CHANGED_ACT if n in by_n]

    # rule 2: the blind repeats, in the state of their first refusal
    r2, r2new = [], []
    for r in rows:
        if kind_of(r["n"]) != "blind_repeat":
            continue
        if EARTHWORKS_ON and r["n"] in NEW_ACT_REPEATS and NEW_ACT_REPEATS[r["n"]] in by_n:
            # a repeat of a new act: the first one changed the state, so the repeat gets the state-true "already"
            # line, and that line repeats byte-identical while the state holds (plan section 6, rule 2)
            first = by_n[NEW_ACT_REPEATS[r["n"]]]
            a_first, a_again, a_third = sb.replay_sequence(first, [first, r, r])
            r2new.append({"n": r["n"], "first": first["n"], "family": r["family"], "first_answer": a_first,
                          "answer": a_again, "third": a_third,
                          "already_line": bool(a_again) and a_again != a_first and "already" in a_again,
                          "repeats_identical": a_again is not None and a_again == a_third})
            continue
        first = first_refusal(rows, r) or r
        got = sb.replay(r, state_of=first)
        got_first = sb.replay(first)
        r2.append({"n": r["n"], "first": first["n"], "family": r["family"], "answer": got["answer"],
                   "first_recorded": first["answer"], "first_replayed": got_first["answer"], "route": got["route"],
                   "identical": got["answer"] is not None and got["answer"].encode("utf-8") == first["answer"].encode("utf-8"),
                   "identical_reworded": got["answer"] is not None and got["answer"] == todays_wording(first["answer"]),
                   "identical_to_replayed_first": got["answer"] is not None and got["answer"] == got_first["answer"]})
    res["rule2"] = {"of": len(r2), "identical": sum(x["identical"] for x in r2),
                    "identical_reworded": sum(x["identical_reworded"] for x in r2),
                    "identical_to_replayed_first": sum(x["identical_to_replayed_first"] for x in r2),
                    "no_answer": sum(1 for x in r2 if x["answer"] is None),
                    "by_family": dict(collections.Counter(x["family"] for x in r2)), "rows": r2,
                    "new_act": {"of": len(r2new), "already_line": sum(x["already_line"] for x in r2new),
                                "repeats_identical": sum(x["repeats_identical"] for x in r2new), "rows": r2new}}

    # rule 5: the true world-state refusals, pinned
    r5 = []
    for r in rows:
        if kind_of(r["n"]) != "true_no":
            continue
        got = sb.replay(r)
        r5.append({"n": r["n"], "family": r["family"], "answer": got["answer"], "recorded": r["answer"],
                   "route": got["route"], "same": got["answer"] == r["answer"],
                   "same_reworded": got["answer"] == todays_wording(r["answer"])})
    pin = hashlib.sha256("\n".join(f"R{x['n']}|{x['answer']}" for x in r5).encode("utf-8")).hexdigest()[:16]
    res["rule5"] = {"of": len(r5), "same_as_recorded": sum(x["same"] for x in r5),
                    "same_reworded": sum(x["same_reworded"] for x in r5),
                    "no_answer": sum(1 for x in r5 if x["answer"] is None),
                    "distinct_sentences": len({x["answer"] for x in r5 if x["answer"]}), "pin_sha": pin, "rows": r5}
    res["fence"] = {"live_writes_turned_away": sum(sb.fence_hits.values()), "files": dict(sb.fence_hits),
                    "network_refused": sb.net_refused, "child_process_refused": sb.proc_refused,
                    "paths_rebased": sb.rebased}
    return res


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Replay the world's refusals on a temp-path world (J-6502).")
    ap.add_argument("--data", default=str(TREE_DATA), help="directory holding the three logs (read only)")
    ap.add_argument("--window-end", type=float, default=WINDOW_END)
    ap.add_argument("--seed", choices=("copy", "fresh"), default="copy",
                    help="copy: temp copy of today's state files; fresh: a newly made world")
    ap.add_argument("--rows", action="store_true", help="one line per replayed refusal")
    ap.add_argument("--json-out", default="", help="write the full result here (must be outside data/)")
    ap.add_argument("--no-numbering-check", action="store_true")
    ap.add_argument("--earthworks", choices=("env", "on", "off"), default="env",
                    help="J-6504 switch garden_earthworks for this run: on / off set NASCENCE_FLOW_GARDEN_EARTHWORKS "
                         "before core is imported; env (default) leaves it as the caller has it (unset = off)")
    a = ap.parse_args(argv)
    if a.earthworks != "env":
        if "core.actions" in sys.modules:
            print("REFUSED: --earthworks was given after core.actions was imported; the dig row is already built"); return 2
        os.environ["NASCENCE_FLOW_GARDEN_EARTHWORKS"] = "1" if a.earthworks == "on" else "0"
    if a.json_out and _data_rel(Path(a.json_out).resolve()) is not None:
        print("REFUSED: --json-out is under data/"); return 2

    built = build_refusals(Path(a.data), a.window_end)
    rows = built["rows"]
    kinds = collections.Counter(kind_of(r["n"]) for r in rows)
    end = datetime.datetime.fromtimestamp(built.get("window_end", 0), datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
    print(f"window: {WINDOW_DAYS} days to {end} UTC | world acts {built['world']} | refused {built['refused']} | "
          f"linked to a deed record {len(rows)} | joined to hands_trace {sum(r['traced'] for r in rows)}")
    print("kinds (J-6480 labels): " + ", ".join(f"{k} {kinds[k]}" for k in ("wrong_hand", "changed_act", "blind_repeat", "true_no")))
    bad = [] if a.no_numbering_check else check_numbering(rows)
    if bad:
        print("REFUSED: the logs do not match the rows the labels were made on:")
        for b in bad:
            print("  - " + b)
        return 3

    sb = Sandbox(seed=a.seed).build()
    try:
        res = run(rows, sb)
    finally:
        fence = dict(sb.fence_hits)
        sb.close()
    r1, r2, r5, fz = res["rule1"], res["rule2"], res["rule5"], res["fence"]
    ew = res.get("earthworks") or {}
    print(f"switch garden_earthworks (J-6504): {'ON' if ew.get('on') else 'off'} | hole and trench in the dig row: "
          f"{'yes' if ew.get('table_words') else 'no'}")
    print(f"sandbox: seed={a.seed} | data paths rebased {fz['paths_rebased']} | writes aimed at live data and turned "
          f"into the sandbox {fz['live_writes_turned_away']} | network refused {fz['network_refused']} | "
          f"child processes refused {fz['child_process_refused']}")
    print(f"RULE 1 changed acts: {r1['differ_from_stock']} of {r1['of']} differ from the hand's stock line | "
          f"distinct answers among them {r1['distinct_answers']} | stock line found for {r1['stock_found']} | "
          f"recorded sentence reproduced {r1['reproduced']} of {r1['of']}")
    print(f"RULE 2 blind repeats: {r2['identical_reworded']} of {r2['of']} byte-identical to the first refusal's "
          f"sentence in today's wording ({r2['identical']} to the bytes recorded then) | identical to the first "
          f"refusal replayed {r2['identical_to_replayed_first']} | no answer "
          f"{r2['no_answer']} | by hand {r2['by_family']}")
    if r2["new_act"]["of"]:
        na = r2["new_act"]
        print(f"RULE 2 repeats of a new act (R10, R23 the test hole again; R17 the trench again): {na['already_line']} of "
              f"{na['of']} get the state-true already line after the first cut | that line repeats byte-identical "
              f"{na['repeats_identical']} of {na['of']}")
    print(f"RULE 5 true refusals: {r5['same_reworded']} of {r5['of']} return the recorded sentence in today's wording "
          f"({r5['same_as_recorded']} the bytes recorded then) | no answer "
          f"{r5['no_answer']} | distinct sentences {r5['distinct_sentences']} | pin {r5['pin_sha']}")
    if a.rows:
        for x in r1["rows"]:
            print(f"  R{x['n']} [{x['act']}] via {x['route'] or '-'} differs={x['differs']} :: {x['answer']}")
        for x in res.get("changed_acts") or []:
            print(f"  changed act R{x['n']} ({x['family']}) :: {x['answer']}")
        for x in r2["rows"]:
            print(f"  R{x['n']} repeat of R{x['first']} ({x['family']}) via {x['route'] or '-'} identical={x['identical']} :: {x['answer']}")
        for x in r2["new_act"]["rows"]:
            print(f"  R{x['n']} new-act repeat of R{x['first']} ({x['family']}) already={x['already_line']} "
                  f"repeats={x['repeats_identical']} :: first: {x['first_answer']} || again: {x['answer']}")
        for x in r5["rows"]:
            print(f"  R{x['n']} ({x['family']}) via {x['route'] or '-'} same={x['same']} :: {x['answer']}")
        if fence:
            print("  fenced files: " + ", ".join(f"{k} x{v}" for k, v in sorted(fence.items())))
    if a.json_out:
        with open(a.json_out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
