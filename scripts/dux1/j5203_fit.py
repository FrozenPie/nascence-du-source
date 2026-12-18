# FIT on the rest (non-sample) only
from j5203_common import *
import json
D = load(); S = D["sample"]; rest = set(range(len(D["mn"]))) - S
C = candidates(D); T = own_truth(D, rest)
print("rest moments", len(rest), "with own key", len(T))
rows = []
for W in (5, 15, 30, 60, 120, 300, 600):
  for org in ("inner", "all"):
    for floor in (1, 20, 60):
      for cutonly in (True, False):
        R = classify(D, C, rest, W, {"inner_thought"} if org == "inner" else None, floor, cutonly)
        cnt = collections.Counter(c for c, _ in R.values())
        okc = bad = 0
        for i, (c, f) in R.items():
            if c == "matched" and i in T:
                if f in T[i]: okc += 1
                else: bad += 1
        rows.append(dict(W=W, org=org, floor=floor, cutonly=cutonly, **cnt, own_correct=okc, own_wrong=bad, own_total=len(T), own_recall=round(okc / len(T), 4)))
        print(rows[-1])
json.dump(rows, open("docs/lab/J-5203_data/fit_grid_rest.json", "w"), indent=0)
