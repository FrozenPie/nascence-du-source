"""(1)+(3b) The 12 conversation-pipeline nodes from data/training/<node>.jsonl (exact system+user text sent; 2026-11-01..11-24).
MEASURED: total chars (system+user) per call, number of lines ending in the ellipsis mark (= cut by the old code).
PROJECTED: each cut line grows from its cut length L (the cut body length ~ the old limit) to X ~ source distribution | X > L,
sources: bracketed memory-fragment lines -> FRAG_EPISODIC; 'Them:/Human:' -> HUMAN; 'You:/A:' -> ENTITY; '(passing stance' -> THOUGHT
(axiom_layers clip 200).  Lines of other kinds (letters 'Travis, ...', 'Scene:', 'Reflection:', theme bullets) are COUNTED but NOT
grown (no measured source) -- reported as unmodelled.  Windows from the lane each node actually used (llm_calls): hot except
ConsolidationNode/CuriosityNode (:11441, 4096 tok = 12,288 chars)."""
import sys, re, random, bisect, datetime, collections
sys.path.insert(0, "C:/Nascence/docs/reviews/prompt_budget_preempt_2026-11-24")
from common import *
import sources
random.seed(7)
S = sources.load()
T0 = datetime.datetime(2026, 11, 1).timestamp()
LANE = {"consolidation": 12288, "curiosity": 12288}
HOT = 73728
BR = re.compile(r"^\s*(?:[-*]\s*)?((?:\[[^\]]*\]\s*)+)")

def cond(src, L):
    i = bisect.bisect_right(src, L)
    return None if i >= len(src) else src[random.randrange(i, len(src))]

def classify_line(ln):
    s = ln.strip()
    if s.startswith("(passing stance"): return "THOUGHT", "stance"
    if re.match(r"^(Them|Human)[^:]{0,30}:", s): return "HUMAN", "exchange_human"
    if re.match(r"^(You|A)[^:]{0,30}:", s): return "ENTITY", "exchange_entity"
    if BR.match(ln): return "FRAG_EPISODIC", "fragment_line"
    if s.startswith("Travis,"): return None, "letter_line(unmodelled)"
    if s.startswith(("Scene:", "Reflection:")): return None, "scene/reflection(unmodelled)"
    return None, "other(unmodelled)"

rows_out = []
drivers = []
for node in ["perception", "emotion", "salience", "memory_router", "recall", "episodic_buffer", "reflection", "critic", "executive", "voice", "consolidation", "curiosity"]:
    rows = [d for d in jl(ROOT + f"/data/training/{node}.jsonl") if d.get("ts", 0) >= T0 and isinstance(d.get("user_prompt"), str)]
    if not rows: continue
    win = LANE.get(node, HOT)
    base, proj = [], []
    kinds = collections.Counter(); grow_by = collections.defaultdict(float); n_cut_prompts = 0
    for d in rows:
        up, sp = d["user_prompt"], d.get("system_prompt") or ""
        tot = len(up) + len(sp)
        base.append(tot)
        cuts = []
        for ln in up.split("\n"):
            if re.search(r"…[\"'”’)\]]{0,3}\s*$", ln):
                src, kind = classify_line(ln)
                body = len(ln.strip()) - (len(BR.match(ln).group(0)) if BR.match(ln) else 0) - 1
                if kind.startswith(("exchange",)): body = len(re.sub(r"^[^:]{0,30}:\s*", "", ln.strip())) - 1
                if kind == "stance": body = 200      # axiom_layers.py:223 clip_sentence(_stance, 200)
                cuts.append((src, kind, max(body, 1)))
        if cuts: n_cut_prompts += 1
        for _, k, _ in cuts: kinds[k] += 1
        for rep in range(5):
            g = 0
            for src, kind, L in cuts:
                if src is None: continue
                x = cond(S[src], L)
                if x is not None:
                    g += x - L
                    if rep == 0: grow_by[kind] += x - L
            proj.append(tot + g)
    n = len(rows)
    r = [node, n, win, q(base, .5), q(base, .95), q(base, .99), max(base), round(100 * q(base, .99) / win, 1),
         sum(1 for b in base if b > win), q(proj, .5), q(proj, .95), q(proj, .99), max(proj), round(100 * q(proj, .99) / win, 1),
         sum(1 for b in proj if b > win) / 5, round(100 * n_cut_prompts / n)]
    rows_out.append(r)
    print(f"{node:16s} n={n:4d} win={win:6d} | MEASURED med={r[3]:6d} p95={r[4]:6d} p99={r[5]:6d} max={r[6]:6d} p99%={r[7]:5.1f} n>win={r[8]:3d} | PROJECTED med={r[9]:6d} p95={r[10]:6d} p99={r[11]:6d} max={r[12]:6d} p99%={r[13]:5.1f} n>win={r[14]:.0f} | prompts with a cut line {r[15]}%")
    print("      cut-line kinds (count):", dict(kinds), "| mean projected growth per prompt by kind:", {k: round(v / n) for k, v in grow_by.items()})
write_csv(OUT + "/conversation_nodes.csv", ["node", "n_nov", "window_chars", "meas_med", "meas_p95", "meas_p99", "meas_max", "meas_p99_pct_window", "meas_n_over_window",
                                           "proj_med", "proj_p95", "proj_p99", "proj_max", "proj_p99_pct_window", "proj_n_over_window", "pct_prompts_with_cut_line"], rows_out)
