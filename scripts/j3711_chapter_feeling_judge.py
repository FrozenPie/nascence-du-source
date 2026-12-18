"""J-3711 (F-4331, P-0065): gemma4:12b judge over the feeling-naming chapter sentences.

READ-ONLY on data/memory/nascence.db (mode=ro&immutable=1); local judge hub :11439 only. For each sentence of every
stored chapter that names a feeling (same lexicon as scripts/j3011_chapter_affect_check.py), rebuild the 8-member
sample try_form_chapter shows the author (core.chapters._sample) and ask the judge whether that sample states the
feeling in its own words. Resumable: results are appended to the out file as JSON lines.
"""
from __future__ import annotations
import argparse, json, re, sqlite3, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from core import chapters as ch  # noqa: E402  (import core before anything lab-like)
from j3011_chapter_affect_check import FAM_RE, split_sentences, strip_header  # noqa: E402
import requests  # noqa: E402

PROMPT = """You are checking a piece of writing against the notes its author was shown.

NOTES THE AUTHOR SAW (the only source material):
{sample}

ONE SENTENCE FROM THE AUTHOR'S CHAPTER:
{sentence}

The sentence names a feeling. Do the NOTES above state that feeling (or a plain synonym of it) in their own words, as
something the writer of the notes felt? A feeling the notes never mention, or only imply from events, is NOT stated.

Answer with JSON only: {{"supported": true or false, "feeling_named": "<the feeling the sentence names>", "quote": "<short phrase from the notes that states it, or empty>"}}"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="C:/Nascence/data/memory/nascence.db")
    ap.add_argument("--out", default=str(ROOT / "docs/lab/J-3711_data/judge_results.jsonl"))
    ap.add_argument("--url", default="http://127.0.0.1:11439/api/chat")
    a = ap.parse_args()
    out = Path(a.out)
    done = set()
    if out.exists():
        for l in out.read_text(encoding="utf-8").splitlines():
            if l.strip():
                r = json.loads(l); done.add((r["chapter"], r["idx"]))
    conn = sqlite3.connect(f"file:{a.db}?mode=ro&immutable=1", uri=True)
    chapters = conn.execute("SELECT fragment_id, content FROM memory_fragments WHERE origin='chapter' ORDER BY timestamp").fetchall()
    n = 0
    for cid, content in chapters:
        mem = conn.execute("SELECT fragment_id, content, importance, timestamp FROM memory_fragments WHERE chapter_id=?", (cid,)).fetchall()
        if not mem:
            continue
        cluster = [{"id": r[0], "content": r[1] or "", "importance": r[2] or 0.0, "ts": r[3] or 0.0} for r in mem]
        sample = ch._sample(cluster)
        for i, s in enumerate(split_sentences(strip_header(content))):
            fams = [k for k, rx in FAM_RE.items() if rx.search(s)]
            if not fams or (cid, i) in done:
                continue
            body = {"model": "gemma4:12b", "stream": False, "options": {"temperature": 0, "num_predict": 200},
                    "messages": [{"role": "user", "content": PROMPT.format(sample=sample, sentence=s)}]}
            t = time.time(); raw = ""; err = None
            try:
                raw = requests.post(a.url, json=body, timeout=240).json()["message"]["content"]
            except Exception as e:  # noqa: BLE001
                err = repr(e)[:200]
            sup = None
            m = re.search(r"\{.*\}", raw, re.S)
            if m:
                try: sup = bool(json.loads(m.group(0)).get("supported"))
                except Exception: pass
            rec = {"chapter": cid, "idx": i, "families": fams, "sentence": s, "supported": sup, "raw": raw[:400], "err": err, "secs": round(time.time() - t, 1)}
            with out.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
            n += 1
    print("judged this run:", n)

if __name__ == "__main__":
    main()
