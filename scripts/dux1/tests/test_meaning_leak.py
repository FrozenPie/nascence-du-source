"""Meaning: the dandelion's observations, hypothesis and fragments are joined by explicit relations or bracket
membership. Leak: as reader `du`, no door question returns a hidden record, a count of hidden records, or a
relation that reveals one. Both run against the real lab volumes."""
import json

from common import C, J, LAB
import door as D

HYP = "hyp:" + C.DANDELION_HYP
BRACKET = "br:script:time_word:" + C.DANDELION_HYP
FORBIDDEN_KEYS = {"seq", "sum", "src", "via", "visibility", "off", "len", "total", "count", "hidden", "built_from"}
FORBIDDEN_TEXT = ("species_ground_truth", "kind_ground_truth", "causal_state", "causal_history")


def _walk(v, strings, keys, dicts):
    if isinstance(v, dict):
        dicts.append(v)
        for k, x in v.items():
            keys.add(k)
            _walk(x, strings, keys, dicts)
    elif isinstance(v, list):
        for x in v:
            _walk(x, strings, keys, dicts)
    elif isinstance(v, str):
        strings.add(v)


def run(t):
    view = J.load_view(LAB)
    lab = D.Door(LAB, "lab")
    du = D.Door(LAB, "du")

    # ---------------- meaning
    ans = lab.evidence_for(HYP, 2, 200)
    by_id = {i["id"]: i for i in ans["items"]}
    hyp = view.current[HYP]
    stated = ["obs:" + s for s in hyp["body"]["supporting_observations"]]
    sup = [o for o in stated if o in by_id and by_id[o]["hop"] == 1 and by_id[o]["link"]["t"] == "SUPPORTS"
           and by_id[o]["link"]["by"] == "du"]
    t.ok("meaning.observations_support_hypothesis", len(stated) > 0 and len(sup) == len(stated),
         "%d of %d source-stated supporting observations reached by a SUPPORTS relation" % (len(sup), len(stated)))
    br = by_id.get(BRACKET)
    brec = (br or {}).get("record", {})
    t.ok("meaning.script_candidate_bracket", br is not None and br["link"]["t"] == "MEMBER_OF"
         and br["link"]["by"] == "script" and br["link"]["status"] == "candidate"
         and brec.get("evidence") == "time window + word match" and brec.get("visibility") == "lab"
         and all(k in brec.get("rule", {}) for k in ("name", "version", "params", "snapshot")),
         "bracket by=script status=candidate, evidence %r, rule pinned" % brec.get("evidence"))
    t0 = hyp["times"]["interpretation"]
    frags = [i for i in ans["items"] if i["id"].startswith("frag:") and i["hop"] == 2 and i["from"] == BRACKET]
    good = [f for f in frags if "dandelion" in f["record"]["body"]["content"].lower()
            and abs(f["record"]["times"]["experienced"] - t0) <= 600]
    before = sum(1 for f in good if f["record"]["times"]["experienced"] <= t0)
    t.ok("meaning.fragments_joined_by_membership", len(frags) > 0 and len(good) == len(frags),
         "%d fragments reached through the bracket, all within 600 s and holding the word (%d before the "
         "hypothesis, %d after)" % (len(frags), before, len(frags) - before))
    members = set(view.members.get(BRACKET, []))
    t.ok("meaning.bracket_holds_all_three_kinds", HYP in members and all(o in members for o in stated)
         and all(f["id"] in members for f in frags), "%d members: hypothesis, %d observations, %d fragments"
         % (len(members), len(stated), len(frags)))
    older = [i for i in ans["items"] if i["link"]["t"] == "SUPERSEDES"]
    t.ok("meaning.revised_hypothesis_chain", len(older) >= 1,
         "%d earlier hypotheses reached by SUPERSEDES within 2 hops" % len(older))

    # ---------------- leak
    declared = {rid for rid, r in view.current.items() if r.get("visibility") != "du"}
    hidden = set(declared)
    for rid, r in view.current.items():
        if view.kind[rid] == "rel" and (r["from"] in declared or r["to"] in declared):
            hidden.add(rid)
        if view.kind[rid] == "member" and r["br"] in declared:
            hidden.add(rid)
    world_n = sum(1 for r in view.current.values() if r.get("by") == "world")
    cand_n = sum(1 for r in view.current.values() if r.get("by") == "script" and r.get("status") == "candidate")
    t.ok("leak.hidden_records_exist", world_n > 0 and cand_n > 0 and len(hidden) > 0,
         "%d hidden records in the volumes (%d by world, %d script candidates)" % (len(hidden), world_n, cand_n))

    nothing = du.get("obj:this_id_does_not_exist")
    same = 0
    for rid in sorted(hidden):
        a = du.get(rid)
        a["args"] = nothing["args"]
        same += (a == nothing)
    t.ok("leak.get_hidden_equals_get_nonexistent", same == len(hidden),
         "%d of %d hidden ids answer exactly like an id that does not exist" % (same, len(hidden)))

    answers = []
    answers.append(du.around(t0, 600, 200))
    times = sorted(r["times"]["experienced"] for r in view.by_type("EXPERIENCE"))
    for x in times[::max(1, len(times) // 25)]:
        answers.append(du.around(x, 3600, 200))
    obs_times = sorted(r["times"]["event"] for r in view.by_type("OBSERVATION"))
    for x in obs_times[::max(1, len(obs_times) // 25)]:
        answers.append(du.around(x, 86400, 200))
    answers.append(du.evidence_for(HYP, 3, 200))
    for o in stated:
        answers.append(du.evidence_for(o, 3, 200))
    for f in frags[:10]:
        answers.append(du.evidence_for(f["id"], 3, 200))
    for bid in [b for b in view.members if b.startswith("br:part_of:")][:10]:
        answers.append(du.evidence_for(bid, 2, 200))
    for word in ("dandelion", "weed", "volunteer_from_seed_bank", "window", "stone", "match"):
        answers.append(du.find_word(word, 200))
    dense = True
    totals = {}
    for vol in view.lines:
        pos, got = 0, 0
        while True:
            a = du.what_changed(vol, pos, 200)
            answers.append(a)
            for i, item in enumerate(a["items"]):
                dense = dense and item["pos"] == pos + i + 1
            got += len(a["items"])
            if not a["truncated"]:
                break
            pos = a["items"][-1]["pos"]
        totals[vol] = got
    expect = {vol: sum(1 for rid, r in view.current.items() if r["_volume"] == vol and rid not in hidden)
              for vol in view.lines}
    hidden_vol = du.what_changed("links", 0, 200)
    no_vol = du.what_changed("no_such_volume", 0, 200)
    hidden_vol["args"] = no_vol["args"]
    t.ok("leak.what_changed_positions_are_dense", dense and totals == expect and hidden_vol == no_vol,
         "Du-side positions have no gaps; returned %s; an all-hidden volume answers like a volume that does "
         "not exist: %s" % (totals, hidden_vol == no_vol))

    for rid in (BRACKET, "obj:garden_plant_dandelion_b443", "space:affect"):
        a = du.evidence_for(rid, 3, 200)
        answers.append(a)
    strings, keys, dicts = set(), set(), []
    _walk([dict(a, args=None) for a in answers], strings, keys, dicts)
    items = sum(len(a["items"]) for a in answers)
    leaked_ids = strings & hidden
    by_world = [d for d in dicts if d.get("by") == "world"]
    cands = [d for d in dicts if d.get("by") == "script" and d.get("status") == "candidate"]
    blob = json.dumps(answers, ensure_ascii=False)
    text_hits = [x for x in FORBIDDEN_TEXT if x in blob]
    t.ok("leak.no_hidden_record_in_any_answer", items > 0 and not leaked_ids and not by_world and not cands,
         "%d answers, %d items: %d hidden ids, %d by-world records, %d script candidates returned"
         % (len(answers), items, len(leaked_ids), len(by_world), len(cands)))
    t.ok("leak.no_count_or_bookkeeping_field", not (keys & FORBIDDEN_KEYS) and not text_hits,
         "forbidden keys seen: %s; hidden-truth field names seen: %s" % (sorted(keys & FORBIDDEN_KEYS), text_hits))

    # the same questions as `lab` do return hidden records, so the checks above are not empty
    lab_strings, lab_keys, lab_dicts = set(), set(), []
    _walk([lab.around(t0, 600, 200), lab.evidence_for(HYP, 2, 200), lab.find_word("dandelion", 200),
           lab.what_changed("links", 0, 50)], lab_strings, lab_keys, lab_dicts)
    t.ok("leak.control_lab_reader_sees_hidden", bool(lab_strings & hidden)
         and any(d.get("by") == "world" for d in lab_dicts),
         "reader lab gets %d hidden ids from four of the same questions" % len(lab_strings & hidden))
    du_ev = du.evidence_for(HYP, 1, 200)
    kinds = sorted({i["link"]["t"] for i in du_ev["items"]})
    t.ok("leak.du_still_reaches_own_evidence", len([i for i in du_ev["items"] if i["link"]["t"] == "SUPPORTS"])
         == len(stated), "reader du reaches the hypothesis's evidence through %s" % kinds)
    lab.close()
    du.close()
