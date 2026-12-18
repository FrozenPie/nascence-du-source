"""SUPERSEDED 2026-11-24 (J-4961, founder ruling: text a model reads is never cut, dropped or selected to fit). This test pinned the pre-ruling cut or the code that cut; it failed after the change (regression run, F-5634) and no longer describes the code, so it skips. Kept for history."""
import sys
print("SKIP: superseded by J-4961")
sys.exit(0)
"""J-4951 (plan docs/staged/cut_everywhere.md): bucket 7/10 -- prompt-bound text no longer hard-sliced mid-word.

Behavioural checks at four prompt sites (needle_triage.read, curiosity_worth.grade, curator.render_character_voice,
retraction_ledger.render) with stubs only -- no live store is written, no model called -- plus a source check that
every changed file imports clip_sentence and the old prompt slices are gone.
Run: python scripts/_test_cut_bucket7.py
"""
import asyncio
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

SENT = "The colony argued about the nest for many days, and the older workers slowly gave way. "


def long_text(n):
    return (SENT * (n // len(SENT) + 3)).strip()


def ends_cleanly(shown: str) -> bool:
    return shown.rstrip()[-1] in ".…!?\"'"


fails = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + (("  " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(name)


# 1. needle_triage.read: PURSUIT / PRIOR POSITION / NEW THOUGHT
from core import needle_triage as nt
seen = {}
fake = types.ModuleType("needle")


def _extract(prompt, schema):
    seen["p"] = prompt
    return None


fake.extract = _extract
sys.modules["needle"] = fake
nt.read(long_text(500), long_text(500), long_text(900), "ctx")
p = seen.get("p", "")
parts = {k: p.split(k + ": ")[1].split("\n\n")[0] for k in ("PURSUIT", "ITS PRIOR POSITION", "NEW THOUGHT")}
check("needle_triage: all three fields clip at a sentence end", all(ends_cleanly(v) for v in parts.values()), str(parts)[-120:])
check("needle_triage: limits unchanged", len(parts["PURSUIT"]) <= 200 and len(parts["ITS PRIOR POSITION"]) <= 280
      and len(parts["NEW THOUGHT"]) <= 450)
del sys.modules["needle"]

# 2. curiosity_worth.grade: question and the 'recently on the agenda' list
from core import curiosity_worth as cw
cap = {}


async def _call_json(urls, sys_p, user, **kw):
    cap["u"] = user
    return {"interesting": 0.5, "reason": "x"}


q = "How do the specific feather edgings of the shearwater contribute to its distinctiveness among the other petrels of the southern ocean, and why does it matter?"
asyncio.run(cw.grade(q, [q, "short one?"], _call_json, ["http://stub"]))
lines = cap["u"].split("\n")
qline = lines[0][len("Question: "):]
rec = [l[2:] for l in lines if l.startswith("- ")]
check("curiosity_worth: question line not cut mid-word", qline == q or ends_cleanly(qline), qline[-40:])
check("curiosity_worth: a 150-char agenda question is no longer cut at 80", rec and rec[0] == q, rec[0][-40:] if rec else "")

# 3. curator.render_character_voice: selected_content and commitments
from core import curator as cu
cap2 = {}


async def _cj2(urls, sys_p, user, **kw):
    cap2["u"] = user
    return {"text": "x"}


content = long_text(2600)
commit = long_text(300)
asyncio.run(cu.render_character_voice(_cj2, ["http://stub"], content, commitments_to_preserve=[commit]))
u = cap2.get("u", "")
body = u.split("claims):\n")[1].split("\n\nCommitments")[0]
cm = u.split("intact:\n- ")[1].split("\n\n")[0]
check("curator: selected_content (2000) ends at a sentence", ends_cleanly(body) and len(body) <= 2000, body[-40:])
check("curator: commitment (120) ends at a sentence", ends_cleanly(cm) and len(cm) <= 120, cm[-40:])

# 4. retraction_ledger.render: the claim being warned about
from core import retraction_ledger as rl
orig = rl.known_errors
rl.known_errors = lambda *a, **k: [{"claimed": long_text(300), "corrected_to": ""}]
try:
    txt = rl.render("q")
finally:
    rl.known_errors = orig
shown = txt.split('NOT true: "')[1].split('"')[0]
check("retraction_ledger: claim ends at a sentence, <=120", ends_cleanly(shown) and len(shown) <= 120, shown[-40:])

# 5. source check: every changed file imports clip_sentence; old prompt slices are gone
checks = {
    "core/concerns.py": ["[:120]}\","],
    "core/journal.py": ["{what[:700]}", "{(impulse or '')[:160]}", "entry[:600]"],
    "core/needle_triage.py": ["{question[:200]}", "{prior_standing[:280]}", "{thought[:450]}"],
    "core/retraction_ledger.py": ["{e['claimed'][:120]}"],
    "core/sitting.py": ["{thought.strip()[:600]}", "{(felt or 'unknown')[:200]}", "{(d.get('text') or '')[:220]}"],
    "nodes/recall_node.py": ["{ex['human'][:400]}", "{ex['entity'][:400]}", "{_content[:600]}"],
    "core/couriers.py": ["split())[:180]"],
    "core/curator.py": ["{selected_content[:2000]}", "c[:120] for c in"],
    "core/curiosity_worth.py": ["{(question or '')[:200]}", "{(q or '')[:80]}"],
}
for rel, olds in checks.items():
    s = (ROOT / rel).read_text(encoding="utf-8")
    check(f"{rel}: uses clip_sentence", "clip_sentence" in s)
    for o in olds:
        check(f"{rel}: old slice {o!r} gone", o not in s)

print("FAILS: %d" % len(fails))
sys.exit(1 if fails else 0)
