"""J-6385: every sentence a failed skill roll in core/fieldcraft can say is a refusal of kind skill, so it docks the
rung under D-0804. Reads the sentences out of the source (AST); no store is read or written, no model call.

Run: python scripts/_test_J-6385_craft_skill_kind.py
"""
import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import procedures as pr  # noqa: E402

# the deed happened, only badly (a banked fire, a number counted, a marker laid): not a refusal
HAPPENED = ("too thin, and some of the red shows through", "call the quarter you reach south",
            "which the book calls south", "the pace is the question", "if you trust the count", "A number, of a sort",
            "Numbers, of a kind", "so is the doubt", "Three stones in a row", "the next big tide will have them")


def text(n):
    if isinstance(n, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in n.values)
    return n.value if isinstance(n, ast.Constant) and isinstance(n.value, str) else None


def sentences(node):
    if isinstance(node, (ast.JoinedStr, ast.Constant)):
        t = text(node)
        return [t] if t and len(t) > 40 else []
    return [s for c in ast.iter_child_nodes(node) for s in sentences(c)]


def is_ok(n):
    return isinstance(n, ast.Name) and n.id == "ok"


said = []
for fn in ast.walk(ast.parse((ROOT / "core" / "fieldcraft.py").read_text(encoding="utf-8"))):
    if not isinstance(fn, ast.FunctionDef) or fn.name == "_try" or "_try(" not in ast.unparse(fn):
        continue
    for n in ast.walk(fn):
        if isinstance(n, ast.If) and isinstance(n.test, ast.UnaryOp) and is_ok(n.test.operand):
            said += [s for b in n.body for s in sentences(b)]
        elif isinstance(n, ast.If) and is_ok(n.test):
            said += [s for b in n.orelse for s in sentences(b)]
        elif isinstance(n, ast.IfExp) and is_ok(n.test):
            said += sentences(n.orelse)
        elif isinstance(n, ast.If) and ast.unparse(n.test) in ("outcome == 'raw'", "outcome == 'burnt'"):
            said += [s for b in n.body for s in sentences(b)]

said = [s for s in dict.fromkeys(said) if not any(h in s for h in HAPPENED)]
fails = [f"{pr.is_refusal(s)}/{pr.refusal_kind(s)}: {s}" for s in said
         if not (pr.is_refusal(s) and pr.refusal_kind(s) == "skill")]
fails += [f"fragment matches no sentence: {f}" for f in pr._ROLL_FAILED if not any(f in s for s in said)]
# a blunt axe is the tool's state, not a failed roll
fails += [f"tagged skill: {s}" for s in ("You swing at it and the axe glances off, biting nowhere. The edge is gone.",
                                         "You swing and the axe bounces, bruising the log. The edge is gone.")
          if pr.refusal_kind(s) == "skill"]
if len(said) < 30:
    fails.append(f"only {len(said)} failure sentences found; the reader has lost the source's shape")
print("FAILED:\n  " + "\n  ".join(fails) if fails else "ALL PASS (%d failed-roll sentences)" % len(said))
sys.exit(1 if fails else 0)
