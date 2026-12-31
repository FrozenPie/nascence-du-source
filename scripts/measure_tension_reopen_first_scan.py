"""READ-ONLY measurement (J-5394 follow-up): what the `tension_reopen` switch would do on the FIRST subconscious scan.

Replays, on in-memory copies, the scan path of nodes/subconscious_node.py: get_shadow_events(limit=300) ->
_cluster_events (connected components, cosine >= 0.55, clusters of >= 3) -> _update_tensions (first tension whose
stored centroid has dot >= 0.70 with the cluster centroid) -> core.tension_reopen.reopen_on_return conditions.
No embedder is needed: shadow_events rows carry their embedding and tensions carry their centroid.
Opens the DB with mode=ro. Writes only to the --out path (a scratch file). Imports nothing from core/ or nodes/.

J-5403 (F-6319) adds the tightened rule beside the first one, so one run prints before and after:
  rule 1 (J-5394, retired): a cluster matched to a resolved tension holds one of my own later uncredited
                   `unresolved_thought` events.
  rule 2 (J-5403, core.tension_reopen.reopen_from_window): the tension kept `resolved_centroid` at its close; each
                   of my later uncredited window thoughts goes to the one resolved tension whose reference it
                   matches best with cosine >= --thought-sim; a tension with >= --min-thoughts of them reopens.
                   No cluster step.
No tension resolved before the switch carries `resolved_centroid`, so rule 2 as shipped reopens none of them. To see
whether rule 2 discriminates, the reference is REBUILT here for tensions the panel closed: the mean vector of the
shadow events the panel credited at that close (resolution_events rows within 10 minutes after `resolved_ts` whose
encounter_similarity equals the tension's `resolution_sim`). Those were the tension's members at the close. Tensions
closed by the scan's proportional rule leave no such trace and get no rebuilt reference.
Also printed: the cluster-gated form of rule 2 (what a threshold alone on the old path would have done), which is why
the cluster step was dropped.

usage: python scripts/measure_tension_reopen_first_scan.py --out <scratch.json> [--root C:/Nascence]
"""
import argparse
import copy
import json
import sqlite3
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CLUSTER_SIM = 0.55
MATCH_SIM = 0.70
OWN = "unresolved_thought"


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * (len(xs) - 1) + 0.5))] if xs else None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=300)
    ap.add_argument("--root", default=str(ROOT), help="tree whose data/ is read (a worktree has no data/)")
    ap.add_argument("--thought-sim", type=float, default=0.70)
    ap.add_argument("--min-thoughts", type=int, default=2)
    a = ap.parse_args()
    now = time.time()
    STATE = Path(a.root) / "data" / "subconscious_state.json"
    DB = Path(a.root) / "data" / "memory" / "nascence.db"

    state = json.loads(STATE.read_text(encoding="utf-8"))
    tensions = copy.deepcopy(state.get("tensions", []))
    resolved = [t for t in tensions if t.get("resolved")]
    with_ts = [t for t in resolved if t.get("resolved_ts") is not None]
    ages_all = [(now - float(t["resolved_ts"])) / 3600 for t in with_ts]

    conn = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT event_id, timestamp, source, rejected_draft, embedding FROM shadow_events "
        "ORDER BY timestamp DESC LIMIT ?", (a.limit,)).fetchall()
    res_ids = {r[0] for r in conn.execute("SELECT DISTINCT shadow_event_id FROM resolution_events")}
    src_counts = {}
    for r in conn.execute("SELECT source, COUNT(*) FROM shadow_events GROUP BY source"):
        src_counts[r[0]] = r[1]
    # J-5403: rebuild the reference (centroid at the close) for tensions the panel closed
    rebuilt = {}
    for t in resolved:
        if not t.get("resolving_thought_id") or t.get("resolved_ts") is None or t.get("resolution_sim") is None:
            continue
        rts = float(t["resolved_ts"])
        vs = [np.frombuffer(r[0], dtype=np.float32) for r in conn.execute(
            "SELECT s.embedding FROM resolution_events r JOIN shadow_events s ON s.event_id = r.shadow_event_id "
            "WHERE r.timestamp BETWEEN ? AND ? AND ABS(r.encounter_similarity - ?) < 0.0002",
            (rts - 2, rts + 600, float(t["resolution_sim"]))) if r[0]]
        if vs:
            c = np.mean(vs, axis=0)
            rebuilt[t.get("id")] = c / (np.linalg.norm(c) + 1e-9)
    conn.close()
    stored_ref = {t.get("id"): np.array(t["resolved_centroid"], dtype=np.float32)
                  for t in resolved if t.get("resolved_centroid")}

    events = [{"event_id": r["event_id"], "timestamp": r["timestamp"], "source": r["source"],
               "text": r["rejected_draft"] or "", "vec": np.frombuffer(r["embedding"], dtype=np.float32)}
              for r in rows if r["embedding"]]
    n = len(events)
    assigned = [-1] * n
    cid = 0
    for i in range(n):
        if assigned[i] != -1:
            continue
        assigned[i] = cid
        for j in range(i + 1, n):
            if assigned[j] == -1 and float(np.dot(events[i]["vec"], events[j]["vec"])) >= CLUSTER_SIM:
                assigned[j] = cid
        cid += 1
    groups = {}
    for idx, ev in enumerate(events):
        groups.setdefault(assigned[idx], []).append(ev)
    clusters = []
    for members in groups.values():
        if len(members) < 3:
            continue
        members.sort(key=lambda e: e["timestamp"])
        c = np.mean([m["vec"] for m in members], axis=0)
        c = c / (np.linalg.norm(c) + 1e-9)
        clusters.append({"members": members, "centroid": c})

    # ── rule 2 kept behind the cluster step (NOT shipped; shown to explain why the cluster step was dropped) ──────────────────
    def cos(u, v):
        d = float(np.linalg.norm(u)) * float(np.linalg.norm(v))
        return float(np.dot(u, v)) / d if d > 0 and len(u) == len(v) else 0.0

    def replay_rule2(refs, sim_min, k_min, detail=False):
        ts2 = copy.deepcopy(state.get("tensions", []))
        out, seen_ref = [], set()
        for cl in clusters:
            m = None
            for t in ts2:
                sc = np.array(t.get("centroid", []), dtype=np.float32)
                if len(sc) == len(cl["centroid"]) and float(np.dot(sc, cl["centroid"])) >= MATCH_SIM:
                    m = t
                    break
            if m is None:
                continue
            ref = refs.get(m.get("id"))
            if m.get("resolved") and m.get("resolved_ts") is not None and ref is not None:
                seen_ref.add(m.get("id"))
                rts = float(m["resolved_ts"])
                own = sorted((x for x in cl["members"] if float(x["timestamp"] or 0) > rts
                              and x["event_id"] not in res_ids and x["source"] == OWN), key=lambda x: x["timestamp"])
                ok = [(x, cos(x["vec"], ref)) for x in own]
                ok = [(x, s) for x, s in ok if s >= sim_min]
                if len(ok) >= k_min:
                    row = {"tension_id": m.get("id"), "label": m.get("label", ""),
                           "resolved_age_h": round((now - rts) / 3600, 1), "cluster_size": len(cl["members"]),
                           "n_own_later": len(own), "n_passing": len(ok)}
                    if detail:
                        row["resolution_thought"] = m.get("resolution_thought")
                        row["thoughts"] = [{"sim": round(s, 3), "text": x["text"]} for x, s in ok]
                    out.append(row)
                    m["resolved"] = False
                    m["reopened_ts"] = now
            m["centroid"] = cl["centroid"].tolist()
            ids = [x["event_id"] for x in cl["members"]]
            if ids and sum(1 for i in ids if i in res_ids) / len(ids) >= 0.5 and not m.get("reopened_ts"):
                m["resolved"] = True
        return out, seen_ref

    shipped, _ = replay_rule2(stored_ref, a.thought_sim, a.min_thoughts)
    with_rebuilt, cluster_with_ref = replay_rule2(rebuilt, a.thought_sim, a.min_thoughts, detail=True)
    grid = {f"sim>={s:.2f},k>={k}": len({r["tension_id"] for r in replay_rule2(rebuilt, s, k)[0]})
            for s in (0.55, 0.60, 0.65, 0.70, 0.75, 0.80) for k in (1, 2, 3)}
    # the same test with the cluster step left out: any of my later uncredited window thoughts against the reference
    own_ev = [e for e in events if e["source"] == OWN and e["event_id"] not in res_ids]
    pair_sims, free = [], {}
    for t in resolved:
        ref = rebuilt.get(t.get("id"))
        if ref is None:
            continue
        ss = [cos(e["vec"], ref) for e in own_ev if float(e["timestamp"] or 0) > float(t["resolved_ts"])]
        pair_sims += ss
        free[t.get("id")] = ss
    free_grid = {f"sim>={s:.2f},k>={k}": sum(1 for ss in free.values() if sum(1 for x in ss if x >= s) >= k)
                 for s in (0.55, 0.60, 0.65, 0.70, 0.75, 0.80) for k in (1, 2, 3)}

    # rule 2 as core.tension_reopen.reopen_from_window applies it: each thought goes to the ONE resolved tension
    # whose reference it matches best (as the resolve side closes at most one tension per thought)
    def window_rule(refs, sim_min, k_min):
        got = {}
        by_id = {t.get("id"): t for t in resolved}
        for e in own_ev:
            best, best_s = None, sim_min
            for tid, ref in refs.items():
                t = by_id.get(tid)
                if t is None or float(e["timestamp"] or 0) <= float(t["resolved_ts"]):
                    continue
                sc = cos(e["vec"], ref)
                if sc >= best_s:
                    best, best_s = tid, sc
            if best is not None:
                got.setdefault(best, []).append((e, best_s))
        return [{"tension_id": tid, "label": by_id[tid].get("label", ""),
                 "resolved_age_h": round((now - float(by_id[tid]["resolved_ts"])) / 3600, 1),
                 "resolution_thought": by_id[tid].get("resolution_thought"), "n_passing": len(v),
                 "thoughts": [{"sim": round(sc, 3), "text": e["text"]} for e, sc in sorted(v, key=lambda z: -z[1])]}
                for tid, v in got.items() if len(v) >= k_min]

    win_shipped = window_rule(stored_ref, a.thought_sim, a.min_thoughts)
    win_rebuilt = window_rule(rebuilt, a.thought_sim, a.min_thoughts)
    win_grid = {f"sim>={sm:.2f},k>={k}": len(window_rule(rebuilt, sm, k))
                for sm in (0.55, 0.60, 0.65, 0.70, 0.75, 0.80) for k in (1, 2, 3)}
    drift = [cos(np.array(t["centroid"], dtype=np.float32), rebuilt[t.get("id")])
             for t in resolved if t.get("id") in rebuilt and len(t.get("centroid") or []) == 384]

    matched_n = matched_resolved = 0
    no_later = no_own = 0
    reopens = []
    upper_bound_ids = set()   # resolved tension matched by >=1 cluster holding an own event (any time)
    for cl in clusters:
        m = None
        sim = 0.0
        for t in tensions:
            sc = np.array(t.get("centroid", []), dtype=np.float32)
            if len(sc) == len(cl["centroid"]):
                sim = float(np.dot(sc, cl["centroid"]))
                if sim >= MATCH_SIM:
                    m = t
                    break
        if m is None:
            continue
        matched_n += 1
        was_resolved = bool(m.get("resolved"))
        if was_resolved:
            matched_resolved += 1
            if any(x["source"] == OWN for x in cl["members"]):
                upper_bound_ids.add(m.get("id"))
            rts = m.get("resolved_ts")
            if rts is not None:
                rts = float(rts)
                later = [x for x in cl["members"] if float(x["timestamp"] or 0) > rts and x["event_id"] not in res_ids]
                own = sorted((x for x in later if x["source"] == OWN), key=lambda x: x["timestamp"])
                if not later:
                    no_later += 1
                elif not own:
                    no_own += 1
                else:
                    reopens.append({
                        "tension_id": m.get("id"), "label": m.get("label", ""), "sim": round(sim, 3),
                        "resolved_ts": rts, "resolved_age_h": round((now - rts) / 3600, 1),
                        "resolution_thought": m.get("resolution_thought"),
                        "n_own_later": len(own), "cluster_size": len(cl["members"]),
                        "gap_h": round((own[-1]["timestamp"] - rts) / 3600, 1),
                        "reopening_thought_id": own[-1]["event_id"], "reopening_thought": own[-1]["text"],
                    })
                    m["resolved"] = False            # as reopen_on_return does; later clusters see it open
                    m["reopened_ts"] = now
        # the scan then rewrites the centroid and member ids of the matched tension
        m["centroid"] = cl["centroid"].tolist()
        ids = [x["event_id"] for x in cl["members"]]
        is_res = bool(ids) and sum(1 for i in ids if i in res_ids) / len(ids) >= 0.5
        if is_res and not m.get("reopened_ts"):
            m["resolved"] = True
            if m.get("resolved_ts") is None:
                m["resolved_ts"] = now

    ages = [r["resolved_age_h"] for r in reopens]
    ev_ts = [e["timestamp"] for e in events]
    summary = {
        "now": now,
        "state_mtime": STATE.stat().st_mtime,
        "active_tensions": len(tensions),
        "resolved_active": len(resolved),
        "resolved_with_ts": len(with_ts),
        "resolved_age_h_all": {"min": round(min(ages_all), 1) if ages_all else None, "p50": pct(ages_all, .5),
                               "max": round(max(ages_all), 1) if ages_all else None},
        "resolved_older_than_3d": sum(1 for x in ages_all if x > 72),
        "shadow_source_counts_all": src_counts,
        "window_events": n,
        "window_span_h": round((max(ev_ts) - min(ev_ts)) / 3600, 1) if ev_ts else None,
        "window_newest_age_h": round((now - max(ev_ts)) / 3600, 1) if ev_ts else None,
        "window_own_events": sum(1 for e in events if e["source"] == OWN),
        "window_events_with_resolution_event": sum(1 for e in events if e["event_id"] in res_ids),
        "clusters_ge3": len(clusters),
        "clusters_matched_a_tension": matched_n,
        "clusters_matched_a_resolved_tension": matched_resolved,
        "matched_resolved_but_no_later_uncredited_member": no_later,
        "matched_resolved_later_members_not_own": no_own,
        "upper_bound_resolved_tensions_with_own_event_in_cluster": len(upper_bound_ids),
        "first_scan_reopens": len(reopens),
        "distinct_tensions_reopened": len({r["tension_id"] for r in reopens}),
        "rule2": {
            "thought_sim": a.thought_sim, "min_thoughts": a.min_thoughts,
            "resolved_with_stored_reference": len(stored_ref),
            "as_shipped_first_scan_reopens": len(win_shipped),
            "resolved_closed_by_panel": sum(1 for t in resolved if t.get("resolving_thought_id")),
            "resolved_with_rebuilt_reference": len(rebuilt),
            "with_rebuilt_reference_reopens": len(win_rebuilt),
            "grid_with_rebuilt_reference_reopens": win_grid,
            "cluster_gated_form_not_shipped": {
                "stored_reference_reopens": len({r["tension_id"] for r in shipped}),
                "rule1_reopens_among_rebuilt": len({r["tension_id"] for r in reopens if r["tension_id"] in rebuilt}),
                "rebuilt_tensions_matched_by_a_cluster": len(cluster_with_ref),
                "with_rebuilt_reference_reopens": len({r["tension_id"] for r in with_rebuilt}),
                "grid_distinct_reopens": grid,
            },
            "no_cluster_step_pairs": len(pair_sims),
            "no_cluster_step_pair_sim": {"p50": pct(pair_sims, .5), "p90": pct(pair_sims, .9),
                                         "p99": pct(pair_sims, .99), "max": max(pair_sims) if pair_sims else None},
            "grid_no_cluster_step_tensions_passing": free_grid,
            "centroid_now_vs_at_close_cosine": {"min": min(drift) if drift else None, "p25": pct(drift, .25),
                                                "p50": pct(drift, .5), "below_0.70": sum(1 for x in drift if x < 0.70),
                                                "n": len(drift)},
        },
        "reopen_resolved_age_h": {"min": min(ages) if ages else None, "p50": pct(ages, .5),
                                  "max": max(ages) if ages else None},
        "reopen_age_buckets": {"<1h": sum(1 for x in ages if x < 1), "1-24h": sum(1 for x in ages if 1 <= x < 24),
                               "1-3d": sum(1 for x in ages if 24 <= x < 72), ">3d": sum(1 for x in ages if x >= 72)},
    }
    Path(a.out).write_text(json.dumps({"summary": summary, "reopens": reopens, "rule2_reopens_rebuilt": win_rebuilt},
                                      ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
