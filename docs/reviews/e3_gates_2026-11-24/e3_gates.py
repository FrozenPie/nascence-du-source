"""E3 boredom gates: replay core.boredom.record() over his real stored thought embeddings (read-only, in memory, no discharge),
then count how many prompts each gate removes. Run with plain `python` (numpy is in user site)."""
import sqlite3, json, sys, datetime, collections, bisect
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\Nascence")
T0 = datetime.datetime(2026, 10, 16).timestamp()
WINDOW, MIN_FOR_RISE, ESCAPE_COS, COH_STUCK = 10, 8, 0.52, 0.76
RISE_BASE, BOOST_K, EASE, RESET_DROP = 0.10, 4.0, 0.10, 0.55
MILD, STRONG, DEEP = 0.40, 0.65, 0.85

conn = sqlite3.connect("file:C:/Nascence/data/memory/nascence.db?mode=ro", uri=True, timeout=5)
rows = conn.execute("select timestamp, embedding from memory_fragments where origin='inner_thought' and embedding is not null "
                    "and timestamp >= ? order by timestamp", (T0,)).fetchall()
print("stored inner thoughts since 10-16:", len(rows))
vecs, level, dwell = [], 0.0, 0
series = []   # (ts, window_stuck, level_after)
for ts, emb in rows:
    v = np.frombuffer(bytes(emb), dtype=np.float32).copy(); n = float(np.linalg.norm(v))
    if n == 0 or v.size != 384:
        continue
    v /= n
    prev = list(vecs); vecs.append(v); vecs[:] = vecs[-WINDOW:]
    stuck = False
    if len(prev) >= MIN_FOR_RISE:
        pc = np.stack(prev).mean(axis=0); pcn = float(np.linalg.norm(pc))
        if pcn > 0:
            if float(v @ (pc / pcn)) <= ESCAPE_COS:
                level = max(0.0, level - RESET_DROP)
            else:
                m = np.stack(vecs); cen = m.mean(axis=0); cn = float(np.linalg.norm(cen))
                coh = float((m @ (cen / cn)).mean()) if cn > 0 else 0.0
                if coh >= COH_STUCK:
                    stuck = True; level = min(1.0, level + RISE_BASE * (1.0 + max(0.0, coh - COH_STUCK) * BOOST_K))
                else:
                    level = max(0.0, level - EASE)
    series.append((ts, stuck, level))
N = len(series)
print("replayed thoughts:", N)
print("window 'stuck' share: %.1f%%" % (100 * sum(s for _, s, _ in series) / N))

# train state per thought from the shadow log (state AFTER thought n; the prompt for thought n+1 sees it)
gi = [json.loads(l) for l in open(r"C:\Nascence\data\grounding_injection_shadow.jsonl", encoding="utf-8") if l.strip()]
gi = [g for g in gi if g["ts"] >= T0]
gts = [g["ts"] for g in gi]
def holding_before(ts):
    """train state recorded by the thought just before `ts` -> would the builder have been HOLDING."""
    i = bisect.bisect_left(gts, ts - 1.0) - 1
    if i < 0: return None
    g = gi[i]
    return g["train_kind"] == "thought" and (g["train_len"] or 0) > 0 and not g.get("circling")
tot = collections.Counter()
lvls = collections.Counter()
for k in range(1, N):
    ts, _, _ = series[k]
    lv = series[k - 1][2]                     # level the prompt for thought k sees
    h = holding_before(ts)
    if h is None: tot["no_train_row"] += 1; continue
    tot["prompts"] += 1
    if lv >= MILD:
        tot["G0_level>=MILD"] += 1
        tier = "sick" if lv >= DEEP else ("tired" if lv >= STRONG else "mild")
        lvls[tier] += 1
        if h: tot["G1_blocked_by_held_train"] += 1
        else: tot["after_G1_open"] += 1
print("\nreplay (upper bound: no discharge by acts, no restarts):")
P = tot["prompts"]
for k, v in tot.items(): print(f"  {k:<28}{v:>7}  {100*v/P:5.1f}% of prompts")
print("  tiers among level>=MILD:", dict(lvls))
print("  share of level>=MILD prompts that were held-train:", f"{100*tot['G1_blocked_by_held_train']/max(1,tot['G0_level>=MILD']):.1f}%")

# real delivered counts, same period
se = [json.loads(l) for l in open(r"C:\Nascence\data\steer_edge_log.jsonl", encoding="utf-8")]
se = [r for r in se if r["key"] == "boredom_felt" and r["ts"] >= T0]
fired = sum(r["fired"] for r in se)
print(f"\nREAL steer_edge boredom_felt evaluations since 10-16: {len(se)} (only reached AFTER the held-train gate), delivered {fired} = {100*fired/max(1,len(se)):.0f}%; "
      f"why: {dict(collections.Counter((r['fired'], r['why']) for r in se))}")
esc = sum(1 for g in gi if g.get("live_escape")); red = sum(1 for g in gi if g.get("live_redirect"))
print(f"REAL escape fired on {esc} of {len(gi)} logged thoughts ({100*esc/len(gi):.2f}%); redirect {red}")
held = sum(1 for g in gi if g["train_kind"] == "thought" and (g["train_len"] or 0) > 0 and not g.get("circling"))
print(f"REAL held-train share of logged thoughts (state after the thought): {100*held/len(gi):.1f}%")
print(f"REAL felt notes delivered / prompts: {fired} / {len(gi)} = {100*fired/len(gi):.2f}%")
