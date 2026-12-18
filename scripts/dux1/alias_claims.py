"""DuX1 alias reading pass, steps 2 to 4: an agent's claims about which factory spellings are one code station
(lab only; nothing in Du reads this; no model call is made here, the reading was done by the agent that wrote the
tables below).

What it writes, and where. The source folder docs/lab/dux1_streams_data is never written. Its three volumes and
manifest are COPIED to docs/lab/dux1_alias_data/volumes, and the claims are appended to the copy's factory_review
volume as one more run (`alias-reading-1`) through journal.run_conversion. They go in that volume, not a fourth one,
because the schema volume gives MAY_BE_SAME, ALIAS, CANONICAL and CHANGES to factory_review (V17, sec 3.4b rule 2).
No existing line is changed: the run only appends, and no FACTORY, CHANGE or symbol-rule claim record gets a revision.

  SAME       (alias id, canonical id, confidence, reason) -> one MAY_BE_SAME/1 assessment (`by: agent`), an ALIAS
             link to the spelling and a CANONICAL link to the record it may be. Never a merge.
  CHANGE_AT  (change id, [factory ids], confidence, reason) -> one CHANGES link per factory (`by: agent`), for a
             change whose factory text no rule could resolve. The reason and confidence sit in the link's body.
  DECLINED   spellings that were read and deliberately left unclaimed, with why.
  DOUBTED    symbol-rule claims this reader does not believe. They are NOT rejected in the output folder (that would
             revise another writer's record); `measure` shows what the count would be without them, in a temp copy.

Evidence rule: a claim needs the same file:line, the same function, the same prompt id, or text in the stream or
census record that says so. Line numbers were checked against the tree the streams were traced on (commit
CHECKED_AT), not the working tree, which has moved since. Resemblance alone is not a claim.
Inside the two frozen giants (`InnerMonologueNode._think`, the orchestrator cycle) "same function" proves nothing,
so there a claim needs overlapping lines.
"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import journal as J              # noqa: E402
import native_streams as N       # noqa: E402

SRC = N.OUT
DATA = os.path.join(N.REPO, "docs", "lab", "dux1_alias_data")
OUT = os.path.join(DATA, "volumes")
RATER = "agent:claude-alias-pass-2026-12-02"
METHOD = "reading"
VIA = "alias_reading/1"
RUN = "alias-reading-1"
CHECKED_AT = "c5a0b6d6"
FAIRLY, SOMEWHAT, UNSURE = "fairly sure", "somewhat sure", "unsure"
CONFIDENCES = (FAIRLY, SOMEWHAT, UNSURE)
P = "fac:"
S = "fac:s:"

SAME = [
    # ---- one function, written two or three ways
    (S + "literal_will_classify_dispatch_dispatch", S + "dispatch_dispatch", FAIRLY,
     "core/dispatch.py:302-338 and :325-327 are both inside def dispatch (266-392); the name says dispatch.dispatch"),
    (S + "literal_will_classify_inside_dispatch_dispatch", S + "dispatch_dispatch", SOMEWHAT,
     "core/dispatch.py:303-310 is the literal_will block of def dispatch; the name says 'inside dispatch.dispatch'"),
    (S + "dispatch_place_busy_gate", S + "dispatch_dispatch", UNSURE,
     "core/dispatch.py:333-338 is a gate block inside def dispatch; S-idle_thought-6 lists it as its own hop"),
    (S + "orchestrator_look_gate", S + "look_gate", FAIRLY, "same lines: core/orchestrator.py:652-676 and :653-676"),
    (S + "orchestrator_keyword_look_gate", S + "look_gate", FAIRLY, "same lines: core/orchestrator.py:653-676"),
    (S + "unsent_letters_delivery", S + "orchestrator_pending_letters", FAIRLY,
     "same lines: core/orchestrator.py:752-765, where state.unsent_letters is filled"),
    (S + "guidance_read_back", S + "relevant_belief_with_id_phrase", FAIRLY,
     "the same three ranges: core/orchestrator.py:1010-1027; core/guidance_learning.py:252-260, :1412-1456"),
    (S + "founder_route", S + "retrieve_founder_memories", SOMEWHAT,
     "both hops cite core/orchestrator.py:1041-1052; the route block there is the call of retrieve_founder_memories"),
    (S + "persist_cycle_join", S + "orchestrator_persist_cycle", FAIRLY,
     "core/orchestrator.py:3352-3364 is inside def _persist_cycle (3317-3379); both names say _persist_cycle"),
    (S + "consolidation_curiosity_feeds", S + "orchestrator_persist_cycle", SOMEWHAT,
     "core/orchestrator.py:3370-3378 is the tail of def _persist_cycle; S-conversation-5 lists it as its own hop"),
    (S + "core_wandering_perceive", S + "wandering_perceive", FAIRLY,
     "same function and lines: core/wandering.py:111-116, def perceive"),
    (S + "core_wandering_render", S + "wandering_render_the_trail", FAIRLY,
     "same function and lines: core/wandering.py:453-487, def render"),
    (S + "sensorium_look", S + "core_sensorium_look", FAIRLY,
     "the hop is named sensorium.look and cites its call at nodes/inner_monologue_node.py:6882 (_room.look); "
     "the other cites the function body core/sensorium.py:3879-4180"),
    (S + "intentions_pending_text_in_build_system_prompt", S + "intentions_pending_text", FAIRLY,
     "same function core/intentions.py:139 and the same call site nodes/inner_monologue_node.py:2944-2947"),
    (S + "will_act_write", S + "route_act_kind_write_author", FAIRLY,
     "nodes/inner_monologue_node.py:6835 is the _author call of the kind == write branch (6834-6836)"),
    (S + "closing_ask_seed_part_closing_ask_build_system_prompt", S + "prompt_build_once_before_the_loop", SOMEWHAT,
     "both cite nodes/inner_monologue_node.py:4475-4479 and :4509/:4510, the prompt build before the attempt loop"),
    (S + "store_fragment_origin_peer_reflection", S + "store_fragment", SOMEWHAT,
     "core/peer_model.py:299 is a store_fragment( call: a call site of the function the other spelling names"),
    # ---- a spelling with no prompt id that is a registered prompt site
    (S + "idle_thought_prompt_model_fills_thought_intention_act_kind_object", P + "P-0022", FAIRLY,
     "nodes/inner_monologue_node.py:2925 is the JSON schema line of _build_system_prompt, which the P-0022 census "
     "row says it sends (system prompt, schema, act-kind list)"),
    (S + "executivenode_prompt", P + "P-0009", FAIRLY,
     "nodes/executive_node.py:136-149 is inside _build_prompt (62-408), the range the P-0009 hops cite (62-407)"),
    (S + "voicenode_prompt", P + "P-0010", SOMEWHAT,
     "nodes/voice_node.py:300-305 is inside _build_prompt_v2 (296-363), the range the P-0010 hops cite; the hop "
     "also cites the v1 builder :114-122"),
    (S + "voice_fidelity_shadow_judge", P + "P-0120", FAIRLY,
     "the P-0120 census row is named 'Voice fidelity shadow judge' and fires at nodes/voice_node.py:376-380; the hop "
     "cites :374-386"),
    (S + "scholar_consult", P + "P-0081", FAIRLY,
     "core/orchestrator.py:2305-2318 is def _consult_library, which the P-0081 census trigger names"),
    (S + "part_writer_plain_prose_part_system_prompt", P + "P-0029", SOMEWHAT,
     "the P-0029 census row covers 'outline, parts, single-shot fallback'; nodes/inner_monologue_node.py:6978-6994 "
     "is the parts loop of _author. S-study_writing-3 lists outline and part writer as two hops of one prompt row"),
    (S + "solve_attempt_deterministic_grade_taught_retry", P + "P-0024", SOMEWHAT,
     "the P-0024 census row is the drill solve (_solve_attempt, from _math_drill and _music_lesson); "
     "nodes/inner_monologue_node.py:2547 is that call. The hop also covers the grade and the retry"),
]

CHANGE_AT = [
    ("C-004", [S + "concerns_current_concerns_peers_du_world_context",
               S + "commitment_ledger_stakes_save_active_log_event"], FAIRLY,
     "the factory text names concerns and _stakes; both are hops of its own stream and its two files"),
    ("C-012", [S + "closure_would_be_fragment_write_live"], FAIRLY,
     "LINE_DOUBT_NOTES is read at core/closure.py:335-336, inside would_be_fragment (329-361)"),
    ("C-013", [S + "innermonologuenode_think_resolved_thought_block"], SOMEWHAT,
     "'a value change inside the existing block'; the only inner_monologue hop of S-commitments-4 is that block"),
    ("C-018", [P + "P-0092"], FAIRLY,
     "_format_lived_thoughts is core/left_lane.py:1142, the first line of the range the P-0092 hop cites"),
    ("C-022", [S + "post_voice_history_founder_log_action_bridge_canon_persist"], FAIRLY,
     "'orchestrator post-voice' is the post-voice hop of its own stream"),
    ("C-027", [S + "post_voice_history_founder_log_action_bridge_canon_persist"], SOMEWHAT,
     "'post-voice'; the change text says 'see S-conversation-1', where the post-voice hop is"),
    ("C-031", [P + "P-0009", P + "P-0007"], SOMEWHAT,
     "the library_note header is in nodes/executive_node.py and nodes/reflection_node.py, the P-0009 and P-0007 "
     "prompt builders, both hops of its stream"),
    ("C-039", [S + "run_cycle_founder_canon_flag"], SOMEWHAT,
     "'orchestrator canon call'; the canon hop of its stream is run_cycle founder_canon flag in core/orchestrator.py"),
    ("C-040", [S + "store_fragment_x2"], FAIRLY,
     "_deliver_told is nodes/inner_monologue_node.py:3047; its two store_fragment calls are the hop at :3076-3082"),
    ("C-042", [P + "P-0018", P + "P-0117", P + "P-0019"], SOMEWHAT,
     "'_new_belief / integrate' is the integrate_guidance hop of its stream, which names these three prompts"),
    ("C-043", [S + "relevant_belief_with_id_phrase"], FAIRLY,
     "_phrase is core/guidance_learning.py:252, in the hop relevant_belief_with_id + _phrase of its own stream"),
    ("C-045", [S + "store_fragment_x2"], FAIRLY,
     "'_deliver_told store' is the store_fragment x2 hop of its own stream (nodes/inner_monologue_node.py:3076-3082)"),
    ("C-048", [S + "route_act_kind_observe"], FAIRLY, "'_route_act observe' is the hop _route_act (kind == observe)"),
    ("C-049", [S + "route_act_kind_observe"], FAIRLY, "'_route_act observe' is the hop _route_act (kind == observe)"),
    ("C-050", [S + "route_act_kind_move"], FAIRLY, "'_route_act move' is the hop _route_act (kind == move)"),
    ("C-062", [S + "second_cat_react_call_in_think"], FAIRLY,
     "'_think cat latch'; the change skips the second cat.react, which is that hop of its stream"),
    ("C-063", [S + "orchestrator_self_facts_gate"], SOMEWHAT,
     "'orchestrator self_facts (cat)' edits the self_facts block (core/orchestrator.py:700-716, inside 694-739)"),
    ("C-070", [S + "keepsakes_keep_act_regex_latch_every_thought"], FAIRLY,
     "'keep_act call site' is the keep_act hop of its stream, which cites the call nodes/inner_monologue_node.py:4757"),
    ("C-073", [P + "P-0030", P + "P-0031", P + "P-0032", P + "P-0033"], SOMEWHAT,
     "'idle seed assembly' is the four seed_parts assembly hops of its stream, one per family"),
    ("C-074", [P + "P-0032"], FAIRLY,
     "nodes/inner_monologue_node.py:3688-3692 is inside the P-0032 hop (3595-3870), which names the Scholar deep memory"),
    ("C-075", [S + "train_carry_mid_thread_retraction_ledger_symbol_readback_opener_diversity"], SOMEWHAT,
     "'mid-thread prompt' and a held train's carry: the train carry (MID-THREAD) hop of its stream"),
    ("C-076", [P + "P-0022"], SOMEWHAT,
     "nodes/inner_monologue_node.py:3042-3044 is in _build_system_prompt (2894-3045); the P-0022 census row lists "
     "world_calls and world_steer among what it sends"),
    ("C-077", [S + "open_question_for_seed_top_open"], FAIRLY,
     "core/frontier.py:1152 is the first line of open_question_for_seed (1152-1187)"),
    ("C-080", [P + "P-0088", P + "P-0035"], FAIRLY,
     "nodes/inner_monologue_node.py:5909-5923 is the deliberation hop; the change text names P-0088 and P-0035"),
    ("C-084", [S + "resolve_drop_lapse"], SOMEWHAT,
     "the change calls intentions.resolve from one helper; resolve / drop / lapse is that hop of its stream"),
    ("C-085", [S + "dispatch_dispatch"], FAIRLY, "core/dispatch.py:353-373 is inside def dispatch (266-392)"),
    ("C-086", [S + "lane_2_witness_verdict_coupling_rides_read_lane2_cup_seed"], FAIRLY,
     "same lines as the hop: nodes/inner_monologue_node.py:4004-4012 and core/lane2.py:59"),
    ("C-087", [S + "judge_panel_rule_detail_genuine"], SOMEWHAT,
     "'re-check the grader' (genuine / undecided / hollow): the judge_panel.rule_detail (genuine?) hop of its stream"),
    ("C-089", [S + "orchestrator_pending_letters", S + "core_letters_write_letter"], SOMEWHAT,
     "'core.orchestrator / core.letters': the two hops of its stream in those two files"),
    ("C-093", [S + "record_reply_store_fragment"], SOMEWHAT,
     "'store_fragment for Du's letters' is the record_reply + store_fragment hop of its stream"),
    ("C-094", [S + "readable_label"], FAIRLY, "schema.readable_label is the readable_label hop (core/schema.py:273-330)"),
    ("C-101", [S + "fetch_hand", S + "peers_remember_inbound"], SOMEWHAT,
     "'fetch percept + remember_inbound': the fetch hand hop of its stream and peers.remember_inbound"),
    ("C-103", [S + "readable_label"], FAIRLY, "schema.readable_label is the readable_label hop (core/schema.py:273-330)"),
    ("C-104", [S + "store_fragment_origin_peer_reflection"], FAIRLY,
     "'peer_model store' is the store_fragment origin='peer_reflection' hop (core/peer_model.py:299-305)"),
    ("C-106", [S + "web_research_maybe_shock", S + "seed_part_in_think"], FAIRLY,
     "'maybe_shock seed part': web_research.maybe_shock and the seed part in _think, both hops of its stream"),
    ("C-107", [S + "p2_delivery_through_the_peer_path_as_it_stands"], FAIRLY,
     "'Visitor delivery (P2)' is the P2 delivery hop of its stream"),
    ("C-109", [S + "blind_passage_selector_to_build"], SOMEWHAT,
     "'Visitor selector', Q3: the blind passage selector hop cites 'plan persona section 1 / Q3'"),
    ("C-114", [S + "orchestrator_look_gate", S + "executivenode_prompt", S + "voicenode_prompt"], FAIRLY,
     "'Orchestrator / Executive / Voice' are the three hops of its stream, in the three files it lists"),
    ("C-117", [S + "thermal_percept_shadow_light_percept_shadow_smell_percept_shadow"], FAIRLY,
     "'percept_shadow (three channels)' is the hop of that name in its stream"),
    ("C-119", [S + "core_sensorium_tick_event_fan_in"], SOMEWHAT,
     "_world_arrival is called at core/sensorium.py:4483, inside the tick event fan-in hop (4474-4569)"),
    ("C-123", [S + "store_episode_record_dream_sources"], SOMEWHAT,
     "the change records dreamt_from sources: the _store_episode + record_dream_sources hop of its stream"),
    ("C-124", [S + "memory_service_ask_dream"], FAIRLY,
     "the change skips memory_service.ask('dream'), which is that hop (nodes/dream_node.py:366-389)"),
    ("C-127", [S + "seed_part_tensions_build_loose_pool"], FAIRLY,
     "same file as the hop: nodes/dream_episode/seed_part_loose_thoughts.py"),
    ("C-134", [S + "orchestrator_recall_balance_memory_service_descend"], FAIRLY,
     "deep_recall is core/memory_levels.py:325, the range that hop cites (325-356)"),
    ("C-136", [S + "retrieve_memoryfragment"], SOMEWHAT,
     "'MemoryFragment' in core/schema.py and core/memory/store.py: the two files the retrieve -> MemoryFragment hop cites"),
    ("C-137", [S + "live_mint_evolve_cool"], SOMEWHAT, "the change is about cooling members: the live mint / evolve + cool hop"),
    ("C-139", [S + "live_mint_evolve_cool"], FAIRLY, "'refinery evolve' is the live mint / evolve + cool hop of its stream"),
    ("C-140", [S + "store"], FAIRLY,
     "the change passes derived_from to store_fragment in consolidate: the store hop (core/grounded_learning.py:341-362)"),
    ("C-144", [S + "recall_chapter"], SOMEWHAT,
     "chapter hits returned through memory_service: the recall_chapter hop cites its caller core/memory_service.py:557"),
    ("C-147", [P + "P-0011"], UNSURE,
     "the fallback prompt is in CuriosityNode._build_prompt (nodes/curiosity_node.py:170-176), next to the P-0011 "
     "range (131-168); not checked that it is the same registered prompt"),
    ("C-152", [S + "retrieve_memoryfragment", S + "readable_label"], FAIRLY,
     "'MemoryFragment / retrieve' and the text names readable_label: two hops of its own stream"),
    ("C-160", [S + "study_note_store_note_diegetic_learn_follow_line_board"], FAIRLY,
     "study_note._diegetic_learn is named in that hop of its stream"),
    ("C-161", [S + "essay_lesson_record_essay_lesson_activity_fragment"], FAIRLY,
     "'_essay_lesson' and 'the activity fragment': the hop essay_lesson.record + _essay_lesson activity fragment"),
    ("C-163", [P + "P-0075", P + "P-0076"], SOMEWHAT,
     "_compose_once is core/essay_lesson.py:732; the P-0075 outline (746-760) and P-0076 section writer (780-816) "
     "hops are inside it"),
    ("C-164", [P + "P-0089", P + "P-0114"], FAIRLY,
     "grade_essay is core/left_lane.py:747 (P-0089 hop 736-760), judge_rederivation is :809 (P-0114 hop 809-822)"),
    ("C-166", [S + "associative_recall_recall_fragments"], SOMEWHAT,
     "'move grounding to a helper': the grounding in _author is the recall_fragments hop "
     "(nodes/inner_monologue_node.py:6940-6944)"),
    ("C-173", [S + "composition_pick_lesson_sources"], FAIRLY,
     "_src_place and _src_sumner are core/composition.py:164 and :189, inside the hop's range 143-272"),
    ("C-175", [S + "drill_activity_fragment"], FAIRLY, "'drill fragments' is the drill activity fragment hop of its stream"),
    ("C-178", [P + "P-0137"], UNSURE,
     "_run_live is core/code_hand.py:366; line 373, inside it, is cited by the P-0137 hop. It may belong to "
     "code_hand.write_file instead"),
]

NO_FACTORY = {      # changes read and left with no factory, by why
    "a new helper or store that does not exist yet": ["C-001", "C-007", "C-020", "C-047", "C-052", "C-057", "C-059",
                                                      "C-061", "C-066", "C-108", "C-116", "C-122"],
    "not a station (a comment, the launcher)": ["C-044", "C-142"],
    "a constant or loop no hop traces": ["C-082", "C-112", "C-155"],
}

DECLINED = {        # spellings read and left unclaimed, by why
    "names two or more stations at once; one record cannot be an alias of several": [
        "look_gate_self_facts_gate", "retrieval_library_founder_route",
        "route_act_dispatch_dispatch_legacy_phrase_latches", "per_attempt_whole_deed_pipeline",
        "peer_reply_first_letter_travis_letter_prompts", "executive_reflection_prompt_block",
        "sensorium_scene_line_mood_current_felt_words", "store_fragment_inner_thought_activity_memory_record",
        "core_moment_record_store_fragment", "store_from_cycle_store_fragment", "record_reply_store_fragment",
        "concerns_current_concerns_peers_du_world_context",
        "associative_recall_recall_fragments_recall_block_theta_inject", "lane_2_witness_cup_climate_cup",
        "p2_delivery_through_the_peer_path_as_it_stands", "study_write_tablet_work_grade_shadow",
        "pursuit_and_commitment_arms", "follow_line_settle_closure_record_line_settled",
        "intention_handling_frontier_note_question_follow_line_board_async_settle_later_set_down_resolve_if_addressed"
        "_capture_intention",
        "wandering_branch_pursuits_return_seed_divergent_memory_else_previous_thought_associative_recall_recall_block",
        "study_note_store_note_diegetic_learn_follow_line_board", "core_spatial_render_study_depth_clauses"],
    "same function as another spelling but a different branch, or a caller and its callee the tracer kept apart": [
        "route_act_kind_write_author", "resolve_drop_lapse", "think_trigger",
        "innermonologuenode_think_commitment_scan_block", "innermonologuenode_think_pursuits_block",
        "dispatch_cat_cat_react", "second_cat_react_call_in_think", "cat_react_bookkeeping",
        "core_peers_deliver_daily_thread_jsonl", "deliver_due_deliver_daily_scheduling"],
    "looks like a prompt site or judge, but no id, line or text ties it to a registered prompt (resemblance only)": [
        "judge_panel_rule_detail_genuine", "peers_contrary_target_judge_hubs_11439_11440",
        "curiosity_flow_build_user_prompt", "code_hand_consult_parse",
        "closure_record_lookup_answered_lookup_arm_template", "inner_monologue_remediation_stream"],
}

DOUBTED = {         # symbol-rule claims (alias id) this reader would reject, by why. Not rejected in the journal.
    "different files: ConsolidationNode._write_output and CuriosityNode._write_output are two functions": [
        "write_output_gates"],
    "blocks of the 3,598-line _think hundreds of lines apart; the one symbol is the giant function": [
        "innermonologuenode_think_seed_assembly", "innermonologuenode_think_resolved_thought_block",
        "innermonologuenode_think_commitment_scan_block", "innermonologuenode_think_pursuits_block",
        "seed_part_in_think", "caller_in_think", "think_replace_store"],
    "two branches of _route_act (kind == observe, kind == move) that do different things": ["route_act_kind_observe"],
}


def _same_records(alias, canonical, confidence, reason, names, rater=RATER, method=METHOD):
    """One claim -> its three records: the assessment and its two links (the shape native_streams writes)."""
    aid = "same:%s:%s" % (method, alias)
    body = {"target": alias, "target_vol": N.MAP, "same_as": canonical, "respect": "code station", "rater": rater,
            "method": method, "outcome": "may_be_same", "confidence": confidence, "number_kind": "categorical",
            "calibrated": False, "reason": reason, "lines_checked_at": CHECKED_AT, "names": names}
    ev = "%s by %s (%s): %s" % (method, rater, confidence, reason)
    out = [{"k": "assess", "id": aid, "t": "MAY_BE_SAME/1", "by": "agent", "via": VIA, "visibility": "lab",
            "status": "candidate", "origin": "inferred", "body": body}]
    for t, to in (("ALIAS", alias), ("CANONICAL", canonical)):
        out.append({"k": "rel", "id": "%s:%s>%s" % (t.lower(), aid, to), "t": t + "/1", "by": "agent", "via": VIA,
                    "visibility": "lab", "status": "candidate", "origin": "inferred", "tier": "asserted", "from": aid,
                    "to": to, "to_vol": N.MAP, "evidence": ev, "body": {}})
    return out


def _change_records(cid, fids, confidence, reason, rater=RATER, method=METHOD):
    gid = cid if cid.startswith("chg:") else "chg:" + cid
    return [{"k": "rel", "id": "changes:%s>%s" % (gid, f), "t": "CHANGES/1", "by": "agent", "via": VIA,
             "visibility": "lab", "status": "candidate", "origin": "inferred", "tier": "asserted", "from": gid, "to": f,
             "to_vol": N.MAP, "evidence": "%s by %s (%s): %s" % (method, rater, confidence, reason),
             "body": {"rater": rater, "method": method, "confidence": confidence, "reason": reason}} for f in fids]


def records(cur, same=SAME, change_at=CHANGE_AT, rater=RATER, method=METHOD):
    """The claim tables -> the records to append, checked against the current view `cur` (id -> record).
    Refuses (ValueError, every problem listed) a claim that names a record that is not there, a confidence outside
    the three words, a spelling claimed twice or already claimed by another writer, a canonical record that is
    itself claimed to be something else (the door follows a chain; this pass writes none), a claim with no
    reason, and a change that already has a factory."""
    bad = []
    earlier = {r["body"]["target"] for r in cur.values()
               if r.get("t") == "MAY_BE_SAME/1" and r.get("status") != "rejected" and r.get("via") != VIA}
    has_factory = {r["from"] for r in cur.values() if r.get("t") == "CHANGES/1" and r.get("via") != VIA}
    aliases = [a for a, _c, _conf, _why in same]
    out = []
    for alias, canonical, conf, why in same:
        for rid in (alias, canonical):
            if (cur.get(rid) or {}).get("t") != "FACTORY/1":
                bad.append("not a FACTORY record: %s" % rid)
        if conf not in CONFIDENCES:
            bad.append("confidence %r is not one of %s: %s" % (conf, CONFIDENCES, alias))
        if not str(why).strip():
            bad.append("a claim needs a reason: %s" % alias)
        if aliases.count(alias) > 1:
            bad.append("spelling claimed twice: %s" % alias)
        if alias in earlier:
            bad.append("spelling already claimed by another writer: %s" % alias)
        if canonical in aliases or alias == canonical:
            bad.append("canonical record is itself claimed to be another: %s" % canonical)
        names = [((cur.get(rid) or {}).get("body") or {}).get("name") for rid in (alias, canonical)]
        out += _same_records(alias, canonical, conf, why, names, rater, method)
    for cid, fids, conf, why in change_at:
        gid = "chg:" + cid
        if (cur.get(gid) or {}).get("t") != "CHANGE/1":
            bad.append("not a CHANGE record: %s" % gid)
        if gid in has_factory:
            bad.append("change already has a factory: %s" % gid)
        if conf not in CONFIDENCES or not str(why).strip() or not fids:
            bad.append("a change link needs factories, a confidence word and a reason: %s" % gid)
        for f in fids:
            if (cur.get(f) or {}).get("t") != "FACTORY/1":
                bad.append("not a FACTORY record: %s (for %s)" % (f, gid))
        out += _change_records(cid, fids, conf, why, rater, method)
    if bad:
        raise ValueError("alias claims refused:\n  " + "\n  ".join(sorted(set(bad))))
    return out


def copy_volumes(src, out):
    """Copy the journal (volumes and manifest, not the projection) from `src` to `out`. `src` is only read."""
    os.makedirs(out, exist_ok=True)
    for name in sorted(os.listdir(src)):
        if name.endswith(J.EXT) or name == J.MANIFEST:
            shutil.copyfile(os.path.join(src, name), os.path.join(out, name))


def append(folder, recs, run_id=RUN):
    """Append `recs` to the factory_review volume of `folder` as one run. Nothing already there is revised or
    tombstoned (no owner prefix is given); a record written before with the same content is not written again."""
    order = list(J.last_run(folder)["volumes"])
    return J.run_conversion(folder, run_id, {N.REVIEW: recs},
                            {N.REVIEW: {"store": "scripts/dux1/alias_claims.py (tables SAME and CHANGE_AT)"}}, order,
                            stats={"rater": RATER, "method": METHOD})


def measure(folder, top=3):
    """What the door says about `folder`: identities as written and through the claims, changes with no factory,
    claims by method and confidence, and the biggest factories through the claims. Read-only."""
    import door_streams as DS
    d = DS.StreamDoor(folder, "lab")
    try:
        as_written = d.factories_by_impact(200, same=False)
        merged = d.factories_by_impact(200, same=True)
        no_factory = d.db.execute("SELECT COUNT(*) FROM rec WHERE t='CHANGE/1' AND current=1 AND id NOT IN "
                                  "(SELECT src FROM edge WHERE t='CHANGES')").fetchone()[0]
        changes = d.db.execute("SELECT COUNT(*) FROM rec WHERE t='CHANGE/1' AND current=1").fetchone()[0]
        claims = {}
        for (rid,) in d.db.execute("SELECT id FROM rec WHERE t='MAY_BE_SAME/1' AND current=1 ORDER BY id"):
            b = d._body(rid)
            key = "%s / %s" % (b.get("method"), b.get("confidence"))
            claims[key] = claims.get(key, 0) + 1
        return {"identities_as_written": as_written["identities"], "identities_through_claims": merged["identities"],
                "changes": changes, "changes_no_factory": no_factory, "claims": claims,
                "top": [{k: x[k] for k in ("factory", "name", "streams", "hops", "losses", "changes")}
                        | {"aliases": len(x["aliases"])} for x in merged["items"][:top]]}
    finally:
        d.close()


def without_doubted(folder):
    """Identities through the claims if the symbol-rule claims in DOUBTED were rejected. Done in a temp copy of
    `folder`: the ALIAS link of each doubted claim gets a revision with status `rejected` there, nowhere else."""
    import projection as PR
    tmp = tempfile.mkdtemp(prefix="dux1_alias_doubt_")
    try:
        copy_volumes(folder, tmp)
        cur = J.load_view(tmp).current
        revs = []
        for alias in (a for group in DOUBTED.values() for a in group):
            rid = "alias:same:%s>%s" % (S + alias, S + alias)
            rec = {k: v for k, v in J.public(cur[rid]).items() if k not in ("seq", "sum", "rev")}
            revs.append(dict(rec, status="rejected"))
        append(tmp, revs, run_id="alias-doubt-sim")
        PR.build(tmp)
        return measure(tmp)["identities_through_claims"]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def unclaimed(folder):
    """On-stream script spellings no claim touches (as alias or canonical), split by whether this pass read and
    declined them. -> {"declined": {why: n}, "no_second_spelling": n, "total": n}"""
    cur = J.load_view(folder).current
    on_stream = {r["to"] for r in cur.values() if r.get("t") == "RUNS_AT/1"}
    touched = set()
    for r in cur.values():
        if r.get("t") == "MAY_BE_SAME/1" and r.get("status") != "rejected":
            touched |= {r["body"]["target"], r["body"]["same_as"]}
    left = {f for f in on_stream if f.startswith(S) and f not in touched}
    declined = {}
    for why, ids in DECLINED.items():
        missing = [i for i in ids if S + i not in cur]
        if missing:
            raise ValueError("DECLINED names a spelling that is not a record: %s" % missing)
        declined[why] = len([i for i in ids if S + i in left])
    return {"declined": declined, "no_second_spelling": len(left) - sum(declined.values()), "total": len(left)}


def main(src=SRC, out=OUT):
    import projection as PR
    import validate as V
    before_dir = tempfile.mkdtemp(prefix="dux1_alias_before_")
    try:
        copy_volumes(src, before_dir)
        PR.build(before_dir)
        before = measure(before_dir)
    finally:
        shutil.rmtree(before_dir, ignore_errors=True)
    if J.last_run(out) is None:
        copy_volumes(src, out)
    cur = J.load_view(out).current
    recs = records(cur)
    if all(r["id"] in cur for r in recs):
        counts = {"new": 0, "note": "already written by an earlier run; no run added"}
    else:
        counts = append(out, recs)
    rep = V.validate_dir(out)
    PR.build(out)
    after = measure(out)
    conf = {}
    for _a, _c, c, _w in SAME:
        conf[c] = conf.get(c, 0) + 1
    with open(os.path.join(os.path.dirname(out), "claims.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("kind\tsubject\tsame_as_or_factory\tconfidence\treason\n")
        for a, c, cf, why in SAME:
            f.write("same\t%s\t%s\t%s\t%s\n" % (a, c, cf, why))
        for cid, fids, cf, why in CHANGE_AT:
            f.write("change_at\tchg:%s\t%s\t%s\t%s\n" % (cid, " | ".join(fids), cf, why))
        for table, kind in ((DECLINED, "unclaimed"), (NO_FACTORY, "change_no_factory"), (DOUBTED, "doubted_rule_claim")):
            for why, ids in table.items():
                for i in ids:
                    f.write("%s\t%s\t\t\t%s\n" % (kind, i, why))
    return {"before": before, "after": after, "written": counts, "validator_ok": rep.ok, "errors": rep.rules(),
            "unresolved_links": len(rep.unresolved), "same_claims": len(SAME), "same_by_confidence": conf,
            "change_links": sum(len(f) for _c, f, _cf, _w in CHANGE_AT), "changes_resolved": len(CHANGE_AT),
            "unclaimed": unclaimed(out), "identities_if_doubted_rule_claims_rejected": without_doubted(out)}


if __name__ == "__main__":
    import json
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(main(*sys.argv[1:3]), indent=1, ensure_ascii=False))
