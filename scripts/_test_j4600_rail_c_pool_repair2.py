"""J-4600: Rail C pool repair 2. Hermetic: temp log, stub embedder, no live store. Run from the worktree:
python scripts/_test_j4600_rail_c_pool_repair2.py  (exit 0 = ALL OK)"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
sys.path.insert(1, str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402

assert ROOT in Path(core.__file__).resolve().parents, core.__file__
lab_env.isolate()
from core import grounding_injection as gi  # noqa: E402

fails = []


def ok(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


ok(gi.is_index_fragment("70 46 White-throated Sparrow, young, p. 70 47 Redpoll, p. 71 48 Siskin"), "index fragment row 8 rejected")
ok(gi.is_index_fragment("41 63 Wood Pewee, p. 40 64 Tennessee Warbler, p. 97 65 Vireo"), "index fragment row 13 rejected")
ok(not gi.is_index_fragment("He walked down to the river in 1887 and watched the barges drift past the old mill until dark."), "prose with one year kept")
ok(gi.is_stock_letter("My dear Friend, I hope this letter finds you in good health and good spirits."), "stock letter rejected")
ok(not gi.is_stock_letter("My dear Friend, I hope you are well. The garden wall collapsed after the storm and I found "
                          "a nest of field mice beneath the stones, which I moved to the shed."), "letter with content kept")

tmp = Path(tempfile.mkdtemp(prefix="j4600_"))
gi._LOG = tmp / "gi.jsonl"
gi._seed_pick_counts = lambda: None
gi.recent_curiosity_themes = lambda *a, **k: []
gi.gather = lambda state=None, now=None: [{"pool": "reading", "text": "a quiet passage about rivers", "ref": "b"}]
stub = lambda t: None  # noqa: E731
sig = {"about": "x", "source": "dmn", "train_kind": "k", "train_len": 1}
r1 = gi.observe(dict(sig), "t1", None, live={}, now=2000.0, embed=stub, bored_streak=2)
ok(r1["would_inject"] and r1["pick"] and r1["pools_v"] == gi.POOLS_V, "first double_repeat injects with pick, pools_v current")
cnt = dict(gi._pick_counts)
r2 = gi.observe(dict(sig), "t2", None, live={}, now=2100.0, embed=stub, bored_streak=2)
ok(r2["cooldown_blocked"] and not r2["would_inject"], "second is cooled, not would_inject")
ok(r2.get("pick") is not None and r2.get("candidates"), "cooled row carries the would-be pick and candidates")
ok(gi._pick_counts == cnt and gi._last_inject_ts == 2000.0, "cooled row changes no pick count and no cooldown stamp")
r3 = gi.observe(dict(sig), "t3", None, live={}, now=2200.0, embed=stub, bored_streak=0)
ok(r3.get("pick") is None, "no reasons: no pick evaluated")
ok(gi.status().get("would_inject") == 1, "status counts only real would-inject rows")

# theme check on a non-frontier pool
c = [{"pool": "reading", "text": "the loop word appears here", "ref": "b"}]
pick, scored = gi.choose(c, {"modal_anchors": [], "modal_first_vec": None}, embed=None, themes=["x"], core_words={"loop"})
ok(pick is None and "theme_core" in scored[0]["feeds_why"], "theme_core now flags a reading candidate")
gi.THEME_ALL_POOLS = False
pick, scored = gi.choose([dict(x) for x in c], {"modal_anchors": [], "modal_first_vec": None}, embed=None, themes=["x"], core_words={"loop"})
ok(pick is not None, "flag off: reading not theme-checked (old behaviour)")
print("ALL OK" if not fails else f"{len(fails)} FAIL")
sys.exit(1 if fails else 0)
