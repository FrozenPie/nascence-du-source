"""J-6307: the T4 "not admitted" line names the criterion that refused."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import provisional_identity as pi

w = pi.admission_refusal(True, 0.2, ["low novelty"])
assert w.startswith("refused by warranted 0.2 < 0.6;") and "grounding <" not in w and "not deciding: ['low novelty']" in w
g = pi.admission_refusal(False, 0.9, [])
assert g.startswith("refused by grounding < 0.22;") and "warranted" not in g.split(";")[0]
b = pi.admission_refusal(False, 0.1, [])
assert b.startswith("refused by grounding < 0.22 and warranted 0.1 < 0.6;")
n = pi.admission_refusal(False, None, ["low fit"])
assert n == "refused by the self-filter fallback (no judge verdict): ['low fit']"
print("ALL PASS")
