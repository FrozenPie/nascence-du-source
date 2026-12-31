"""J-6709 offline replay (read-only): how often would a new tension have matched an archived one?

  python scripts/j6709_tension_revival_replay.py --data C:/Nascence/data --out pairs.jsonl

Every tension on file (archive and active list) is taken as a "new" one and compared with the rows that had ALREADY been
archived before its first event (strict: the whole cluster is later than the putting-away). The formation time itself is
not stored, so this undercounts matches against rows archived during the cluster's own span. Embeddings are the stored
centroids; no model call. Writes only --out.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import tension_revival_shadow as trv  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    data = Path(a.data)
    rows, mat = trv.load_archive(data / "tensions_archive.jsonl")
    with open(data / "tensions_archive.jsonl", encoding="utf-8") as f:
        cands = [json.loads(line) for line in f if line.strip()]
    state = json.loads((data / "subconscious_state.json").read_text(encoding="utf-8"))
    cands += state.get("tensions", [])
    first_archived = min(r.get("_demoted_ts") or 9e12 for r in rows)
    pairs, eligible = [], 0
    for c in cands:
        if not c.get("centroid") or c.get("first_ts", 0) <= first_archived:
            continue
        eligible += 1
        hit = trv.best_match(c["centroid"], rows, mat, before_ts=c["first_ts"])
        if hit:
            old, sim, n_above = hit
            pairs.append({"new_label": c.get("label"), "archived_label": old.get("label"), "similarity": round(sim, 4),
                          "n_above": n_above, "count": old.get("count"), "why": old.get("_demoted_why"),
                          "attempts": len(old.get("resolution_attempts") or []), "archived_id": old.get("id"),
                          "shared": len(set(c.get("member_event_ids") or []) & set(old.get("member_event_ids") or []))})
    Path(a.out).write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in pairs), encoding="utf-8")
    sims = sorted(p["similarity"] for p in pairs)
    print(f"archived={len(rows)} candidates={len(cands)} eligible={eligible} matched={len(pairs)}")
    if pairs:
        print("sim quartiles", [sims[len(sims) * k // 4] for k in (0, 1, 2, 3)], sims[-1])
        for t in (0.75, 0.8, 0.85, 0.9, 0.95):
            print(f"  >= {t}: {sum(s >= t for s in sims)}")
        print("why", Counter(p["why"] for p in pairs), "with shared events", sum(p["shared"] > 0 for p in pairs))
        print("with attempts", sum(p["attempts"] > 0 for p in pairs), "distinct archived", len({p['archived_id'] for p in pairs}),
              "identical label", sum(p["new_label"] == p["archived_label"] for p in pairs))


if __name__ == "__main__":
    main()
