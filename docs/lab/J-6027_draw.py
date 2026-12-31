"""J-6027: seeded draw of Rail C double_repeat picks (pools_v 4) and the blind 15-row sheet for Travis.
No model. Reads a COPY of data/grounding_injection_shadow.jsonl plus read-only source stores to recover the
pick text the log clipped at 160 chars. usage: python J-6027_draw.py <shadow_copy.jsonl> <live_repo_root>"""
import collections, hashlib, json, random, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from core.grounding_injection import excerpt_before, is_abstract_question  # pure functions
SEED, N, N_TRAVIS = 6027, 30, 15
SRC, LIVE = Path(sys.argv[1]), Path(sys.argv[2])
OUT = HERE / "J-6027_data"

def jsonl(p):
    out = []
    for l in open(p, encoding="utf-8", errors="replace"):
        try: out.append(json.loads(l))
        except Exception: pass
    return out

def strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from strings(v)
    elif isinstance(o, list):
        for v in o: yield from strings(v)

rows = [r for r in jsonl(SRC) if r.get("trigger") == "double_repeat" and r.get("pools_v") == 4]
picked = [r for r in rows if r.get("pick")]
uniq = {}
for r in picked:
    uniq.setdefault(r["pick"]["text"], r)          # first occurrence in log order
keys = list(uniq)
rng = random.Random(SEED)
draw = rng.sample(keys, N)
travis = rng.sample(draw, N_TRAVIS)

stores = {}
for name in ("frontier.json", "frontier_archive.json", "conversation_state.json"):
    p = LIVE / "data" / name
    if p.exists(): stores[name] = [s for s in strings(json.loads(p.read_text(encoding="utf-8")))]
for p in [*(LIVE / "data").rglob("letters.jsonl"), *(LIVE / "data").rglob("founder_conversation_log.jsonl")]:
    stores[p.name] = [s for r in jsonl(p) for s in strings(r)]
stores["life_events.jsonl"] = [" ".join(str(r.get("line") or "").split()) for r in jsonl(LIVE / "data" / "life_events.jsonl")]

def recover(c):
    """(text, how). The log keeps 160 chars of a pick; the pool item itself was at most 300."""
    t = c["text"]
    if len(t) < 160: return t, "whole in log"
    if c["pool"] == "reading":
        m = re.match(r"(.*) @(\d+)$", str(c.get("ref")))
        for b in sorted((LIVE / "data" / "books").glob("*.txt")):
            if m and b.stem.replace("_", " ").strip()[:60] == m.group(1):
                ex = excerpt_before(b.read_text(encoding="utf-8", errors="ignore"), int(m.group(2)))
                if ex.startswith(t): return ex, "rebuilt from book (whole excerpt)"
    for name, ss in stores.items():
        hits = sorted({v[:300] for s in ss for v in (s, " ".join(s.split())) if v.startswith(t)}, key=len)
        if hits: return hits[-1], f"recovered from {name}"
    return t, "CLIPPED at 160 in the log, not recovered"

out = []
for i, k in enumerate(draw, 1):
    r = uniq[k]; c = r["pick"]; full, how = recover(c)
    out.append({"n": i, "ts": r["ts"], "pool": c["pool"], "ref": c.get("ref"), "text": full, "text_source": how,
                "logged_text": k, "loop_topic_logged": r.get("loop_topic"), "cooldown_blocked": r.get("cooldown_blocked"),
                "sim_to_loop": c.get("sim_to_loop"), "feeds_loop": c.get("feeds_loop"), "for_travis": k in travis})
with open(OUT / "draw.jsonl", "w", encoding="utf-8", newline="\n") as f:
    for x in out: f.write(json.dumps(x, ensure_ascii=False) + "\n")

# Rail C's own pool cap is 300 characters: a longer source was only ever offered as its first 300.
def cell(s): return " ".join(str(s or "").split()).replace("|", "\\|")
sheet = ["# J-6027: Rail C picks, 15 for Travis to judge", "",
 "Question per row: is the offered pick OFF the loop and concrete? Write P (pass), B (borderline) or F (fail).",
 "Blind sheet: no model verdict, pool name or similarity is shown. The loop text is what the log kept (first 140 characters).",
 "Rail C offers at most 300 characters of a pick, so a longer passage ends mid-sentence here as it would there.",
 f"Drawn with random.Random({SEED}): {N} of {len(keys)} distinct picks, then {N_TRAVIS} of those {N}.", "",
 "| n | loop he was in (start) | offered pick | your call |", "|---|---|---|---|"]
sheet += [f"| {x['n']} | {cell(x['loop_topic_logged'])} | {cell(x['text'])} |  |" for x in out if x["for_travis"]]
(HERE.parents[0] / "reviews" / "J-6027_rail_c_sheet_for_travis.md").write_text("\n".join(sheet) + "\n", encoding="utf-8", newline="\n")

# counts that need no judge
st = {"rows": len(rows), "rows_with_pick": len(picked), "distinct_picks": len(keys),
      "first_ts": min(r["ts"] for r in picked), "last_ts": max(r["ts"] for r in picked),
      "source_sha256": hashlib.sha256(SRC.read_bytes()).hexdigest(), "seed": SEED,
      "cooled_share": [sum(1 for r in rows if r.get("cooldown_blocked")), len(rows)],
      "would_inject": sum(1 for r in rows if r.get("would_inject")),
      "pick_pool": dict(collections.Counter(r["pick"]["pool"] for r in picked)),
      "picks_feeds_loop": [sum(1 for r in picked if r["pick"].get("feeds_loop")), len(picked)],
      "draw_pool": dict(collections.Counter(x["pool"] for x in out)),
      "draw_text_source": dict(collections.Counter(x["text_source"] for x in out))}
by = collections.defaultdict(lambda: [0, 0])
for r in rows:
    for c in r.get("candidates") or []:
        by[c["pool"]][0] += bool(c.get("feeds_loop")); by[c["pool"]][1] += 1
st["candidates_feeds_loop_by_pool"] = dict(by)
# J-3337 rows 1, 10, 4 against today's concreteness check
prefixes = {"row1": "A warning can endanger a group by causing panic", "row10": "Does the scale weigh only grain",
            "row4": "I want to read a chapter of Rebecca"}
all_rows = jsonl(SRC)
for tag, pre in prefixes.items():
    t = next((c["text"] for r in all_rows for c in (r.get("candidates") or []) if str(c.get("text", "")).startswith(pre)), None)
    st[f"j3337_{tag}"] = {"found": t, "is_abstract_question": None if t is None else is_abstract_question(t)}
(OUT / "stats.json").write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(st, ensure_ascii=False, indent=1))
