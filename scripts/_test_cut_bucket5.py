"""J-4949 (cut_everywhere bucket 5): prompt text in evidence_recall, lane2, pursuit_close_shadow, tension_ledger,
identity_estate and nature_study is clipped at a sentence/word end, never mid-word. One changed site per file.
Everything is stubbed or under a temp dir; no live store is written.   python scripts/_test_cut_bucket5.py
"""
from __future__ import annotations

"""SUPERSEDED 2026-11-24 (J-4961, founder ruling: text a model reads is never cut, dropped or selected to fit). This test pinned the pre-ruling cut or the code that cut; it failed after the change (regression run, F-5634) and no longer describes the code, so it skips. Kept for history."""
import sys
print("SKIP: superseded by J-4961")
sys.exit(0)
import asyncio
import json
import sys
import tempfile
from pathlib import Path
from unittest import mock

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core  # noqa: E402
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import evidence_recall as er, lane2, pursuit_close_shadow as pcs, tension_ledger as tl  # noqa: E402
from core import identity_estate as ie, nature_study as ns, profile  # noqa: E402

FAILS: list[str] = []


def check(cond, msg):
    print(f"  [{'PASS' if cond else 'FAIL'}] {msg}")
    if not cond:
        FAILS.append(msg)


def sentences(n: int) -> str:
    return " ".join(f"The tide turned at hour {i} and the gulls moved along the shingle." for i in range(n))


def ends_clean(txt: str) -> bool:
    """Ends at a sentence end or an ellipsis after whole words (never a bare mid-sentence fragment)."""
    return txt.rstrip().endswith(("…", ".", "?", "!"))


LONG = sentences(30)                       # far over every limit used below

print("[1] evidence_recall.render: the question shown to him is clipped at a boundary")
q = ("How much of what I believe about patience has actually been tested by days that asked it of me, "
     "and how much is only a story I tell? " * 3).strip()
out = er.render(q, {"episodes": [], "outcome": "empty"})
shown = out.split("this — ", 1)[1].split(" — and found", 1)[0]
check(len(shown) <= 120 and shown.endswith("…"),
      f"question clipped with an ellipsis: {shown!r}")
check(shown[:-1] == q[:len(shown) - 1].rstrip() and (q[len(shown) - 1:len(shown)] in ("", " ") or shown[-2] in ".?!"),
      "clip lands on a word/sentence boundary of the original")
short = "Is the tide kind?"
check(short in er.render(short, {"episodes": [], "outcome": "unclear"}), "a short question is shown whole")

print("[2] lane2._made_line: a long place name is clipped at a word end")
place = "the far end of the long grey shingle spit beyond the old wooden groyne"
line = lane2._made_line(None, None, place)
check("in the " in line and line.endswith("…"),
      f"place clipped: {line!r}")
tail = line.split("in the ", 1)[1].rstrip("…")
check(place.startswith(tail) and (place[len(tail):len(tail) + 1] == " "), "place cut at a word boundary")

print("[3] pursuit_close_shadow._user_text: driving question / standing clipped at a sentence end")
f = {"driving_q": LONG, "standing": LONG, "done_when": "", "open": ""}
txt = pcs._user_text(f)
dq = txt.split("PURSUIT (driving question): ", 1)[1].split("\n\n", 1)[0]
check(len(dq) <= 240 and dq.endswith("…"), f"driving_q ends clean: ...{dq[-40:]!r}")
check(dq.rstrip("…").endswith("shingle.") or dq.endswith("…"), "driving_q ends on a whole sentence")
stand = txt.split("ITS STANDING POSITION: ", 1)[1].split("\n\n", 1)[0]
check(len(stand) <= 320 and stand.rstrip("…").endswith("shingle."), f"standing ends on a whole sentence: ...{stand[-30:]!r}")
b = pcs.build_prompt  # build_prompt needs a live pursuit; the stored-field path is covered by _user_text above
check(callable(b), "build_prompt still importable")

print("[4] tension_ledger._judge_resolution_strict: thought and label clipped before the judge sees them")
seen: dict = {}


async def fake_detail(system, user, key, **kw):
    seen["user"] = user
    return {"verdict": False, "v1": False, "v2": False, "how": "agreed"}


with mock.patch("core.judge_panel.rule_detail", fake_detail):
    try:
        asyncio.run(tl._judge_resolution_strict(LONG, LONG))
    except Exception as exc:                     # the judge result handling is not under test
        print("  (post-judge handling raised, ignored:", type(exc).__name__, ")")
u = seen.get("user", "")
thought = u.split("THOUGHT: ", 1)[1].split("\n\nDoes the thought", 1)[0]
label = u.split("TENSION: ", 1)[1].split("\n\nTHOUGHT:", 1)[0]
check(len(thought) <= 600 and thought.rstrip("…").endswith("shingle."), f"thought ends on a whole sentence: ...{thought[-30:]!r}")
check(len(label) <= 200 and label.rstrip("…").endswith("shingle."), f"label ends on a whole sentence: ...{label[-30:]!r}")

print("[5] identity_estate.seed: a long held stand is clipped at a sentence end")
tmp = Path(tempfile.mkdtemp(prefix="J4949_estate_"))
stand_txt = ("I will keep checking what I believe against what I have actually lived, because a belief I have never "
             "tested is only a mood. I will also say so out loud when I find I was wrong about it, every time.")
(tmp / "commitment_active.json").write_text(json.dumps([{"id": "abc12345", "statement": stand_txt, "load_bearing": True}]),
                                            encoding="utf-8")
with mock.patch.object(ie, "_DATA", tmp), mock.patch.object(ie, "_ESTATE_F", tmp / "identity_estate.json"), \
        mock.patch.object(ie, "_becoming_seed_on", lambda: False):
    try:
        ie.seed()
        est = json.loads((tmp / "identity_estate.json").read_text(encoding="utf-8"))
        st = [n for n in est["nodes"] if n.get("type") == "stand"]
        txt5 = st[0]["text"] if st else ""
    except Exception as exc:
        txt5 = ""
        print("  seed raised:", type(exc).__name__, exc)
check(txt5.startswith("I hold: ") and len(txt5) <= len("I hold: ") + 160 and txt5.endswith("…")
      and txt5.rstrip("…").endswith("is only a mood."), f"stand text clipped at a sentence end: {txt5!r}")

print("[6] nature_study._record: the stored memory fragment is clipped at a boundary")
got: dict = {}
obs = sentences(30)
with mock.patch.object(ns, "_LOG", tmp / "nature_log.jsonl"), mock.patch.object(ns, "_STATE", tmp / "nature_state.json"), \
        mock.patch("core.memory.store.store_fragment", lambda **k: got.update(k)), \
        mock.patch("core.competence.record_drill_accuracy", lambda *a, **k: None):
    ns._record(obs, "", 0.5, "fb", "study", "scene")
body = got.get("content", "")
check(body.startswith("[My nature study] ") and len(body) - len("[My nature study] ") <= 600
      and body.rstrip("…").endswith("shingle."), f"fragment ends on a whole sentence: ...{body[-30:]!r}")
row = json.loads((tmp / "nature_log.jsonl").read_text(encoding="utf-8").splitlines()[0])
check(row["observation"] == obs[:300], "the log row still keeps its plain [:300] (not a prompt)")

print("FAIL" if FAILS else "ALL PASS", FAILS)
sys.exit(1 if FAILS else 0)
