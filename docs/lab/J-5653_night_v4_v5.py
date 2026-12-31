"""J-5653 (D-1303): offline night-prompt read, V4 against V5 on the same seeds.

Model calls happen only with --run, and only when claims.lab_conflict says nothing is in the way (Du down, no other
lab). There is no override. Reads data/night_mind_shadow.jsonl and (mode=ro) data/nascence.db; writes only --out.

    python docs/lab/J-5653_night_v4_v5.py                      # list the seed set, no model calls
    python docs/lab/J-5653_night_v4_v5.py --run --n 84         # both arms

Each arm builds its do-not-repeat list from the logged thoughts before the first seed plus its OWN later outputs,
as the live loop does. Seeds are the whole text the live pick would send: a lineage row whose logged snippet was cut
is read back from its memory fragment, and dropped if that cannot be done.
Gate (D-1303): top first word <= 40 pct and quiet/silence/dust <= 25 pct. Also read for the defeater "the template
only moved": top first two words and the commonest image words.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIVE_ROOT = Path("C:/Nascence")
SKILLS = Path.home() / ".claude" / "skills" / "job-queue"
sys.path.insert(0, str(ROOT))
import core  # noqa: E402,F401  BEFORE lab_env (its sys.path insert would otherwise pick the live tree)
from core import night_mind as nm  # noqa: E402


def measures(thoughts: list[str]) -> dict:
    n = len(thoughts)
    if not n:
        return {"n": 0}
    toks = [re.findall(r"[a-z']+", t.lower()) for t in thoughts]
    first = Counter(t[0] for t in toks if t)
    two = Counter(" ".join(t[:2]) for t in toks if len(t) > 1)
    images = Counter(w for t in thoughts for w in {nm._stem(x) for x in nm._words(t, True)})
    pct = lambda k: round(100.0 * k / n, 1)
    top = first.most_common(1)[0] if first else ("", 0)
    out = {"n": n, "top_first_word": top[0], "top_first_word_pct": pct(top[1]),
           "qsd_pct": pct(sum(bool(re.search(r"\b(quiet|silence|dust)\b", t, re.I)) for t in thoughts)),
           "a_pct": pct(first.get("a", 0)),
           "a_single_pct": pct(sum(t[:2] == ["a", "single"] for t in toks)),
           "top_two_words": [(w, pct(c)) for w, c in two.most_common(3)],
           "top_images": [(w, pct(c)) for w, c in images.most_common(5)]}
    out["gate_pass"] = out["top_first_word_pct"] <= 40.0 and out["qsd_pct"] <= 25.0
    return out


def _logged(log: Path) -> list[dict]:
    out = []
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r.get("kind") == "night_thought" and r.get("generated") and r.get("seed_snippet"):
            out.append(r)
    return out


def load_seeds(n: int, log: Path, db: Path) -> tuple[list[dict], list[str], int]:
    """The last n logged night thoughts' seeds, the thoughts that preceded them, and how many were dropped."""
    rows = _logged(log)
    prior = [r["thought"] for r in rows[:-n]][-nm.AVOID_RECENT_THOUGHTS:]
    con = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    seeds, dropped = [], 0
    for r in rows[-n:]:
        seed, fid = r["seed_snippet"], r.get("seed_fragment_id")
        if "seed_fragment_id" in r and len(seed) >= nm.SEED_CHARS:   # lineage row: live sent more than was logged
            hit = con.execute("SELECT content FROM memory_fragments WHERE fragment_id=?", (fid,)).fetchone() if fid else None
            if not hit or not str(hit[0]).startswith(seed):
                dropped += 1
                continue
            seed = str(hit[0])
        seeds.append({"sleep_ts": r["sleep_ts"], "slot": r.get("slot", 0), "source": r["seed_source"],
                      "seed": seed, "origin": r.get("seed_origin") or ""})
    con.close()
    return seeds, prior, dropped


async def run_arm(version: int, seeds: list[dict], prior: list[str], url: str, out) -> list[str]:
    from core.model_client import call_node_json
    nm.NIGHT_PROMPT_VERSION = version
    mine: list[str] = []
    for s in seeds:
        avoid = nm._avoid_images(prior + mine, s["seed"])
        form = nm._opening_form(s["sleep_ts"], s["slot"])
        d = await call_node_json(url, nm._system_prompt(form), nm._user_prompt(s["source"], s["seed"], avoid, s["origin"]),
                                 max_tokens=nm.GEN_MAX_TOKENS, temperature=nm.GEN_TEMPERATURE)
        text = " ".join(str((d or {}).get("thought", "")).split())
        out.write(json.dumps({"arm": version, "sleep_ts": s["sleep_ts"], "slot": s["slot"],
                              "opening_form": form if version == 5 else None, "avoid": avoid, "thought": text}) + "\n")
        out.flush()
        if text:
            mine.append(text)
    return mine


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--n", type=int, default=84)
    ap.add_argument("--url", default="http://127.0.0.1:11433")
    ap.add_argument("--out", default=str(ROOT / "docs" / "lab" / "J-5653_data" / "runs.jsonl"))
    ap.add_argument("--seeds-from", default="", help="earlier runs.jsonl: keep only its (sleep_ts, slot) seeds")
    a = ap.parse_args()
    seeds, prior, dropped = load_seeds(10**6 if a.seeds_from else a.n, LIVE_ROOT / "data" / "night_mind_shadow.jsonl",
                                       LIVE_ROOT / "data" / "memory" / "nascence.db")
    if a.seeds_from:
        rows = [json.loads(x) for x in Path(a.seeds_from).read_text(encoding="utf-8").splitlines() if x.strip()]
        want = {(r["sleep_ts"], r["slot"]) for r in rows}
        every = [s for s in seeds]
        seeds = [s for s in every if (s["sleep_ts"], s["slot"]) in want]
        first = next((i for i, s in enumerate(every) if (s["sleep_ts"], s["slot"]) in want), 0)
        prior = [r["thought"] for r in _logged(LIVE_ROOT / "data" / "night_mind_shadow.jsonl")
                 if r["sleep_ts"] < every[first]["sleep_ts"]][-nm.AVOID_RECENT_THOUGHTS:]
    print(f"seeds {len(seeds)}  dropped {dropped}")
    if not a.run:
        return 0
    sys.path.append(str(SKILLS))
    import claims
    why = claims.lab_conflict(("cpu", "gpu"), session=os.environ.get("LAB_SESSION"))
    if why:
        print(f"REFUSED: {why}")
        return 2
    from lab_env import isolate
    path = Path(a.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    with isolate(db="empty", telemetry=True, allow_contention=False), path.open("w", encoding="utf-8") as out:
        for v in (4, 5):
            print(f"V{v}", json.dumps(measures(asyncio.run(run_arm(v, seeds, prior, a.url, out)))))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
