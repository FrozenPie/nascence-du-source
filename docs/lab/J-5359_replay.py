"""J-5359: offline replay of the two drafted study-note prompts (RECORD, REACTION; staged study_note_purpose section 11a)
against the Pukeko sitting (3 draws) and 8 boundary-start passages from the J-5099 pool (pronoun starts, seed 5359).
Baseline: the current first-person note prompt (_NOTE_SYS_FIRST_PERSON) on the same passages. Hot lane :11433 only.
Passages whole (the 5000-char sitting budget, _CHUNK_CHARS). Nothing live, no flag."""
import asyncio, json, random, sys, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path("C:/Nascence"); HERE = ROOT / "docs/lab/J-5359_data"
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from core.model_client import call_node_json
from core import study_note
sys.path.insert(0, "C:/Users/USER/.claude/skills/job-queue")
from lab_env import isolate
URLS = ["http://127.0.0.1:11433"]
RECORD_SYS = ("I have just read this passage from '{title}'. I write down what it says, so that I can check it against the passage later. "
              "Each fact names who or what it is about. If the passage speaks in the first person, the speaker is the author or the character, never me: "
              "I write \"the author tramped the shore\", not \"I tramped the shore\". If the passage starts in the middle of something and I cannot tell who is "
              "speaking or who a sentence is about, I write \"unclear who\" and I do not name anyone. I add nothing from elsewhere. "
              "Output ONLY JSON: {{\"title\", \"subject\", \"facts\": [{{\"fact\", \"about\", \"quote\"}}], \"unclear\": []}}.")
REACT_SYS = ("I have just read a passage and written down what it says (below). Now I write what I make of it: what it brings up, what it reminds me of, "
             "what I still wonder. This is my own musing, not a fact about the world, and I do not restate the facts. If I have nothing real to say I leave a part "
             "empty. Output ONLY JSON: {\"thoughts\", \"connects_to\", \"question\"}.")


def passages():
    c = json.load(open(ROOT / "docs/lab/J-5099_data/J-5099_candidates.json", encoding="utf-8"))
    pk = [x for x in c if x["fid"].startswith("3a5ad9c4")]
    out = []
    for x in pk[:1]:
        out.append(("pukeko", x))
    rest = [x for x in c if x["nfacts"] > 0 and not x["fid"].startswith("3a5ad9c4")]
    for k, x in enumerate(random.Random(5359).sample(rest, 8)):
        out.append((f"boundary{k}", x))
    return out


async def main():
    cache = {}
    jobs = []
    for name, x in passages():
        t = cache.setdefault(x["book"], open(x["book"], encoding="utf-8", errors="replace").read())
        p = t[int(x["off"]):int(x["off"]) + 5000]
        title = Path(x["book"]).stem.replace("_", " ")
        reps = 3 if name == "pukeko" else 1
        for r in range(reps):
            jobs.append((name, r, title, p, x))
    with isolate(db="empty"), open(HERE / "runs.jsonl", "w", encoding="utf-8") as f:
        for name, r, title, p, x in jobs:
            row = {"name": name, "rep": r, "fid": x["fid"], "off": x["off"], "title": title, "passage": p, "first_sentence": x.get("sent")}
            user = f"The passage(s), from '{title}':\n{p}"
            for key, sysm, u in (("baseline", study_note._NOTE_SYS_FIRST_PERSON, user), ("record", RECORD_SYS.format(title=title), user)):
                t0 = time.time()
                try: row[key] = await call_node_json(URLS, sysm, u, max_tokens=1500, temperature=0.5, tier=3)
                except Exception as e: row[key] = {"error": repr(e)}
                row[key + "_s"] = round(time.time() - t0, 1)
            rec = row["record"]
            u2 = user + "\n\nWhat I wrote down it says:\n" + json.dumps(rec, ensure_ascii=False)
            try: row["reaction"] = await call_node_json(URLS, REACT_SYS, u2, max_tokens=1000, temperature=0.5, tier=3)
            except Exception as e: row["reaction"] = {"error": repr(e)}
            f.write(json.dumps(row, ensure_ascii=False) + "\n"); f.flush()
            print(name, r, row["baseline_s"], row["record_s"], flush=True)

asyncio.run(main())
