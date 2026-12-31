"""J-6067: offline replay of the study-note RECORD draft against a reworded one (F-6842: wrong referent, broken JSON).
Same passages as docs/lab/J-5359_replay.py (Pukeko sitting + 8 boundary-start passages, seed 5359), 3 draws each, per arm.
Arm v1 = the section 11a RECORD wording as J-5359 ran it. Arm v2 = who-is-who first, and no title in the output (the
caller already knows it; the two J-5359 breakages were the model escaping the closing quote of the title).
Raw strings are kept (call_node, no parse retry), so each draw is one output. Hot lane :11433 only. Passages whole.
Nothing live, no flag. Writes docs/lab/J-6067_data/runs.jsonl one row at a time; a restart skips rows already there.
    python docs/lab/J-6067_replay.py            run the draws
    python docs/lab/J-6067_replay.py score      counts per arm from the rows"""
import asyncio, json, os, random, re, sys, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path("C:/Nascence"); HERE = ROOT / "docs/lab/J-6067_data"; RUNS = HERE / "runs.jsonl"
URL = "http://127.0.0.1:11433"
DRAWS = 3

V1 = ("I have just read this passage from '{title}'. I write down what it says, so that I can check it against the passage later. "
      "Each fact names who or what it is about. If the passage speaks in the first person, the speaker is the author or the character, never me: "
      "I write \"the author tramped the shore\", not \"I tramped the shore\". If the passage starts in the middle of something and I cannot tell who is "
      "speaking or who a sentence is about, I write \"unclear who\" and I do not name anyone. I add nothing from elsewhere. "
      "Output ONLY JSON: {{\"title\", \"subject\", \"facts\": [{{\"fact\", \"about\", \"quote\"}}], \"unclear\": []}}.")

V2 = ("I have just read this passage from '{title}'. I write down what it says, so that I can check it against the passage later. "
      "The passage may start in the middle of something. So before any fact, I read its opening sentences and, for each word there that points "
      "at someone or something without naming it (he, she, him, her, it, they, them, I, we), I write down who or what it points at and the "
      "words of the passage that show me. Only the passage's own words count for this: the name of the book and what the book is mostly about "
      "do not tell me who \"him\" or \"it\" is. If the words around it never name them, I write \"unclear who\", and I add what kind of one it "
      "is (a man, a woman, a bird, a thing) only when the passage's own words about it show that. Then I write each fact, naming who or what "
      "it is about, and keeping to those same answers: a fact about someone unclear says \"unclear who\" and never a guessed name or kind. "
      "If the passage speaks in the first person, the speaker is whoever is speaking there (the author, a character, or someone the author "
      "is quoting), never me: I write \"the speaker tramped the shore\", not \"I tramped the shore\". I add nothing from elsewhere. "
      "Every \"unclear who\" also goes in the \"unclear\" list. "
      "Output ONLY JSON: {{\"opening\": [{{\"word\", \"refers_to\", \"shown_by\"}}], \"subject\", \"facts\": [{{\"fact\", \"about\", \"quote\"}}], \"unclear\": []}}.")


# v3 (added after v2's 14 cut-off outputs: its "opening" list grew one entry per pronoun over the whole passage and ran
# into the 2500-token cap). Same intent, but the who-is-who step is one line about the first two sentences only.
V3 = ("I have just read this passage from '{title}'. I write down what it says, so that I can check it against the passage later. "
      "The passage may start in the middle of something. So first I look again at its first two sentences, and only those, and in \"opening\" "
      "I write one short line saying who or what each he, she, him, her, it, they, I and we in them is, going only by the passage's own words. "
      "The name of the book and what the book is mostly about do not tell me who \"him\" or \"it\" is. Where the words around it never name them, "
      "I write \"unclear who\", adding what kind of one it is (a man, a woman, a bird, a thing) only when the passage's own words about it show that. "
      "Then I write each fact, naming who or what it is about. Where the passage only says he, him or it and I do not know who that is, I write "
      "\"unclear who\" in that place in the fact itself, and never a guessed name or kind, and I also put it in the \"unclear\" list. "
      "If the passage speaks in the first person, the speaker is whoever is speaking there (the author, a character, or someone the author "
      "is quoting), never me: I write \"the speaker tramped the shore\", not \"I tramped the shore\". I add nothing from elsewhere. "
      "Output ONLY JSON: {{\"opening\": \"\", \"subject\": \"\", \"facts\": [{{\"fact\", \"about\", \"quote\"}}], \"unclear\": []}}.")

# v3long = v3 with room for a full fact list (6000 tokens; at 2500 whole lists were cut off in v2 and v3, while all 27 v1
# outputs ended on their own). v4 = the same wording with the book's name left out of both messages, since the name
# ("... Birds of New Zealand") is what a chunk that starts mid-story has to guess from.
V4 = V3.replace("from '{title}'. ", ". ").replace("passage . ", "passage. ").replace("The name of the book and what the book is mostly about", "What the passage is mostly about").replace("about do not tell me", "about does not tell me")

ARMS = {"v1": V1, "v2": V2, "v3": V3, "v3long": V3, "v4": V4}
RUN_ARMS = ("v3long", "v4")          # v1, v2 are done; v3 (2500 tokens) was stopped after its cut-offs showed
CAP = {"v3long": 6000, "v4": 6000}
NO_TITLE = ("v4",)


def passages():
    c = json.load(open(ROOT / "docs/lab/J-5099_data/J-5099_candidates.json", encoding="utf-8"))
    pk = [x for x in c if x["fid"].startswith("3a5ad9c4")]
    out = [("pukeko", pk[0])]
    rest = [x for x in c if x["nfacts"] > 0 and not x["fid"].startswith("3a5ad9c4")]
    out += [(f"boundary{k}", x) for k, x in enumerate(random.Random(5359).sample(rest, 8))]
    books = {}
    for name, x in out:
        t = books.setdefault(x["book"], open(x["book"], encoding="utf-8", errors="replace").read())
        title = Path(x["book"]).stem.replace("_", " ")
        yield name, title, t[int(x["off"]):int(x["off"]) + 5000], x


def read_rows():
    return [json.loads(l) for l in open(RUNS, encoding="utf-8")] if RUNS.exists() else []


async def run():
    sys.path.insert(0, str(ROOT))
    from core import model_client, speech_timing_shadow, telemetry
    sys.path.insert(0, "C:/Users/USER/.claude/skills/job-queue")
    from lab_env import isolate
    HERE.mkdir(exist_ok=True)
    done = {(r["arm"], r["name"], r["rep"]) for r in read_rows()}
    pas = list(passages())
    stop = time.time() + float(os.environ.get("BUDGET_S", "1e9"))   # no new draw starts after this; a restart resumes
    with isolate(db="empty", also=[(telemetry, ["_LAT"]), (speech_timing_shadow, ["_LOG"])]), open(RUNS, "a", encoding="utf-8") as f:
        # draw by draw, both arms side by side, so a stopped run still holds a fair comparison
        for rep in range(DRAWS):
            for name, title, p, x in pas:
                for arm in RUN_ARMS:
                    sysm = ARMS[arm]
                    if (arm, name, rep) in done or time.time() > stop:
                        continue
                    t0 = time.time()
                    row = {"arm": arm, "name": name, "rep": rep, "fid": x["fid"], "off": x["off"], "title": title}
                    try:
                        row["raw"] = await model_client.call_node(
                            URL, sysm.format(title=title),
                            f"The passage(s):\n{p}" if arm in NO_TITLE else f"The passage(s), from '{title}':\n{p}",
                            max_tokens=CAP.get(arm, 2500), temperature=0.5, timeout=300, tier=3)
                    except Exception as e:
                        row["error"] = repr(e)
                    row["secs"] = round(time.time() - t0, 1)
                    if "error" not in row:
                        f.write(json.dumps(row, ensure_ascii=False) + "\n"); f.flush()
                    print(arm, name, rep, row["secs"], row.get("error", len(row.get("raw", ""))), flush=True)


def norm(s):
    return " ".join(str(s).split())


def parse(raw):
    """Strict: the text must be one JSON object holding a subject, a non-empty facts list of objects and an unclear list."""
    try:
        d = json.loads(raw.strip())
    except ValueError:
        return None, "not_json"
    if not (isinstance(d, dict) and isinstance(d.get("facts"), list) and d["facts"] and "subject" in d):
        return d, "wrong_shape"
    if not all(isinstance(x, dict) and x.get("fact") for x in d["facts"]):
        return d, "wrong_shape"
    return d, "ok"


def score():
    pas = {name: p for name, _, p, _ in passages()}
    for arm in ARMS:
        rows = [r for r in read_rows() if r["arm"] == arm]
        n = {"draws": len(rows), "ok": 0, "not_json": 0, "wrong_shape": 0, "facts": 0, "first_person_facts": 0,
             "quote_exact": 0, "quote_ws": 0, "quote_missing": 0, "draws_with_unclear_list": 0, "draws_saying_unclear_who": 0}
        for r in rows:
            d, state = parse(r["raw"])
            n[state] += 1
            if state != "ok":
                print(f"  BAD {arm} {r['name']} {r['rep']}: {state}: {r['raw'][:120]!r}")
                continue
            p = pas[r["name"]]
            n["draws_with_unclear_list"] += bool(d.get("unclear"))
            n["draws_saying_unclear_who"] += "unclear who" in r["raw"].lower()
            for x in d["facts"]:
                n["facts"] += 1
                n["first_person_facts"] += bool(re.search(r"\b(I|me|my|we|our)\b", re.sub(r"\"[^\"]*\"|“[^”]*”", "", str(x["fact"]))))
                q = str(x.get("quote") or "")
                if q and q in p:
                    n["quote_exact"] += 1
                elif q and norm(q) in norm(p):
                    n["quote_ws"] += 1
                else:
                    n["quote_missing"] += 1
        print(arm, json.dumps(n))


if __name__ == "__main__":
    if "score" in sys.argv[1:]:
        score()
    else:
        asyncio.run(run())
