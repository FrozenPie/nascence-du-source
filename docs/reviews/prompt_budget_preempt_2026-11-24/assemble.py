"""Merge the pieces into ALL_STATIONS.csv (one row per measurable station group) and print the headline lists."""
import sys, csv, collections, re
sys.path.insert(0, "C:/Nascence/docs/reviews/prompt_budget_preempt_2026-11-24")
from common import *
st = list(csv.DictReader(open(OUT + "/station_sizes.csv", encoding="utf-8")))
cut = list(csv.DictReader(open(OUT + "/cut_sites.csv", encoding="utf-8")))
bymod = collections.defaultdict(list)
for r in cut: bymod[r["file"][:-3].replace("/", ".")].append(r)
bg = {r["scenario"]: r for r in csv.DictReader(open(OUT + "/background_11441_projection.csv", encoding="utf-8"))}
cn = {r["node"]: r for r in csv.DictReader(open(OUT + "/conversation_nodes.csv", encoding="utf-8"))}
idle = list(csv.DictReader(open(OUT + "/idle_projection.csv", encoding="utf-8")))
MODELLED = {("core.memory_levels", "shadow_distill"): ["memory_levels.shadow_distill [semantic clusters]", "memory_levels.shadow_distill [self clusters]"],
            ("core.follow_line", "_gen_json"): ["follow_line._gen_json grounds [semantic 14d]", "follow_line._gen_json grounds [all episodic 14d]"],
            ("nodes.subconscious_node", "_self_relate_check"): ["subconscious._self_relate_check"],
            ("nodes.subconscious_node", "_t2_synthesise"): ["subconscious._t2_synthesise"],
            ("nodes.dream_node", "_gen_episode"): ["dream_node._gen_episode memories k=6 [semantic 14d]", "dream_node._gen_episode memories k=6 [all episodic 14d]"]}
rows = []
for s in st:
    mod, cls, fn = s["module"], s["class"], s["fn"]
    label = (cls or fn or mod) if mod == "core.node_base" else f"{mod}:{fn or '-'}"
    if mod == "core.node_base" and cls.replace("Node", "").lower() in ("perception", "emotion", "salience", "recall", "episodicbuffer", "reflection", "critic", "executive", "voice", "consolidation", "curiosity"):
        status = "see conversation_nodes.csv (larger n from data/training)"
    elif mod == "nodes.inner_monologue_node" and fn == "_think":
        status = "modelled: idle_projection.csv"
    elif (mod, fn) in MODELLED:
        status = "modelled: background_11441_projection.csv (semantic-source scenario is the high one)"
    elif not bymod.get(mod):
        status = "no cut removed in this module (inputs from other modules may still grow)"
    else:
        same = [c for c in bymod[mod] if fn and c["enclosing_function"].split(".")[-1] == fn]
        status = (f"cut sites in function ({len(same)}), not modelled" if same else f"no cut inside the function; {len(bymod[mod])} cut sites elsewhere in module (shared helpers), not modelled")
    rows.append([label, s["registry_ids"], s["n"], s["lanes(port x n)"], s["window_chars_now"], s["total_med"], s["total_p95"], s["total_max"], s["p95_pct_window"], s["max_pct_window"], status])
write_csv(OUT + "/ALL_STATIONS.csv", ["station", "registry_ids", "n_calls", "lanes", "window_chars_now", "total_med", "total_p95", "total_max", "p95_pct_window", "max_pct_window", "projection_status"], rows)
print("rows", len(rows))
cnt = collections.Counter(r[-1].split(":")[0].split(" (")[0][:40] for r in rows); print(cnt)
# registry coverage
reg = list(jl(ROOT + "/docs/prompt_registry.jsonl"))
live = [r for r in reg if r["status"] in ("LIVE", "SHADOW", "LIVE-PROVISIONAL")]
meas = set()
for r in rows:
    for i in r[1].split(";"):
        if re.match(r"P-\d+", i): meas.add(i)
for i in range(1, 14): meas.add("P-%04d" % i)   # conversation nodes via data/training
print("registry LIVE/SHADOW/LIVE-PROV:", len(live), "| matched to measured rows (llm_calls or training):", sum(1 for r in live if r["id"] in meas),
      "| of the rest, in judge_panel/left_lane/lane2 buckets (not separable):", sum(1 for r in live if r["id"] not in meas and r["lane"] and any(k in r["lane"] for k in ("judge", "mixtral", "Left", "Lane 2", "JUDGE"))))
