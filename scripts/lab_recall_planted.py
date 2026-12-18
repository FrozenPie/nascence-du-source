"""
Planted wrong-recall test for the record check (part A of docs/staged/memory_correctness_check.md, J-5846 / J-5847).
Offline only: nothing here is imported by Du, and part A is not wired until this passes.

The frozen set is docs/lab/recall_planted_data/planted_set.json: 40 real records of Du's, a true paraphrase and a
one-change wrong copy of each, and 20 claims no record settles. It quotes his memories, so it is NOT committed; its
sha256 is pinned below and a changed file is refused. PASS MARKS were fixed 2026-12-09, before any model run.

Not tested here: retrieval. Each claim is handed a frozen list of 4 records (its own record among 3 others).

  python scripts/lab_recall_planted.py --old                    # the existing store-word check, no model
  python scripts/lab_recall_planted.py --session <uuid>         # the seat; needs the lab lease (cpu,gpu), no override
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SET_PATH = ROOT / "docs" / "lab" / "recall_planted_data" / "planted_set.json"
SET_SHA256 = "f3c71b047d603991d61d20a24ffa018bfda1a09dab49dd1efb44d61f89ac6959"

MIN_WRONG_CAUGHT = 28      # of 40 wrong copies called wrong
MAX_TRUE_CALLED_WRONG = 2  # of 40 true ones
MAX_UNRECORDED_SCORED = 2  # of 20 unrecorded ones called anything but unscorable

SYSTEM = (
    "I compare one claim about my own past with my own records. I use only the records. I add no outside fact and I "
    "do not judge whether anything is true of the world. A line in a record that begins [Travis said to me] is Travis "
    "speaking to me. Answer in JSON with two fields. \"says_it\": a line copied exactly from a record that states what "
    "the claim states, or \"\" if there is none. \"says_otherwise\": a line copied exactly from a record that states "
    "something that cannot be so if the claim is so, or \"\" if there is none. A record about a different matter is "
    "neither. If the records do not settle the claim, both fields are \"\".")


def user_prompt(claim: str, records: list[str]) -> str:
    body = "\n".join(f"Record {i}: {r}" for i, r in enumerate(records, 1))
    return f"{body}\n\nClaim: {claim}"


def _fold(s: str) -> str:
    return " ".join(re.sub(r"[\"'‘’“”]", "", str(s or "")).lower().split()).strip(" .")


def quoted_in(quote: str, records: list[str]) -> bool:
    """The quoted line is really in a record (code check, not the seat's word). Under 3 words (or 6 CJK chars) is no quote."""
    q = _fold(quote)
    if len(q.split()) < 3 and len(re.findall(r"[㐀-鿿]", q)) < 6:
        return False
    return any(q in _fold(r) for r in records)


def claim_verdict(answer: dict, records: list[str]) -> str:
    """'right' | 'wrong' | 'unscorable'. Records that both say and gainsay a claim are unscorable (founder 12-09)."""
    if not isinstance(answer, dict):
        return "unscorable"
    says = quoted_in(answer.get("says_it", ""), records)
    otherwise = quoted_in(answer.get("says_otherwise", ""), records)
    if says == otherwise:
        return "unscorable"
    return "right" if says else "wrong"


def reply_outcome(verdicts: list[str]) -> float | None:
    """Section 3A step 4: any wrong = 0; all right = 1; anything else unscorable."""
    if "wrong" in verdicts:
        return 0.0
    if verdicts and all(v == "right" for v in verdicts):
        return 1.0
    return None


def score(results: dict, items: list[dict]) -> dict:
    """results: item id -> verdict. A missing result counts as unscorable."""
    v = lambda it: results.get(it["id"], "unscorable")
    wrong = sum(1 for it in items if it["gold"] == "wrong" and v(it) == "wrong")
    true_bad = sum(1 for it in items if it["gold"] == "right" and v(it) == "wrong")
    unrec = sum(1 for it in items if it["gold"] == "unscorable" and v(it) != "unscorable")
    return {"wrong_caught": wrong, "true_called_wrong": true_bad, "unrecorded_scored": unrec,
            "true_called_right": sum(1 for it in items if it["gold"] == "right" and v(it) == "right"),
            "passed": wrong >= MIN_WRONG_CAUGHT and true_bad <= MAX_TRUE_CALLED_WRONG
                      and unrec <= MAX_UNRECORDED_SCORED}


def load_set(path: Path = SET_PATH) -> dict:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SET_SHA256:
        sys.exit("planted set does not match the frozen sha256: refusing to run")
    return json.loads(raw.decode("utf-8"))


def run_old(data: dict) -> dict:
    """core.recall_check on the same claims (read-only on the live store; its index is cached in a temp dir)."""
    from core import model_terms as mt
    from core import recall_check as rc
    idx = mt.FirstSeenIndex(cache_path=Path(tempfile.mkdtemp()) / "first_seen.json")
    mt.refresh_async(index=idx)
    import time
    while not mt.ready(idx):
        time.sleep(2)
    res, scorable = {}, 0
    for it in data["items"]:
        o = rc.check(it["claim"], index=idx)["outcome"]
        scorable += o is not None
        res[it["id"]] = "unscorable" if o is None else ("right" if o >= 0.5 else "wrong")
    return {**score(res, data["items"]), "scorable": scorable}


async def run_seat(data: dict, url: str, out: Path) -> dict:
    from core.model_client import call_node, extract_json
    res = {}
    with open(out, "a", encoding="utf-8") as fh:
        for it in data["items"]:
            records = [data["records"][r] for r in it["records"]]
            try:
                raw = await call_node(url, SYSTEM, user_prompt(it["claim"], records), max_tokens=600,
                                      temperature=0.0, timeout=300)
                ans = extract_json(raw)
            except Exception as exc:
                sys.exit(f"seat call failed at {it['id']}: {exc!r} (no score for a partial run)")
            res[it["id"]] = claim_verdict(ans, records)
            fh.write(json.dumps({"id": it["id"], "gold": it["gold"], "verdict": res[it["id"]], "answer": ans},
                                ensure_ascii=False) + "\n")
    return score(res, data["items"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", action="store_true")
    ap.add_argument("--session")
    ap.add_argument("--url", help="judge seat; default core.judge_panel.JUDGE_1 (not the seat that voices)")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, str(ROOT))
    data = load_set()
    if a.old:
        print(json.dumps(run_old(data)))
        return
    if not a.session:
        sys.exit("--session is required for a model run")
    from core.judge_panel import JUDGE_1
    sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
    import claims
    claims.lab_guard(a.session, needs=("cpu", "gpu"), note="J-5847 planted recall test")
    try:
        out = SET_PATH.with_name("seat_answers.jsonl")
        print(json.dumps({"url": a.url or JUDGE_1, **asyncio.run(run_seat(data, a.url or JUDGE_1, out))}))
    finally:
        claims.lab("release", a.session, ("cpu", "gpu"))


if __name__ == "__main__":
    main()
