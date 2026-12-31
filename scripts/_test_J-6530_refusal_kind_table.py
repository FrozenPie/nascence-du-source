"""J-6530: scripts/refusal_kind_table.py, the instruments-only kind table for the plain world refusal sentences.

J-6538 moved the precond sentences into the live table (core.procedures._PRECOND_SAID); the table here keeps only the
carrier note (kind object). Check 4 now also holds the two tables apart: a sentence the live table names must not be
in this one, and the nine sentences still all get a kind.

Reads the hands' return strings out of the source (AST). No model call, no store read or written, no hand is run, so it
is safe while Du is up. Checks:
  1. every fragment is still a sentence its module returns (a reworded sentence fails here);
  2. every fragment grades as a refusal and the LIVE table gives it no skill kind;
  3. the table never overrules the live table, and holds no skill kind;
  4. the nine sentences F-7758 counted (49 of 68 graded refusals, 14 days to 2026-12-24) all get a kind;
  5. no module under core/ or nodes/ imports the table (it is for instruments only);
  6. answers that are not in the table stay unknown.
Run: python scripts/_test_J-6530_refusal_kind_table.py
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import core  # noqa: E402

assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
from core import procedures as pr  # noqa: E402
import refusal_kind_table as T  # noqa: E402

fails = []


def literals(mod):
    """Every string a module can say: constants, and f-strings with each placeholder shown as {}."""
    out = []
    for n in ast.walk(ast.parse((ROOT / "core" / f"{mod}.py").read_text(encoding="utf-8"))):
        if isinstance(n, ast.JoinedStr):
            out.append("".join(v.value if isinstance(v, ast.Constant) else "{}" for v in n.values))
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            out.append(n.value)
    return out


# 1, 2, 3
n = 0
for mod, frags in T.INSTRUMENT_KINDS.items():
    said = literals(mod)
    for frag, kind in frags:
        n += 1
        if kind not in T.KINDS:
            fails.append(f"{mod}: kind {kind!r} is not one of {T.KINDS}: {frag}")
        whole = [s for s in said if frag in s]
        if not whole:
            fails.append(f"{mod}: no longer said: {frag}")
            continue
        for s in whole:
            ans = s.replace("{}", "thing")
            if not pr.is_refusal(ans):
                fails.append(f"{mod}: not graded a refusal: {ans}")
            live = pr.refusal_kind(ans)
            if live == "skill":
                fails.append(f"{mod}: the live table calls this skill, the table must not name it: {ans}")
            got = T.instrument_kind(ans)
            if live != "unknown" and got != live:
                fails.append(f"{mod}: overrules the live kind {live} with {got}: {ans}")
            if live == "unknown" and got != kind:
                fails.append(f"{mod}: want {kind}, got {got}: {ans}")
if "skill" in T.KINDS or any(k == "skill" for v in T.INSTRUMENT_KINDS.values() for _, k in v):
    fails.append("the table holds a skill kind; that move needs a ruling (D-0804)")

# 4. the sentences as the logs hold them (docs/reviews/result_record_reader_2026-12-25.md section 2), with their counts
F7758 = [
    (15, "You go to the barrel and turn the tap: a trickle, then nothing. The barrel is dry. It needs rain.", "precond"),
    (10, "The bed is waterlogged; digging now would only make a puddled mess of it. Let it drain.", "precond"),
    (8, "You write out a note, but nothing on it is a thing the carrier brings; you fold it and put it back in your "
        "pocket.", "object"),
    (4, "You would need the water pail, filled, or a scoop of sand; you have neither to hand.", "precond"),
    (3, "There are no dry logs to split; only the green stack, which would only bruise.", "precond"),
    (3, "There is nothing here to saw.", "precond"),
    (3, "You turn up the wick and strike a match \u2014 nothing. The lamp is dry; it wants oil before it will burn.",
     "precond"),
    (2, "There is nothing in the grate to bank.", "precond"),
    (1, "Not in the dark.", "precond"),
]
if sum(c for c, _, _ in F7758) != 49:
    fails.append("the F-7758 sample no longer adds to 49")
for _, ans, want in F7758:
    live = pr.refusal_kind(ans)
    if want == "object":
        if live != "unknown":
            fails.append(f"the live table now gives the carrier note a kind ({live}); that needs a ruling: {ans}")
    else:
        if live != want:
            fails.append(f"J-6538: the live table should give {want}, gives {live}: {ans}")
        if T.table_kind(ans) != "unknown":
            fails.append(f"J-6538: one source: the live table names this, drop it from the instruments table: {ans}")
    if T.instrument_kind(ans) != want:
        fails.append(f"want {want}, got {T.instrument_kind(ans)}: {ans}")
left = sum(c for c, ans, _ in F7758 if T.instrument_kind(ans) == "unknown")
if left:
    fails.append(f"{left} of the 49 are still unknown")

# the live table still wins where it has a kind
for ans, want in [("The netting is already stretched over the bed.", "already"),
                  ("You have no seed to hand.", "precond"),
                  ("The knot slips and comes apart in your hand.", "skill")]:
    if T.instrument_kind(ans) != pr.refusal_kind(ans) or pr.refusal_kind(ans) != want:
        fails.append(f"live kind not kept ({pr.refusal_kind(ans)} / {T.instrument_kind(ans)}, want {want}): {ans}")

# 6. not in the table: stays unknown (a narrated answer, an empty one)
for ans in ["a white butterfly stutters over the bed and will not settle, then does, on the thyme", "", None]:
    if T.instrument_kind(ans) != "unknown" or T.table_kind(ans) != "unknown":
        fails.append(f"should stay unknown: {ans!r}")
if pr.refusal_kind("You cannot see the book from the garden.") != "precond":
    fails.append("the placeholder fragment (now in the live table) does not match a filled sentence")
if T._rx("a {} b") != r"a\ .+?\ b":
    fails.append("the table's own placeholder pattern changed: %r" % T._rx("a {} b"))
if set(T.KINDS) != {"object"}:
    fails.append(f"J-6538: the instruments table should hold only object, holds {T.KINDS}")

# 5. instruments only: nothing under core/ or nodes/ names the module
for sub in ("core", "nodes"):
    for path in (ROOT / sub).rglob("*.py"):
        if "refusal_kind_table" in path.read_text(encoding="utf-8", errors="replace"):
            fails.append(f"live code names the instruments-only table: {path.relative_to(ROOT)}")

print("FAILED:\n  " + "\n  ".join(fails) if fails else "J-6530 refusal_kind_table: all checks passed (%d fragments)" % n)
sys.exit(1 if fails else 0)
