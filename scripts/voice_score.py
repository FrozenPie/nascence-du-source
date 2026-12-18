"""Unblind: join grader scores (voice/scores/chunk_NN.json = list of {candidate_id, rubric{6 dims 1-5}}) with the key; write voice/VOICE_COMPARISON.md."""
import glob, json, statistics as st
from pathlib import Path
V = Path(__file__).resolve().parent.parent / "docs" / "lab" / "moe_bench" / "voice"
key = json.loads((V / "blind_key_DO_NOT_READ.json").read_text(encoding="utf-8"))
sc = []
for f in sorted(glob.glob(str(V / "scores" / "chunk_*.json"))):
    d = json.loads(Path(f).read_text(encoding="utf-8")); sc += d if isinstance(d, list) else d.get("scores", [])
DIMS = ["voice_continuity", "novelty", "grounding", "instruction_adherence", "internal_coherence", "specificity"]
by, fam, dup = {}, {}, []
seen = {}
for s in sc:
    k = key.get(s["candidate_id"]); r = s.get("rubric") or {}
    if not k or not all(d in r for d in DIMS): continue
    m = round(sum(r[d] for d in DIMS) / 6, 2)
    if k["kind"] == "duplicate_control": dup.append((k["fixture_id"], k["model"], m)); continue
    by.setdefault(k["model"], []).append((m, r)); fam.setdefault((k["model"], k["fixture_id"].split("_")[0]), []).append(m)
out = ["# Voice / deliberation blind-graded comparison", "", "Graded blind by independent Claude subagents (a different family from every candidate), 6-dimension 1-5 rubric from the 11-18 report. n = fixtures graded per model. Screening only: differences of ~0.2 are within noise.", "",
       "| model | n | mean | " + " | ".join(DIMS) + " |", "|---|---|---|" + "---|" * 6]
for m, v in sorted(by.items(), key=lambda kv: -st.mean(x[0] for x in kv[1])):
    out.append(f"| {m} | {len(v)} | {st.mean(x[0] for x in v):.2f} | " + " | ".join(f"{st.mean(x[1][d] for x in v):.2f}" for d in DIMS) + " |")
out += ["", "## By prompt family (mean)", "", "| model | " + " | ".join(sorted({p for _, p in fam})) + " |", "|---|" + "---|" * len({p for _, p in fam})]
for m in sorted(by, key=lambda m: -st.mean(x[0] for x in by[m])):
    out.append(f"| {m} | " + " | ".join(f"{st.mean(fam[(m, p)]):.2f}" if (m, p) in fam else "-" for p in sorted({p for _, p in fam})) + " |")
(V / "VOICE_COMPARISON.md").write_text("\n".join(out), encoding="utf-8"); print("\n".join(out)); print("duplicate controls graded:", len(dup))
