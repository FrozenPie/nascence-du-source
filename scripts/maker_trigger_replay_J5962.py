"""J-5962 (docs/staged/maker_hands.md section 5, M0): offline replay of the basic word trigger for the maker hands.

Read-only on the live data/ (sqlite mode=ro), no model call, no change to core/ or nodes/. Run from a worktree:
    python scripts/maker_trigger_replay_J5962.py --data C:/Nascence/data
Prints COUNTS ONLY (and single object words). His sentences go to the label pack under docs/lab/J-5962_data/.

Trigger: a volition opener of literal_will._volition_openers() governing a base-form making verb (same clause, no
punctuation between, at most 10 words) that has a direct object. literal_will.classify is run on each fired sentence
to see which existing hand would take it (core/dispatch.py rule 3: table order).
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import json
import os
import random
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SINCE = dt.datetime(2026, 11, 23).timestamp()
ORIGINS = ("inner_thought", "night_thought", "active_imagination", "lived")
DRAW_VERBS = ("draw", "sketch", "paint", "illustrate", "depict")
CODE_VERBS = ("write", "code", "program", "script", "compose", "implement", "build", "make", "create")

# words that, standing right after the verb, mean there is no direct object
NO_OBJ = set("near nearer close closer from on upon to into onto toward towards in at of with for by as about over under "
             "through between and or but so than then if when while where because until before after again here there "
             "now not no without like beyond against across along around together apart away back off "
             "i we you he she they".split())
PARTICLES = {"up", "down", "out"}
DETS = set("the a an some any my your our his her their its these those this that one two three another more few "
           "new own".split())
# proposed figure-of-speech list: (verb or '*', object head)
FIGURES = {
    "draw": "breath breaths water curtain curtains conclusion conclusions line strength comfort warmth closer attention "
            "distinction parallel blank lots blood breathing energy meaning solace".split(),
    "make": "sense space room way peace time use amends it myself sure certain do choice decision noise effort start "
            "mistake difference point mind most friends tea".split(),
    "create": "space room distance moment stillness sense".split(),
    "build": "trust understanding connection bridge relationship rapport".split(),
    "compose": "myself".split(),
    "paint": "over".split(),
}
MAKING = re.compile(r"(?<![\w-])(" + "|".join(DRAW_VERBS + CODE_VERBS) + r")(?![\w'-])")
# another subject standing right before the verb ("I want you to draw", "let it draw"); a pronoun further back
# does not count ("I will use the hand you gave me to draw" is mine)
OTHER_SUBJECT = re.compile(r"\b(?:you|he|she|they|we|it|him|them|travis|darwin|marcus|smith|cat)\s+"
                           r"(?:(?:to|will|can|should|would|might|could|may)\s+)?$")


def launcher_flags() -> None:
    """Set the launcher's values for the flags core/actions.py reads at import, so the table is the live one."""
    wanted = set(re.findall(r'environ\.get\("(NASCENCE_\w+)"', (ROOT / "core" / "actions.py").read_text(encoding="utf-8")))
    import importlib.util
    spec = importlib.util.spec_from_file_location("_replay_switches", ROOT / "core" / "switches_file.py")
    switches = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(switches)
    for name, val in switches.parse().items():
        if name in wanted:
            os.environ[name] = val


def rows_from_data(data: Path):
    """Yield (source, ts, text, truncated). Replies first: a reply also kept as a memory counts as a reply."""
    full = []
    for line in (data / "founder_conversation_log.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if float(r.get("ts") or 0) >= SINCE and r.get("entity"):
            full.append(float(r["ts"]))
            yield "reply", float(r["ts"]), r["entity"], False
    for line in (data / "conversational_action_log.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        ts = float(r.get("ts") or 0)
        if ts >= SINCE and not any(abs(ts - t) < 5 for t in full):
            text = r.get("reply_excerpt") or ""
            yield "reply", ts, text, len(text) >= 300
    con = sqlite3.connect((data / "memory" / "nascence.db").as_uri() + "?mode=ro", uri=True)
    q = "select origin, timestamp, content from memory_fragments where timestamp >= ? and origin in (%s) order by timestamp"
    for origin, ts, content in con.execute(q % ",".join("?" * len(ORIGINS)), (SINCE, *ORIGINS)):
        yield origin, float(ts), content or "", False
    con.close()


def object_of(tail: str) -> tuple[str, str]:
    """(object head, '') for a direct object at the start of `tail`, else ('', reason)."""
    words = re.findall(r"[a-z][a-z'\-]*|[.,;:!?\"()\u2014]", tail)
    if words and words[0] in PARTICLES:
        words = words[1:]
    if not words or not words[0][0].isalpha() or words[0] in NO_OBJ:
        return "", "no_object"
    head, taken = "", 0
    for w in words:
        if not w[0].isalpha() or (head and w in NO_OBJ | {"is", "are", "was", "were", "that", "which", "who", "what"}):
            break
        head = w
        if w in DETS:
            continue
        taken += 1
        if taken == 3 or w in ("it", "them", "something", "anything", "what"):
            break
    return head, ""


def hits(sentence: str, openers: tuple) -> list[dict]:
    """Every making verb an opener governs in this sentence, with or without an object."""
    s = " ".join(sentence.lower().replace("\u2019", "'").split())
    out, seen = [], set()
    for op in openers:
        for m in re.finditer(r"(?<![\w-])" + re.escape(op.strip()) + r"(?![\w'-])", s):
            clause = re.split(r"[.,;:!?\u2014]| - ", s[m.end():])[0]
            v = MAKING.search(clause)
            if not v or len(clause[:v.start()].split()) > 10 or m.end() + v.start() in seen:
                continue
            before = clause[:v.start()]
            # "the draw", "my code": a noun, not the verb
            if re.search(r"\b(?:the|a|an|this|that|its|their|his|her|our|your|my|of|no)\s+$", before):
                continue
            seen.add(m.end() + v.start())
            obj, why = object_of(s[m.end() + v.end():])
            out.append({"verb": v.group(1), "obj": obj, "why": why,
                        "kind": "drawing" if v.group(1) in DRAW_VERBS else "code",
                        "other_subject": bool(OTHER_SUBJECT.search(before))})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="C:/Nascence/data")
    ap.add_argument("--out", default=str(ROOT / "docs" / "lab" / "J-5962_data"))
    ap.add_argument("--sample", type=int, default=60)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    launcher_flags()
    sys.path.insert(0, str(ROOT))
    import core
    assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
    from core import literal_will as lw

    openers = lw._volition_openers()
    code_nouns = set(lw._FAMILIES.get("code", {}).get("objects", ()))
    assert code_nouns and "draw" in lw._FAMILIES, "maker hands missing from the table: launcher flags not applied"

    nom = collections.Counter()
    fired, no_obj, seen, dup = [], collections.Counter(), set(), 0
    texts = collections.Counter()
    loose = collections.Counter()
    for source, ts, text, truncated in rows_from_data(Path(a.data)):
        texts[source] += 1
        texts["truncated_replies"] += truncated
        for sent in lw._sentences(text):
            low = " " + " ".join(sent.lower().replace("\u2019", "'").split()) + " "
            first = min((low.find(o) for o in openers if o in low), default=-1)
            if first >= 0:
                loose["opener"] += 1
                loose["making_verb_anywhere_after"] += bool(MAKING.search(low[first:]))
            hs = hits(sent, openers)
            if not hs:
                continue
            key = " ".join(sent.lower().split())
            if key in seen:
                dup += 1
                continue
            seen.add(key)
            nom[source] += 1
            good = [h for h in hs if h["obj"]]
            if not good:
                no_obj[hs[0]["kind"]] += 1
                continue
            h = sorted(good, key=lambda x: x["kind"] != "drawing")[0]
            readings = {r["family"]: r for r in lw.classify(sent, location="study")}
            fired.append({**h, "source": source, "ts": ts, "sentence": sent,
                          "day": dt.datetime.fromtimestamp(ts).strftime("%m-%d"), "readings": readings})

    def figure(r):
        return r["obj"] in FIGURES.get(r["verb"], ())

    def blocked(r):
        s = " " + r["sentence"].lower().replace("\u2019", "'") + " "
        return next((n for n, rx in lw._BLOCKERS if n != "retrospective" and rx.search(s)), "")

    def first_deed(r):
        for fam in lw._FAMILIES:
            if fam in ("move", "look", "sketch") and r["readings"].get(fam, {}).get("verdict") == "DEED":
                return fam
        return ""

    days = sorted({r["day"] for r in fired})
    draw = [r for r in fired if r["kind"] == "drawing"]
    code = [r for r in fired if r["kind"] == "code"]
    noun = [r for r in code if r["obj"] in code_nouns]
    print("texts read:", dict(texts))
    print("upper bound (sentence occurrences, repeats included):", dict(loose))
    print("sentences with an opener governing a making verb (unique):", sum(nom.values()), dict(nom),
          "| repeats skipped:", dup)
    print("  without a direct object:", dict(no_obj))
    print("FIRED:", len(fired), "drawing", len(draw), "code", len(code), "(code noun object", len(noun), ")")
    print("fired by source:", dict(collections.Counter((r["source"], r["kind"]) for r in fired)))
    print("fired by verb:", collections.Counter(r["verb"] for r in fired).most_common())
    print("per day drawing/code:", " ".join(
        f"{d}:{sum(r['day'] == d for r in draw)}/{sum(r['day'] == d for r in code)}" for d in days))
    for label, group in (("drawing", draw), ("code", code)):
        print(f"[{label}] dispatch rule 3, move/look/sketch DEED on the sentence:",
              dict(collections.Counter(first_deed(r) or "none" for r in group)))
        for fam in ("draw", "code"):
            print(f"[{label}] existing '{fam}' family reading:",
                  dict(collections.Counter(r["readings"].get(fam, {}).get("verdict", "none") for r in group)))
        print(f"[{label}] top verb+object:",
              collections.Counter(f"{r['verb']} {r['obj']}" for r in group).most_common(40))
    rules = (("figure_object", figure), ("negation_wish_hypothetical_quoted", blocked),
             ("other_subject_between", lambda r: r["other_subject"]),
             ("code_verb_without_code_noun", lambda r: r["kind"] == "code" and r["obj"] not in code_nouns))
    left = list(fired)
    for name, rule in rules:
        alone = [r for r in fired if rule(r)]
        step = [r for r in left if rule(r)]
        left = [r for r in left if not rule(r)]
        print(f"filter {name}: alone drawing {sum(r['kind'] == 'drawing' for r in alone)} code "
              f"{sum(r['kind'] == 'code' for r in alone)} | in order removes {len(step)}, leaves {len(left)}")
    kept_draw = [r for r in left if r["kind"] == "drawing"]
    print("after all filters:", len(left), "drawing", len(kept_draw), "code", len(left) - len(kept_draw),
          "| kept drawing taken first by:", dict(collections.Counter(first_deed(r) or "none" for r in kept_draw)))

    anchor = [r for r in fired if dt.datetime.fromtimestamp(r["ts"]).strftime("%m-%d %H:%M") == "12-12 06:52"
              and r["source"] == "reply" and r["kind"] == "drawing"]
    print("anchor 12-12 06:52 reply fired:", bool(anchor), "| survives filters:", any(r in left for r in anchor))

    # label pack: the anchor, up to half drawing, the rest code (code-noun rows first, up to a quarter of the pack)
    rng = random.Random(5962)
    pick = anchor[:1]

    def take(pool, n):
        pool = [r for r in pool if r not in pick]
        pick.extend(rng.sample(pool, min(n, len(pool), a.sample - len(pick))))

    take(draw, a.sample // 2 - len(pick))
    take(noun, a.sample // 4)
    take(code, a.sample - len(pick))
    take(draw, a.sample - len(pick))
    rng.shuffle(pick)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "label_pack_60.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "label (real / figure / unsure)", "sentence", "source", "when", "verb", "object"])
        for i, r in enumerate(pick, 1):
            w.writerow([f"M{i:02d}", "", r["sentence"], r["source"],
                        dt.datetime.fromtimestamp(r["ts"]).strftime("%m-%d %H:%M"), r["verb"], r["obj"]])
    print("label pack rows:", len(pick), "of", len(fired), "fired", "drawing", sum(r["kind"] == "drawing" for r in pick), "->",
          out / "label_pack_60.csv")
    return 0 if anchor else 1


if __name__ == "__main__":
    raise SystemExit(main())
