"""J-4470: what happens to a follow_line return whose grounds were found.

Read-only. Reads data/logs/follow_line_shadow.jsonl (rows: would_return, settled, ride follow_line:return).
Each would_return row is one finished line. Its fate is the next event for the same q_id:
  settled yes / partly / no  -> it was in an idle-thought prompt and he gave a verdict
  settled unsaid             -> it was in an idle-thought prompt and the thought's `settled` field was empty
  expired                    -> it was never put in a prompt (TTL or cap), fell back to the frontier offer path
  none                       -> no later event (superseded by a new run, lost at a restart, or still waiting)
Days are local time (the same clock as data/nascence.log).

Usage: python docs/lab/J-4470_follow_line_unsaid_rate.py [--out FILE.json]
"""
import collections
import datetime
import json
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "data" / "logs" / "follow_line_shadow.jsonl"


def day(ts):
    return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")


def load():
    ev = collections.defaultdict(list)          # q_id -> [(ts, lineno, type, row)]
    with open(SRC, encoding="utf-8", errors="replace") as f:
        for n, line in enumerate(f, 1):
            try:
                r = json.loads(line)
            except Exception:
                continue
            k = r.get("kind")
            if k == "would_return":
                ev[r["q_id"]].append((r["ts"], n, "return", r))
            elif k == "settled":
                ev[r["q_id"]].append((r["ts"], n, "settled", r))
            elif k == "ride" and r.get("line") == "follow_line:return":
                v = r.get("value") or {}
                s = v.get("stop_name")
                if s in ("expired", "delivered", "given_back"):
                    ev[v.get("q_id")].append((r["ts"], n, s, r))
    return ev


def main():
    ev = load()
    runs = []
    for q_id, rows in ev.items():
        rows.sort(key=lambda x: (x[0], x[1]))
        for i, (ts, n, typ, r) in enumerate(rows):
            if typ != "return":
                continue
            fate, fn, fts, frow, delivered = "none", None, None, None, False
            for ts2, n2, typ2, r2 in rows[i + 1:]:
                if typ2 == "return":
                    break
                if typ2 == "delivered":
                    delivered = True
                elif typ2 == "settled":
                    fate, fn, fts, frow = r2.get("verdict") or "unsaid", n2, ts2, r2
                    break
                elif typ2 == "expired":
                    fate, fn, fts = "expired", n2, ts2
                    break
            if fate == "none" and delivered:
                fate = "delivered_no_settle"
            g = ((r.get("stops") or {}).get("grounds") or {})
            j = r.get("judged") or {}
            runs.append({
                "q_id": q_id, "ts": ts, "line": n, "day": day(ts), "kind": r.get("kind_cargo"),
                "source": r.get("source"), "grounds": g.get("outcome"), "n_grounds": g.get("n"),
                "why": ((r.get("stops") or {}).get("why") or {}).get("supports"),
                "ja": j.get("a"), "jb": j.get("b"), "fate": fate, "fate_line": fn,
                "wait_s": round(fts - ts) if fts else None,
                "thought_len": len((frow or {}).get("thought") or "") if frow else None,
                "q": r.get("q"),
            })
    out = {"source": str(SRC), "n_returns": len(runs)}
    FATES = ["yes", "partly", "no", "unsaid", "expired", "delivered_no_settle", "none", "yes_weak"]

    def table(rs):
        c = collections.Counter(x["fate"] for x in rs)
        met = sum(c[k] for k in ("yes", "partly", "no", "unsaid", "yes_weak"))
        return {"n": len(rs), **{k: c[k] for k in FATES if c[k]}, "met_in_prompt": met,
                "unsaid_of_met": round(c["unsaid"] / met, 4) if met else None,
                "unsaid_of_all": round(c["unsaid"] / len(rs), 4) if rs else None}

    def sel(kind=None, grounds=None, both_yes=None):
        rs = runs
        if kind:
            rs = [x for x in rs if x["kind"] == kind]
        if grounds:
            rs = [x for x in rs if x["grounds"] == grounds]
        if both_yes:
            rs = [x for x in rs if x["ja"] == "yes" and x["jb"] == "yes"]
        return rs

    out["all_returns"] = table(runs)
    out["by_grounds_question"] = {g: table(sel("question", g)) for g in ("found", "empty", "unclear")}
    out["by_grounds_claim"] = {g: table(sel("claim", g)) for g in ("found", "empty", "unclear")}
    Q = sel("question", "found")
    out["question_found"] = table(Q)
    out["question_found_judge_yes_yes"] = table(sel("question", "found", True))
    out["question_found_by_source"] = {s: table([x for x in Q if x["source"] == s])
                                       for s in sorted({x["source"] for x in Q})}
    out["question_found_by_why"] = {str(w): table([x for x in Q if x["why"] == w])
                                    for w in sorted({str(x["why"]) for x in Q})}
    days = sorted({x["day"] for x in Q})
    out["question_found_by_day"] = {d: table([x for x in Q if x["day"] == d]) for d in days}
    uns = [x for x in Q if x["fate"] == "unsaid"]
    out["unsaid_empty_thought"] = sum(1 for x in uns if not x["thought_len"])
    w = sorted(x["wait_s"] for x in uns if x["wait_s"] is not None)
    out["unsaid_wait_s_median"] = w[len(w) // 2] if w else None
    for f in ("yes", "partly", "no"):
        ww = sorted(x["wait_s"] for x in Q if x["fate"] == f and x["wait_s"] is not None)
        out[f"{f}_wait_s_median"] = ww[len(ww) // 2] if ww else None
    # repeat exposure: how many grounded returns did one q_id get, and how many of them unsaid
    per = collections.defaultdict(list)
    for x in Q:
        per[x["q_id"]].append(x["fate"])
    out["question_found_distinct_q_ids"] = len(per)
    out["q_ids_only_ever_unsaid_or_unmet"] = sum(1 for v in per.values()
                                                 if not any(f in ("yes", "partly", "no") for f in v))
    out["examples_unsaid"] = [{k: x[k] for k in ("day", "q_id", "line", "fate_line", "source", "ja", "jb", "q")}
                              for x in uns[:3] + uns[len(uns) // 2:len(uns) // 2 + 3] + uns[-3:]]
    wind = [x for x in Q if "web" in (x["q"] or "").lower() and x["day"] == "2026-11-16"]
    out["nov16_web_questions"] = [{k: x[k] for k in ("q_id", "line", "fate", "fate_line", "ja", "jb", "wait_s", "q")}
                                  for x in wind]
    if "--out" in sys.argv:
        Path(sys.argv[sys.argv.index("--out") + 1]).write_text(json.dumps(out, indent=1, ensure_ascii=False),
                                                              encoding="utf-8")
    brief = {k: v for k, v in out.items() if k not in ("question_found_by_day", "examples_unsaid", "nov16_web_questions")}
    print(json.dumps(brief, indent=1))
    print("by day (question, grounds found): day n yes partly no unsaid expired other unsaid_of_met")
    for d, t in out["question_found_by_day"].items():
        other = t["n"] - sum(t.get(k, 0) for k in ("yes", "partly", "no", "unsaid", "expired"))
        print(d, t["n"], t.get("yes", 0), t.get("partly", 0), t.get("no", 0), t.get("unsaid", 0),
              t.get("expired", 0), other, t["unsaid_of_met"])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
