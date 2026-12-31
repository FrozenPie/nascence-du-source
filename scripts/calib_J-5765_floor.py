"""J-5765: calibrate the query-to-belief cosine floor of core/guidance_meaning_match.py. CPU embedder, no language model.

  sheet DATA_DIR OUT_DIR   embed every logged internal input since SINCE against the promoted beliefs; write sheet.json
                           (query + one belief, shuffled, NO scores, for blind labelling) and pairs.json (the scores).
  score OUT_DIR            join labels.json ({pair id: "yes" | "weak" | "no"}) to pairs.json, print a table per floor.

Reads DATA_DIR read-only (nascence.log, guidance_beliefs.json)."""
from __future__ import annotations

import json
import os
import random
import re
import sys
from pathlib import Path

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))

SINCE = "2026-11-26"
TOP_N, RANDOM_N, SEED = 40, 20, 5765
FLOORS = [round(0.30 + 0.025 * i, 3) for i in range(17)]
_LINE = re.compile(r"^(\d{4}-\d\d-\d\d) .*?\[CYCLE [0-9a-f]+\] internal: (.+)$")


def sheet(data: Path, out: Path) -> None:
    import core
    assert Path(core.__file__).resolve().parent.parent == TREE, core.__file__
    from core.memory.store import _cosine, _embed
    queries = {}
    with open(data / "nascence.log", encoding="utf-8", errors="replace") as f:
        for line in f:
            m = _LINE.match(line.rstrip("\n"))
            if m and m.group(1) >= SINCE:
                queries.setdefault(m.group(2), m.group(1))
    beliefs = json.loads((data / "guidance_beliefs.json").read_text(encoding="utf-8"))
    promoted = [b for b in beliefs if b.get("status") == "promoted"]
    vecs = {b["id"]: _embed(b.get("principle", "") + " " + b.get("scope", "")) for b in promoted}
    pairs = []
    for i, q in enumerate(queries):
        v = _embed(q)
        for group in ("non_self", "self"):
            elig = [b for b in promoted if (b.get("domain") == "self") == (group == "self")]
            sim, b = max(((float(_cosine(v, vecs[b["id"]])), b) for b in elig), key=lambda x: x[0])
            pairs.append({"q": i, "group": group, "raw": round(sim, 4), "belief_id": b["id"], "query": q,
                          "belief": b.get("principle", ""), "scope": b.get("scope", "")})
    rng = random.Random(SEED)
    chosen = []
    for group in ("non_self", "self"):
        ranked = sorted((p for p in pairs if p["group"] == group), key=lambda p: -p["raw"])
        chosen += ranked[:TOP_N]
        chosen += rng.sample(ranked[TOP_N:], min(RANDOM_N, max(0, len(ranked) - TOP_N)))
    rng.shuffle(chosen)
    out.mkdir(parents=True, exist_ok=True)
    for n, p in enumerate(chosen):
        p["pid"] = "P%03d" % n
    (out / "sheet.json").write_text(json.dumps(
        [{k: p[k] for k in ("pid", "query", "belief", "scope")} for p in chosen], ensure_ascii=False, indent=1),
        encoding="utf-8")
    sims = {g: sorted(p["raw"] for p in pairs if p["group"] == g) for g in ("non_self", "self")}
    (out / "pairs.json").write_text(json.dumps(
        {"queries": len(queries), "promoted": len(promoted), "all_top_raw": sims,
         "sheet": [{k: p[k] for k in ("pid", "group", "raw", "belief_id")} for p in chosen]}, indent=1),
        encoding="utf-8")
    print(f"queries {len(queries)}, promoted beliefs {len(promoted)}, sheet rows {len(chosen)}")
    for g, s in sims.items():
        print(g, "top raw cosine quantiles 50/90/99/max:",
              [s[int(len(s) * q)] for q in (0.5, 0.9, 0.99)] + [s[-1]])


def score(out: Path) -> None:
    pairs = json.loads((out / "pairs.json").read_text(encoding="utf-8"))
    labels = json.loads((out / "labels.json").read_text(encoding="utf-8"))["labels"]
    for group in ("non_self", "self"):
        rows = [p for p in pairs["sheet"] if p["group"] == group]
        allraw = pairs["all_top_raw"][group]
        print(f"\n{group}: labelled {len(rows)}, yes {sum(labels[p['pid']] == 'yes' for p in rows)}, "
              f"weak {sum(labels[p['pid']] == 'weak' for p in rows)}")
        print("floor | share of queries that would fire | labelled above | yes | weak | no")
        for fl in FLOORS:
            above = [labels[p["pid"]] for p in rows if p["raw"] >= fl]
            share = sum(x >= fl for x in allraw) / len(allraw)
            print(f"{fl:.3f} | {share:.3f} | {len(above)} | {above.count('yes')} | {above.count('weak')} "
                  f"| {above.count('no')}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "sheet":
        sheet(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        score(Path(sys.argv[2]))
