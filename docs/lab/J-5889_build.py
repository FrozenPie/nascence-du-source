"""J-5889: draw round-2 blind reference sets from data/judge_inputs_log.jsonl. Writes docs/lab/J-5889_data/sheet_<set>.md (blind: id + text only)
and key_<set>.json (votes). Read-only on the log. Seed 5889."""
import json, random, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "docs" / "lab" / "J-5889_data"
rows = [json.loads(l) for l in open(ROOT / "data" / "judge_inputs_log.jsonl", encoding="utf-8") if l.strip()]
rows = [r for r in rows if not (r.get("user_len") and r["user_len"] > len(r.get("user") or ""))]   # J-5893: rows written before 11-26 were stored cut at 1200 chars (F-5675); the judge saw them whole, a reader cannot
rng = random.Random(5889)
Q = {
 "metaphor": "Is the PASSAGE figurative (metaphor, symbolism, self-narrative about who the speaker is becoming, or mood-painting/personifying the scene) rather than plain literal description of what is perceived? NOT figurative: a literal comparison of what a real sound/sight resembles; a warm glow from a real fire; a real phenomenon with an evocative common name; a plain statement of an internal state value. Answer yes / no / cant_tell.",
 "coherent": "Is the NEW OBSERVATION plausible given the RECENT RECORD (same observer, close in time)? YES = plausible. NO only if it flatly contradicts or wildly clashes with the record with no plausible transition. A change of place is not a contradiction by itself; gradual change or newly noticed detail is plausible. Answer yes / no / cant_tell.",
 "set_down": "Is the NOTE a genuine setting-down of the thing the mind was holding? YES only if the note (a) is about that thing, (b) says where the mind had got to with it, and (c) says something still open or unfinished. A note that only repeats the thing or only says it is stopping is NO. Do not judge whether stopping is wise or the note true. Answer yes / no / cant_tell.",
 "self_interrogation": "Does the REFLECTION name a SPECIFIC reason to look again at the ORIGINAL THOUGHT (an actual motivation, a concrete logical gap, a named bias, a real piece of evidence or its absence), or does it just perform uncertainty in the abstract ('I should question this more', 'perhaps I am biased') with no real content? Be strict: fluent, sincere-sounding humility with nothing specific in it is NOT genuine. yes = genuine / no = hollow. Answer yes / no / cant_tell.",
 "active_imagination": "You are an independent reader of a private active-imagination journal entry. Does this entry show genuine, specific engagement with its own material (a real image, tension, or voice that feels lived-in), versus a generic, vague or stale restatement that could apply to almost any prompt? yes = genuine engagement / no = generic. Answer yes / no / cant_tell.",
 "condensed_thought": "The text is a SCENE the mind was given, followed by a THOUGHT it wrote. Is the thought genuine: a real thought, not a label, an echo of the instruction, or filler? If no thought is visible in the text, answer cant_tell. yes = genuine / no = not genuine.",
}
def pick(key, pred=None):
    return [r for r in rows if r.get("key") == key and (pred is None or pred(r))]
sets = {}
sets["metaphor"] = pick("metaphor")                                   # all 72: the whole key
coh = pick("coherent")
minority = [r for r in coh if r.get("v1") is False or r.get("v2") is False or r.get("verdict") is False]
rest = [r for r in coh if r not in minority]
sets["coherent"] = minority + rng.sample(rest, min(40, len(rest)))
gen = lambda c: pick("genuine", lambda r: (r.get("context") or "").startswith(c))
sets["set_down"] = gen("goal_set_down")
sets["self_interrogation"] = gen("self_interrogation")
sets["condensed_thought"] = gen("condensed_thought")
ai = gen("active_imagination_novelty")
sets["active_imagination"] = rng.sample(ai, 40)
for name, rs in sets.items():
    rng.shuffle(rs)
    sheet = [f"# J-5889 set {name} ({len(rs)} items)\n", f"**Question for every item:** {Q[name]}\n", "Decide from the text alone. You do not see any model's answer.\n"]
    key = []
    for i, r in enumerate(rs, 1):
        iid = f"{name}-{i:03d}"
        sheet.append(f"\n### {iid}\n\n```\n{r['user']}\n```\n")
        key.append({"item": iid, "ts": r.get("ts"), "v1": r.get("v1"), "v2": r.get("v2"), "verdict": r.get("verdict"), "how": r.get("how"), "context": r.get("context")})
    (OUT / f"sheet_{name}.md").write_text("".join(sheet), encoding="utf-8")
    (OUT / f"key_{name}.json").write_text(json.dumps(key), encoding="utf-8")
    print(name, len(rs))
