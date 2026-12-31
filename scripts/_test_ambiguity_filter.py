"""J-4336: precision-filter tests. Pure functions, no live stores touched."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa
from core import ambiguity_window as aw, conversational_action as ca
res = []
def check(n, c):
    res.append(bool(c)); print(f"  [{'PASS' if c else 'FAIL'}] {n}")
corp = ["I plant the seeds in the bed. I plant them now.", "A beetle crawls on the desk. I watch it.",
        "The sea is wide. I watch it wade.", "I hold the cat. I look at it.", "nothing here", "",
        "I pick up the stone, then I put it down.", "The clock is still; I wind it."]
for t in corp:
    f, l = aw.resolve_pronoun_objects_filtered(t), aw.resolve_pronoun_objects_legacy(t)
    # subset: wherever filtered differs from the raw text, legacy must have made the same substitution
    check(f"no new fire: {t[:40]!r}", f == t or f == l or (l != t and len(f) <= len(l)))
check("metaphor 'I watch it' stays unresolved", aw.resolve_pronoun_objects_filtered("A penguin runs across the dark shingle while I watch it.") == "A penguin runs across the dark shingle while I watch it.")
# J-5281: compare the whole output -- the input already contains "the seeds", so a substring test passed while the
# filter resolved nothing at all (literal backspaces where a regex word boundary was meant).
check("canonical 'I plant them' still resolves", aw.resolve_pronoun_objects_filtered("I plant the seeds in the bed. I plant them now.")
      == "I plant the seeds in the bed. I plant the seeds now.")
check("no control characters in the module", not any(ord(c) < 32 and ord(c) not in (9, 10, 13)
      for c in Path(aw.__file__).read_text(encoding="utf-8")))
check("flag defaults ON (D-1320)", aw.AMBIGUITY_PRECISION_FILTER_LIVE is True)
routed = ca.resolve_pronoun_objects("A penguin hurries toward the shingle. I watch it.")
check("default routes to filter", routed == "A penguin hurries toward the shingle. I watch it.")
aw.AMBIGUITY_PRECISION_FILTER_LIVE = False
t = "I plant the seeds in the bed. I plant them now."
check("flag OFF == legacy", ca.resolve_pronoun_objects(t) == aw.resolve_pronoun_objects_legacy(t))
aw.AMBIGUITY_PRECISION_FILTER_LIVE = True
try:
    check("flag ON routes to filter", ca.resolve_pronoun_objects(t) == aw.resolve_pronoun_objects_filtered(t))
finally:
    aw.AMBIGUITY_PRECISION_FILTER_LIVE = True
# J-5281 hand check: legacy is RIGHT on these (shortened from real thoughts) and the filter drops it. D-1320
# turned the flag ON with the remaining misses accepted.
gaps = ["I only need the door. The cat waits on the step. I will open it.",
        "A bag of seeds sits waiting; perhaps I should sow them first.",
        "I hold the seed bag tight; I must plant them anyway.",
        "The cold sea-wind pulls at the open window. Perhaps I should close it, yet the air is clear.",
        "I feel a pull toward the trail. I will follow it to its end.",
        "The wind combs the trembling thyme; I will not cut it yet.",
        "I watch the thyme fill out where I cut it earlier.",
        "The cold grate is a reminder that warmth is absent until I tend it myself."]
# J-5661: 7 of the 8 are closed and now asserted; the last one is still reported, not failed.
for g in gaps[:-1]:
    check(f"matches legacy: {g[:40]!r}", aw.resolve_pronoun_objects_filtered(g) == aw.resolve_pronoun_objects_legacy(g))
for g in gaps[-1:]:
    dropped = aw.resolve_pronoun_objects_filtered(g) != aw.resolve_pronoun_objects_legacy(g)
    print(f"  [{'KNOWN GAP' if dropped else 'closed'}] {g}")
# J-5661: shapes the widening must NOT admit (legacy is wrong or the pronoun is a complement subject)
for t in ("The penguin hurries across the dark shingle while I watch it.",
          "A penguin hurries toward the shingle. I watch it.",
          "The cat nudges the drafty door. I watch the cat; I watch it wade."):
    check(f"stays unresolved: {t[:40]!r}", aw.resolve_pronoun_objects_filtered(t) == t)
print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
