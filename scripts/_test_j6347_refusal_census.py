"""J-6347: the hands' narrated refusals are not graded as successes. Reads the hands' return strings out of the source
(AST, no model calls, no store read or written) and checks that every census fragment is still a sentence its module
returns, that it grades as a refusal, and that the named success sentences do not."""
import ast, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import procedures as pr


def literals(mod):
    """Every string a module can say: constants, and f-strings with each placeholder shown as {}."""
    out = []
    for n in ast.walk(ast.parse((ROOT / "core" / f"{mod}.py").read_text(encoding="utf-8"))):
        if isinstance(n, ast.JoinedStr):
            out.append("".join(v.value if isinstance(v, ast.Constant) else "{}" for v in n.values))
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            out.append(n.value)
    return out


fails = []
for mod, frags in pr._SAID_CENSUS.items():
    said = literals(mod)
    for f in frags:
        if not any(f in s for s in said):
            fails.append(f"{mod}: no longer said: {f}")
        elif not pr.is_refusal("You try. " + f + "."):
            fails.append(f"{mod}: not a refusal: {f}")

for ans in ["You already have the trowel with you.", "You already have the barrow in hand.", "The broad beans are already in."]:
    if not pr.is_refusal(ans):
        fails.append("not a refusal: " + ans)

# deeds that happened stay successes (each still a sentence in its module)
for mod, f in [
    ("fieldcraft", "and feed it to the kindling in the grate. A fire, without a match."),
    ("fieldcraft", "done through, and good."),
    ("fieldcraft", "Everything clean, the cloth not greasy."),
    ("fieldcraft", "The loop holds; the line is shorter by the length you took up"),
    ("garden", "You scatter a pinch by the bath, but nothing is flying in this"),
    ("garden", "The trap stands set under the tree, jaws open, the bait untouched."),
    ("study_life", "You strike a match and light the lamp"),
    ("study_life", "You fill the kettle from the pail and set it on the fire."),
    ("study_life", "You rake the cold ash out of the grate into the bucket"),
    ("supply", "put it in the letterbox and push the flag up."),
    ("cat", "She waits until you turn away, then eats fast"),
    ("shore_life", "you keep the two best shells"),
    ("wood_life", "You go up the oak as far as the second fork"),
]:
    if not any(f in s for s in literals(mod)):
        fails.append(f"{mod}: success sample no longer said: {f}")
    elif pr.is_refusal(f):
        fails.append(f"success read as refusal: {f}")

print("FAILED:\n  " + "\n  ".join(fails) if fails else "ALL PASS (%d census fragments)" % sum(map(len, pr._SAID_CENSUS.values())))
sys.exit(1 if fails else 0)
