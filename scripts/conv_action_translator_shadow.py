"""J-5686 (plan conversation_actions section 3): the deed translator beside the live reply bridge, on labelled replies.

OFFLINE and shadow only. Nothing here dispatches, and nothing under core/ or nodes/ imports it. The bridge side is the
live pure path (literal_will.classify then conversational_action.guard) and writes nothing. The translator side calls the
hot lane and runs only with --run-translator (the lab lane must be free); it reuses the J-5372 prompts unchanged.
Labels are Claude's (D-1600), not Travis's: docs/lab/conversation_actions/J-5686_reply_labels_claude.jsonl.

  python scripts/conv_action_translator_shadow.py                        # bridge against the labels
  python scripts/conv_action_translator_shadow.py --run-translator       # NEEDS the model lane; resumable
Reads the live replies read-only (--data).
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAB = ROOT / "docs" / "lab" / "conversation_actions"
LABELS = LAB / "J-5686_reply_labels_claude.jsonl"
RESULTS = LAB / "J-5686_translator_results.jsonl"


def _jsonl(path: Path) -> list:
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()] if path.exists() else []


def replies(data: Path, cycle_ids: set) -> dict:
    """cycle_id -> the whole spoken reply, from the voice training log."""
    out = {}
    for r in _jsonl(data / "training" / "voice.jsonl"):
        if r.get("cycle_id") in cycle_ids and isinstance(r.get("output"), dict):
            out[r["cycle_id"]] = r["output"].get("final") or ""
    return out


def bridge_read(text: str, location: str) -> list:
    """Families the live bridge would have pinned for this reply (classify + guard; no dispatch)."""
    from core import conversational_action as ca, literal_will as lw
    t = ca.resolve_pronoun_objects(text)
    cands = [c for c in lw.classify(t, "", location=location) if c.get("verdict") == "DEED"]
    if not cands:
        return []
    verdicts, _ = ca.guard(t, cands, location)
    return sorted({v["family"] for v in verdicts if v.get("verdict") == "kept"})


def translator_read(text: str, t13, t11, verbs: list) -> dict:
    """Every sentence of the reply through gate -> translator (5 samples) -> verifier. Pass line as T1-3: 3 of 5 and yes."""
    from core import literal_will as lw
    tsys = t13.TRANSLATE_SYS.format(verbs=", ".join(verbs))
    gs = t13.obj(kind={"type": "string", "enum": t11.LABELS})
    ts = t13.obj(verb={"type": "string", "enum": ["NONE"] + verbs}, object={"type": "string", "maxLength": 200})
    vs = t13.obj(commits={"type": "string", "enum": ["no", "yes"]})
    deeds = []
    for sentence in lw._sentences(text):
        u = t13.user_text({"thought": text, "clause": sentence})
        if (t13.chat(t11.GATE_SYS, u, gs, 0.0) or {}).get("kind") != "will":
            continue
        named = [d for d in (t13.chat(tsys, u, ts, 0.7, seed=i + 1) for i in range(5))
                 if d and d.get("verb") not in (None, "", "NONE")]
        if len(named) < 3:
            continue
        verb = collections.Counter(d["verb"] for d in named).most_common(1)[0][0]
        obj = next(d.get("object", "") for d in named if d["verb"] == verb)
        ver = t13.chat(t13.VERIFY_SYS, u + f"\n\nThe act named: {verb} {obj}".rstrip(), vs, 0.0) or {}
        if ver.get("commits") == "yes":
            deeds.append({"verb": verb, "object": obj, "sentence": sentence})
    return {"deeds": deeds}


def score(rows: list, fired: dict) -> dict:
    """Reply level: did the reader find any deed. UNSURE rows are left out."""
    c = collections.Counter()
    for r in rows:
        if r["label"] != "UNSURE" and r["cycle_id"] in fired:
            c[(r["label"] == "DEED", bool(fired[r["cycle_id"]]))] += 1
    return {"deed_hit": c[(True, True)], "deed_missed": c[(True, False)],
            "false_fire": c[(False, True)], "true_quiet": c[(False, False)]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=r"C:/Nascence/data", help="read only")
    ap.add_argument("--run-translator", action="store_true", help="model calls on the hot lane")
    a = ap.parse_args()
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "scripts"))
    import maker_trigger_replay_J5962 as replay
    replay.launcher_flags()
    rows = _jsonl(LABELS)
    texts = replies(Path(a.data), {r["cycle_id"] for r in rows})
    rows = [r for r in rows if r["cycle_id"] in texts]
    bridge = {r["cycle_id"]: bridge_read(texts[r["cycle_id"]], r["location"]) for r in rows}
    out = {"replies": len(rows), "labels": dict(collections.Counter(r["label"] for r in rows)),
           "bridge": score(rows, bridge)}
    if a.run_translator:
        sys.path.insert(0, str(ROOT / "docs" / "lab" / "deed_reading"))
        import T1_3_translator as t13
        verbs, done = t13.verb_table(), {r["cycle_id"] for r in _jsonl(RESULTS)}
        for r in rows:
            if r["cycle_id"] not in done:
                res = translator_read(texts[r["cycle_id"]], t13, t13.t11, verbs)
                with open(RESULTS, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"cycle_id": r["cycle_id"], **res}, ensure_ascii=False) + "\n")
    got = {r["cycle_id"]: r["deeds"] for r in _jsonl(RESULTS)}
    if got:
        out["translator"] = score(rows, got)
        out["bridge_on_same_rows"] = score([r for r in rows if r["cycle_id"] in got], bridge)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
