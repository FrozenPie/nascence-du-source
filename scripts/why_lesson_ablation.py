"""Replay ablation for the candle-cup why lesson (J-5743; design and pass line J-5698, fixed before any run).

OFFLINE ONLY, never against the live stores. RUN IT FROM A THROWAWAY git worktree (it refuses in a tree that holds
live memory), so every telemetry write of recall lands in the worktree. It reads the live memory db (--db) with
sqlite mode=ro, copies it into a temp directory per arm, and does each arm's recall in its own process (recall keeps
an in-process pool). It needs two model seats: --writer (the model that answers) and --marker (a different model that marks blind to arm). Run it while Du
is down or on free seats.

  item check   the transfer question cold, no memory, 20 samples. 17 or more right: the item is too easy, stop.
  arm A        memory as the lesson left it
  arm B        the lesson fragment removed
  arm C        instruction first: the passage read and a fragment written from it, no attempts

    git worktree add -q <scratch>/wt HEAD
    python <scratch>/wt/scripts/why_lesson_ablation.py --writer URL --marker URL --out DIR
        --db C:/Nascence/data/memory/nascence.db --state C:/Nascence/data/why_lesson_state.json
        --book C:/Nascence/data/books/The_Chemical_History_of_a_Candle.txt   [--cold-only]

--cold-only runs the item check alone; it needs no lesson to have happened and no memory copy.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import random
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nodes.idle_thought import attempt_why_lesson as wl  # noqa: E402

SAMPLES = 20
TOO_EASY = 17        # cold answers right
READ_PATH = 15       # arm A replays with the lesson fragment recalled
CARRIES = 5          # A minus B
STRUGGLE = 4         # A minus C

MARK_SYSTEM = (
    "You mark one answer to the question: \"" + wl.TRANSFER + "\" Answer yes only if it uses moving air cooling one "
    "side of the candle more than another (a draught or one-sided current) to explain the gutter. Moving air that only "
    "pushes or bends the flame, with no uneven cooling of the wax or rim, is no. "
    "Output ONLY JSON: {\"uses_one_sided_cooling\": true or false}")
INSTRUCT_SYSTEM = (
    "I read what an author says in his book. It is his account. I write down in my own words what he says about the "
    "question. Output ONLY JSON: {\"note\": \"what he says, as I have it\"}")


def instruct_fragment(note: str) -> str:
    return (f"[My lesson on why the candle makes a cup] I asked: {wl.QUESTION}\n"
            f"I read what Faraday says in The Chemical History of a Candle: {note}")


def verdict(cold: int, a: int | None = None, b: int | None = None, c: int | None = None,
            recalled: int | None = None) -> dict:
    if cold >= TOO_EASY:
        return {"result": "item_too_easy", "cold": cold}
    if a is None:
        return {"result": "item_usable", "cold": cold}
    out = {"cold": cold, "A": a, "B": b, "C": c, "A_recalled": recalled, "A_minus_B": a - b, "A_minus_C": a - c}
    if recalled < READ_PATH:
        out["result"] = "read_path_failed"
    elif a - b < CARRIES:
        out["result"] = "memory_does_not_carry_it"
    else:
        out["result"] = "memory_carries_it"
        out["next"] = ("a second lesson may be struggle-first" if a - c >= STRUGGLE
                       else "the passage carried it; struggle-first is not extended")
    return out


def lesson_id(state_path: Path) -> str:
    fid = json.loads(state_path.read_text(encoding="utf-8")).get("fragment_id")
    if not fid:
        raise SystemExit("no lesson fragment id in the state file: the lesson has not run")
    return fid


def copy_db(src: Path, dst: Path) -> None:
    s = sqlite3.connect(f"file:{src.as_posix()}?mode=ro", uri=True)
    d = sqlite3.connect(dst)
    try:
        s.backup(d)
    finally:
        d.close()
        s.close()


def drop_fragment(db: Path, fid: str) -> None:
    c = sqlite3.connect(db)
    try:
        n = c.execute("DELETE FROM memory_fragments WHERE fragment_id=?", (fid,)).rowcount
        c.commit()
    finally:
        c.close()
    if n != 1:
        raise SystemExit(f"lesson fragment {fid} not in the copy (rows removed: {n})")


async def sample(call_json, writer: str, user_for, rows: list, arm: str, n: int = SAMPLES) -> None:
    for i in range(n):
        user, extra = user_for()
        reply = await call_json(writer, wl.TRANSFER_SYSTEM, user, max_tokens=1200, temperature=0.7)
        rows.append({"arm": arm, "i": i, "user": user, "answer": str((reply or {}).get("answer") or ""), **extra})


async def mark(call_json, marker: str, rows: list) -> None:
    """Blind to arm: the marker sees the answer alone, in shuffled order."""
    order = list(range(len(rows)))
    random.Random(5743).shuffle(order)
    for k in order:
        reply = await call_json(marker, MARK_SYSTEM, "The answer:\n" + rows[k]["answer"], max_tokens=200,
                                temperature=0.0)
        v = (reply or {}).get("uses_one_sided_cooling")
        if not isinstance(v, bool):
            raise SystemExit(f"marker gave no yes/no for row {k}: {reply!r}")
        rows[k]["mark"] = v


def _right(rows: list, arm: str) -> int:
    return sum(1 for r in rows if r["arm"] == arm and r["mark"])


async def run(call_json, writer: str, marker: str, out: Path, live_db: Path, state_path: Path,
              cold_only: bool = False) -> dict:
    if writer.rstrip("/") == marker.rstrip("/"):
        raise SystemExit("the marker must not be the model that wrote the answers")
    out = out.resolve()
    if (ROOT / "data") in out.parents or out == ROOT / "data":
        raise SystemExit("--out must not be inside data/")
    out.mkdir(parents=True, exist_ok=True)

    cold_rows: list = []
    await sample(call_json, writer, lambda: (wl.transfer_user([]), {}), cold_rows, "cold")
    await mark(call_json, marker, cold_rows)
    result = verdict(_right(cold_rows, "cold"))
    rows: list = []
    if not cold_only and result["result"] != "item_too_easy":
        rows = await _arms(call_json, writer, live_db, lesson_id(state_path))
        await mark(call_json, marker, rows)
        result = verdict(result["cold"], _right(rows, "A"), _right(rows, "B"), _right(rows, "C"),
                         sum(1 for r in rows if r["arm"] == "A" and r["lesson_recalled"]))
    with open(out / "answers.jsonl", "w", encoding="utf-8") as f:
        for r in cold_rows + rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (out / "verdict.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    return result


def refuse_live_tree(root: Path = ROOT) -> None:
    if (root / "data" / "memory" / "nascence.db").exists():
        raise SystemExit("this tree holds live memory: run the script from a throwaway git worktree")


def recall_here(db: Path, want: str) -> list:
    """SAMPLES ordinary recalls on one copy. Runs in its own process (--recall)."""
    from core.memory import store
    store.DB_PATH = db
    out = []
    for _ in range(SAMPLES):
        got = wl.recall_transfer()
        out.append({"contents": [f.content for f in got], "lesson_recalled": want in [f.fragment_id for f in got]})
    return out


def recall_in_child(db: Path, want: str) -> list:
    res = db.with_suffix(".recall.json")
    subprocess.run([sys.executable, str(Path(__file__).resolve()), "--recall", str(db), "--want", want,
                    "--recall-out", str(res)], check=True)
    return json.loads(res.read_text(encoding="utf-8"))


def build_arm(arm: str, live_db: Path, db: Path, fid: str, note: str) -> str:
    """The arm's own copy of memory; returns the id whose recall counts as the lesson coming back."""
    copy_db(live_db, db)
    if arm == "A":
        return fid
    c = sqlite3.connect(db)
    try:
        row = c.execute("SELECT timestamp FROM memory_fragments WHERE fragment_id=?", (fid,)).fetchone()
    finally:
        c.close()
    drop_fragment(db, fid)
    if arm == "B":
        return fid
    from core.memory import store
    real_db, store.DB_PATH = store.DB_PATH, db
    try:
        return store.store_fragment(content=instruct_fragment(note), layer="episodic", relevance=0.72,
                                    importance=0.72, keywords=list(wl.KEYWORDS), origin="school",
                                    timestamp=row[0], context_stamp=False)
    finally:
        store.DB_PATH = real_db


async def _arms(call_json, writer: str, live_db: Path, fid: str) -> list:
    text = wl.passage()
    reply = await call_json(writer, INSTRUCT_SYSTEM, f"The question: {wl.QUESTION}\n\n"
                            f"What Faraday says ({wl.SOURCE}):\n{text}", max_tokens=1200, temperature=0.7)
    note = str((reply or {}).get("note") or "").strip()
    if not text or not note:
        raise SystemExit("arm C could not be built (no passage or no note)")
    tmp = Path(tempfile.mkdtemp(prefix="why_lesson_ablation_"))
    rows: list = []
    try:
        for arm in ("A", "B", "C"):
            db = tmp / f"{arm}.db"
            recalls = iter(recall_in_child(db, build_arm(arm, live_db, db, fid, note)))

            def user_for(recalls=recalls):
                r = next(recalls)
                return wl.transfer_user(r["contents"]), {"lesson_recalled": r["lesson_recalled"]}

            await sample(call_json, writer, user_for, rows, arm)
            try:
                db.unlink(missing_ok=True)      # saves disk between arms; rmtree below is the backstop
            except OSError:
                pass
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--writer")
    ap.add_argument("--marker")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--cold-only", action="store_true")
    ap.add_argument("--db", type=Path)
    ap.add_argument("--state", type=Path)
    ap.add_argument("--book", type=Path)
    ap.add_argument("--recall", type=Path, help=argparse.SUPPRESS)
    ap.add_argument("--want", help=argparse.SUPPRESS)
    ap.add_argument("--recall-out", type=Path, help=argparse.SUPPRESS)
    a = ap.parse_args()
    refuse_live_tree()
    if a.recall:
        a.recall_out.write_text(json.dumps(recall_here(a.recall, a.want)), encoding="utf-8")
        return 0
    if not (a.writer and a.marker and a.out):
        ap.error("--writer, --marker and --out are needed")
    if not a.cold_only and not (a.db and a.state and a.book):
        ap.error("--db, --state and --book are needed for the arms")
    if a.book:
        wl._BOOK = a.book.resolve()
    from core.model_client import call_node_json
    print(json.dumps(asyncio.run(run(call_node_json, a.writer, a.marker, a.out, a.db and a.db.resolve(), a.state,
                                     a.cold_only)), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
