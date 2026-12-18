"""(1) Per-station size of what is actually sent TODAY (pre-451dd687 code), from data/llm_calls.jsonl.

llm_calls rows: pc = len(user_prompt) BEFORE _cap_prompt, sc = len(system_prompt), node = base url,
by = module:line[(Class)], fn = qualified function (present on ~1/3 of rows).
total = pc + sc.  Window = CURRENT lane rule (hot 24576 tok, :11441 4096, else 8192; chars = tok*3).
Prints a summary; writes station_sizes.csv.
"""
import collections, re, json, sys
sys.path.insert(0, "C:/Nascence/docs/reviews/prompt_budget_preempt_2026-11-24")
from common import *

rows = [r for r in jl(ROOT + "/data/llm_calls.jsonl") if "pc" in r and "by" in r]
print("llm_calls rows", len(rows))

# registry index
reg = list(jl(ROOT + "/docs/prompt_registry.jsonl"))
idx = collections.defaultdict(set)
for r in reg:
    for k in r.get("keys", []):
        mod, _, qual = k.partition(":")
        qual = qual.split("#")[0]
        idx[(mod, qual.split(".")[-1])].add(r["id"])
        idx[("*class", qual)].add(r["id"])
        idx[("*raw", k.split("#")[0])].add(r["id"])


def parse(r):
    by = r["by"]
    fn = r.get("fn") or ""
    m = re.match(r"^([\w\.]+):(\d+)(?:\((\w+)\))?$", by)
    if m:
        mod, line, cls = m.group(1), m.group(2), m.group(3)
    else:
        mod, line, cls = by, "", None
    fnlast = fn.split(".")[-1] if fn else ""
    return mod, fnlast, cls, fn


groups = collections.defaultdict(list)
meta = {}
for r in rows:
    mod, fnlast, cls, fn = parse(r)
    key = (mod, cls or "", fnlast if not (cls and mod == "core.node_base") else "")
    # NodeBase.run / run_best_of: the station is the node class, not the shared dispatcher
    groups[key].append(r)

out = []
for key, rs in groups.items():
    mod, cls, fnlast = key
    tot = [r["pc"] + (r.get("sc") or 0) for r in rs]
    nodes = collections.Counter(r["node"] for r in rs)
    lane, _ = nodes.most_common(1)[0]
    win = window_chars(lane)
    # registry ids
    ids = set()
    if cls:
        ids |= idx.get(("*class", cls), set())
    if fnlast:
        ids |= idx.get((mod, fnlast), set())
    if not ids and mod in ("judge_panel", "left_lane", "lane2") or mod.startswith("judge_panel"):
        ids = {"(judge_panel/left_lane/lane2 callers: many stations)"}
    med, p95, mx = q(tot, .5), q(tot, .95), max(tot)
    sc = [r.get("sc") or 0 for r in rs]
    out.append([mod, cls, fnlast, ";".join(sorted(ids)), len(rs), "|".join(f"{n.split(':')[-1]}x{c}" for n, c in nodes.most_common(3)),
                win, med, p95, mx, round(100 * med / win, 1), round(100 * p95 / win, 1), round(100 * mx / win, 1),
                q(sc, .5), sum(1 for r in rs if r.get("cap"))])
out.sort(key=lambda x: -x[11])
hdr = ["module", "class", "fn", "registry_ids", "n", "lanes(port x n)", "window_chars_now", "total_med", "total_p95", "total_max",
       "med_pct_window", "p95_pct_window", "max_pct_window", "system_med", "n_capped_old"]
write_csv(OUT + "/station_sizes.csv", hdr, out)
print("groups", len(out), "with registry id", sum(1 for o in out if o[3]), "calls with id", sum(o[4] for o in out if o[3]), "of", len(rows))
print("capped under old code:", sum(1 for r in rows if r.get("cap")))
print("top 25 by p95 % of window (n>=3):")
for o in [o for o in out if o[4] >= 3][:25]:
    print(f"  {o[0][:30]:30s} {o[1][:14]:14s} {o[2][:24]:24s} n={o[4]:5d} lane={o[5][:14]:14s} win={o[6]:6d} med={o[7]:6d} p95={o[8]:6d} max={o[9]:6d} p95%={o[11]}")

# registry stations with zero measured calls
measured = set()
for o in out:
    for i in o[3].split(";"):
        measured.add(i)
unm = [r for r in reg if r["id"] not in measured and r["status"] in ("LIVE", "SHADOW", "LIVE-PROVISIONAL")]
print("registry LIVE/SHADOW/LIVE-PROV stations total:", sum(1 for r in reg if r["status"] in ("LIVE", "SHADOW", "LIVE-PROVISIONAL")), "unmatched to llm_calls:", len(unm))
write_csv(OUT + "/stations_not_measured.csv", ["id", "status", "family", "lane", "calls_7d", "name", "keys"],
          [[r["id"], r["status"], r["family"], r.get("lane"), r.get("calls_7d"), r["name"][:90], ";".join(r["keys"])[:120]] for r in unm])

# cross-check chars/token for hot lane via llm_latency pe (prompt_eval_count tokens)
lat = collections.defaultdict(list)
for r in jl(ROOT + "/data/llm_latency.jsonl"):
    if "pe" in r and r.get("fn"):
        lat[(r["by"].split(":")[0], r["fn"].split(".")[-1])].append(r["pe"])
print("chars-per-token cross-check (median total chars / median prompt_eval_count tokens), same module+fn:")
for o in out:
    k = (o[0], o[2])
    if o[4] >= 20 and k in lat and len(lat[k]) >= 20:
        print(f"  {o[0][:34]:34s} {o[2][:22]:22s} med_chars={o[7]:6d} med_pe_tok={q(lat[k], .5):6d} chars/tok={o[7] / max(1, q(lat[k], .5)):.2f} (n_pe={len(lat[k])})")
