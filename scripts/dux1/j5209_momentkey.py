"""J-5209: is fragment_context.moment_ts an exact key to a moments.jsonl row, given the 0.1 s rounding at core/moment.py:126?
Read-only: moments.jsonl (live file, Du stopped) and fragment_context / memory_fragments from a DB COPY. Usage:
python j5209_momentkey.py DB_COPY_FILE RESULT_JSON. Prints counts only. Everything here is measurement of stored values; the reading
of what the numbers mean is inference and is labelled so in the report."""
import collections, json, os, sqlite3, sys, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
DB, RES = sys.argv[1], sys.argv[2]
MOM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "moments.jsonl")


def norm(s):
    return " ".join(unicodedata.normalize("NFC", s or "").split())


ts_rows = collections.defaultdict(list)       # ts -> [(line, thought_norm)]
n = 0
with open(MOM, encoding="utf-8") as f:
    for line_no, line in enumerate(f, 1):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        n += 1
        ts_rows[r["ts"]].append((line_no, norm(r.get("thought"))))
R = {"moments_rows": n, "moments_distinct_ts": len(ts_rows), "moments_ts_shared_by_2_plus_rows": sum(1 for v in ts_rows.values() if len(v) > 1),
     "moments_rows_in_shared_ts": sum(len(v) for v in ts_rows.values() if len(v) > 1),
     "moments_ts_not_on_0.1_grid": sum(1 for t in ts_rows if round(t, 1) != t)}
conn = sqlite3.connect("file:%s?mode=ro" % DB.replace("\\", "/"), uri=True)
rows = conn.execute("SELECT c.fragment_id, c.moment_ts, c.own_moment_ts, f.origin, f.content, f.timestamp FROM fragment_context c "
                    "LEFT JOIN memory_fragments f ON f.fragment_id = c.fragment_id").fetchall()
conn.close()
R["fragment_context_rows"] = len(rows)
sortedts = sorted(ts_rows)
import bisect


def near(v, tol=0.15):
    i = bisect.bisect_left(sortedts, v - tol)
    return [t for t in sortedts[i:i + 4] if abs(t - v) <= tol]


def analyse(col, idx):
    vals = [(r[0], r[idx], r) for r in rows if r[idx] is not None]
    distinct = {v for _, v, _ in vals}
    exact = {v for v in distinct if v in ts_rows}
    unique = {v for v in exact if len(ts_rows[v]) == 1}
    miss = distinct - exact
    nearmiss = {v for v in miss if near(v)}
    same_text = diff_text = no_frag = 0
    by_origin = collections.Counter()
    for fid, v, r in vals:
        if v not in ts_rows or r[4] is None:
            no_frag += 1
            continue
        fc = norm(r[4])
        th = [t for _, t in ts_rows[v]]
        same = any(t and (fc == t or (len(t) >= 20 and fc.startswith(t))) for t in th)
        if same:
            same_text += 1
            by_origin[(r[3], "same")] += 1
        else:
            diff_text += 1
            by_origin[(r[3], "stored_during")] += 1
    return {"rows": len(vals), "distinct_values": len(distinct), "exact_match_distinct": len(exact), "exact_match_rows": sum(1 for _, v, _ in vals if v in exact),
            "unique_row_match_distinct": len(unique), "no_exact_match_distinct": len(miss), "no_exact_but_within_0.15s_distinct": len(nearmiss),
            "rows_whose_fragment_text_is_the_matched_moment_thought": same_text, "rows_whose_text_is_not_that_thought": diff_text,
            "rows_unmatched_or_no_fragment": no_frag,
            "top_origins": [(list(k), c) for k, c in by_origin.most_common(8)]}, exact


R["own_moment_ts"], own_exact = analyse("own_moment_ts", 2)
R["moment_ts"], mom_exact = analyse("moment_ts", 1)
both = [(r[1], r[2]) for r in rows if r[1] is not None and r[2] is not None]
R["rows_with_both_keys"] = len(both)
R["rows_both_keys_equal"] = sum(1 for a, b in both if a == b)
R["rows_only_moment_ts"] = sum(1 for r in rows if r[1] is not None and r[2] is None)
R["rows_only_own_moment_ts"] = sum(1 for r in rows if r[1] is None and r[2] is not None)
R["rows_neither"] = sum(1 for r in rows if r[1] is None and r[2] is None)
R["moments_joined_by_own_moment_ts"] = len(own_exact)
R["moments_joined_by_moment_ts"] = len(mom_exact)
R["moments_joined_by_moment_ts_beyond_own"] = len(mom_exact - own_exact)
R["moments_joined_by_either"] = len(mom_exact | own_exact)
R["moments_not_joined_by_either"] = len(ts_rows) - len(mom_exact | own_exact)
# the older moments: what share of moments (distinct ts) has a key from a fragment at all
R["share_of_moment_ts_values_joined_by_either_pct"] = round(100.0 * len(mom_exact | own_exact) / len(ts_rows), 2)
json.dump(R, open(RES, "w"), indent=1)
print(json.dumps(R, indent=1))
