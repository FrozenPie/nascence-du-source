"""Intent -> action census (read-only). Founder + auditors, 2026-11-25 (wrist-device naming case).

QUESTION: where is Du's ability to act being lost between what he decides/says and what a hand actually does?
Reads data/hands_trace.jsonl (one row per thought: the dispatcher's decision per candidate deed), data/commitment_ledger.jsonl
(formed commitments), data/intentions_log.jsonl (staged / lapsed / fired). WRITES NOTHING under data/. Output goes to
docs/reviews/intent_action_census_<date>.md plus a raw evidence file of the exact rows behind every number
(docs/reviews/intent_action_census_<date>_raw.jsonl) so the conclusions can be challenged row by row.

Three failure classes (GPT/auditor framing, applied to the decision words the dispatcher already logs):
  RECOGNITION  hand-declined  the shared classifier called it a DEED and routed it to a hand, the hand's own parse refused it
               DROP-no-hand   a deed shape with no hand behind it
  EXECUTION    STAGE-place / STAGE-busy   recognised, could not proceed now (place or another world act in progress)
  AMBIGUITY    DROP-weak-intent           the clause carried perhaps / maybe / might / I wonder ... so it never routes
  (FIRE = the hand answered; SKIP-asleep = he was asleep.)
'hand-declined' is NOT automatically a defect: a hand may refuse for a good reason. The raw file lets a reader judge.
Run:  python scripts/intent_action_census.py [--days N]   (default: all history, plus a last-7-day cut)
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("NASCENCE_WRIST_DEVICE", "live")      # so the classifier knows the wrist family exists
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

DATA = ROOT / "data"
OUT = ROOT / "docs" / "reviews"
CLASS = {"hand-declined": "RECOGNITION", "DROP-no-hand": "RECOGNITION", "by-design-elsewhere": "ELSEWHERE (by design)", "STAGE-place": "EXECUTION",
         "STAGE-busy": "EXECUTION", "DROP-weak-intent": "AMBIGUITY", "FIRE": "FIRE", "SKIP-asleep": "ASLEEP",
         "DROP-claimed": "CLAIMED"}


BY_DESIGN: set = set()         # families whose Action has binds="" : handled by a latch in the monologue, not a dispatch hand
_FIRM = None


def _firm_will(thought: str, obj: str) -> bool:
    """PROXY: a sentence that names the deed's object and carries a firm-will marker (I will / I'll / I shall / I am going to /
    (felt need such as 'I need to' is NOT counted). Aspiration ('I want', 'I feel the pull', 'maybe') does not count."""
    import re
    global _FIRM
    if _FIRM is None:
        _FIRM = re.compile(r"\b(?:I\s+will|I'll|I\s+shall|I\s+am\s+going\s+to)\b", re.I)    # "I must / I need to" read as felt need in the samples: not counted
    o = (obj or "").lower()
    for sent in re.split(r"(?<=[.!?])\s+", thought or ""):
        if _FIRM.search(sent) and (not o or o in sent.lower()):
            return True
    return False


def _read(path: Path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except Exception:
                continue


def _day(ts) -> str:
    return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")


def _pct(a: int, b: int) -> str:
    return "0%" if not b else f"{100.0 * a / b:.0f}%"


def _table(head, rows) -> str:
    out = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def _short(text, n=220) -> str:
    return " ".join(str(text or "").split())[:n]            # for the report only; never fed to a model


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=0, help="limit all sections to the last N days (0 = all history)")
    args = ap.parse_args()
    now = time.time()
    t_min = now - args.days * 86400 if args.days else 0
    t7 = now - 7 * 86400
    stamp = datetime.date.today().isoformat()
    OUT.mkdir(parents=True, exist_ok=True)
    raw_path = OUT / f"intent_action_census_{stamp}_raw.jsonl"
    md_path = OUT / f"intent_action_census_{stamp}.md"
    raw: list = []
    sample_cap: collections.Counter = collections.Counter()

    def keep(kind: str, key: str, row: dict, cap: int = 25) -> None:
        if sample_cap[(kind, key)] < cap:
            sample_cap[(kind, key)] += 1
            raw.append({"kind": kind, "key": key, **row})

    try:
        from core import actions as _act
        BY_DESIGN.update(a.family for a in _act.ACTIONS if not a.binds)
    except Exception:
        pass
    rows = [r for r in _read(DATA / "hands_trace.jsonl") if r.get("ts", 0) >= t_min]
    md: list = [f"# Intent -> action census ({stamp})", "",
                f"Read-only. {len(rows)} thought rows from data/hands_trace.jsonl, "
                f"{_day(rows[0]['ts'])} to {_day(rows[-1]['ts'])}. Raw rows behind each number: `{raw_path.name}`.", ""]

    # ---- A. dispatcher decisions per family, all time and last 7 days
    def decisions(since: float):
        fam: dict = collections.defaultdict(collections.Counter)
        for r in rows:
            if r.get("ts", 0) < since:
                continue
            for d in (r.get("dispatch") or []):
                dec = str(d.get("decision", "")).split(":")[0]
                if d.get("family") in BY_DESIGN and dec == "DROP-no-hand":
                    dec = "by-design-elsewhere"
                fam[d.get("family")][dec] += 1
                if dec == "hand-declined" and _firm_will(r.get("thought"), d.get("object")):
                    fam[d.get("family")]["declined_firm_will"] += 1
                    if any(str(x.get("decision", "")).startswith("FIRE") for x in (r.get("dispatch") or [])):
                        fam[d.get("family")]["firm_will_rescued"] += 1      # another hand fired on the same thought
                    keep("firm_will_declined", str(d.get("family")), {
                        "ts": r["ts"], "cycle": r.get("cycle"), "family": d.get("family"), "object": d.get("object"),
                        "thought": r.get("thought"), "decision": d.get("decision")}, cap=400)
                if dec in ("hand-declined", "DROP-no-hand", "DROP-weak-intent") or d.get("family") == "wrist":
                    keep("decision", f"{d.get('family')}|{dec}", {
                        "ts": r["ts"], "cycle": r.get("cycle"), "family": d.get("family"), "decision": d.get("decision"),
                        "object": d.get("object"), "thought": r.get("thought"), "intention": r.get("intention")})
        return fam

    for label, since in (("All history", t_min), ("Last 7 days", t7)):
        fam = decisions(since)
        tot = collections.Counter()
        for c in fam.values():
            tot.update(c)
        md += [f"## A. Dispatcher decisions, {label}", ""]
        cls = collections.Counter()
        for k, v in tot.items():
            if k in ("declined_firm_will", "firm_will_rescued"):
                continue
            cls[CLASS.get(k, k)] += v
        nn = sum(cls.values())
        md += [_table(["Class", "Count", "Share of routed deeds"],
                      [(k, v, _pct(v, nn)) for k, v in cls.most_common()]),
               "", f"Of the hand-declined, {tot.get('declined_firm_will', 0)} sit in a sentence with a firm-will marker "
               "(I will / I'll / I shall / I am going to; not 'I need to', which reads as felt need) that also names the deed's object: "
               "the proxy for 'a real decision a hand refused'. "
               f"{tot.get('firm_will_rescued', 0)} of those had a different hand fire on the same thought, so the thought still acted.", ""]
        lines = []
        for f_, c in sorted(fam.items(), key=lambda kv: -sum(kv[1].values())):
            n = sum(v for k2, v in c.items() if k2 not in ("declined_firm_will", "firm_will_rescued"))
            if n < 15 and f_ != "wrist":
                continue
            rec = c.get("hand-declined", 0) + c.get("DROP-no-hand", 0)
            lines.append((f_, n, c.get("FIRE", 0), rec, c.get("declined_firm_will", 0),
                          c.get("STAGE-place", 0) + c.get("STAGE-busy", 0), c.get("DROP-weak-intent", 0),
                          c.get("by-design-elsewhere", 0), _pct(rec, n)))
        md += [_table(["Hand", "Routed", "FIRE", "RECOGNITION", "...with firm will", "EXECUTION", "AMBIGUITY",
                       "By design elsewhere", "Recognition share"], lines), ""]

    # ---- B. what he DECLARES he is doing (act_kind) vs what a hand did
    md += ["## B. Declared act vs executed", "",
           "`act_kind` is the act he names at the end of a thought. Only kinds that run through a dispatch hand are "
           "comparable here; read, observe, search, recall, write and think run through the monologue's own act executor, "
           "which this trace does not record, so their no-hand shares are NOT losses and are left out of the table.", ""]
    ak: dict = collections.defaultdict(lambda: collections.Counter())
    for r in rows:
        k = r.get("act_kind") or "none"
        ak[k]["n"] += 1
        if r.get("hands"):
            ak[k]["hand_answered"] += 1
        elif k != "none":
            ak[k]["declared_no_hand"] += 1
            keep("declared_no_hand", k, {"ts": r["ts"], "cycle": r.get("cycle"), "act_kind": k,
                                         "act_object": r.get("act_object"), "thought": r.get("thought"),
                                         "dispatch": r.get("dispatch")})
        if r.get("unanswered_deed"):
            ak[k]["unanswered_deed_flag"] += 1
    md += [_table(["act_kind", "Thoughts", "A hand answered", "Declared, no hand answered", "No-hand share", "unanswered_deed flag"],
                  [(k, c["n"], c["hand_answered"], c["declared_no_hand"],
                    "-" if k == "none" else _pct(c["declared_no_hand"], c["n"]), c["unanswered_deed_flag"])
                   for k, c in sorted(ak.items(), key=lambda kv: -kv[1]["n"])
                    if kv_ok(k, ak) and k in HAND_KINDS]), ""]

    # ---- C. staged intentions: did they ever fire or lapse
    ev = collections.Counter()
    staged_keys: dict = {}
    for r in _read(DATA / "intentions_log.jsonl"):
        if r.get("ts", 0) < t_min:
            continue
        ev[r.get("event")] += 1
        if r.get("event") == "staged":
            staged_keys[r.get("key")] = staged_keys.get(r.get("key"), 0) + 1
    md += ["## C. Staged intentions (data/intentions_log.jsonl)", "",
           _table(["Event", "Count"], ev.most_common()), "",
           f"{len(staged_keys)} distinct staged keys; the most re-staged: "
           + ", ".join(f"{k} x{v}" for k, v in sorted(staged_keys.items(), key=lambda kv: -kv[1])[:6]), ""]

    # ---- D. commitments: deed-shaped? did a hand of that family ever fire afterwards?
    from core import literal_will as lw
    fires: dict = collections.defaultdict(list)
    for r in rows:
        for d in (r.get("dispatch") or []):
            if str(d.get("decision", "")).startswith("FIRE"):
                fires[d.get("family")].append(r["ts"])
    formed = [r for r in _read(DATA / "commitment_ledger.jsonl") if r.get("event") == "formed" and r.get("ts", 0) >= t_min]
    cat = collections.Counter()
    by_fam: dict = collections.defaultdict(collections.Counter)
    for r in formed:
        st = r.get("statement", "")
        try:
            cl = [c for c in lw.classify(st, "", location="study") if c.get("verdict") == "DEED"]
        except Exception:
            cl = []
        if not cl:
            cat["no deed shape (abstract, refusal, mental or not actionable by the grammar)"] += 1
            keep("commitment", "no-deed-shape", {"ts": r["ts"], "id": r.get("id"), "statement": st, "scope": r.get("scope")})
            continue
        fam = cl[0]["family"]
        if fam in BY_DESIGN:
            cat["deed-shaped, handled outside dispatch by design (letter / travis / author)"] += 1
            continue
        hit = any(r["ts"] <= t <= r["ts"] + 172800 for t in fires.get(fam, []))
        key = "deed-shaped, a hand of that family fired within 48h" if hit else "deed-shaped, no hand of that family fired within 48h"
        cat[key] += 1
        by_fam[fam][("fired" if hit else "never")] += 1
        if not hit:
            keep("commitment", f"never-fired|{fam}", {"ts": r["ts"], "id": r.get("id"), "family": fam, "statement": st})
    md += ["## D. Commitments formed (data/commitment_ledger.jsonl, event=formed)", "",
           f"{len(formed)} formed. Shape judged by the live shared classifier (`literal_will.classify`), wrist flag on only;"
           " family-level match is coarse: a fire of the same family within 48 hours, not proof it was this commitment.", "",
           _table(["Category", "Count", "Share"], [(k, v, _pct(v, len(formed))) for k, v in cat.most_common()]), ""]
    fl = [(f_, c["fired"] + c["never"], c["fired"], c["never"], _pct(c["never"], c["fired"] + c["never"]))
          for f_, c in sorted(by_fam.items(), key=lambda kv: -(kv[1]["fired"] + kv[1]["never"]))][:14]
    md += [_table(["Family", "Deed-shaped commitments", "A hand fired within 48h", "Never", "Never share"], fl), ""]

    # ---- E. wrist, by itself
    wr = [r for r in rows if any(d.get("family") == "wrist" for d in (r.get("dispatch") or []))]
    md += ["## E. The wrist hand", "",
           f"{len(wr)} thoughts reached it ({sum(1 for r in wr for d in r['dispatch'] if d.get('family') == 'wrist' and d.get('decision') == 'FIRE')} fired). "
           "The raw file holds each one with the thought text.", ""]

    md += ["## Reading this", "",
           "- RECOGNITION counts a hand's own refusal after the shared classifier already called the sentence a deed. Some are "
           "legitimate (nothing to do there); the raw sample lets you judge. It is the class the wrist case belongs to.",
           "- EXECUTION and AMBIGUITY are not recognition defects: staged intentions waited for a place or a free hand; "
           "weak-intent clauses were refused on purpose.",
           "- The commitment cut (D) is coarse by family and by 48 hours; treat it as a size estimate, not a verdict.", ""]
    md_path.write_text("\n".join(md), encoding="utf-8")
    with open(raw_path, "w", encoding="utf-8") as fh:
        for r in raw:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {md_path.relative_to(ROOT)} and {raw_path.relative_to(ROOT)} ({len(raw)} raw rows)")
    return 0


HAND_KINDS = {"move", "world", "harvest", "gather", "keep", "whittle", "light"}


def kv_ok(k, ak) -> bool:
    return ak[k]["n"] >= 5


if __name__ == "__main__":
    raise SystemExit(main())
