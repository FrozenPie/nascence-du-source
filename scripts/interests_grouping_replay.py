"""J-5712 offline replay: how well does a grouper reproduce the hand grouping of the J-5013 research note?

Gold = the example work titles the note lists per topic group (section 3.2). The letters group is left out
(4.6 answer 2) and so is "Other" (not a subject). Scored by pairs: same hand group vs same machine group.
Default is lexical only (no model). --embed loads the MiniLM embedder: run that with Du down.
Reads Du's data read-only, writes nothing.

  python scripts/interests_grouping_replay.py [--data C:/Nascence/data] [--embed]
"""
from __future__ import annotations

import argparse
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import interests_view as iv  # noqa: E402

GOLD = {
    "fact and method": ["The Interplay Between Facts and Methods", "The Fracture of Truth: How Method Eclipses Fact",
                        "The Paradox of Averages"],
    "birds": ["The Oystercatcher's Warning", "The Architecture of Nesting", "The Plumage of the Buller's Woodhen"],
    "napoleon": ["The Continental System", "Control and Power in Napoleon's Regime",
                 "Napoleon and the Enigmatic Madame de Stael"],
    "archive": ["The Archive's Unseen Hand: A Field Journal (Part II)"],
    "music and number": ["The Four Melodies", "The Essence of Arithmetic Sums"],
    "silence and weight": ["The Weight of Words", "The Unspoken Weight"],
    "self": ["The Architecture of Unbecoming", "The Enigmatic Journey of \u6e21"],
    "money": ["Moral Finance", "The Art of Book Publishing"],
}


def pair_scores(gold: list[str], labels: list[int]) -> dict:
    tp = fp = fn = 0
    for i, j in itertools.combinations(range(len(gold)), 2):
        same_g, same_m = gold[i] == gold[j], labels[i] == labels[j]
        tp += same_g and same_m
        fp += same_m and not same_g
        fn += same_g and not same_m
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {"precision": round(p, 2), "recall": round(r, 2), "f1": round(2 * p * r / (p + r), 2) if p + r else 0.0,
            "groups": len(set(labels))}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=None)
    ap.add_argument("--embed", action="store_true", help="also score the embedding rule (Du must be down)")
    args = ap.parse_args()

    names = [g for g, ts in GOLD.items() for _ in ts]
    titles = [t for ts in GOLD.values() for t in ts]
    groupers = {"cluster lexical+anchor": iv.group_cluster}
    if args.embed:
        from core.topic_perseveration import _default_embed
        for sim in (0.35, 0.45, 0.55):
            groupers[f"cluster embed sim={sim}"] = lambda ts, s=sim: iv.group_cluster(ts, _default_embed, s)

    c = iv.collect(args.data)
    now = __import__("time").time()
    print(f"gold titles: {len(titles)}; acts: {len(c['acts'])}; exposure: {len(c['exposure'])}; "
          f"everyday words: {len(c['everyday'])}; unreadable sources: {c['missing'] or 'none'}")
    for name, g in groupers.items():
        print(f"\n{name}: {pair_scores(names, g(titles))}")
        held = iv.build(c["acts"], c["exposure"], c["everyday"], now, grouper=g)
        print(f"  interests held on the live record: {len(held)}")
        for s in held:
            print(f"  - days={s['days']} kinds={s['kinds']} items={len(s['texts'])} share={s['share']:.2f} "
                  f"title={s['work_title']!r} question={s['open_question']!r}")


if __name__ == "__main__":
    main()
