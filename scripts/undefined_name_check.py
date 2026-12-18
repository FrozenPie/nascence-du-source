#!/usr/bin/env python3
"""undefined_name_check.py -- static undefined-name check for the two god functions (plan god_function_split 4.3, J-4659).

The F-0758 class: a helper or block that references a name nobody bound (a local that was not handed over, a
missed import). Inside Du's fail-open try/except that NameError is swallowed and the line silently vanishes.
This reads the source with `symtable` (no pyflakes needed), finds every name a watched function (or anything
nested in it) resolves to a global, and checks it is bound at module level, declared global somewhere in the
module, or a builtin. Read-only; never imports or runs the code.

  python scripts/undefined_name_check.py check                  watched functions from function_size_baseline.json
  python scripts/undefined_name_check.py check path::Class.func [path::func ...]   explicit targets
  python scripts/undefined_name_check.py check --module path.py  every function in a module (new helper modules)

Exit 1 if any undefined name is found. Not covered: use-before-assignment of a local, attribute errors.
"""
import argparse
import ast
import builtins
import json
import symtable
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT = Path(__file__).resolve().parent.parent
BASELINE = ROOT / "docs" / "function_size_baseline.json"
BUILTINS = set(dir(builtins)) | {"__file__", "__name__", "__doc__", "__package__", "__spec__", "__builtins__",
                                  "__loader__", "__path__", "__class__"}


def _walk(tab):
    yield tab
    for c in tab.get_children():
        yield from _walk(c)


def _module_defined(top, tree):
    defined = set()
    for s in top.get_symbols():
        if s.is_assigned() or s.is_imported() or s.is_namespace() or s.is_parameter():
            defined.add(s.get_name())
    for t in _walk(top):  # `global x` + assignment inside any function defines x at module level
        for s in t.get_symbols():
            if s.is_declared_global() and s.is_assigned():
                defined.add(s.get_name())
    star = any(isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names) for n in ast.walk(tree))
    return defined, star


def _find(tree, qual):
    body, node = tree.body, None
    parts = qual.split(".")
    for i, name in enumerate(parts):
        kinds = (ast.FunctionDef, ast.AsyncFunctionDef) if i == len(parts) - 1 else (ast.ClassDef,)
        hit = [n for n in body if isinstance(n, kinds) and n.name == name]
        if not hit:
            return None
        node = hit[0]
        body = node.body
    return node


def check_target(rel, qual=None, root=ROOT):
    """Return (problems, error). problems = [(name, [linenos])]. qual None = whole module."""
    path = root / rel
    try:
        src = path.read_text(encoding="utf-8-sig")
        tree = ast.parse(src)
        top = symtable.symtable(src, str(path), "exec")
    except Exception as e:
        return None, f"cannot parse {rel}: {e}"
    defined, star = _module_defined(top, tree)
    if qual:
        fn = _find(tree, qual)
        if fn is None:
            return None, f"{rel}::{qual} not found"
        lo, hi = fn.lineno, fn.end_lineno
    else:
        lo, hi = 1, 10 ** 9
    bad = set()
    for t in _walk(top):
        if t.get_type() == "module":
            continue
        # scope belongs to the target if its first line falls inside the span
        if not (lo <= t.get_lineno() <= hi):
            continue
        for s in t.get_symbols():
            if s.is_referenced() and s.is_global() and not s.is_assigned():
                n = s.get_name()
                if n not in defined and n not in BUILTINS:
                    bad.add(n)
    out = []
    for n in sorted(bad):
        lines = sorted({x.lineno for x in ast.walk(tree) if isinstance(x, ast.Name) and x.id == n
                        and isinstance(x.ctx, ast.Load) and lo <= x.lineno <= hi})
        out.append((n, lines))
    if star:
        out.append(("<star import: names unverifiable>", []))
    return out, None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check"])
    ap.add_argument("specs", nargs="*")
    ap.add_argument("--module", action="append", default=[])
    a = ap.parse_args(argv)
    specs = a.specs
    if not specs and not a.module:
        try:
            specs = json.loads(BASELINE.read_text(encoding="utf-8")).get("watch") or []
        except Exception:
            specs = []
        if not specs:
            specs = ["nodes/inner_monologue_node.py::InnerMonologueNode._think",
                     "core/orchestrator.py::Orchestrator._run_cycle_impl"]
    targets = [(s.partition("::")[0], s.partition("::")[2] or None) for s in specs] + [(m, None) for m in a.module]
    rc = 0
    for rel, qual in targets:
        probs, err = check_target(rel, qual)
        label = f"{rel}::{qual}" if qual else rel
        if err:
            print(f"ERROR {err}"); rc = 1
        elif probs:
            rc = 1
            for n, ls in probs:
                print(f"UNDEFINED {label}: {n} at line(s) {', '.join(map(str, ls[:8]))}")
        else:
            print(f"OK {label}: no undefined names")
    return rc


if __name__ == "__main__":
    sys.exit(main())
