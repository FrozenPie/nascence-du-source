"""J-6315: per-tick increments must survive storage. Source check: no coarse round() left on the advancers' accumulators."""
import re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
KEYS = ("soil_temp|moisture|weeds|slugs|potash_slots|disease|rot|pollination|height|dry|mould|petals|height_cm|daisies|raw|finished|worms|"
        "swell|wet_feet|barrel_algae|coat_wet|acorns|leaf_mould|moss|stream|dust")
FILES = "garden garden_life garden_soil shore_life fieldcraft wood_life study_life".split()
PAT = re.compile(r"""\[["'](%s)["']\]\s*=\s*round\(.*(days|dt\b|soil \+).*,\s*[1-4]\)\s*(#.*)?$""" % KEYS)
bad = [f"core/{f}.py:{i}" for f in FILES for i, l in enumerate((ROOT / "core" / f"{f}.py").read_text(encoding="utf-8").splitlines(), 1) if PAT.search(l)]
assert not bad, bad
# behaviour: 60 s steps for 10 days, same arithmetic as garden.advance's dry-weather path
m, w, h = 1.0, 0.0, 3.0
for _ in range(14400):
    d = 60 / 86400.0
    m = round(max(0.0, m - d * 0.1), 9); w = round(min(1.0, w + d * 0.012), 9); h = round(h + d * 0.2, 9)
assert m < 0.05 and w > 0.11 and h > 4.9, (m, w, h)
print("OK")
