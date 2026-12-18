"""Assemble the data sections of docs/reviews/benchmark_report_2026-11-23.md from the week's benchmark artefacts. Read-only on inputs.
Writes docs/reviews/_benchmark_report_generated.md (sections A, E, F, G, H, I)."""
import glob, json, statistics as st, time
from collections import Counter, defaultdict
from pathlib import Path

R = Path(r"C:\Nascence"); B = R / "docs" / "lab" / "moe_bench"


def rd(p): return Path(p).read_text(encoding="utf-8", errors="replace")


def q(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(p * len(v)))] if v else None


def jl(p):
    j = None
    try: j = json.loads(rd(p))
    except Exception: pass
    return j


out = []
add = lambda *a: out.extend(a)
fm = lambda v: f"{v:.1f}" if v else "-"

# ---- A. live lane stats, last 7 days
rows = [json.loads(l) for l in open(R / "data" / "llm_latency.jsonl", encoding="utf-8", errors="replace") if l.strip().startswith("{")]
end = max(r["ts"] for r in rows); start = end - 7 * 86400; W = [r for r in rows if r["ts"] >= start]
nz = lambda t: time.strftime("%m-%d %H:%M", time.gmtime(t + 13 * 3600))
add(f"## A. Live lane statistics, last 7 days (`data/llm_latency.jsonl`, {nz(start)} to {nz(end)} NZ; {len(W):,} calls)", "",
    "Summed seconds overlap when calls run concurrently (they overstate wall time); read the ranking. `fail` = `ok` flag 0 (timeout or transport). "
    "tok/s = eval tokens / call seconds for ok calls with at least 20 output tokens (includes prefill and queueing, so it understates raw decode).", "",
    "| port | model | calls | fail % | median s | p90 s | p99 s | sum hours | median prompt tok | tok/s (median) |", "|---|---|---|---|---|---|---|---|---|---|")
g = defaultdict(list)
for r in W: g[(r.get("node"), r.get("model"))].append(r)
for (node, model), v in sorted(g.items(), key=lambda kv: -sum(x["s"] for x in kv[1])):
    s = [x["s"] for x in v]; ok = [x for x in v if x.get("ok")]; pe = [x["pe"] for x in v if x.get("pe")]
    tps = [x["ec"] / x["s"] for x in ok if x.get("ec") and x["ec"] >= 20 and x["s"] > 0]
    add(f"| {node} | {model} | {len(v):,} | {100 * (1 - len(ok) / len(v)):.1f} | {st.median(s):.1f} | {q(s, .9):.1f} | {q(s, .99):.1f} | {sum(s) / 3600:.1f} | "
        f"{int(st.median(pe)) if pe else '-'} | {st.median(tps):.1f} |" if tps else
        f"| {node} | {model} | {len(v):,} | {100 * (1 - len(ok) / len(v)):.1f} | {st.median(s):.1f} | {q(s, .9):.1f} | {q(s, .99):.1f} | {sum(s) / 3600:.1f} | {int(st.median(pe)) if pe else '-'} | - |")
add("", "### Top callers per port (by summed seconds)", "", "| port | caller | calls | fail % | median s | sum hours |", "|---|---|---|---|---|---|")
gf = defaultdict(list)
for r in W: gf[(r.get("node"), r.get("fn") or r.get("by"))].append(r)
byn = defaultdict(list)
for (node, fn), v in gf.items(): byn[node].append((sum(x["s"] for x in v), fn, v))
for node, lst in sorted(byn.items()):
    for tot, fn, v in sorted(lst, key=lambda x: -x[0])[:6]:
        add(f"| {node} | {fn} | {len(v):,} | {100 * (1 - sum(1 for x in v if x.get('ok')) / len(v)):.1f} | {st.median([x['s'] for x in v]):.1f} | {tot / 3600:.1f} |")
add("", "### Daily health: Ramses Mixtral hub (:11438) vs the hot lane (:11433)", "", "| day (NZ) | :11438 calls | fail % | median s | :11433 calls | fail % | median s |", "|---|---|---|---|---|---|---|")
d = defaultdict(lambda: defaultdict(list))
for r in W:
    if r.get("node") in ("11438", "11433"): d[time.strftime("%m-%d", time.gmtime(r["ts"] + 13 * 3600))][r["node"]].append(r)
for day in sorted(d):
    cells = []
    for n in ("11438", "11433"):
        v = d[day][n]
        cells += [f"{len(v):,}", f"{100 * (1 - sum(1 for x in v if x.get('ok')) / len(v)):.0f}" if v else "-", f"{st.median([x['s'] for x in v]):.1f}" if v else "-"]
    add(f"| {day} | " + " | ".join(cells) + " |")
go = [json.loads(l) for l in open(R / "data" / "ground_outcome.jsonl", encoding="utf-8") if l.strip()]
okl = [x["latency_s"] for x in go if x["outcome"] == "ok"]
add("", f"### Grounding outcomes (Mixtral lane, `data/ground_outcome.jsonl`, all {len(go):,} rows)", "",
    f"Outcome counts: {dict(Counter(x['outcome'] for x in go))}. Median latency of ok rows {st.median(okl):.1f} s, p90 {q(okl, .9):.1f} s.", "")

# ---- E. speed shapes
add("## E. Speed at Du's real prompt shapes (warm medians, 128 output tokens, GTX 1080 Ti)", "",
    "| model | runtime | prefill tok/s @560 | @1900 | @4000 | decode tok/s @1900 | TTFT s @1900 | wall s @560 | @1900 | @4000 |", "|---|---|---|---|---|---|---|---|---|---|")
for f in sorted(glob.glob(str(B / "shape" / "*.json"))):
    s = jl(f)
    if not s: continue
    sh = s["shapes"]; w = lambda t, k: ((sh.get(t) or {}).get("warm_median") or {}).get(k, "-")
    add(f"| {s['model']} | {s['backend']} | {w('560','prefill_tps')} | {w('1900','prefill_tps')} | {w('4000','prefill_tps')} | {w('1900','decode_tps')} | {w('1900','ttft_s')} | {w('560','wall_s')} | {w('1900','wall_s')} | {w('4000','wall_s')} |")

# ---- F. offload sweeps
add("", "## F. Expert-offload placement sweeps (llama-bench, 24 threads, fa on; ncmoe = layers whose experts stay on CPU)", "", "| model | ncmoe | decode tok/s | best prefill tok/s | VRAM peak MiB |", "|---|---|---|---|---|")
for f in sorted(glob.glob(str(B / "S_*_ncmoe*.json"))):
    j = jl(f)
    if not j: continue
    nm = Path(f).stem; vr = [int(x) for x in rd(f.replace(".json", ".vram")).split() if x.strip().isdigit()]
    tg = next((x["avg_ts"] for x in j if not x.get("n_prompt")), 0); pp = max((x["avg_ts"] for x in j if x.get("n_prompt")), default=0)
    add(f"| {nm.split('_ncmoe')[0][2:]} | {nm.split('_ncmoe')[1]} | {tg:.1f} | {pp:.0f} | {max(vr) if vr else '-'} |")
ov = jl(B / "overnight" / "ncmoe.json") or {}
for name, v in ov.items():
    for r in v["rows"]: add(f"| {name} (overnight) | {r['ncmoe']} | {(r['decode_tps'] or 0):.1f} | {(r['prefill_tps'] or 0):.0f} | {r['vram_peak_mib']} |")

# ---- G. KV
add("", "## G. KV-cache quantisation and context depth (llama-bench, MoE GGUFs at the chosen offload, GPU)", "", "| model | KV type | prefill @depth 0 | prefill @depth 4096 | decode @depth 0 | decode @depth 4096 |", "|---|---|---|---|---|---|")
for f in sorted(glob.glob(str(B / "kv" / "kv_*.json"))):
    j = jl(f)
    if not j: continue
    pick = lambda depth, gen: next((x["avg_ts"] for x in j if x.get("n_depth", 0) == depth and ((x.get("n_gen", 0) > 0) if gen else (x.get("n_prompt", 0) > 0))), None)
    nm = Path(f).stem[3:]; kvt = nm.rsplit("_", 1)[1] if nm[-4:] in ("q8_0", "q4_0") or nm.endswith("f16") else "?"
    if nm.endswith(("q8_0", "q4_0")): kvt = nm[-4:]; m = nm[:-5]
    elif nm.endswith("f16"): kvt = "f16"; m = nm[:-4]
    else: m = nm
    add(f"| {m} | {kvt} | {fm(pick(0, False))} | {fm(pick(4096, False))} | {fm(pick(0, True))} | {fm(pick(4096, True))} |")

# ---- H. CPU only
add("", "## H. CPU-only prefill and decode (llama-bench, 24 threads, Threadripper 3970X at 3200 MT/s; 1100-token prefill, 64-token decode)", "", "| run | prefill tok/s | decode tok/s |", "|---|---|---|")
for f in sorted(glob.glob(str(B / "cpu_bench" / "cpu_*.json"))) + sorted(glob.glob(str(B / "cpuonly_L_*.json"))) + [str(B / "L_ministral8b_cpu.json")]:
    j = jl(f)
    if not j: continue
    pp = max((x["avg_ts"] for x in j if x.get("n_prompt")), default=0); tg = max((x["avg_ts"] for x in j if not x.get("n_prompt")), default=0)
    add(f"| {Path(f).stem} | {pp:.0f} | {tg:.1f} |")

# ---- I. T1
add("", "## I. T1 thread sweep on the existing CPU hub models (llama-bench CPU, idle machine)", "", "| model | threads | prefill tok/s (1100) | decode tok/s |", "|---|---|---|---|")
for f in (B / "T1_falcon3_7b.json", B / "T1_gemma4_12b.json"):
    j = jl(f)
    if not j: continue
    by = defaultdict(dict)
    for x in j: by[x["n_threads"]]["pp" if x.get("n_prompt") == 1100 else ("tg" if x.get("n_gen") else "pp512")] = round(x["avg_ts"], 1)
    for t, v in sorted(by.items()): add(f"| {f.stem[3:]} | {t} | {v.get('pp', '-')} | {v.get('tg', '-')} |")
(R / "docs" / "reviews").mkdir(exist_ok=True)
(R / "docs" / "reviews" / "_benchmark_report_generated.md").write_text("\n".join(out), encoding="utf-8")
print(len(out), "lines")
