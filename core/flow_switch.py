"""The one switch helper for the factory flow build (BUILD_PLAN section 0, mechanism M0).

`on(name)` answers "is this flow switch on right now". Order of reading:
  1. the hot file `data/flow_switches.json` (a flat JSON object, name -> true/false), re-read at most every 10 s
     (the `core/life.py` `_flags()` pattern). A name PRESENT in the file is decided by the file, either way, so a flip
     with `scripts/flow_switch.py off NAME` undoes a launcher env line in seconds.
  2. env `NASCENCE_FLOW_<NAME uppercased>` in ("1", "true", "on"), read per call.
  3. False.
An absent, empty or unreadable file means the file decides nothing (everything falls to env, then off).

Rules for callers (BUILD_RULES 1-2): import this module locally inside the function, call `on()` at use time and never at
import time, and keep the off path byte-identical to the code before the switch existed.

`legacy_cut(text, n, site)` is the single home of every old slice on text a model reads: `text[:n]` while `whole_text`
is off, the whole text when on. It also takes a list (a slice of the list).

Nothing here raises, writes a file, or creates anything under data/. The file is written only by `scripts/flow_switch.py`,
which is the founder's act. `_SWITCH_F` is a module-level path so tests monkeypatch it.
"""
from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path

logger = logging.getLogger("nascence.flow_switch")

_DATA = Path(__file__).resolve().parent.parent / "data"
_SWITCH_F = _DATA / "flow_switches.json"          # tests monkeypatch this
_CACHE_S = 10.0
_cache: dict = {"ts": 0.0, "v": {}, "path": None}
_TRUE = ("1", "true", "on")
ENV_PREFIX = "NASCENCE_FLOW_"

# Every known switch (BUILD_PLAN section 1), with one line on what turning it ON does. All default OFF.
SWITCHES: dict = {
    "dream_echo_guard": "J-5922 / F-6916: a dream scene that runs on into the prompt it was given ('NEW:', 'The dream so far:', a chat token) keeps its prose before the marker; the echoed part is dropped (nodes/dream_episode/after_scene_guard.py).",
    "dream_pole_cut_guard": "J-5922 / F-6916: a pole line that was stored cut mid-word (120 or 160 characters, no sentence end) is left out of the dream's seed instead of reaching the dreamer cut (nodes/dream_episode/after_scene_guard.py).",
    "pattern_label_whole": "J-5993 / F-6916 part 2: a stored tension pattern label (and the label kept in a T4 rest record) keeps the whole correction text instead of its first 120 or 160 characters cut mid-word (core/pattern_label.py). Restart-gated.",
    "enactments_off_loop": "J-5980 / F-6959: the deed read behind the commitment scan (_recent_enactments, a 210k-row sort that froze the event loop up to 301 s) runs in a worker thread instead of on the loop. Same rows, same order; only where it runs changes.",
    "name_resolver_shadow": "J-5800 / F-6771: for helper-tool inputs (left-lane grounder, deliberation integrate) that mention a name I gave a thing, log what my own naming deeds say it names (core/name_resolver_shadow.py). Record only: nothing reads it, nothing reaches a prompt.",
    "self_ask_record": "J-6323 / D-1570: at a refusal about lamp oil or the seed tin, record my question and what my own deed record answers, or that I do not know (core/self_ask.py, data/logs/self_ask.jsonl). Record only: nothing reads it, nothing reaches me.",
    "claims_from_deeds": "D-1574: 'I am capable at X' comes only from deeds with a right or wrong answer, with no score; a domain without such deeds gets no claim (core/deed_claims.py: the held self-claims and the estate's competence nodes).",
    "sentence_veto_garden": "D-1577, ON unless set off: the sentence reader may stop the old words' garden deeds (mention, question or negation; core/sentence_veto.py).",
    "sentence_veto_cat": "D-1577, ON unless set off: the sentence reader may stop the old words' cat tending and call (mention, question or negation; core/sentence_veto.py).",
    "sentence_veto_letter": "D-1577, ON unless set off: the sentence reader may stop the old words' letter to Travis (mention, question or negation; core/sentence_veto.py).",
    "sentence_veto_book": "D-1577, ON unless set off: the sentence reader may stop the old words' ask for another book (mention, question or negation; core/sentence_veto.py).",
    "doing_line": "Founder 12-19: while I am on a walk my idle thought is told where I am going and the words I set out with (nodes/idle_thought/seed_part_doing.py). Off = no line.",
    "deed_vote_places": "Founder 12-19 (start them): the same two-of-three vote where a place has its own words (core.hands.wants and core/sentence_veto); one place is left out with deed_vote_skip_<module>. Needs deed_vote. Off = those places as before.",
    "deed_vote": "Founder 12-19: whether a sentence of my thought is a deed I mean is decided by two of three readers (word grammar, dependency reader, and my model where those two disagree), core/deed_vote.py, data/logs/deed_vote.jsonl. Needs sentence_reader_live. Off = reader and word lists as before.",
    "sentence_reader_live": "Founder 12-18: the sentence reader (C2, a child process under the parser venv) drives my hands beside the word lists and vetoes their act from a negated, remembered, imagined or another's sentence (core/sentence_reader_live.py, data/logs/sentence_reader_live.jsonl). Off = word lists alone.",
    "creation_facts": "J-5957 / D-1479: the cycle id, bound moment and writing site of every new memory are recorded in a side table at write (core/creation_facts.py). Record only: nothing reads it, nothing reaches me.",
    "source_record": "Founder 2026-12-09: where each new memory, finding, challenge and retraction came from is recorded at write (core/source_record.py). Record only: nothing reads it, nothing reaches me.",
    "satisfaction_callers": "J-6014 / F-5113: a newly staged intention records intention_formed and a fired curiosity question records curiosity_fired in the satisfaction log (wanting side). Moves snapshot()'s gap and the D-0871 shadow rows. Turn on after J-6001's baseline read.",
    "label_seed": "M1: model-authored or outside text entering the idle seed carries a first-person source label.",
    "label_recall": "M1: recalled text that I did not author carries a first-person source label.",
    "label_sleep": "M1: dream carry and other sleep-made text carries a first-person source label.",
    "percept_ledger": "M2: each rendered percept line is noted and written to data/percepts_by_moment.jsonl at bind.",
    "deed_record": "M3: at bind, asked-for percepts are joined to the thought in the sidecar data/deed_records.jsonl.",
    "deed_memory": "M3: a deed is also stored as an origin=action fragment derived from the thought.",
    "seed_capture": "M4: each seed part is recorded with a source class (shadow, log only).",
    "hold_filter": "M4: while a train is held, only carry, this tick's earned percepts and one support line are sent.",
    "deed_once": "M5: one deed, one firing (no second cat reaction, one look per thought, no second loop after a deed).",
    "no_garden_default": "M5 (C-050): a move the world cannot place is a logged decline, not a walk to the garden.",
    "deed_told": "M5: a staged or declined deed returns one plain line that I see.",
    "obs_deliberation": "M6: the deliberation judge's verdict goes to the observer and no longer rewrites my thought.",
    "obs_grades": "M6: the judge's school and essay grades, drill tallies and levels go to the observer, not to me.",
    "teacher_grade": "J-5578 (D-1220..D-1225, D-1249, D-1250): my teacher's word on my writing, nature study and essay reaches me labelled and fallible; the silent judge's grade goes to the observer; the writing rung moves on the teacher's mark; what I say back goes to a person to answer, no model rereads it (D-1348).",
    "obs_lane2": "M6: the Lane 2 judge's verdict goes to the observer.",
    "obs_closure": "M6: the closure judge's verdict goes to the observer; my own act or a plain check decides.",
    "obs_evidence": "M6: the evidence-recall judge's verdict goes to the observer.",
    "obs_gist": "M6: gist judgements go to the observer.",
    "obs_dream": "M6: dream judgements go to the observer.",
    "obs_worth": "M6: curiosity-worth ratings go to the observer.",
    "obs_tablets": "C-151: while tablet read-back is paused, a due symbol tablet is not written (observer row only).",
    "raw_thought": "M6: the reading latch keeps my thought as I thought it and stores the passage as origin=reading.",
    "whole_text": "M7: every legacy slice or top-N on text a model reads is lifted; text passes whole.",
    "lineage": "M8: derived memories record what they were derived from; deep recall returns origin and time.",
    "recall_kind": "M9: recall labels say what kind of memory this is (for example compressed from N memories).",
    "own_origins": "M9: my letters are stored as my_letter and my works as work.",
    "reply_stand_scan": "M10: each reply is queued and scanned for a stand in shadow (data/reply_stand_shadow.jsonl).",
    "stand_span": "M10: a formed stand must carry a verbatim span of my own words.",
    "cycle_authorship": "M11: the cycle fragment is written as labelled first-person lines with cycle id and lineage.",
    "conv_records": "M12: the Executive reads my notes on cat, books and scene as dated records, not live world state.",
    "guidance_quote": "M13: a guidance belief keeps Travis's anchored quotes, plain confidence and times heard.",
    "canon_whole": "M14: founder words, told messages and parcel notes are stored whole through the canon call.",
    "letter_context": "M15: a letter is written with the whole thread with that friend in view.",
    "peer_wall": "M15: personas no longer receive my held stand; steadying notes are not written.",
    "shock_off": "M15: the web-research shock is gated off.",
    "earned_only": "M16: arrivals, world calls and weather are held until I am where they can be perceived.",
    "own_prior": "M17: my own earlier work is given as a labelled input block where the writer lacked it.",
    "idle_first_person": "D-1356: the code's own second person in my idle prompt is worded as I; what others said keeps its you.",
    "idle_noticing": "D-1357: order-like idle seed lines are said to me as what is so, and I choose.",
    "idle_musings": "D-1358: my night thoughts and self-looks come back to me once each, labelled as my own musing, not certain.",
    "letter_journal_first_person": "J-6122 / D-1587: the code's own words in the letter and journal prompts (P-0026, P-0027, P-0028, P-0068, P-0069) are worded in I / my (core/letter_voice.py). Off until Travis has read the wording.",
    "t4_arc_entry_prose": "D-1594 (J-6003): the T4 stage 4 arc_entry line asks for 50-120 words of prose in full sentences, not a title (core/t4_arc_prose.py).",
    "part_headings_carry": "J-6172 / D-1588 (J-2928 arm c): a later part of a Grand Work is given one line naming the parts already written, instead of the last 700 characters of the previous part.",
    "first_person": "M18: prompt text of my own systems is worded in first person.",
    "exec_alone_frame": "D-0904: on internal (alone) cycles the Executive system prompt drops the SPEAKER BOUNDARY paragraph. Menu wording unchanged; human cycles unchanged.",
    "cuts_not_shown": "D-1592 (J-6304, F-7482): the follow-line objection judge's verdict no longer reaches me: no 'Against it' line in a return and no objected Doubted note on the memory. Verdicts are still logged.",
    "give_back": "J-5397 (F-6343): a follow-line return taken by a tick that made no thought goes back to the waiting list, and the waiting list is kept across a restart (data/follow_line_pending.json).",
    "claim_whole": "J-6040 (D-1423): a study-note claim boards the follow line whole (the full understanding, subject and book title), not its first sentence.",
    "partly_match": "J-6040 (D-1424): a partly answer is recorded as a match on the slot; my delivering thought is no longer stored as the slot text.",
    "closure_sources": "J-6040 (D-1425): a follow-line closure keeps the ids of the grounds it rests on and my word on each (no confidence is stored where I stated none), and keeps the panel status mark, held too, when the closing judge is observer only.",
    "cons_no_reboard": "J-6040 (D-1420): a consequence a model wrote is not boarded again as my claim, with or without own_why; it still shows in the return under the label it has there.",
    "own_why": "J-5863 (D-1427): the follow line writes no why of its own and nobody judges one; a return shows each ground under its own label, any consequence as only supposed (and not boarded again), and asks me why it holds or not.",
    "return_sittings": "J-5597 (D-1290): a long follow-line return reaches me over several idle sittings, each ground whole; it stays on the waiting list (kept across a restart) until every sitting got a thought.",
    "own_writing_not_world": "J-5840 (D-1399): my own notes and writing stay readable and recallable but do not count as outside support or world material anywhere; shown as evidence they are labelled as my own musing.",
    "own_not_grounds": "J-5803 (D-1350): my own notes and musings are not grounds for my own follow-line question; they are shown whole, each labelled as my own unchecked musing.",
    "tension_reopen": "J-5394 (P-0103 exception): my own later unresolved thought reopens a resolved tension; the resolving thought is kept whole in its records.",
    "ask_what_record": "J-5960 (plan ask_what A0): record only. A sentence where I say I mean to act and name no object my hand can use is written to data/ask_what_shadow.jsonl; no model call, nothing shown to me.",
    "ask_back": "J-5408 (D-1215 c): after some of my thoughts a part of my own mind asks me how I know a thing I said about the world; the question is shown to me before my next thought.",
    "own_act_link": "J-5424 (D-1216, D-1218): my own questions and earlier words are joined to what a deed or a later meeting gave back, in data/own_act_links.jsonl. Record only, no model, no prompt reads it.",
    "skip_pass3": "J-5423 (D-1217 b): while obs_deliberation is on, deliberation runs the grounder only and does not call pass 3.",
    "not_done_record": "J-5606 (D-1292): a deed stand that would end as not done is written to data/commitment_not_done_shadow.jsonl. Record only: nothing is retired, no reward, no model, no prompt reads it.",
    "stand_check": "J-5607 (D-1292): now and then one old stand is put to me whole, beside my thought; my answer is logged to data/commitment_stand_check.jsonl. Record only: it ends nothing, and no prompt reads it.",
    "train_fork_shadow": "J-4642 (D-0964): at a thread-end close on a fresh anchor, my closing thought is forked into prove and disprove beside my thought and logged to data/train_fork_shadow.jsonl. Record only: nothing is fed back.",
    "noted_match": "J-5605 (D-1293): record only; log which noted insight would have been shown (data/noted_insights_matches.jsonl). Nothing reaches me.",
    "noted_show": "J-5605 (D-1293): a noted insight near what is in front of me is shown whole, with its date and that I have not checked it.",
    "challenge_keep": "J-5812: when the scan says Travis contradicted a claim I hold about myself, his whole message is kept (data/travis_said_to_weigh.jsonl).",
    "challenge_show": "J-5812: a day or more later, a kept message near what is in front of me is offered in the idle seed with his name and no verdict, at most 3 times.",
    "noted_move": "J-5605 (D-1292): insight-labelled stands move whole to data/noted_insights.json. Only works while noted_show is on and the reader has run; ids in noted_insights_keep_held.json stay held or come back.",
    "stand_batches": "J-5630 (D-1296): the stand-drop judge reads the deeds in several calls of whole entries, off the scan lock; any real defeater drops the stand; a failed call or an entry too big for the judge lane holds it.",
    "peer_notes": "J-5631 (D-1297): a peer whose thread is too big reads it in parts into its own notes, then writes with the latest exchange whole; a failed part means no letter, and that peer waits so the others get their turn.",
    "assessment_events": "J-6084 (D-1493): a retraction of a memory and an answered challenge are also noted beside the item as an assessment event (data/assessment_events.jsonl). Record only: nothing reads it, nothing reaches me.",
    "journal_cap_links": "J-6047 (D-0868): a new week or moon page also links sideways to the gists nearest it in meaning and to moments from other times lived in the same felt place (memory_links semantic_gist, geometry_neighbour); links only, no text.",
    "week_all_entries": "J-5645 (D-1301): my week page is written from every entry of the week, whole; a week too big for one call is written in parts of whole entries and the parts are joined; a failed part or an entry too big for the lane means no page yet.",
    "refinery_partition": "J-5975 (D-1489 part 2): a refinery cluster too big for one window is split by relationship into sub-themes that each fit (core/refinery_partition.py); members that join no sub-theme stay warm. Never cut to 8.",
    "refinery_batches": "A refinery cluster too big for one call is read in several calls of whole members, oldest first, one partial insight each, then combined; any failed call means no insight and nothing cooled.",
    "count_limits_off": "J-5816 (founder 2026-12-09): lists a model reads that the builder already holds are shown whole, not first/last N (core/count_limits.py).",
    "tier_c_whole": "J-5153: the waking dream line, the code line I am shown, a goal's text and a study note's body fields are passed whole instead of cut.",
    "list_whole": "J-5600 (D-1282, 1283, 1286, 1287): the journal sees every distinct deed, a recalled chapter gives all its members, and T5 and new-theme prompts see the whole cluster; a T5 cluster too big for its lane is read in several calls of whole moments.",
    "essay_sections": "J-5776 (D-1340): the capstone essay is written in several calls: one section per group of whole notes, the earlier reading as its own comparison section, no 80-note, 15-note or 5000-character limits.",
    "essay_chapters": "Founder 2026-12-09 (design B): the capstone essay is chapters by subject, written on the hot lane from whole notes, other books named, each chapter graded against its own notes, and my teacher reads the one I choose.",
    "essay_groups": "J-5643 (D-1302): an essay too big for one grading call is checked against the notes in several calls of whole notes; a sentence counts when any group supports it; a failed call or a note too big for a group leaves the essay ungraded.",
    "consolidate_hot": "J-5632 (D-1298): the sleep batch's understanding note is written on the hot lane, not tried on :11441 first.",
    "wake_stack_probe": "J-5467 (F-6439): while I am awake, a stalled event loop (over 20 s) has its stack written to data/wake_stall_stack_probe.jsonl. Record only, no model, no prompt reads it.",
    "live_take": "Founder 2026-12-11: ON restores the live second take's model call (core/left_lane.py start) and its :11445 hub at the next server start. Off = paused: no take block, only the code arithmetic check.",
    "take_reads_state": "J-5674 (D-1313, D-1316): after a cycle, my narrow take is built again with what I carry and logged to data/take_reads_state.jsonl. Record only: nothing reads it.",
    "second_look_record": "J-5675 (D-1314, D-1316): after the Witness prediction call, one more small look at the plain percepts is logged to data/second_look.jsonl with whether the idle seed would have offered it. Record only: nothing reads it.",
    "stand_scan_batches": "J-5777 (D-1318): the commitment scan shows me all my stands over several calls of whole lines when one window is too small; the new stand comes from the first call, drops from any.",
    "stand_view_integrity": "J-5700: commitment_integrity uses the graded formula over my held stands instead of the one that is full at 3.",
    "stand_view_anchor": "J-5700: the held stand I am anchored on, and that a friend knows of, is a recent one, rotated, not the oldest.",
    "reflection_freight_record": "J-5672 (F-6618): each Reflection run logs the whole bus thoughts, raw window and draft to data/reflection_freight_record.jsonl. Record only: no model, no prompt reads it.",
    "closing_words_recall": "J-5738 (F-6679): my own closing words about a question may come back to me in grounded recall; rewritten and dream closure memories stay out.",
    "why_lesson": "J-5743 (friction B3): once ever, a nature period's observation slot becomes the why-the-candle-makes-a-cup lesson (my three explanations, their gaps, Faraday's passage whole), and a later day asks the guttering question through recall. Founder flips.",
    "book_bag_no_aim": "J-5713 (D-1323): the standing aim no longer counts towards which book I am drawn to, new or reread.",
    "prompt_call_provenance": "J-5693 (D-1487): every model call writes one hash-only row (station label, SHA-256 of the whole request, sizes, lane, model) to data/prompt_call_provenance.jsonl. Record only: no prompt text, nothing reads it.",
    "dux1n_door": "J-5946 (D-1468, D-1470, D-1486): the live DuX1 write door: records handed to core/dux1n_door.py are appended to the native volume data/dux1n/du_live.dux1n and to its plain text journal beside it. Record only: nothing reads the volume. Stays off until S4.",
    "seat_resolver": "J-5699: a prompt with a valid live row in data/prompt_seat_table.json is sent to that row's seats; no live rows, no change.",
    "judge_off_what_changed": "Judges deep dive 2026-12-09: the goal what-changed judge (P-0130, no reader) is not called; its whole input is saved to data/judge_pending/.",
    "judge_off_goal_conflict": "Judges deep dive 2026-12-09: the goal conflict judge (P-0129, no reader) is not called; each pair is saved once to data/judge_pending/.",
    "judge_off_voice_fidelity": "Judges deep dive 2026-12-09: the voice fidelity judge (P-0120, observer only) is not called; synthesis, reply and input are saved whole to data/judge_pending/.",
    "judge_off_curiosity_worth": "Judges deep dive 2026-12-09: while obs_worth is on, the curiosity worth grade (P-0049) is not asked; its input is saved to data/judge_pending/.",
    "judge_off_self_interrogation": "D-1432: self-interrogation (P-0042) and its genuine grade (P-0105) are not asked; the thought and both prompts are saved whole to data/judge_pending/.",
    "judge_off_active_imagination": "D-1432: the active-imagination novelty judge (P-0104) is not asked; seed and entry are saved whole to data/judge_pending/.",
    "judge_off_closure_gate": "D-1433: the closure gate (P-0131) is not asked; question and finding are saved whole to data/judge_pending/ and his settled yes closes the question.",
    "judge_off_lane2_metaphor": "D-1433: the Lane 2 metaphor judge (P-0110) is not asked; the passage is saved whole to data/judge_pending/.",
    "lane2_coherence_move_line": "J-5704 (F-6628): the Lane 2 coherence judge (P-0111) gets a wording that expects different surroundings after a move, plus one code-computed line saying whether I moved. No effect while judge_off_lane2_coherence is on.",
    "judge_off_lane2_coherence": "D-1433: the Lane 2 coherence judge (P-0111) is not asked; record and new observation are saved whole to data/judge_pending/.",
    "judge_off_episodic_buffer": "J-3557: the episodic buffer shadow judge (P-0122) has had its read; it is not called and each sampled scene is saved whole to data/judge_pending/.",
    "judge_off_dream_resolution": "J-5934 (D-1457): while obs_dream is on, the dream resolution judge (P-0107) is not asked; the whole arc prompt is saved to data/judge_pending/.",
    "judge_off_evidence": "D-1434: while obs_evidence is on, the evidence-bears judge (P-0099) is not asked; each question and episode pair is saved whole to data/judge_pending/ for J-2615.",
    "guidance_meaning_match": "J-5765: internal-cycle guidance read-back matches by embedding only; inert until core/guidance_meaning_match.QUERY_FLOOR is calibrated.",
    "pursuit_decay_once": "J-6109 / F-7081: pursuit heat decay charges each hour once (a `decayed_at` stamp) instead of compounding on every observe; a pursuit revived by a confirmed advance cools from its revival. Pursuits then stay active about ten times longer.",
    "pursuit_judge_live_first": "J-6110 / F-7081: the sleep sweep's advance judge takes items of active pursuits first (newest first), then the newest of the rest, instead of register order; an older thought confirmed later does not replace a newer standing position.",
    "attention_on_skip": "J-6033: the attention schema is computed on cycles with no recall pass (task mode); adds an attention line to their prompts. Travis flips it.",
    "salience_retired": "J-6203 / D-1509: the Salience model call is not made; urgency is a rule (internal 0.15, human 0.2, time pressure or a correction 0.7, both 0.9), focus is the Perception entities, the Executive prompt loses its Salience line. Travis flips it.",
}


def take_hub_needed() -> bool:
    """True when something would call the :11445 take hub: the live take, or its record-only second look."""
    return on("live_take") or on("take_reads_state")


def judge_hidden() -> bool:
    """True when the silent judge's grade of my writing, nature study or essay is kept from me: `obs_grades`, or
    `teacher_grade` (the teacher speaks then, and two graders never both reach me)."""
    return on("obs_grades") or on("teacher_grade")


def _truthy(v) -> bool:
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return v == 1
    return str(v).strip().lower() in _TRUE


def _file_switches() -> dict:
    """The hot file's content, cached for _CACHE_S seconds per path. Absent or unreadable = {}. Never raises."""
    try:
        now = time.time()
        path = _SWITCH_F
        if _cache["path"] == str(path) and now - _cache["ts"] < _CACHE_S:
            return _cache["v"]
        v: dict = {}
        try:
            p = Path(path)
            if p.exists():
                loaded = json.loads(p.read_text(encoding="utf-8")) or {}
                if isinstance(loaded, dict):
                    v = loaded
        except Exception:
            v = {}
        _cache["ts"], _cache["v"], _cache["path"] = now, v, str(path)
        return v
    except Exception:
        return {}


def _reset_cache() -> None:
    """Forget the cached file content (tests, and scripts/flow_switch.py after a write)."""
    try:
        _cache["ts"], _cache["v"], _cache["path"] = 0.0, {}, None
    except Exception:
        pass


def on(name) -> bool:
    """True when switch `name` is on. File first (if the name is in it), then env NASCENCE_FLOW_<NAME>, else False."""
    try:
        key = str(name or "").strip()
        if not key:
            return False
        v = _file_switches()
        if key in v:
            return _truthy(v[key])
        return os.environ.get(ENV_PREFIX + key.upper(), "").strip().lower() in _TRUE
    except Exception:
        return False


def legacy_cut(text, n, site: str = ""):
    """`text[:n]` while `whole_text` is off (today's behaviour, byte-identical); `text` whole when it is on.
    Works on a str or a list. `site` names the call site for the debug log only. Never raises."""
    try:
        if on("whole_text"):
            return text
        return text[:n]
    except Exception:
        try:
            logger.debug("[flow_switch] legacy_cut failed at %s; text passed whole", site)
        except Exception:
            pass
        return text


def tier_c_cut(text, n, site: str = ""):
    """J-5153: a cut found in a helper whose output another module hands to a model. `text[:n]` (a negative `n` keeps
    the last -n characters) while `tier_c_whole` is off; `text` whole when it is on. Never raises."""
    try:
        if on("tier_c_whole"):
            return text
        return text[n:] if n < 0 else text[:n]
    except Exception:
        logger.debug("[flow_switch] tier_c_cut failed at %s; text passed whole", site)
        return text


def all_switches() -> dict:
    """Every known switch name mapped to its one-line meaning (a copy)."""
    try:
        return dict(SWITCHES)
    except Exception:
        return {}


if __name__ == "__main__":   # scripts/launch_servers.ps1 asks whether to start the take hub
    print("yes" if take_hub_needed() else "no")
