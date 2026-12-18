"""Map the cuts removed by 451dd687 (core/ + nodes/) to the measured stations.
For each removed line that contains a cut idiom, find the enclosing function in the OLD file (451dd687^) via ast,
then join to stations_sizes.csv on (module, fn).  Prints counts; writes cut_sites.csv (one row per removed cut line)."""
import ast, json, re, subprocess, sys, csv, collections
sys.path.insert(0, "C:/Nascence/docs/reviews/prompt_budget_preempt_2026-11-24")
from common import *

diff = subprocess.run(["git", "-C", ROOT, "show", "451dd687", "-U0", "--", "core", "nodes"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
removed = []
cur = None; old = 0
for l in diff.splitlines():
    if l.startswith("diff --git"):
        cur = l.split(" b/")[-1]; continue
    m = re.match(r"@@ -(\d+)", l)
    if m: old = int(m.group(1)); continue
    if l.startswith("---") or l.startswith("+++"): continue
    if l.startswith("-"):
        removed.append((cur, old, l[1:].strip())); old += 1
pat = re.compile(r"\[:\s*\d+\]|\[-\d+:\]|clip\w*\(|\[:\w+\]|_cap\w*\(|\[:\w+\s*[-+*]")
sel = [(f, o, t) for f, o, t in removed if pat.search(t) and not t.startswith("#")]
print("removed lines", len(removed), "cut-idiom lines", len(sel))

cache = {}
def funcs(path):
    if path in cache: return cache[path]
    src = subprocess.run(["git", "-C", ROOT, "show", "451dd687^:" + path], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    out = []
    try:
        tree = ast.parse(src)
    except Exception:
        cache[path] = out; return out
    def walk(node, prefix):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = prefix + ch.name
                if not isinstance(ch, ast.ClassDef):
                    out.append((ch.lineno, ch.end_lineno, q))
                walk(ch, q + ".")
            else:
                walk(ch, prefix)
    walk(tree, "")
    cache[path] = out; return out

rows = []
for f, o, t in sel:
    fs = [x for x in funcs(f) if x[0] <= o <= x[1]]
    q = min(fs, key=lambda x: x[1] - x[0])[2] if fs else "<module>"
    lim = re.findall(r"\[:\s*(\d+)\]|clip\w*\([^()]*?,\s*(\d+)\)", t)
    lims = [a or b for a, b in lim]
    rows.append([f, o, q, ",".join(lims), t[:150]])
write_csv(OUT + "/cut_sites.csv", ["file", "old_line", "enclosing_function", "limits_found", "code"], rows)

# join to measured stations
st = list(csv.DictReader(open(OUT + "/station_sizes.csv", encoding="utf-8")))
bymod = collections.defaultdict(list)
for r in rows:
    mod = r[0][:-3].replace("/", ".")
    bymod[mod].append(r)
print("station | n calls | window | p95 chars | cut sites in same fn | cut sites elsewhere in module")
for s in st:
    mod = s["module"]
    cls = s["class"]
    if mod == "core.node_base" and cls:
        continue
    cs = bymod.get(mod, [])
    fn = s["fn"]
    same = [c for c in cs if fn and c[2].split(".")[-1] == fn]
    if cs:
        print(f"  {mod[:32]:32s} {fn[:20]:20s} n={s['n']:>5} win={s['window_chars_now']:>6} p95={s['total_p95']:>6} same_fn={len(same):2d} module_total={len(cs):2d}")
