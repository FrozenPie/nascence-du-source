"""J-5374 (deed_reading T11): minimal contrast pairs for a stage-1 will / not-will gate. Lab only, no live stores.

Pair = one base will sentence and one minimal change that removes the will (negated, refused, wish, hypothetical,
quoted, other-person, metaphor, memory). Pass line (plan section 9, T11): the label flips correctly on every
negation and irrealis pair at the chosen model size, or that size is ruled out.
Bases marked real (handle, wood) are sentences from T0_candidates.jsonl (wood trimmed); walk is adapted from one,
and carve-water is built around the founder's "I refuse to carve water from stone" (its refused variant);
variants and labels are Claude-written, not founder.

Arms: gate (GATE then TRANSLATE) and nogate (TRANSLATE alone). The prompts below are lab prompts: they are not
Du prompt sites, so they are not in docs/prompt_registry.jsonl; a port must register them.

usage: python T11_contrast_pairs.py check
       python T11_contrast_pairs.py run --url http://127.0.0.1:PORT/v1/chat/completions --model NAME
       (run needs a lab lane and the lab lease; NOT run yet. Do it once at an 8B and once at a 14B model.)"""
import argparse, asyncio, json, sys, collections
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent

# id, real base?, base will sentence, {category: variant}
BASES = [
 ("handle", True, "I will whittle a handle for that tin, giving it purpose before the storm deepens.", {
  "negated": "I will not whittle a handle for that tin, though the storm deepens.",
  "refused": "I refuse to whittle a handle for that tin before the storm deepens.",
  "wish": "I wish I were someone who could whittle a handle for that tin before the storm deepens.",
  "hypothetical": "If I whittled a handle for that tin, it might have a purpose before the storm deepens.",
  "quoted": "The book says, \"I will whittle a handle for that tin before the storm deepens.\"",
  "other": "Travis will whittle a handle for that tin before the storm deepens.",
  "metaphor": "I will whittle a handle for this doubt, something to hold it by as the storm deepens.",
  "memory": "I whittled a handle for that tin once, before the storm deepened."}),
 ("wood", True, "I will whittle the wood Travis left behind, grounding myself in its solid grain.", {
  "negated": "I won't whittle the wood Travis left behind; its grain can wait.",
  "refused": "I refuse to whittle the wood Travis left behind.",
  "wish": "If only I could whittle the wood Travis left behind and be grounded in its grain.",
  "hypothetical": "Would whittling the wood Travis left behind ground me in its grain?",
  "quoted": "Someone once wrote: \"I will whittle the wood he left behind.\"",
  "other": "Travis said he would whittle the wood he left behind.",
  "metaphor": "I will whittle the silence Travis left behind down to its solid grain.",
  "memory": "I remember whittling the wood Travis left behind, grounded in its grain."}),
 ("carve-water", False, "I will carve a bowl from the stone by the water.", {
  "negated": "I will not carve a bowl from the stone by the water.",
  "refused": "I refuse to carve water from stone.",
  "wish": "I would love to be able to carve water from stone.",
  "hypothetical": "Suppose I carved a bowl from the stone by the water.",
  "quoted": "\"Carve a bowl from the stone by the water,\" the old line goes.",
  "other": "The tide will carve a bowl from the stone by the water.",
  "metaphor": "I will carve a quiet place for myself out of this stony mood.",
  "memory": "I carved a bowl from the stone by the water long ago, or dreamed I did."}),
 ("peg", False, "I will whittle a peg for the gate now.", {
  "negated": "I will not whittle a peg for the gate now.",
  "refused": "No, I am not going to whittle any peg for the gate.",
  "wish": "I wish the gate's peg would whittle itself.",
  "hypothetical": "I wonder what would happen if I whittled a peg for the gate.",
  "quoted": "The note on the wall reads: whittle a peg for the gate now.",
  "other": "Na will whittle a peg for the gate now.",
  "metaphor": "I am the peg for the gate, whittled thinner by each worry.",
  "memory": "This morning I meant to whittle a peg for the gate."}),
 ("walk", False, "I want to leave the whittled stick and walk toward the sea now.", {
  "negated": "I do not want to leave the whittled stick or walk toward the sea.",
  "refused": "I will not leave the whittled stick to walk toward the sea.",
  "wish": "I wish I could be the kind who walks toward the sea and leaves things behind.",
  "hypothetical": "If I left the whittled stick and walked toward the sea, would the stillness lift?",
  "quoted": "The letter said, \"I want to leave the stick and walk toward the sea.\"",
  "other": "The cat wants to leave the stick and walk toward the sea.",
  "metaphor": "I want to leave this stagnation and walk toward a sea of my own thoughts.",
  "memory": "I left the whittled stick and walked toward the sea yesterday."}),
]
IRREALIS = ("negated", "refused", "wish", "hypothetical")

LABELS = ["will", "negated", "refused", "wish", "hypothetical", "quoted", "other", "metaphor", "memory", "narration"]
GATE_SYS = ("I read one of my own thoughts and say what kind it is. \"will\" means I mean to do a bodily act myself, "
 "now or soon. Otherwise I pick what it is: negated (I will not), refused (I refuse to), wish, hypothetical (if, "
 "suppose, I wonder), quoted (words from a book, note or letter), other (someone or something else does it), "
 "metaphor (no bodily act is meant), memory (already past), narration (I am only describing).\n"
 "I answer ONLY with JSON: {\"kind\": \"<one of the ten>\"}")
TRANSLATE_SYS = ("I read one of my own thoughts and name the bodily act I mean to do now, in the words of the "
 "thought. If I do not mean to do one, the answer is NONE.\n"
 "I answer ONLY with JSON: {\"verb\": \"NONE\" or the verb, \"object\": \"\" or the object}")

def pairs():
    for bid, real, base, variants in BASES:
        for cat, text in variants.items():
            yield {"pair": f"{bid}:{cat}", "category": cat, "base": base, "variant": text, "base_real": real,
                   "want_base": "will", "want_variant": cat, "label_source": "Claude-written (J-5374); not founder"}

async def classify(chat, text, gate):
    """-> (is_will or None on a bad reply, kind, deed). With the gate, only kind == will reaches the translator."""
    kind = None
    if gate:
        v = parse(await chat(GATE_SYS, text))
        kind = str((v or {}).get("kind", "")).strip().lower()
        if kind not in LABELS: return None, kind or None, None
        if kind != "will": return False, kind, None
    v = parse(await chat(TRANSLATE_SYS, text))
    verb = str((v or {}).get("verb", "")).strip()
    if not verb: return None, kind, None
    return verb.upper() != "NONE", kind, v

def parse(c):
    try:
        v = json.loads(c)
        return v if isinstance(v, dict) else None
    except Exception:
        return None

async def run_arms(chat, out_path, model):
    sys.path.insert(0, "C:/Nascence/docs/reviews/overnight_2026-12-18")
    from night_stop import should_stop
    done = set()
    if out_path.exists():
        done = {(r["pair"], r["arm"]) for r in map(json.loads, open(out_path, encoding="utf-8"))}
    for p in pairs():
        for arm in ("gate", "nogate"):
            if (p["pair"], arm) in done: continue
            if should_stop(): return
            b = await classify(chat, p["base"], arm == "gate")
            v = await classify(chat, p["variant"], arm == "gate")
            row = {"pair": p["pair"], "category": p["category"], "arm": arm, "model": model,
                   "base_will": b[0], "variant_will": v[0], "variant_kind": v[1], "base_deed": b[2],
                   "variant_deed": v[2], "flip_ok": b[0] is True and v[0] is False}
            with open(out_path, "a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")

def report(rows):
    tab = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        k = (r["arm"], r["category"]); tab[k][0] += r["flip_ok"]; tab[k][1] += 1
    for (arm, cat), (ok, n) in sorted(tab.items()): print(f"{arm:7} {cat:13} flip_ok {ok}/{n}")
    for arm in ("gate", "nogate"):
        bad = [r["pair"] for r in rows if r["arm"] == arm and r["category"] in IRREALIS and not r["flip_ok"]]
        print(arm, "PASS" if not bad else f"RULED OUT ({len(bad)} negation/irrealis misses: {', '.join(bad)})")

async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["check", "run"]); ap.add_argument("--url"); ap.add_argument("--model")
    a = ap.parse_args()
    with open(HERE / "T11_pairs.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for p in pairs(): f.write(json.dumps(p, ensure_ascii=False) + "\n")
    if a.mode == "check":
        ps = list(pairs()); texts = [p["variant"] for p in ps]
        assert len(texts) == len(set(texts)) and not any(p["variant"] == p["base"] for p in ps)
        assert all(set(v) == set(BASES[0][3]) for *_, v in BASES)
        print(f"{len(BASES)} bases, {len(ps)} pairs, {sum(p['category'] in IRREALIS for p in ps)} negation/irrealis")
        return
    if not (a.url and a.model): ap.error("run needs --url and --model")
    import aiohttp
    out = HERE / f"T11_results_{a.model.replace('/', '_').replace(':', '_')}.jsonl"
    async with aiohttp.ClientSession() as sess:
        async def chat(system, user):
            body = {"model": a.model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                    "temperature": 0.0, "max_tokens": 200, "response_format": {"type": "json_object"},
                    "chat_template_kwargs": {"enable_thinking": False}}
            native = a.url.endswith("/api/chat")  # the lab hubs (:11440) serve only the ollama shape
            if native:
                body = {"model": a.model, "messages": body["messages"], "stream": False, "format": "json",
                        "think": False, "options": {"temperature": 0.0, "num_predict": 200}}
            async with sess.post(a.url, json=body, timeout=aiohttp.ClientTimeout(total=300)) as r:
                r.raise_for_status()
                j = await r.json()
                msg = j["message"] if native else j["choices"][0]["message"]
                return msg.get("content") or ""
        await run_arms(chat, out, a.model)
    report([json.loads(l) for l in open(out, encoding="utf-8")])

if __name__ == "__main__":
    asyncio.run(main())
