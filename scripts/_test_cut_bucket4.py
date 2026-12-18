"""SUPERSEDED 2026-11-24 (J-4961, founder ruling: text a model reads is never cut, dropped or selected to fit). This test pinned the pre-ruling cut or the code that cut; it failed after the change (regression run, F-5634) and no longer describes the code, so it skips. Kept for history."""
import sys
print("SKIP: superseded by J-4961")
sys.exit(0)
"""J-4948 (cut_everywhere bucket 4/10): prompt cuts in librarian, memory_levels, dream_node, executive_node use
core.text_clip.clip_sentence; procedures.py slices are ledger keys/logs and stay.
Pure checks (AST of the source + the helper at each site's limit); no model call, no live store written.
   python scripts/_test_cut_bucket4.py"""
import ast, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core.text_clip import clip_sentence

# cut_census.py runs main() on import, so take only its `sites` function (and LO/HI bounds) from the source
_src = (ROOT / "scripts" / "cut_census.py").read_text(encoding="utf-8")
_tree = ast.parse(_src)
_ns = {"ast": ast, "Path": Path, "LO": 20, "HI": 4000}
for _n in _tree.body:
    if isinstance(_n, ast.Assign) and any(getattr(t, "id", "") in ("LO", "HI") for t in _n.targets):
        exec(compile(ast.Module([_n], []), "cut_census", "exec"), _ns)
    if isinstance(_n, ast.FunctionDef) and _n.name == "sites":
        exec(compile(ast.Module([_n], []), "cut_census", "exec"), _ns)
sites = _ns["sites"]

bad = []
def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        bad.append(name)

# one changed site per file: (file, snippet that must now be present, limit at that site)
CASES = [
    ("core/librarian.py", "clip_sentence(question, 120)", 120),
    ("core/memory_levels.py", "clip_sentence(held, 600)", 600),
    ("nodes/dream_node.py", "clip_sentence(state.axiom, 300)", 300),
    ("nodes/executive_node.py", "clip_sentence(ex.get('human',''), 400)", 400),
]
for rel, snippet, lim in CASES:
    src = (ROOT / rel).read_text(encoding="utf-8")
    check(f"{rel}: {snippet} present", snippet in src)
    ast.parse(src)
    # a long text of whole sentences, longer than the limit: must end at a sentence end, never mid-word
    text = " ".join(f"Sentence number {i} is a complete thought about the bee colony." for i in range(1, 60))
    out = clip_sentence(text, lim)
    check(f"{rel}: long sentence-ended text cut at a sentence end", out.endswith(".…") and len(out) <= lim)

# the old slice at these sites would have cut mid-word; the new call does not
t = "word " * 5 + "x" * 0 + "The quick brown foxes jumped over the lazy dogs again and again until the whole afternoon was gone, " * 3
check("hard slice would cut mid-word here", t[:120] != t[:120].rstrip() or not t[:120].endswith((" ", ".")) )
check("clip_sentence never ends mid-word", clip_sentence(t, 120).rstrip("…").split()[-1] in t.split())

# census: no FSTRING/CONCAT slice left at the converted lines; procedures.py all keys/logs, left on purpose
left = {rel: [k for _, _, k in sites(ROOT / rel) if k in ("FSTRING", "CONCAT")] for rel, _, _ in CASES}
check("librarian: only the 3 log slices remain", len(left["core/librarian.py"]) == 3)
check("memory_levels: only the 3 log slices remain (line ~1290)", len(left["core/memory_levels.py"]) == 3)
check("dream_node: only the 3 stored-record slices remain", len(left["nodes/dream_node.py"]) == 3)
check("executive_node: none remain", len(left["nodes/executive_node.py"]) == 0)
print("FAILS:", bad or "none")
sys.exit(1 if bad else 0)
