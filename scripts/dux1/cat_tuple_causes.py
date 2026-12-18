"""DuX1 cat tuple lab: why the tom-only proposals of cat_tuple_v1 fail, and what the grey-only rows hold
(lab only; read-only; no model call).

  python scripts/dux1/cat_tuple_causes.py [cache.json]

Counts only, written to docs/lab/dux1_cat_tuple_data/causes.json. The text tests are plain word patterns over the
text the referent ledger kept (it cuts at 120 characters, some readers at 70), so they are a floor, not a reading.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cat_tuple_join as TJ          # noqa: E402
import cat_tuple_sources as TS       # noqa: E402

OUT = os.path.join(TS.CS.REPO, "docs", "lab", "dux1_cat_tuple_data")
W = r"(?<![a-z-])(?:%s)(?![a-z-])"
ANY_CAT = re.compile(W % "cat|cats|kitten|stray|moggy|puss|tomcat", re.I)      # core/cat_referent.py:58
CAT_NOUN = re.compile(W % "cat|cats|kitten|moggy|puss|tomcat", re.I)           # the same without "stray"
NOT_A_MOMENT = re.compile(r"^\s*(?:\[my study note|\[active imagination|\[gist|q:)", re.I)
BOOK_OR_GENERAL = re.compile(r"our cats|persian|maltese|proverb|study note|feline|cat book|book (?:on|about) cats|"
                             r"\bcats\b|\ba cat\b|any cat|every cat", re.I)
HER = re.compile(r"\b(?:she|her|hers)\b", re.I)
LISTED = set().union(*TJ.VISIBLE.values())


def text_counts(rows):
    seen, repeats = {}, 0
    for r in sorted(rows, key=lambda r: r["ts"]):
        k = r["text"][:60].lower()
        repeats += k in seen and r["ts"] - seen[k] < 10
        seen[k] = r["ts"]
    hit = lambda rx: sum(1 for r in rows if rx.search(r["text"]))             # noqa: E731
    return {"rows": len(rows), "kept_text_names_a_cat": hit(CAT_NOUN), "kept_text_any_cat_word": hit(ANY_CAT),
            "kept_text_names_no_cat": len(rows) - hit(ANY_CAT), "study_note_imagination_gist_or_question": hit(NOT_A_MOMENT),
            "book_or_cats_in_general_words": hit(BOOK_OR_GENERAL), "she_or_her_in_kept_text": hit(HER),
            "same_text_logged_again_within_10s": repeats, "distinct_texts_by_first_60_chars": len(seen),
            "text_cut_at_70_or_less": sum(1 for r in rows if len(r["text"]) <= 70)}


def main(cache=None, out=OUT):
    src = TS.load(cache) if cache and os.path.exists(cache) else TS.extract()
    idx = TJ.Index(src)
    unsaid = [r for r in TJ.assign(src, idx) if r["said"] is None]
    tom = [r for r in unsaid if r["cat"] == TJ.TOM]
    grey = [r for r in unsaid if r["cat"] == TJ.GREY]
    tup = src["tuples"]
    first = src["tom_ledger"]["first_ts"]
    flag_only = [r for r in tom if r["tom"] == ["distant_cat_recent"]]
    # the same join with the far-shape label left out of the tom's reach
    no_flag = {}
    for r in unsaid:
        t = [w for w in r["tom"] if w != "distant_cat_recent"]
        k = "either" if r["grey"] and t else "one_grey" if r["grey"] else "one_tom" if t else r["verdict"] \
            if r["verdict"] == "unlabelled" else "neither"
        no_flag[k] = no_flag.get(k, 0) + 1
    res = {
        "tom_only": dict(text_counts(tom), **{
            "reach_reasons": _count(",".join(r["tom"]) for r in tom),
            "rest_on_distant_cat_recent_alone": len(flag_only),
            "tom_on_a_visit_inside_the_900s_window": sum(1 for r in tom if any(a <= r["ts"] and b >= r["ts"] - 900
                                                                               for a, b, _w in idx.visits)),
            "his_place": _count(r["place"] for r in tom),
            "grey_at_a_spot_the_visibility_table_does_not_list": sum(1 for r in tom if r["grey_at"] not in LISTED),
            "grey_unlisted_spots": _count(r["grey_at"] for r in tom if r["grey_at"] not in LISTED),
            "grey_at_a_listed_spot_seen_from_another_place": sum(1 for r in tom if r["grey_at"] in LISTED),
            "grey_state_unknown": sum(1 for r in tom if r["grey_at"] is None),
            "before_the_toms_first_ledger_row": sum(1 for r in tom if r["ts"] < first)}),
        "grey_only": text_counts(grey),
        "far_shape_label": {"tuples": len(tup), "true": sum(1 for t in tup if t["distant"]),
                            "share": round(sum(1 for t in tup if t["distant"]) / float(len(tup)), 4),
                            "by_place": {p: [sum(1 for t in tup if t["place"] == p and t["distant"]),
                                             sum(1 for t in tup if t["place"] == p)] for p in sorted(TJ.VISIBLE)},
                            "label_window_s": 3600, "rule_window_s": TJ.RULE["params"]["tail_s"]},
        "tom_world": {"visits": len(idx.visits), "visit_seconds": round(sum(b - a for a, b, _w in idx.visits)),
                      "seen_events": sum(1 for e in idx.events if e[2] == "seen"),
                      "yowl_bouts": sum(1 for e in idx.events if e[2] == "yowl"),
                      "seen_close": src["tom_state"].get("seen_close"), "first_ledger_ts": first},
        "same_join_without_the_far_shape_label": no_flag}
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "causes.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, ensure_ascii=False, sort_keys=True)
    return res


def _count(it):
    out = {}
    for x in it:
        out[str(x)] = out.get(str(x), 0) + 1
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(main(sys.argv[1] if len(sys.argv) > 1 else None), indent=1, ensure_ascii=False))
