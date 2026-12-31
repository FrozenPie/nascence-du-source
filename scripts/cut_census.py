"""Census of hard text cuts (`x[:N]`) that sit inside text a model may read.  python scripts/cut_census.py [--write]

Founder ruling 2026-11-23: Du was shown half-sentences because prompt builders hard-sliced text. This lists every
`expr[:N]` (N a constant 20..4000) in core/ and nodes/ and tags where it sits:
  FSTRING  inside an f-string placeholder          -> almost certainly shown to a model or a log line
  CONCAT   an operand of `"literal" + x[:N]` / `x[:N] + "literal"` / `"..." % x[:N]` / `.format(x[:N])`
  OTHER    anywhere else (dict values, returns, log rows): NOT counted as a prompt cut until read
Heuristic and read-only: it cannot see a slice that is stored in a variable and used later. Fix a hit by calling
core.text_clip.clip_sentence(text, N) (never longer than N), then re-run; the count should only go down.
--check fails if any file gained a likely prompt cut vs docs/cut_census_baseline.json; --accept rewrites that baseline
(only after fixing, so it goes down). --write saves docs/reviews/cut_census_2026-11-23.md (per-file counts + every FSTRING/CONCAT site)."""
import ast, sys, collections, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
LO, HI = 20, 4000

def sites(path):
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except Exception:
        return []
    parent = {}
    for p in ast.walk(tree):
        for c in ast.iter_child_nodes(p):
            parent[c] = p
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Slice) and n.slice.lower is None and n.slice.step is None \
           and isinstance(n.slice.upper, ast.Constant) and isinstance(n.slice.upper.value, int) and LO <= n.slice.upper.value <= HI:
            kind, cur = "OTHER", n
            for _ in range(6):
                p = parent.get(cur)
                if p is None:
                    break
                if isinstance(p, ast.FormattedValue):
                    kind = "FSTRING"; break
                if isinstance(p, ast.BinOp) and isinstance(p.op, (ast.Add, ast.Mod)):
                    other = p.right if cur is p.left else p.left
                    if (isinstance(other, ast.Constant) and isinstance(other.value, str)) or isinstance(other, ast.JoinedStr):
                        kind = "CONCAT"; break
                if isinstance(p, ast.Call) and isinstance(p.func, ast.Attribute) and p.func.attr == "format":
                    kind = "CONCAT"; break
                cur = p
            out.append((n.lineno, n.slice.upper.value, kind))
    return out

def main():
    rows = []
    for d in ("core", "nodes"):
        for f in sorted((ROOT / d).rglob("*.py")):
            for ln, n, k in sites(f):
                rows.append((str(f.relative_to(ROOT)).replace("\\", "/"), ln, n, k))
    # 2026-11-24 (J-4961): a call to a cutting helper is a prompt cut too. clip_sentence and _seed_cut are retired names.
    _h = re.compile(r"(?<![A-Za-z_])(clip_sentence|_seed_cut)\(")
    for d in ("core", "nodes"):
        for f in sorted((ROOT / d).rglob("*.py")):
            rel = str(f.relative_to(ROOT)).replace("\\", "/")
            if rel.endswith("text_clip.py"):
                continue
            for i, l in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                if _h.search(l) and not re.match(r"\s*(def |#)", l):
                    rows.append((rel, i, 0, "HELPER"))
    c = collections.Counter(r[3] for r in rows)
    print(f"{len(rows)} constant-bounded slices: {dict(c)}")
    per = collections.Counter(r[0] for r in rows if r[3] != "OTHER")
    for f, n in per.most_common(15):
        print(f"  {n:4d}  {f}")
    likely = c["FSTRING"] + c["CONCAT"] + c["HELPER"]
    base_path = ROOT / "docs" / "cut_census_baseline.json"
    if "--accept" in sys.argv:
        import json; base_path.write_text(json.dumps({"likely_prompt_cuts": likely, "per_file": dict(per)}, indent=1), encoding="utf-8")
        print(f"baseline written: {likely}")
    if "--check" in sys.argv:
        import json
        base = json.loads(base_path.read_text(encoding="utf-8")) if base_path.exists() else None
        if base is None:
            print("no baseline; run with --accept"); sys.exit(1)
        grew = {f: (base["per_file"].get(f, 0), n) for f, n in per.items() if n > base["per_file"].get(f, 0)}
        if grew:
            print("GREW (text a model reads is passed whole, never cut; text no model reads uses clip_field):", grew); sys.exit(1)
        print(f"ratchet: green ({likely} <= baseline {base['likely_prompt_cuts']})")
    if "--write" in sys.argv:
        out = ["# Cut census 2026-11-23 (scripts/cut_census.py)", "",
               f"{len(rows)} constant-bounded `x[:N]` slices in core/ and nodes/ (N {LO}..{HI}): {dict(c)}.",
               "FSTRING and CONCAT are the likely prompt cuts; OTHER is not read yet. Heuristic, read-only.", "",
               "## Per file (FSTRING + CONCAT)", ""]
        out += [f"- {n}  {f}" for f, n in per.most_common()]
        out += ["", "## Every FSTRING / CONCAT site (file:line, N, kind)", ""]
        out += [f"- {f}:{ln}  [:{n}]  {k}" for f, ln, n, k in rows if k != "OTHER"]
        (ROOT / "docs/reviews/cut_census_2026-11-23.md").write_text("\n".join(out) + "\n", encoding="utf-8")
        print("wrote docs/reviews/cut_census_2026-11-23.md")

main()
