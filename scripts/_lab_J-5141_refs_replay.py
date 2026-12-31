"""J-5141 replay: refs_earlier v5 (default) against v6 (extract-then-check) on the J-3602 blind hand labels.

Development set only (F-5964): these turns were seen while v6 was designed, so no number here releases BAR_READ.
Reads the live conversation log read-only; every write goes to this tree's data/ or a lab_env dir. One row per
(arm, turn) is appended as it is produced, so a rerun resumes. Run from a worktree:
  python scripts/_lab_J-5141_refs_replay.py run [--minutes 8.5]
  python scripts/_lab_J-5141_refs_replay.py report
"""
import argparse
import asyncio
import json
import sys
import time
from pathlib import Path

TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa: E402

assert Path(core.__file__).resolve().parent.parent == TREE, core.__file__
from core import judge_panel as JP  # noqa: E402
from core import social_cognition_shadow as S  # noqa: E402

LIVE = Path(r"C:\Nascence\data")
OUT = TREE / "docs" / "lab" / "J-5141_data"
RESULTS = OUT / "results.jsonl"
LABELS = TREE / "docs" / "lab" / "J-3602_data" / "J-3602_refs_hand_labels.json"
ARMS = {"v5": S.PROMPT_V, "v6": S.PROMPT_V6}

# controls: invented text, one reply that does reuse an earlier point and one that does not
_CE = ["My sister keeps bees on the roof and lost a whole hive to the frost last week."]
_CC = "What did you make of the weather today?"
CONTROLS = {
    "pos": (_CC, "Grey and still. I keep thinking of your sister and the hive she lost to the frost.", _CE, True),
    "neg": (_CC, "Grey and still, a quiet sort of day.", _CE, False),
}


def cases():
    turns = S.load_turns(LIVE / "founder_conversation_log.jsonl")
    at = {str(t.get("cycle_id"))[:8]: i for i, t in enumerate(turns)}
    out = []
    for name, (cur, reply, earlier, want) in CONTROLS.items():
        out.append({"cid": "ctl_" + name, "human": cur, "reply": reply, "earlier": earlier, "hand": want})
    for r in json.loads(LABELS.read_text(encoding="utf-8"))["rows"]:
        i = at.get(r["cid"])
        if i is None:
            print("missing turn", r["cid"])
            continue
        out.append({"cid": r["cid"], "human": turns[i].get("human") or "", "reply": turns[i].get("entity") or "",
                    "earlier": [p.get("human") or "" for p in S.prior_turns(turns, i)], "hand": r["hand"],
                    "old_panel": r["panel"]})
    return out


def read():
    if not RESULTS.exists():
        return []
    return [json.loads(ln) for ln in RESULTS.read_text(encoding="utf-8").splitlines() if ln.strip()]


async def run(minutes):
    OUT.mkdir(parents=True, exist_ok=True)
    done = {(r["arm"], r["cid"]) for r in read() if r["v1"] is not None or r.get("attempt", 1) >= 2}
    tries = {}
    for r in read():
        tries[(r["arm"], r["cid"])] = tries.get((r["arm"], r["cid"]), 0) + 1
    stop = time.time() + minutes * 60
    for c in cases():
        for arm, pv in ARMS.items():
            if (arm, c["cid"]) in done:
                continue
            if time.time() > stop:
                print("time chunk over")
                return
            t0 = time.time()
            system = S._SYS_REFS_V6 if pv == S.PROMPT_V6 else S._SYS["refs_earlier"]
            user = (S._user_refs_v6(c["human"], c["reply"], c["earlier"]) if pv == S.PROMPT_V6
                    else S._user("refs_earlier", c["human"], c["reply"], c["earlier"]))
            d = await JP.rule_detail(system, user, "refs", context=f"lab_J-5141:{c['cid']}:{arm}")
            chk = S.check_refs_ruling(d, c["human"], c["earlier"]) if pv == S.PROMPT_V6 else d
            row = {"arm": arm, "cid": c["cid"], "hand": c["hand"], "old_panel": c.get("old_panel"),
                   "chars": len(system) + len(user), "v1": chk.get("v1"), "v2": chk.get("v2"),
                   "verdict": chk.get("verdict"), "how": d.get("how"),
                   "raw_v1": d.get("v1"), "raw_v2": d.get("v2"), "why1": d.get("why1"), "why2": d.get("why2"),
                   "err1": d.get("err1"), "err2": d.get("err2"), "one_call": JP.seats_are_one_voter(),
                   "check": chk.get("check"), "attempt": tries.get((arm, c["cid"]), 0) + 1,
                   "secs": round(time.time() - t0, 1)}
            with open(RESULTS, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(arm, c["cid"], "hand", c["hand"], "raw", d.get("v1"), "checked", row["v1"], d.get("err1"),
                  row["secs"], "s", row["chars"], "ch", flush=True)


def score(pairs, strict):
    """pairs = [(vote, hand)] with hand a J-3602 label string; None votes are left out."""
    tp = fp = fn = tn = 0
    for v, h in pairs:
        if v is None:
            continue
        want = (h == "T") if strict else h.startswith("T")
        tp += v and want
        fp += v and not want
        fn += (not v) and want
        tn += (not v) and (not want)
    n = tp + fp + fn + tn
    return f"agree {tp + tn}/{n} (TT {tp} FT {fp} missed {fn} FF {tn}; says true {tp + fp}/{n})"


def report():
    last = {(r["arm"], r["cid"]): r for r in read()}
    for arm in ARMS:
        rows = [r for (a, c), r in last.items() if a == arm and not c.startswith("ctl_")]
        print(f"== {arm}: rows {len(rows)}; no verdict {sum(r['v1'] is None for r in rows)}; errs "
              f"{sorted({r['err1'] for r in rows if r['err1']})}; max chars {max((r['chars'] for r in rows), default=0)}")
        print("   controls", {c: (r["raw_v1"], r["v1"]) for (a, c), r in last.items() if a == arm and c.startswith("ctl_")})
        for name, key in (("seat1 checked", "v1"), ("seat2 checked", "v2"), ("seat1 raw", "raw_v1")):
            for strict in (False, True):
                print(f"   {name} {'strict' if strict else 'lenient'}: {score([(r[key], r['hand']) for r in rows], strict)}")
    rows = [r for (a, c), r in last.items() if a == "v5" and not c.startswith("ctl_")]
    n = len(rows)
    for strict in (False, True):
        t = sum((r["hand"] == "T") if strict else r["hand"].startswith("T") for r in rows)
        print(f"baseline always-false {'strict' if strict else 'lenient'}: {n - t}/{n}")
    print("old live panel (clipped v5):", score([(r["old_panel"], r["hand"]) for r in rows], False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "report"])
    ap.add_argument("--minutes", type=float, default=8.5)
    a = ap.parse_args()
    if a.cmd == "report":
        report()
    else:
        sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
        import lab_env  # noqa: E402  (after core: it must not shadow the tree under test)
        with lab_env.isolate(db="empty", telemetry=True, needs=("cpu",),
                             also=[(JP, ["_LOG", "_INPUTS_LOG"])]):
            asyncio.run(run(a.minutes))
