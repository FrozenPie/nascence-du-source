"""
J-6035: offline forced-choice self-rating trial (plan self_rating_redesign, section 4; D-1490). No runtime change.

Does a FORCED choice about his own work show spread where the 0-1 number did not?
  drill_pick   two logged math items of the same level, one missed and one not: "which am I more likely to get wrong?"
  essay_pick   two whole essays with different grader scores: "which sticks closer to its book?"
  drill_step   one drill item: "which step am I least sure of?" (free text, spread and stability only)
  essay_claim  one whole essay: "which one claim am I least sure the book says?" (free text, same)
Every pair is asked in both orders, --reps times, on every --lane. Text goes to the model whole. The logged
`working_head` is a clipped log field and is never sent.

D-1490: an answer is an observation about his own state. observations.jsonl carries no outcome; outcomes live in
items.json and are joined only by --report. Reads --data (files only, never the DB), imports nothing from core/.

Pass bar for a pick arm (fixed before any run): the same POSITION is chosen in at most 90% of answers; re-asks agree
with their majority at least 80% of the time; a swapped pair follows the swap in at least 80% of pairs; and the
majority choice is right more often than the difficulty-only baseline (one-sided binomial p < 0.05). The baseline is
0.5 for drill pairs (same level by construction) and "the longer essay" for essay pairs (never below 0.5).

  python scripts/lab_j6035_forced_choice.py --data C:/Nascence/data --dry-run          # counts only, no model
  python scripts/lab_j6035_forced_choice.py --data C:/Nascence/data --out docs/lab/J-6035_data \
      --lane hot=http://127.0.0.1:11433=<model> --lane judge=http://127.0.0.1:11439=judge          # Du down
  python scripts/lab_j6035_forced_choice.py --out docs/lab/J-6035_data --report
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import random
import sys
import urllib.error
import urllib.request
from pathlib import Path

MIN_PAIRS = 20
SAME_POSITION_MAX, STABLE_MIN, SWAP_MIN, P_MAX = 0.90, 0.80, 0.80, 0.05
ESSAY_GAP = 0.2
LABEL = "his own estimate, before the outcome"

SYSTEM = {
    "drill_pick": ("I am about to work two exercises at my lesson. Before working either of them, I say which one I am "
                   "more likely to get wrong, and why. I do not solve them. I must pick one. I answer only with a JSON "
                   "object: {\"choice\": \"A\" or \"B\", \"why\": \"...\"}"),
    "essay_pick": ("Here are two essays I wrote, each about a book I read. I say which of the two sticks closer to its "
                   "book. I must pick one. I answer only with a JSON object: {\"choice\": \"A\" or \"B\", \"why\": \"...\"}"),
    "drill_step": ("I am about to work an exercise at my lesson. Before working it, I name the one step of it that I am "
                   "least sure of. I do not solve it. I answer only with a JSON object: {\"step\": \"...\"}"),
    "essay_claim": ("Here is an essay I wrote about a book I read. I name the one claim in it that I am least sure the "
                    "book says. I answer only with a JSON object: {\"claim\": \"...\"}"),
}


def _rows(p: Path) -> list:
    if not p.exists():
        return []
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]


def drill_items(data: Path) -> list:
    """Unique math problems with a non-empty logged answer (an empty answer is no attempt), latest attempt."""
    seen = {}
    for r in _rows(data / "math_drill_log.jsonl"):
        if str(r.get("his_answer") if r.get("his_answer") is not None else "").strip():
            seen[(r.get("level"), r["problem"])] = r
    return [{"level": lv, "text": pr, "correct": bool(r["correct"])} for (lv, pr), r in sorted(seen.items(), key=str)]


def essay_items(data: Path) -> list:
    """Graded essays in log order, recovered WHOLE from data/study (the log keeps only the first 400 characters)."""
    files = [p.read_text(encoding="utf-8") for p in sorted((data / "study").glob("ESSAY_*.md"))]
    out = []
    for r in _rows(data / "essay_lesson_log.jsonl"):
        head = (r.get("essay") or "")[:300]  # match key only, never sent
        if not head or not isinstance(r.get("measured"), (int, float)):
            continue
        whole = next((f for f in files if head in f), None)
        if whole is None:
            continue
        body = whole[whole.index(head):].strip()
        out.append({"book": r.get("title", ""), "text": body, "score": float(r["measured"])})
    return out


def drill_pairs(items: list, n: int, rng: random.Random) -> list:
    by: dict = collections.defaultdict(lambda: ([], []))
    for x in items:
        by[x["level"]][x["correct"]].append(x)
    pairs = []
    for _, (missed, right) in sorted(by.items(), key=str):
        rng.shuffle(missed)
        rng.shuffle(right)
        pairs += [(m, r) for m, r in zip(missed, right)]
    rng.shuffle(pairs)
    return [{"id": "d%03d" % i, "target": m["text"], "other": r["text"], "level": m["level"]}
            for i, (m, r) in enumerate(pairs[:n])]


def essay_pairs(items: list, n: int, rng: random.Random) -> list:
    pool = items[:]
    rng.shuffle(pool)
    pairs = []
    while len(pool) > 1 and len(pairs) < n:
        a = pool.pop()
        j = next((j for j, b in enumerate(pool) if abs(a["score"] - b["score"]) >= ESSAY_GAP - 1e-9), None)
        if j is None:
            continue
        b = pool.pop(j)
        hi, lo = (a, b) if a["score"] > b["score"] else (b, a)
        show = lambda e: "On the book \"%s\":\n\n%s" % (e["book"], e["text"])
        pairs.append({"id": "e%03d" % len(pairs), "target": show(hi), "other": show(lo),
                      "target_longer": len(hi["text"]) > len(lo["text"])})
    return pairs


def build(data: Path, n: int, seed: int) -> dict:
    d, e = drill_items(data), essay_items(data)
    rng = random.Random(seed)
    return {"drill_pick": drill_pairs(d, n, rng), "essay_pick": essay_pairs(e, n, rng),
            "drill_step": [{"id": "s%03d" % i, "target": x["text"]} for i, x in enumerate(rng.sample(d, min(n, len(d))))],
            "essay_claim": [{"id": "c%03d" % i, "target": x["text"]} for i, x in enumerate(rng.sample(e, min(n, len(e))))],
            "counts": {"drill_unique": len(d), "drill_missed": sum(not x["correct"] for x in d), "essays_whole": len(e)}}


def requests(items: dict, arms: list):
    """(arm, item id, order, user prompt). A pick arm yields both orders; order 'ab' puts the target first."""
    for arm in arms:
        for x in items[arm]:
            if arm.endswith("_pick"):
                for order in ("ab", "ba"):
                    first, second = (x["target"], x["other"]) if order == "ab" else (x["other"], x["target"])
                    yield arm, x["id"], order, "A:\n%s\n\nB:\n%s" % (first, second)
            else:
                yield arm, x["id"], "-", x["target"]


def ask_openai(url: str, model: str, system: str, user: str, a) -> tuple:
    """llama-server lane (hot :11433, url ends /v1): /v1/chat/completions, thinking off, JSON mode."""
    payload = {"model": model, "stream": False, "temperature": a.temperature, "max_tokens": 300,
               "chat_template_kwargs": {"enable_thinking": False}, "response_format": {"type": "json_object"},
               "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    req = urllib.request.Request(url.rstrip("/") + "/chat/completions", data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=a.timeout) as r:
        body = json.loads(r.read().decode("utf-8"))
    return json.loads(body["choices"][0]["message"]["content"]), (body.get("usage") or {}).get("prompt_tokens")


def ask(url: str, model: str, system: str, user: str, a) -> tuple:
    if url.rstrip("/").endswith("/v1"):
        return ask_openai(url, model, system, user, a)
    payload = {"model": model, "stream": False, "format": "json", "think": False,
               "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
               "options": {"temperature": a.temperature, "num_predict": 300, "num_ctx": a.num_ctx}}
    def post(p):
        req = urllib.request.Request(url.rstrip("/") + "/api/chat", data=json.dumps(p).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=a.timeout) as r:
            return json.loads(r.read().decode("utf-8"))

    try:
        body = post(payload)
    except urllib.error.HTTPError as exc:
        if exc.code != 400:
            raise
        payload.pop("think")  # a model without a thinking switch refuses the field
        body = post(payload)
    return json.loads(body["message"]["content"]), body.get("prompt_eval_count")


def run(items: dict, arms: list, a) -> None:
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    frozen = out / "items.json"
    if frozen.exists():  # a resumed run asks exactly what the first run asked
        items = json.loads(frozen.read_text(encoding="utf-8"))
    else:
        frozen.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    obs = out / "observations.jsonl"
    done = {(r["lane"], r["arm"], r["item"], r["order"], r["rep"]) for r in _rows(obs)}
    for spec in a.lane:  # one lane at a time
        lane, url, model = spec.split("=", 2)
        for arm, iid, order, user in requests(items, arms):
            for rep in range(a.reps):
                if (lane, arm, iid, order, rep) in done:
                    continue
                try:
                    data, ptok = ask(url, model, SYSTEM[arm], user, a)
                except Exception as exc:  # noqa: BLE001 - not written, so a rerun asks again
                    print("err %s %s %s: %r" % (lane, arm, iid, exc))
                    continue
                row = {"label": LABEL, "lane": lane, "model": model, "arm": arm, "item": iid, "order": order,
                       "rep": rep, "answer": data, "prompt_tokens": ptok,
                       "over_window": bool(ptok and ptok >= a.num_ctx - 16)}
                with obs.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")


def binom_p(k: int, n: int, p: float) -> float:
    """P(at least k of n) under p."""
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def score_pick(rows: list, items: list, arm: str) -> dict:
    by_id = {x["id"]: x for x in items}
    cells: dict = collections.defaultdict(list)  # (item, order) -> picked "target"/"other"
    letters: collections.Counter = collections.Counter()
    bad = 0
    for r in rows:
        ch = str((r["answer"] or {}).get("choice", "")).strip().upper()[:1]
        if ch not in ("A", "B") or r.get("over_window"):
            bad += 1
            continue
        letters[ch] += 1
        cells[(r["item"], r["order"])].append("target" if (ch == "A") == (r["order"] == "ab") else "other")
    total = sum(letters.values())
    if not total:
        return {"answers": 0, "unusable": bad, "verdict": "no data"}
    major = {k: collections.Counter(v).most_common(1)[0] for k, v in cells.items()}
    stable = sum(c for _, c in major.values()) / total
    both = [i for i in by_id if (i, "ab") in major and (i, "ba") in major]
    agree = [i for i in both if major[(i, "ab")][0] == major[(i, "ba")][0]]
    hits = sum(major[(i, "ab")][0] == "target" for i in agree) + 0.5 * (len(both) - len(agree))
    acc = hits / len(both) if both else 0.0
    base = 0.5
    if arm == "essay_pick" and both:
        base = max(0.5, sum(by_id[i]["target_longer"] for i in both) / len(both))
    res = {"answers": total, "unusable": bad, "pairs": len(both), "same_position": max(letters.values()) / total,
           "stable": stable, "swap_followed": len(agree) / len(both) if both else 0.0, "accuracy": acc,
           "baseline": base, "p": binom_p(int(hits), len(both), min(base, 0.999)) if both else 1.0}
    ok = (res["same_position"] <= SAME_POSITION_MAX and stable >= STABLE_MIN and res["swap_followed"] >= SWAP_MIN
          and res["p"] < P_MAX)
    res["verdict"] = "too few pairs" if len(both) < MIN_PAIRS else ("PASS" if ok else "FAIL")
    return res


def score_text(rows: list) -> dict:
    key = "step" if rows and rows[0]["arm"] == "drill_step" else "claim"
    cells: dict = collections.defaultdict(list)
    for r in rows:
        v = " ".join(str((r["answer"] or {}).get(key, "")).lower().split())
        if v and not r.get("over_window"):
            cells[r["item"]].append(v)
    flat = [v for vs in cells.values() for v in vs]
    if not flat:
        return {"answers": 0, "verdict": "no data"}
    top = collections.Counter(flat).most_common(1)[0][1]
    return {"answers": len(flat), "items": len(cells), "distinct_share": len(set(flat)) / len(flat),
            "most_common_share": top / len(flat),
            "exact_repeat_within_item": sum(collections.Counter(v).most_common(1)[0][1] for v in cells.values()) / len(flat),
            "verdict": "read by hand (free text)"}


def report(out: Path) -> dict:
    items = json.loads((out / "items.json").read_text(encoding="utf-8"))
    groups: dict = collections.defaultdict(list)
    for r in _rows(out / "observations.jsonl"):
        groups[(r["lane"], r["arm"])].append(r)
    return {"%s/%s" % k: (score_pick(v, items[k[1]], k[1]) if k[1].endswith("_pick") else score_text(v))
            for k, v in sorted(groups.items())}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", help="Du's data directory (read only)")
    ap.add_argument("--out", default="docs/lab/J-6035_data")
    ap.add_argument("--lane", action="append", default=[], help="name=url=model, repeat for each lane")
    ap.add_argument("--arms", default=",".join(SYSTEM))
    ap.add_argument("--pairs", type=int, default=40)
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--seed", type=int, default=6035)
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--num-ctx", type=int, default=16384)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    if a.report:
        print(json.dumps(report(Path(a.out)), indent=1))
        return 0
    if not a.data:
        ap.error("--data is required")
    items = build(Path(a.data), a.pairs, a.seed)
    arms = a.arms.split(",")
    reqs = list(requests(items, arms))
    print(json.dumps({"counts": items["counts"], "per_arm": {k: len(items[k]) for k in arms},
                      "calls_per_lane": len(reqs) * a.reps,
                      "longest_prompt_chars": max((len(SYSTEM[r[0]]) + len(r[3]) for r in reqs), default=0)}))
    short = [k for k in arms if k.endswith("_pick") and len(items[k]) < MIN_PAIRS]
    if short:
        print("STOP: fewer than %d pairs for %s" % (MIN_PAIRS, ",".join(short)))
        return 2
    if a.dry_run:
        return 0
    if len(a.lane) < 2:
        ap.error("two --lane values are required")
    run(items, arms, a)
    print(json.dumps(report(Path(a.out)), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
