"""(3c) List-slot projection for background stations on the 4096-token lane :11441 (12,288 chars) that quote N memory fragments
which the old code cut to L chars each.  PROJECTED = assumption-labelled.
Slot count k per call is DERIVED from the measured prompt size: k = round((pc - header)/(E[min(X,L)] + label)) clamped to [1,kmax]
(kmax from the code constant named; header/label rough).  Each slot grows by (X-L)+, X drawn from the measured length distribution
of the fragments that station actually reads (origin sets taken from the code, see ST), from memory_fragments (read-only,
immutable open).  Bootstrap: every measured call of the station as a base x 200.
Scenarios for shadow_distill: the cluster kind is not recorded in llm_calls, so self / semantic / episodic are shown separately."""
import sys, random, sqlite3, time
sys.path.insert(0, "C:/Nascence/docs/reviews/prompt_budget_preempt_2026-11-24")
from common import *
random.seed(11)
db = sqlite3.connect("file:" + ROOT + "/data/memory/nascence.db?mode=ro&immutable=1", uri=True)
def lens(origins, days=None, level0=False):
    ph = ",".join("?" * len(origins)); sql = f"select length(content) from memory_fragments where origin in ({ph}) and content is not null"
    args = list(origins)
    if days: sql += " and timestamp > ?"; args.append(time.time() - days * 86400)
    if level0: sql += " and abstraction_level = 0"
    a = [r[0] for r in db.execute(sql, args)]
    return a
SRC = {
 "SELF(inner_thought,subconscious_synthesis,seed)": lens(("subconscious_synthesis", "inner_thought", "seed"), level0=True),
 "SEMANTIC(reading,study,research)": lens(("reading", "study", "research"), level0=True),
 "EPISODIC(lived)": lens(("lived",), level0=True),
 "WORLD_ORIGINS 14d (evidence_recall list)": lens(("reading", "study", "research", "understanding", "essay", "lived", "action", "activity", "journal", "journal_week", "letter", "peer", "nature", "sound", "listening", "affection"), days=14),
 "world material 14d (study,reading,research)": lens(("study", "reading", "research"), days=14),
 "ALL episodic 14d": [r[0] for r in db.execute("select length(content) from memory_fragments where layer='episodic' and timestamp>? and content is not null", (time.time() - 14 * 86400,))],
}
for k, a in SRC.items():
    a.sort(); print(f"  source {k:50s} n={len(a):6d} med={q(a,.5)} p90={q(a,.9)} max={a[-1]}")
rows = [r for r in jl(ROOT + "/data/llm_calls.jsonl") if "pc" in r]
ST = [("memory_levels.shadow_distill [self clusters]", "core.memory_levels", "shadow_distill", 300, 10, 60, 3, "SELF(inner_thought,subconscious_synthesis,seed)"),
      ("memory_levels.shadow_distill [semantic clusters]", "core.memory_levels", "shadow_distill", 300, 10, 60, 3, "SEMANTIC(reading,study,research)"),
      ("memory_levels.shadow_distill [episodic clusters]", "core.memory_levels", "shadow_distill", 300, 10, 60, 3, "EPISODIC(lived)"),
      ("follow_line._gen_json grounds [all episodic 14d]", "core.follow_line", "_gen_json", 200, 8, 300, 40, "ALL episodic 14d"),
      ("follow_line._gen_json grounds [semantic 14d]", "core.follow_line", "_gen_json", 200, 8, 300, 40, "world material 14d (study,reading,research)"),
      ("subconscious._self_relate_check", "nodes.subconscious_node", "_self_relate_check", 200, 8, 500, 4, "WORLD_ORIGINS 14d (evidence_recall list)"),
      ("subconscious._t2_synthesise", "nodes.subconscious_node", "_t2_synthesise", 160, 6, 700, 14, "world material 14d (study,reading,research)"),
      ("dream_node._gen_episode memories k=6 [all episodic 14d]", "nodes.dream_node", "_gen_episode", 140, -6, 0, 0, "ALL episodic 14d"),
      ("dream_node._gen_episode memories k=6 [semantic 14d]", "nodes.dream_node", "_gen_episode", 140, -6, 0, 0, "world material 14d (study,reading,research)")]
out = []
for label, mod, fn, L, kmax, hdr, lab, src in ST:
    F = SRC[src]
    rs = [r for r in rows if r["by"].startswith(mod + ":") and (r.get("fn") or "").split(".")[-1] == fn]
    base = [r["pc"] + r["sc"] for r in rs]
    win = window_chars(rs[0]["node"])
    emin = sum(min(x, L) for x in F) / len(F); eov = sum(max(0, x - L) for x in F) / len(F)
    ks = [-kmax] * len(rs) if kmax < 0 else [max(1, min(kmax, round((r["pc"] - hdr) / (emin + lab)))) for r in rs]   # kmax<0 = fixed k from code (dream_node k=6)
    proj = [r["pc"] + r["sc"] + sum(max(0, random.choice(F) - L) for _ in range(k)) for r, k in zip(rs, ks) for _ in range(200)]
    be = int(0.6 * win - q(base, .99))
    o = [label, len(rs), win, q(base, .5), q(base, .99), max(base), round(100 * q(base, .99) / win, 1), round(sum(ks) / len(ks), 1), round(eov),
         q(proj, .5), q(proj, .99), max(proj), round(100 * q(proj, .99) / win, 1), be]
    out.append(o)
    print(f"{label:50s} n={o[1]:4d} win={win} | MEASURED med={o[3]} p99={o[4]} max={o[5]} ({o[6]}%) k_est={o[7]} (kmax {kmax}) E[(X-L)+]/slot={o[8]} | PROJECTED med={o[9]} p99={o[10]} max={o[11]} ({o[12]}% of window) | break-even extra for 60%: {o[13]}")
write_csv(OUT + "/background_11441_projection.csv", ["scenario", "n", "window_chars", "meas_med", "meas_p99", "meas_max", "meas_p99_pct", "k_est_mean", "E_over_L_per_slot",
          "proj_med", "proj_p99", "proj_max", "proj_p99_pct", "breakeven_extra_chars_for_60pct"], out)
