"""J-6305: replay settle_overlap variants against hand grades. Read-only, no model, no import of core."""
import ast, json, re, statistics as st, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parent.parent
tree = ast.parse((R / "core/follow_line.py").read_text(encoding="utf-8"))
want = {"_OVERLAP_STOP", "_content_terms", "settle_overlap", "SETTLE_OVERLAP_MIN"}
ns = {"re": re}
exec(compile(ast.Module(body=[n for n in tree.body if ({getattr(n, "name", "")} | {t.id for t in getattr(n, "targets", []) if isinstance(t, ast.Name)}) & want],
                        type_ignores=[]), "x", "exec"), ns)
so = ns["settle_overlap"]

rows = [json.loads(l) for l in open(R / "data/logs/follow_line_shadow.jsonl", encoding="utf-8") if l.strip()]
wr = {r["q_id"]: r for r in rows if r.get("kind") == "would_return"}
grades = json.load(open(R / "docs/lab/J-4029_data/hand_grades.json"))["grades_closures_by_index"]
cl = [r for r in rows if r.get("kind") == "settled" and r.get("resolved") is True and r.get("closure_how") == "ok"][:48]
assert len(cl) == 48 == len(grades)

VARIANTS = {"question+return (built)": lambda q, ret, th: so(q, ret, th)["score"],
            "question only": lambda q, ret, th: so(q, "", th)["score"],
            "question+first 900 chars of return": lambda q, ret, th: so(q, ret[:900], th)["score"]}


def report(name, data):
    """data: list of (grade, score); grade yes / partly / no."""
    out = []
    for t in (0.10, 0.15, 0.20):
        cells = []
        for g in ("no", "partly", "yes"):
            v = [s for gg, s in data if gg == g]
            cells.append(f"{g} {sum(s < t for s in v)}/{len(v)}")
        out.append(f"  thr {t:.2f} rejects: " + ", ".join(cells))
    print(name, *out, sep="\n")


print("J-4029 48 closes (Claude grades)")
for n, f in VARIANTS.items():
    report(n, [(g, f(c["q"], wr[c["q_id"]].get("return_text") or "", c["thought"])) for c, g in zip(cl, grades)])

# J-6283 50: per-close scores are in the J-6287 appendix (q+ret and q columns)
txt = (R / "docs/reviews/closure_gate_evidence_J-6287_2026-12-18.md").read_text(encoding="utf-8")
a = []
for ln in txt.splitlines():
    c = [x.strip() for x in ln.split("|")[1:-1]]
    if len(c) == 10 and re.match(r"A\d\d$", c[0]) and c[-1] != "-":
        g = {"answered": "yes", "partly": "partly"}.get(c[1], "no")
        a.append((g, float(c[8]), float(c[9]), c[2]))
print("J-6283 closes, 49 with a thought (Claude grades)")
report("question+return (built)", [(g, x) for g, x, _, _ in a])
report("question only", [(g, x) for g, _, x, _ in a])
report("question only, real questions (type q)", [(g, x) for g, _, x, t in a if t == "q"])

h = [r for r in rows if r.get("kind") == "settle_overlap"]
th = {(r["q_id"], r.get("cycle_id", "")[:8]): r for r in rows if r.get("kind") == "settled"}
th = {(q, c): r for (q, c), r in th.items()}
j = [(r, th.get((r["q_id"], r["cycle_id"]))) for r in h]
j = [(r, s) for r, s in j if s]
print("all shadow rows", len(h), "joined to their thought", len(j))
full = {r["q_id"]: (wr.get(r["q_id"]) or {}).get("return_text") or "" for r, _ in j}
for label, f in VARIANTS.items():
    sc = [f(s["q"], full[r["q_id"]], s["thought"]) for r, s in j]
    print(f"  {label}: median {st.median(sc):.3f}, under 0.15: {sum(x < .15 for x in sc)}/{len(sc)}")
