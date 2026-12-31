"""J-4940: v2 valence rank bonus is sign-sensitive (opposite-sign <0, unvalenced 0, bounded, dread cap kept)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import valence_rank_shadow as vrs
M, C = vrs.MAX_WEIGHT, vrs.NEG_CONGRUENCE_CAP
assert vrs.bonus(0.8, -0.8) < 0 and vrs.bonus(0.3, -0.1) < 0   # old v1 gave these > 0
assert abs(vrs.bonus(1.0, 1.0) - M) < 1e-9 and vrs.bonus(0.0, 0.5) == 0.0 and vrs.bonus(0.5, 0.0) == 0.0
assert abs(vrs.bonus(-1.0, -1.0) - M * C) < 1e-9 and abs(vrs.bonus(-1.0, 1.0) + M * C) < 1e-9
assert all(abs(vrs.bonus(q / 10, f / 10)) <= M for q in range(-10, 11) for f in range(-10, 11))
items = vrs.rerank(0.8, [(0.5, "neg", -0.8), (0.5, "pos", 0.8), (0.5, "none", None)])
by = {d["id"]: d for d in items}
assert by["pos"]["shadow_rank"] == 0 and by["neg"]["shadow_rank"] == 2 and by["none"]["shadow_rank"] == 1
assert all("term_delta" in d for d in items)
print("OK")
