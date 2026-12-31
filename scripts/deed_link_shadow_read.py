"""J-4449: the read of the judged deed-link shadow (spec J-4293, plan stand_kinds_and_accumulation item 8).

Read-only on data/ (the database is opened mode=ro), no model calls.

    python scripts/deed_link_shadow_read.py                          the read, overall and per judge model
    python scripts/deed_link_shadow_read.py --whole OUT.json         the 40-case pack with WHOLE texts, no verdicts
    python scripts/deed_link_shadow_read.py --score LABELS.json      score [{"id","label","reason"}] against the judge

Spec bar: raw agreement >= 70 percent AND judge not_linked on at least half of the overlap-fired pairs the labeller
also calls not linked. FAIL also if unclear is over 40 percent of rows. The lane name in the log (`judge_mixtral` before 12-15) says nothing of the model
whatever served it, so every figure is also split by the `model` column.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

LOG = ROOT / "data" / "logs" / "deed_link_shadow.jsonl"
DB = ROOT / "data" / "memory" / "nascence.db"
LEDGER = ROOT / "data" / "commitment_ledger.jsonl"
KEY = ROOT / "docs" / "lab" / "J-4689_data" / "key_J-4689.json"
LABELS = ("linked", "not_linked", "unclear")


def _jsonl(path: Path) -> list[dict]:
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
    return out


def _judged(rows: list[dict]) -> dict:
    """(stand_id, candidate_ref) -> the row that carries the verdict (the first without an error)."""
    out: dict = {}
    for r in rows:
        if not r.get("error"):
            out.setdefault((r["stand_id"], r["candidate_ref"]), r)
    return out


def summary(rows: list[dict]) -> dict:
    ok = [r for r in rows if not r.get("error")]
    n_un = sum(r["verdict"] == "unclear" for r in rows)
    return {"rows": len(rows), "stands": len({r["stand_id"] for r in rows}), "error_rows": len(rows) - len(ok),
            "verdicts_all_rows": dict(Counter(r["verdict"] for r in rows)),
            "verdicts_without_errors": dict(Counter(r["verdict"] for r in ok)),
            "unclear_share_all": round(n_un / len(rows), 3) if rows else None,
            "unclear_share_without_errors":
                round(sum(r["verdict"] == "unclear" for r in ok) / len(ok), 3) if ok else None,
            "deed": dict(Counter(r["verdict"] for r in ok if r["candidate_type"] == "deed")),
            "choice": dict(Counter(r["verdict"] for r in ok if r["candidate_type"] == "choice")),
            "overlap_fired": dict(Counter(r["verdict"] for r in ok if r.get("overlap_fired")))}


def read(rows: list[dict]) -> dict:
    models = sorted({str(r.get("model")) for r in rows})
    out = {"all": summary(rows)}
    for m in models:
        part = [r for r in rows if str(r.get("model")) == m]
        out[m] = dict(summary(part), first=time.strftime("%Y-%m-%d", time.localtime(min(r["ts"] for r in part))),
                      last=time.strftime("%Y-%m-%d", time.localtime(max(r["ts"] for r in part))))
    out["errors"] = dict(Counter(str(r.get("error_detail") or r.get("error"))[:60] for r in rows if r.get("error")))
    return out


def _whole_candidate(row: dict, con, ledger: list[dict]) -> str | None:
    """The candidate as the judge saw it: the log keeps only 300 characters. None when it cannot be recovered."""
    logged, ts = row["candidate_text"], float(row["candidate_ts"])
    if row["candidate_type"] == "choice":
        found = [f"A pull to give the stand up came, for this reason: \"{str(e.get('why') or '').strip()}\". "
                 f"The stand was kept." for e in ledger
                 if str(e.get("id")) == row["stand_id"] and abs(float(e.get("ts") or 0) - ts) < 0.002]
    elif row["candidate_origin"] == "action":
        from core.activity_memory import _summary
        found = [_summary(a, t, 1, s, s) for s, a, t in con.execute(
            "SELECT ts, action_type, target FROM activity_events WHERE ts BETWEEN ? AND ?", (ts - 0.002, ts + 0.002))]
    else:
        found = [c or "" for (c,) in con.execute(
            "SELECT content FROM memory_fragments WHERE origin=? AND timestamp BETWEEN ? AND ?",
            (row["candidate_origin"], ts - 0.002, ts + 0.002))]
    return next((c for c in found if c.startswith(logged)), None)


def whole_pack(key: list[dict], rows: list[dict], con, ledger: list[dict]) -> list[dict]:
    """The pack in key order: stand, scope, held since and candidate, whole. Nothing from the judge goes in."""
    judged = _judged(rows)
    formed = {str(e.get("id")): e for e in ledger if e.get("event") == "formed"}
    out = []
    for k in key:
        row = judged[(k["stand_id"], k["candidate_ref"])]
        stand = formed.get(k["stand_id"], {})
        statement = str(stand.get("statement") or "")
        text = _whole_candidate(row, con, ledger)
        out.append({"id": k["id"],
                    "stand": statement if statement.startswith(row["stand_statement"]) else row["stand_statement"],
                    "about": str(stand.get("scope") or ""),
                    "held_since": time.strftime("%Y-%m-%d %H:%M", time.localtime(float(stand.get("ts") or 0))),
                    "candidate_type": row["candidate_type"], "source": row["candidate_origin"],
                    "candidate": text if text is not None else row["candidate_text"],
                    "candidate_whole": text is not None or len(row["candidate_text"]) < 300})
    return out


def score(labels: list[dict], key: list[dict], rows: list[dict], skip: frozenset = frozenset()) -> dict:
    """Agreement of a filled sheet with the judge, overall and per judge model."""
    judged = _judged(rows)
    lab = {x["id"]: str(x.get("label", "")).strip().lower() for x in labels}
    pairs = []
    for k in key:
        if k["id"] in skip or lab.get(k["id"]) not in LABELS:
            continue
        model = str(judged.get((k["stand_id"], k["candidate_ref"]), {}).get("model"))
        pairs.append((model, k["judge_verdict"], lab[k["id"]], bool(k["overlap_fired"])))

    def one(sel: list) -> dict:
        n = len(sel)
        both = [p for p in sel if p[3] and p[2] == "not_linked"]
        agree = sum(p[1] == p[2] for p in sel)
        half = sum(p[1] == "not_linked" for p in both)
        return {"n": n, "agree": agree, "agreement": round(agree / n, 3) if n else None,
                "confusion_judge_then_label": {f"{j}>{l}": c for (j, l), c in
                                               sorted(Counter((p[1], p[2]) for p in sel).items())},
                "overlap_labelled_not_linked": len(both), "of_which_judge_not_linked": half,
                "pass": bool(n and agree / n >= 0.7 and both and half * 2 >= len(both))}

    out = {"all": one(pairs)}
    for m in sorted({p[0] for p in pairs}):
        out[m] = one([p for p in pairs if p[0] == m])
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--whole", metavar="OUT.json")
    ap.add_argument("--score", metavar="LABELS.json")
    ap.add_argument("--skip", default="", help="comma list of case ids to leave out of --score")
    a = ap.parse_args()
    rows = _jsonl(LOG)
    if a.score:
        labels = json.loads(Path(a.score).read_text(encoding="utf-8"))
        res = score(labels, json.loads(KEY.read_text(encoding="utf-8")), rows,
                    frozenset(s for s in a.skip.split(",") if s))
    elif a.whole:
        con = sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)
        res = whole_pack(json.loads(KEY.read_text(encoding="utf-8")), rows, con, _jsonl(LEDGER))
        con.close()
        Path(a.whole).write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"{len(res)} cases, {sum(r['candidate_whole'] for r in res)} whole -> {a.whole}")
        return 0
    else:
        res = read(rows)
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
