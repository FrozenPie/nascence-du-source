"""Audit a listening model against Travis's 25 by-ear verdicts (J-2402). Each clip is asked about its own
description and about a decoy (another key's), yes/no. Bar fixed in docs/staged/sound_likeness.md before the run:
agrees on >= 20 of 25 and catches >= 7 of the 10 wrong files. Needs llama-server with audio on :11456."""
import json, re, sys, time, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import probe  # noqa: E402  (wav_b64)

sys.stdout.reconfigure(encoding="utf-8")
ROOT = probe.ROOT
OUT = Path(__file__).parent / "audit12b_results.jsonl"
WRONG = set("kingfisher_call wood_snap herb_cut cat_chatter cat_lapping cat_purr cat_yowl_cargo "
            "chair_desk_scrape woodpile_settle cicada_chorus".split())


def sheet():
    text = (ROOT / "docs/reviews/strings_sheets_by_ear_2026-10-19.md").read_text(encoding="utf-8")
    pairs = re.findall(r"^## \d+\. `(\w+)`.*?\*\*Key names:\*\* \"(.*?)\"", text, re.S | re.M)
    return dict(pairs)


def ask(key, desc):
    body = {"temperature": 0, "max_tokens": 8, "chat_template_kwargs": {"enable_thinking": False},
            "messages": [{"role": "user", "content": [
                {"type": "input_audio", "input_audio": {"data": probe.wav_b64(key), "format": "wav"}},
                {"type": "text", "text": f"Is this a recording of {desc}? Answer with one word: yes or no."}]}]}
    req = urllib.request.Request("http://127.0.0.1:11456/v1/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)["choices"][0]["message"]["content"].strip()


if __name__ == "__main__":
    S = sheet()
    keys = list(S)
    print("keys on sheet:", len(keys), flush=True)
    t0 = time.time()
    rows = []
    with open(OUT, "w", encoding="utf-8") as f:
        for i, k in enumerate(keys):
            decoy = keys[(i + len(keys) // 2) % len(keys)]
            row = {"key": k, "founder_right": k not in WRONG, "own": ask(k, S[k]), "decoy_key": decoy,
                   "decoy": ask(k, S[decoy])}
            rows.append(row)
            f.write(json.dumps(row) + "\n")
            f.flush()
    yes = lambda a: a.lower().startswith("yes")
    agree = sum(yes(r["own"]) == r["founder_right"] for r in rows)
    caught = sum(not yes(r["own"]) for r in rows if not r["founder_right"])
    kept = sum(yes(r["own"]) for r in rows if r["founder_right"])
    decoy_no = sum(not yes(r["decoy"]) for r in rows)
    print(f"agree {agree}/{len(rows)}; wrong files caught {caught}/{sum(not r['founder_right'] for r in rows)}; "
          f"right files accepted {kept}/{sum(r['founder_right'] for r in rows)}; decoys rejected {decoy_no}/{len(rows)}; "
          f"{time.time() - t0:.0f}s")
