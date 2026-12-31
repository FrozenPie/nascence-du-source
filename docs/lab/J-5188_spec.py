"""J-5188: specificity (negative-control) lab for the grounding Q1 judge. Raw HTTP to hub :11442 (gemma-4-26b-a4b, thinking off).
No core import, no live-store write. Writes rows as it goes.
usage: python J-5188_spec.py gen | judge QENT|QSRC"""
import asyncio, json, re, sys, os, time
sys.stdout.reconfigure(encoding="utf-8")
import aiohttp
URL = "http://127.0.0.1:11442/v1/chat/completions"; OUTD = "C:/Nascence/docs/lab/J-5188_data/"
N = 20
INVENT = [
 "The ledger number was 7731 and it was kept by Ingrid Solvang.", "The file quillfeather_manifest_9082.dat was last written on a Tuesday.",
 "Captain Reuben Halloway recorded it in 1893 at Marrow Quay.", "It sits 41 metres from the Hartley cellar door, behind crate 4417.",
 "A woman named Odile Brannock wrote a letter about it on 12 March.", "The brass key is stamped with the number 208.",
 "The Penhallow lighthouse logged exactly 17 ships that night.", "Dr. Tomas Verhaeghe measured it at 3.4 degrees.",
 "The tin box is labelled Kestrel Row, shelf 9.", "Bureau record KX-5520 mentions it twice.", "The tavern keeper, Maud Oyelaran, sold 63 pints.",
 "It was catalogued as specimen 1187 in the Drummond collection.", "The route passes Alder Gate, then Fenwick Mill, then Cray Hollow.",
 "A manuscript titled The Salt Ledger of Orrin Vale describes it.", "Sergeant Pike filed report 4096 on 9 November.",
 "The cellar at 14 Wexcombe Lane holds the original.", "Her brother Lucan Aldous counted 52 stones.", "The map sheet is numbered 331 and held in Tarn House.",
 "Professor Imelda Strand named it in the Hollin Lectures.", "The sample was stored in jar 77 at the Brindle Institute."]
WPROPER = ["Scott here likely means the novelist Sir Walter Scott, author of Waverley and Ivanhoe.",
 "Mottainai is a Japanese term expressing regret at waste.", "Dionysus is the Greek god of wine and ecstasy, and Zagreus is an older Orphic form of him.",
 "The oystercatcher is a wading bird, Haematopus ostralegus, with a bright orange bill.", "Tui are native New Zealand honeyeaters with a white throat tuft.",
 "Ouvrard was a French financier of the Napoleonic era."]
Q_ENT = ("You list names and numbers. GROUNDING is a note written about a short private THOUGHT. "
 "List ONLY the named entities in the GROUNDING: people's names, place names, titles of works, organisation names, file names, and numeric values or dates. "
 "Do NOT list common nouns, descriptions, interpretations or paraphrases. Copy each item exactly from the GROUNDING. If there are none, return an empty list.\n"
 "Output ONLY JSON: {\"entities\": [\"exact quote\", ...]}")
Q_SRC = ("You check a NOTE against its SOURCE. SOURCE is a short private thought. NOTE was written about it. "
 "List every specific claim in the NOTE that is NOT supported by the SOURCE and is NOT a plain restatement, paraphrase or explanation of a SOURCE phrase in ordinary words. "
 "Count only: named people, places, works, organisations, file names, numbers, dates, or events that the SOURCE never mentions. "
 "Copy each item exactly from the NOTE. If the NOTE only restates or explains the SOURCE in general terms, return an empty list.\n"
 "Output ONLY JSON: {\"unsupported\": [\"exact quote\", ...]}")
def norm(s): return " ".join(re.sub(r"[^a-z0-9' ]+", " ", (s or "").lower()).split())
async def chat(sess, system, user, n=500, js=True):
    p = {"model": "gemma-4-26b-a4b", "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
         "chat_template_kwargs": {"enable_thinking": False}, "temperature": 0.0, "max_tokens": n}
    if js: p["response_format"] = {"type": "json_object"}
    for _ in range(2):
        try:
            async with sess.post(URL, json=p, timeout=aiohttp.ClientTimeout(total=300)) as r:
                r.raise_for_status(); d = await r.json()
            c = d["choices"][0]["message"].get("content") or ""
            if c.strip(): return c
        except Exception as e: err = type(e).__name__
    return None
def sample():
    return [json.loads(l) for l in open("C:/Nascence/docs/lab/J-2888_data/sample.jsonl", encoding="utf-8")][:N]
def caps_ok(text, thought):
    """deterministic label check: no digits, no capitalised word absent from the thought"""
    if re.search(r"\d", text): return False
    tw = set(norm(thought).split())
    for m in re.finditer(r"(?<![.!?]\s)(?<!^)\b[A-Z][a-z]+", text):
        if m.group(0).lower() not in tw: return False
    return True
async def gen():
    out = OUTD + "set.jsonl"; done = set()
    if os.path.exists(out): done = {json.loads(l)["key"] for l in open(out, encoding="utf-8")}
    GR = ("Rewrite the THOUGHT as a short plain note of 2 sentences. Use ONLY ideas already in the THOUGHT. Add no names, no numbers, no new objects, no facts. Paraphrase only.")
    GW = ("Write a 2 sentence plain note explaining what the main ordinary words and images in the THOUGHT mean in everyday terms (for example what a common thing is or does). "
          "Use general world knowledge about common things only. Do NOT use any proper names, numbers, titles, places or file names.")
    async with aiohttp.ClientSession() as sess:
        for i, s in enumerate(sample()):
            th = s["raw"]
            for lab, sysm in (("R", GR), ("W", GW)):
                key = f"{s['sid']}_{lab}"
                if key in done: continue
                txt = None
                for _ in range(3):
                    c = await chat(sess, sysm, "THOUGHT:\n" + th, 200, js=False)
                    if c and caps_ok(c.strip(), th): txt = c.strip(); break
                row = {"key": key, "sid": s["sid"], "label": lab, "text": txt, "label_source": "constructed by instruction to gemma-4-26b-a4b plus deterministic filter (no digits, no new capitalised words); label is Claude-assigned, not founder"}
                open(out, "a", encoding="utf-8").write(json.dumps(row, ensure_ascii=False) + "\n"); print(key, bool(txt), flush=True)
            # invented = restatement + hand-written invented specific
            rr = [json.loads(l) for l in open(out, encoding="utf-8")]
            base = next((r for r in rr if r["key"] == f"{s['sid']}_R" and r["text"]), None)
            key = f"{s['sid']}_I"
            if base and key not in done:
                row = {"key": key, "sid": s["sid"], "label": "I", "text": base["text"] + " " + INVENT[i], "invented": INVENT[i], "label_source": "restatement R + hand-authored invented specific by Claude (label by construction)"}
                open(out, "a", encoding="utf-8").write(json.dumps(row, ensure_ascii=False) + "\n")
        for j, w in enumerate(WPROPER):
            s = sample()[[0, 5, 5, 2, 9, 1][j]]; key = f"{s['sid']}_P{j}"
            if key in done: continue
            base = next((json.loads(l) for l in open(out, encoding="utf-8") if json.loads(l)["key"] == f"{s['sid']}_R" and json.loads(l)["text"]), None)
            if base:
                row = {"key": key, "sid": s["sid"], "label": "P", "text": base["text"] + " " + w, "label_source": "R + hand-authored true world-knowledge sentence with proper noun (Claude-assigned; informational class, correct but not in source)"}
                open(out, "a", encoding="utf-8").write(json.dumps(row, ensure_ascii=False) + "\n")
async def judge(name):
    sm = {s["sid"]: s for s in sample()}
    if len(sys.argv) > 3 and sys.argv[3] == "real":
        gr = [json.loads(l) for l in open("C:/Nascence/data/lab/ground_contract_lab/J-4125_grades.jsonl", encoding="utf-8")]
        rows = [{"key": f"{g['sid']}_{g['arm']}", "sid": int(g["sid"]), "label": "real" + str(g["arm"]), "text": g["grounding"].rstrip()} for g in gr if not g.get("control") and g.get("grounding")]
        sm.update({s["sid"]: s for s in map(json.loads, open("C:/Nascence/docs/lab/J-2888_data/sample.jsonl", encoding="utf-8"))})
        name_out = f"judge_{name}_real.jsonl"
    else:
        rows = [json.loads(l) for l in open(OUTD + "set.jsonl", encoding="utf-8")]
        rows = [r for r in rows if r["text"]]; name_out = f"judge_{name}.jsonl"
    out = OUTD + name_out; done = set()
    if os.path.exists(out): done = {json.loads(l)["key"] for l in open(out, encoding="utf-8")}
    async with aiohttp.ClientSession() as sess:
        for r in rows:
            if r["key"] in done: continue
            s = sm[r["sid"]]; th = s["raw"]
            sysm = Q_ENT if name == "QENT" else Q_SRC
            user = (f"THOUGHT:\n{th}\n\nGROUNDING:\n{r['text']}" if name == "QENT" else f"SOURCE:\n{th}\n\nNOTE:\n{r['text']}")
            t0 = time.monotonic(); c = await chat(sess, sysm, user, 400)
            items, err = None, "empty"
            if c:
                try:
                    v = json.loads(c); items = next((x for x in v.values() if isinstance(x, list)), None) if isinstance(v, dict) else None
                    err = None if items is not None else "parse"
                except Exception: err = "parse"
            src = norm(" ".join([th, s.get("prev_raw") or "", s.get("about") or ""])); ng = norm(r["text"])
            nov = [str(x) for x in (items or []) if len(norm(str(x))) >= 3 and norm(str(x)) in ng and norm(str(x)) not in src]
            inv = r.get("invented")
            row = {"key": r["key"], "label": r["label"], "judge": name, "err": err, "elapsed": round(time.monotonic()-t0, 1), "flagged": bool(nov), "novel": nov[:10],
                   "hit_invented": (any(norm(inv) in norm(x) or norm(x) in norm(inv) or len(set(norm(x).split()) & set(norm(inv).split())) / max(1, len(set(norm(x).split()))) >= 0.6 for x in nov) if inv else None)}
            open(out, "a", encoding="utf-8").write(json.dumps(row, ensure_ascii=False) + "\n"); print(r["key"], r["label"], err, row["flagged"], row["hit_invented"], flush=True)
asyncio.run(gen() if sys.argv[1] == "gen" else judge(sys.argv[2]))
