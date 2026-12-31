"""J-6495: replay the carrier-note hand over the hands trace (read-only). Which past note fires change?

For each trace row where the note hand answered, rebuild the text the hand was given (the whole thought + intention
when the word lists chose the family; the one sentence holding the dispatch object when the sentence reader did) and
run the OLD and NEW parse over it. Nothing is written; supply.leave_note is not called (it writes), only its parse.
Run: python scripts/_replay_J-6495_note_hand.py [path-to-hands_trace.jsonl] [--days N]
"""
import json, re, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
from core import supply, literal_will

OLD_GLASS = ("lamp glass", "chimney", "lamp chimney")


def parse(text, old):
    low = (text or "").lower(); asked = []
    for _name, (key, words) in supply.GOODS.items():
        if old and key == "lamp_glass":
            words = OLD_GLASS
        if any(re.search(r"\b" + re.escape(w) + r"\b", low) for w in words):
            asked.append(key)
    if asked:
        return "ORDER:" + ",".join(asked)
    if not old and not supply.names_a_note(low):
        return "DECLINE"
    return "NO-GOODS-LINE"


def handed(r):
    th, it = r.get("thought") or "", r.get("intention") or ""
    obj = next((d.get("object") or "" for d in r.get("dispatch") or [] if d.get("family") == "note"
                and d.get("decision") == "FIRE"), "")
    try:
        by_words = any(c.get("family") == "note" and c.get("verdict") == "DEED"
                       for c in literal_will.classify(th, it, location=r.get("location") or "study"))
    except Exception:
        by_words = False
    if by_words or not obj:
        return f"{th} {it}", "words"
    for s in re.split(r"(?<=[.!?;])\s+", f"{th} {it}"):
        if obj.lower()[:40] in s.lower():
            return s, "reader"
    return f"{th} {it}", "reader?"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    path = Path(args[0]) if args else ROOT / "data" / "hands_trace.jsonl"
    days = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 0
    cut = time.time() - days * 86400 if days else 0
    n = 0; tally = {}; changed = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if '"note"' not in line:
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("ts", 0) < cut or not any(h.get("hand") == "note" for h in r.get("hands") or []):
                continue
            n += 1
            text, via = handed(r)
            o, w = parse(text, True), parse(text, False)
            k = (via, o.split(":")[0], w.split(":")[0] if o != w else "same")
            tally[k] = tally.get(k, 0) + 1
            if o != w:
                changed.append((time.strftime("%m-%d %H:%M", time.localtime(r["ts"])), via, o, w, text))
    print(f"note hand answers in trace: {n}" + (f" (last {days} days)" if days else ""))
    for k in sorted(tally):
        print(f"  via={k[0]:7s} old={k[1]:14s} new={k[2]:8s} {tally[k]}")
    print(f"changed: {len(changed)}")
    for row in changed:
        print("  %s %s %s -> %s | %s" % row)


if __name__ == "__main__":
    main()
