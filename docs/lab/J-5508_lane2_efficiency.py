"""J-5508 (I-0190, D-0987): read-only Lane 2 measurement. Works on COPIES in argv[1]; writes only there."""
import sys, json, time, shutil, statistics, collections
from pathlib import Path
sys.path.insert(0, "C:/Nascence")
from core import lane2 as L
tmp = Path(sys.argv[1]); tmp.mkdir(parents=True, exist_ok=True)
for n in ("lane2_shadow.jsonl", "lane2_store.json", "lane2_hints.json", "lane2_would_ask.jsonl"):
    shutil.copy(L._DATA / n, tmp / n)
L._LOG, L._STATE, L._HINTS, L._LOG_WONDER = (tmp / "lane2_shadow.jsonl", tmp / "lane2_store.json",
                                             tmp / "lane2_hints.json", tmp / "lane2_would_ask.jsonl")
rows = []
for l in L._LOG.open(encoding="utf-8"):
    try: rows.append(json.loads(l))
    except Exception: pass
store = L._load_store(); preds = store["prediction"]; t0 = preds[0]["ts"]
win = [r for r in rows if r.get("ts", 0) >= t0]
ticks = [r for r in win if r.get("kind") == "tick"]
out = {"window_days": round((win[-1]["ts"] - t0) / 86400, 1), "ticks": len(ticks), "preds": len(preds)}

# 1. head-of-line blocking
asleep, c, blocked_ids = 0.0, collections.Counter(), {}
for r in win:
    if r.get("skip") == "asleep": asleep = r["ts"]
    if r.get("kind") != "tick": continue
    t = r["ts"]
    due = [p for p in preds if p["ts"] < t - 1 and p["due_ts"] <= t and (p.get("judged_ts") is None or p["judged_ts"] >= t - 1)]
    c["due_0" if not due else "due_1" if len(due) == 1 else "due_2plus"] += 1
    if not due: continue
    per = {"world_fields": r.get("world_fields"), "world": {"daylight": r.get("daylight")}}
    def state(p):
        j = L._prediction_judgeability(p, t, r.get("standpoint"), r.get("place"), asleep)
        if j.startswith("matched"):
            if L._prediction_field_ok(p["expect"], per): return "judge"
            return "expire" if t > p["due_ts"] + L._GRACE_S else "wait"
        return "wait" if j == "waiting" else "expire"
    if state(due[0]) != "wait": continue
    c["head_waiting"] += 1
    behind = [(i, state(p)) for i, p in enumerate(due[1:], 1)]
    if any(s == "judge" for _, s in behind):
        c["judgeable_behind_waiting_head"] += 1
        for i, s in behind:
            if s == "judge": blocked_ids[due[i]["ts"]] = due[i]
    if any(s == "expire" for _, s in behind): c["expirable_behind_waiting_head"] += 1
out["queue"] = dict(c)
out["blocked_preds_final"] = dict(collections.Counter(f'{p.get("verdict")}/{p.get("judged_how")}' for p in blocked_ids.values()))

# 3. dropped saves
stored = {(p["ts"], p["expect"]) for p in preds}
skipped = [r for r in win if r.get("skip") in ("pending-cap", "trivial-excluded")]
def gated(r):
    return (not r.get("expect_next") or r.get("expect_is_question") or r.get("expect_is_plan") or r.get("heard_steady_sound")
            or any(abs(s["ts"] - r["ts"]) < 90 and str(r["expect_next"]).startswith(s.get("expect", "\0")) for s in skipped if s["skip"] == "trivial-excluded")
            or any(abs(s["ts"] - r["ts"]) < 90 for s in skipped if s["skip"] == "pending-cap"))
elig = [r for r in ticks if r["ts"] > t0 and not gated(r)]
miss = [r for r in elig if (r["ts"], r["expect_next"]) not in stored]
final = ("held", "broke", "unsettled", "cannot_tell", "unjudgeable")
je = collections.Counter((r["judged_expect"], r.get("judged_pred_place")) for r in win if r.get("judged_expect") and r.get("prior_verdict") in final)
have = collections.Counter((p["expect"], p.get("place")) for p in preds if p.get("verdict"))
anyp = collections.Counter((p["expect"], p.get("place")) for p in preds)
relost = {k: n - have[k] for k, n in je.items() if anyp[k] and n > have[k]}
H = L._load_hints(); n = collections.Counter(r.get("kind") for r in rows)
out["saves"] = {"eligible_expects": len(elig), "missing_from_store": len(miss), "miss_samples": [(r["ts"], r["expect_next"][:60]) for r in miss[:5]],
    "closures_logged_beyond_store": sum(relost.values()),
    "hint_pushed_log_vs_file": [n["hint_pushed"], H.get("pushed_total")], "hint_consumed_log_vs_file": [n["hint_consumed"], H.get("consumed_total")],
    "hint_expired_log_vs_file": [n["hint_expired"], H.get("expired_total")]}

# 2/4. timings (ms, median / max of 9)
def tm(f, k=9):
    v = []
    for _ in range(k):
        a = time.perf_counter(); f(); v.append((time.perf_counter() - a) * 1000)
    return [round(statistics.median(v), 1), round(max(v), 1)]
pc = {"world_fields": ticks[-1].get("world_fields")}
out["ms"] = {"_load_store": tm(L._load_store), "_save_store": tm(lambda: L._save_store(L._load_store())),
    "_consolidate_knowledge": tm(lambda: L._consolidate_knowledge(store)), "_wonder_recent_rows": tm(L._wonder_recent_rows),
    "_wonder_asks_today": tm(lambda: L._wonder_asks_today(time.time())), "_latest_tick_row": tm(L._latest_tick_row),
    "_canon_topic_fields": tm(L._canon_topic_fields), "status": tm(L.status)}
print(json.dumps(out, indent=1))
(Path("C:/Nascence/docs/lab/J-5508_data/result.json")).write_text(json.dumps(out, indent=1), encoding="utf-8")
