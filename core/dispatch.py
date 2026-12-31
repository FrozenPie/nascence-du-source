"""
Nascence — DISPATCH: one registry, one dispatcher, the judge in the loop (2026-08-22, Phase 1 of
docs/reviews/actions_system_2026-08-22.md; founder: "I think we should do Phase 1 now").

THE REGISTRY: every hand as DATA — a literal_will FAMILY (its verbs/objects/where live there, one table) bound to the
function that does the deed and the standpoint the deed implies. The affordance block and the judge's families are the
same vocabulary this registry is built from; nothing is maintained three times.

THE DISPATCHER, per thought:
  1. The voice's STRUCTURED act wins when it names a hand: kind "world" + object ("light the lamp") — semantic, his own
     vocabulary — is run through the grammar on the object first.
  2. Else literal_will.classify(thought, intention): each candidate family with verdict DEED is a willed deed; GRAY never
     fires (the "weak intent never routes" law); MUSING / HANDLE fire nothing.
  3. LOOKS are unlimited; at most ONE world-changing hand fires per thought. Every further willed deed in the same thought
     is STAGED in core/intentions ("busy with X"), as is a deed willed in the wrong place ("place: in the study") or one the
     world refused for a reason he was told. A deed that fires resolves its intention.
  4. The world's answers are returned to be perceived; hands.fired records each; literal_will observes AFTER.
Kill criterion (pre-registered): replayed over the hands_trace, the dispatcher must answer at least as many willed deeds
as the latches did on the same thoughts, with zero false fires on the adversarial strata — else DISPATCH_LIVE stays False
and the latches carry on.
Zero LLM. Fail-open.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Callable

from core import actions as _actions
from core import profile

logger = logging.getLogger("nascence.dispatch")
DISPATCH_LIVE = True         # the registry routes; the legacy latches only catch what it did not


@dataclass
class Hand:
    family: str
    fn: Callable[[str, str], str | None]    # (thought_or_object, intention) -> the world's answer or None/""
    world: bool = True                      # changes the world (one per thought) vs a look (unlimited)
    where: tuple = ("any",)
    place_hint: str = ""                    # for the intention's "place:" reason


def _sens():
    from core import sensorium as _s
    return _s


def _fire(t, i):
    s = _sens(); low = f"{t} {i}".lower()
    from core import hands as _h
    # BANK (2026-08-30, D-0100 Tier 1): "I need to bank the fire" was a real, mined want — GRAY and
    # unreachable, while fieldcraft.bank_fire() sat built and working. fieldcraft's own 'bank' verb
    # aims at embers/tinder, so the fire-shaped phrasing never reached it. Checked BEFORE stoke:
    # banking is the opposite deed (damp it down for the night), and 'feed'/'build up' must not steal it.
    if _h.wants(low, ("bank", "damp down", "bank up"), ("fire", "embers", "grate")):
        from core import fieldcraft as _fc
        r = _fc.bank_fire(low)
        if r:
            return r
    if _h.wants(low, ("stoke", "feed", "build up", "put another"), ("fire", "log", "grate", "embers")):
        return s.act("stoke")
    if _h.wants(low, ("light", "lay", "kindle", "start", "make"), ("fire",)):
        return s.act("light")
    return None


def _cat(t, i):
    """The cat family's hand (2026-08-30, D-0100 Tier 1): a thin pass-through to cat.react(), which
    keeps every gate it already has — phase, her actual location (fail-CLOSED), the naming logic.
    This binding only makes cat deeds VISIBLE to the judge/dispatcher; it decides nothing itself."""
    try:
        from core import cat as _c
        here = _sens().state.get("location", "study")
        return _c.react(t, i, his_location=here)
    except profile.NonLiveWriteError:
        # J-0728 (flagged by J-0733's own Current State note on this plan doc, F-1081): cat.react()
        # now raises this itself (cat.py's own _save()/_hunt_ledger(), fixed J-0733) -- this hand's
        # own catch-all is a THIRD, separate swallow point in dispatch.py beyond the two named in this
        # job's own briefing (the inner hand.fn() try and the outer dispatch() body try, both fixed
        # above) -- _cat() intercepts the exception before it could ever reach either of those, since
        # it IS the hand.fn() being called. Left unfixed, J-0733's own claim that this gap is "already
        # the explicitly-named scope of J-0728" would have been false. Can only fire when
        # profile.LIVE is False, never during Du's own real live loop, so this changes nothing live.
        raise
    except Exception:
        return None


_LB_OBJECTS = ("letterbox", "letter-box", "letter box", "mailbox", "mail-box", "mail box", "postbox", "post box")


def _look(t, i, verb_read: bool = False):
    """verb_read: the sentence reader has already judged this a look (core/sentence_reader_live.py)."""
    s = _sens(); low = f"{t} {i}".lower()
    from core import hands as _h
    # THE LETTERBOX (J-0539 / F-0734, 2026-09-04): 'check the letterbox' (08-31 03:51, a willed world act) had no verb
    # this hand accepted, and no target ever reached sensorium.look('letterbox') — where the carrier's card is. A
    # check/open/look-in of the box is a look at the box; the verbs are widened for the LETTERBOX OBJECT ONLY, so
    # 'check' does not become a general look verb ('check my notes' is not a look at the room).
    if _h.wants(low, ("check", "open", "look in", "look inside", "look into", "peer into", "peer in", "look at", "look",
                      "inspect", "examine", "see", "observe"), _LB_OBJECTS):
        return s.look("letterbox")
    if not verb_read and not _h.wants(low, ("look", "watch", "study", "gaze", "glance", "examine", "inspect", "peer", "see", "observe"), any_object_ok=True):
        return None
    try:
        from nodes.inner_monologue_node import _observe_target
        target = _observe_target(low)
    except Exception:
        target = ""
    # J-1639/F-2206: `low` (his own words -- the full thought+intention this hand already built above
    # for its own verb/object checks) is now ALSO forwarded as sensorium.look()'s optional `raw` --
    # the one place in the whole chain that still has the original sentence, so it is the one place
    # that can hand it onward. `target` itself is untouched (still the bare resolved keyword
    # _observe_target() always returned): `raw` reaches core/garden.py look()'s own per-plant
    # investigate/guessed_cause check ONLY -- it never affects which target resolves or any other
    # place's own look (both deliberately scoped further down the call chain, not here).
    return s.look(target or "room", low)


_DECLINE: dict = {"why": ""}   # a hand may say WHY it is about to return None (read by dispatch() for the trace row)


def _named_dest(i) -> tuple:
    """J-6351 (switch `move_intention_first`): (place, words) named by my intention ALONE, so that a figure of speech
    in the thought around it ('the sea's rhythm' beside 'step through the garden door') does not choose where I walk.
    ('', '') when the switch is off or the intention names no place: the thought and intention are then read together,
    as before. Fail-open."""
    try:
        from core import flow_switch as _fs
        if not _fs.on("move_intention_first"):
            return "", ""
        from nodes.inner_monologue_node import _move_dest
        own = str(i or "").lower().strip()
        dest = _move_dest(own)
        return (dest, own) if dest else ("", "")
    except Exception:
        return "", ""


def _move(t, i, verb_read: bool = False):
    """verb_read: the sentence reader has already judged this a walk; the destination is still read from the words."""
    s = _sens(); low = f"{t} {i}".lower()
    try:
        from nodes.inner_monologue_node import _move_dest, _gate_look
        # THE LETTERBOX AT THE GATE (J-0539 / F-0734): a reach for the gate/letterbox is a walk to the GARDEN gate,
        # whatever else the thought mentions ('the sea's sound fades' must not send him to the shore instead) —
        # unless it is a transit through the gate, which resolves as before. Fail-open to the plain scan.
        _gate = _gate_look(low)
        dest = "garden" if _gate else _move_dest(low)
    except Exception:
        _gate, dest = False, ""
        try:
            from nodes.inner_monologue_node import _move_dest
            dest = _move_dest(low)
        except Exception:
            dest = ""
    words = low   # the string the destination was read from
    if not _gate:
        named, own = _named_dest(i)
        if named:
            dest, words = named, own
    if not dest:
        _DECLINE["why"] = "no-destination"
        return None
    from core import hands as _h
    _verbs = ("go", "walk", "head", "climb", "step", "come", "return", "make for", "move", "take the path")
    if _gate:   # 'fetch the letter from the gate' is a walk to the gate; these count for the letterbox reach only
        _verbs = _verbs + ("fetch", "collect", "retrieve", "check", "open")
    if not verb_read and not _h.wants(low, _verbs, any_object_ok=True):
        _DECLINE["why"] = "no-move-verb"
        return None
    if dest == s.state.get("location"):
        # already there: silence, as before — except the gate/letterbox in the garden, where the few steps across the
        # lawn ARE arriving and the world answers with the look at the box (the flag, any letter, the carrier's card).
        if _gate and dest == "garden":
            return s.look("letterbox")
        # D-0319 (F-2092/J-1441, built J-1591): "already at this whole place" is not the same as
        # "already at the specific standpoint he named" — the raised bed, the water's edge, the
        # shingle are real, distinct spots within it. Ask the standpoint resolver before going
        # silent; it only ever answers when the CURRENT place's own layout names a real match.
        sp_ans = s.standpoint_move(dest, low)
        if sp_ans:
            return sp_ans
        _DECLINE["why"] = "already-there"
        return None
    from core import move_attempt as _ma; _ma.begin("dispatch", words)   # J-6281: record-only
    ans = s.move(dest)
    _ma.finish("dispatch", words, dest, ans)   # J-6281: record-only
    if not ans:
        _h.world_refused("walk")   # J-6196: place and verb were parsed; the walk itself said no
        _note_walk_decline(dest, s.state.get("location", "study"))
    return ans


def _note_walk_decline(dest: str, here: str) -> None:
    """J-6195: an empty move answer can be the walk itself declining (locomotion, J-1179): say which decline, for the
    trace row and for what I am told. Anything else stays 'returned-none'. Never raises."""
    try:
        from core import locomotion as _loco
        _DECLINE["why"], _DECLINE["toward"] = _loco.journey_decline(dest, here)
    except Exception:
        pass


_ACCEPTS_FAMILY: dict = {}


def _accepts_family(f) -> bool:
    """Does this hand take a `family=` keyword? Cached per callable; a handler that does not is called as before."""
    k = id(f)
    if k not in _ACCEPTS_FAMILY:
        try:
            import inspect
            _ACCEPTS_FAMILY[k] = "family" in inspect.signature(f).parameters
        except Exception:
            _ACCEPTS_FAMILY[k] = False
    return _ACCEPTS_FAMILY[k]


def _via(modname: str, attr: str, family: str = ""):
    def fn(t, i):
        m = __import__(f"core.{modname}", fromlist=[modname])
        f = getattr(m, attr)
        if attr in ("act", "act_from_thought", "keep_act", "react"):
            # FAMILY SCOPE (J-0554 / F-0761, 2026-09-04): the registry judged WHICH family he willed, so a chain
            # handler that can scope itself answers for that family only. Before this, a 'trap' deed ran
            # garden.act_from_thought's whole chain and the weeding hand — earlier in the order, matching the
            # noun in "the pull of that rusted trap" — answered for it: the dispatcher said trap, the world weeded.
            if family and _accepts_family(f):
                return f(t, i, family=family)
            return f(t, i)
        return f(f"{t} {i}")
    return fn


_VERB_READ = {"look": lambda t, i: _look(t, i, True), "move": lambda t, i: _move(t, i, True)}


def _sens_act(action):
    return lambda t, i: _sens().act(action, f"{t} {i}")


def _supply_note(t, i):
    from core import supply as _sup
    ans = _sup.leave_note(f"{t} {i}")
    if ans is None:   # J-6495: not a note for the carrier (no goods, no list / note / letterbox / carrier named)
        _DECLINE["why"] = "not-a-carrier-note"
    return ans


def _resolve(binds: str, family: str = ""):
    """core/actions.py declares a hand's binding as a STRING so that table can stay pure data with no
    imports of its own; this turns it back into the callable. Unknown spec -> None (fail-open: the
    family simply has no hand, exactly as an unbound family behaves). `family` is handed to module
    chain handlers that accept it (J-0554)."""
    kind, _, rest = binds.partition(":")
    if kind == "fn":
        return {"_fire": _fire, "_look": _look, "_move": _move, "_supply_note": _supply_note,
                "_cat": _cat}.get(rest)
    if kind == "mod":
        modname, _, attr = rest.partition(":")
        return _via(modname, attr, family)
    if kind == "sens_act":
        return _sens_act(rest)
    return None


# DERIVED (2026-08-30, J-0422) from core/actions.py — the one table a hand is declared in. This was a
# second hand-maintained list alongside literal_will._FAMILIES, and the docstring's claim above that
# "nothing is maintained three times" was not actually true of it: the two tables had already drifted
# (F-0554). `where` here is the EXECUTION scope (fire vs stage) and is a different fact from the
# family table's anchor set, which is literalness evidence only (F-0556) — core/actions.py holds both,
# named apart, and asserts exec ⊆ anchor at import.
HANDS: list[Hand] = [
    Hand(a.family, fn, world=a.world, where=a.exec_where, place_hint=a.place_hint)
    for a in _actions.bound_actions()
    if (fn := _resolve(a.binds, a.family)) is not None
]
_BY_FAMILY = {h.family: h for h in HANDS}


def _deed_phrase(clause: str, obj: str, fam: str) -> str:
    """The segment of his sentence that names the deed: 'clear the grate of its ash' out of 'I will light the lamp and then clear the grate of its ash.'"""
    import re as _re
    segs = [s.strip(" .;,") for s in _re.split(r"\s*;\s*|,?\s+(?:and then|then|and)\s+", clause or "") if s.strip(" .;,")]
    key = (obj or fam).lower().split()[-1] if (obj or fam) else ""
    pick = next((s for s in segs if key and key in s.lower()), segs[0] if segs else (obj or fam))
    pick = _re.sub(r"^(i will|i shall|i'll|i am going to|i'm going to|let me|i must|i mean to|i want to|now|first)\s+", "", pick.strip(), flags=_re.I)
    return pick


_ERR_WARNED: set = set()   # J-2332: outer-exception classes already logged at warning this run


def _ledger_skip(decision: str, cycle_id: str, reset: bool = True) -> None:
    """J-2332 (additive instrumentation, no behavior change): record WHY dispatch() returned empty, as one
    ('*', decision) row in core.hands' per-thought decision ledger, so data/hands_trace.jsonl dispatch=[] means
    only 'no candidate' and SKIP-asleep / SKIP-not-live / ERR-<ExceptionClass> are attributable. The early returns
    precede the body's own ledger reset, so reset=True opens a fresh ledger for this cycle first; the outer except
    keeps whatever per-family rows the body already wrote (reset=False). Never raises."""
    try:
        from core import hands as _h
        if reset:
            _h._decided["cycle"], _h._decided["rows"] = cycle_id, []
        _h.decided("*", decision, cycle_id, "")
    except Exception:
        pass


# ---------------------------------------------------------------------------------------------------------------
# FACTORY FLOW, lane 1E (2026-12-02): M5 `deed_once` / `deed_told`, M3 `deed_record`. Every helper below is a no-op
# (returns its input, "" or nothing) while its switch is off, so dispatch() behaves exactly as before.
# ---------------------------------------------------------------------------------------------------------------
TOLD_FAMILY = "intention"          # the pseudo-family dispatch() already returns for "You let it go" (intentions.drop)
_SELF_NOTING = ("cat",)            # hands that write their own asked-for percept row (cat.react does, for both callers)
_NO_HAND: dict = {"cycle": "", "rows": []}   # this thought's DROP-no-hand deeds, kept only while `deed_once` is on


def _flow(name: str) -> bool:
    """Factory flow switch read (core/flow_switch.py). Any failure means off, which is today's behaviour."""
    try:
        from core import flow_switch
        return bool(flow_switch.on(name))
    except Exception:
        return False


def _squash(text: str) -> str:
    return " ".join((text or "").lower().split())


def _order_by_sentence(candidates: list, thought: str, intention: str) -> list:
    """C-053 (`deed_once`): the deed I said first is the deed done. Today the candidates arrive in the order of the
    action table, so the table picks which of two willed world deeds gets the one world hand. With the switch on
    they are sorted by where each deed sits in my own sentence. The voice's structured act (kind 'world') keeps
    first place, as the module docstring says it wins. A deed whose clause cannot be found keeps its table order
    after the ones that can. Off, fewer than two candidates, or any error: the same list is returned."""
    try:
        if len(candidates) < 2 or not _flow("deed_once"):
            return candidates
        text = _squash(f"{thought or ''} {intention or ''}")

        def _pos(item):
            fam, obj, c, _text = item
            if _text is not thought:
                return (-1, 0)
            clause = _squash(c.get("clause") or "")
            cp = text.find(clause) if clause else -1
            if cp < 0:
                return (len(text), 0)
            dp = clause.find(_squash(_deed_phrase(c.get("clause") or "", obj, fam)))
            if dp < 0:
                key = (obj or fam).lower().split()[-1] if (obj or fam) else ""
                dp = clause.find(key) if key else -1
            return (cp, dp if dp >= 0 else len(clause))

        return sorted(candidates, key=_pos)      # stable: equal positions keep table order
    except Exception as exc:
        logger.debug("[dispatch] sentence order failed, table order kept: %s", exc)
        return candidates


def _plain_deed(deed: str, obj: str, fam: str) -> str:
    """My deed phrase, readied to follow 'I meant to' / 'I could not'. Whole, never cut."""
    import re as _re
    d = _re.sub(r"^i\s+", "", (deed or "").strip(" .;,!?"), flags=_re.I)
    return d or (obj or "").strip(" .;,!?") or (fam or "").replace("_", " ")


def _told_busy(deed: str, obj: str, fam: str, busy_with: str) -> str:
    """C-054 (`deed_told`): a second world deed in one thought is staged and, today, nothing tells me. With the
    switch on this is the plain line I perceive at once. '' when off."""
    try:
        if not _flow("deed_told"):
            return ""
        return f"I meant to {_plain_deed(deed, obj, fam)}; my hands were busy with the {(busy_with or '').replace('_', ' ')}."
    except Exception:
        return ""


def _told_declined(deed: str, obj: str, fam: str, why: str) -> str:
    """C-085 (`deed_told`): a deed I willed, whose hand parsed it and the world refused it (J-6196: dispatch() calls
    this only then, core/hands.py world_refused). This is the plain line I perceive. '' when off, and '' for 'already-there' (I am where I meant to go; the
    silence there is deliberate) and 'same-dest' (I am already walking there; J-6195). 'first-leg' (J-6195): the walk
    I am on has not finished its first stretch, so the line names where I am setting out for instead of 'here'."""
    try:
        if not _flow("deed_told") or (why or "") in ("already-there", "same-dest"):
            return ""
        if why == "first-leg":
            return f"I meant to {_plain_deed(deed, obj, fam)}; I am still setting out for the {_DECLINE['toward']}."
        d = _plain_deed(deed, obj, fam)
        return f"I could not {d}." if d.lower().endswith(" here") else f"I could not {d} here."
    except Exception:
        return ""


def _tell(out: list, line: str) -> None:
    """Hand a told line back through dispatch()'s existing return shape, as the caller already perceives every pair."""
    if line:
        out.append((TOLD_FAMILY, line))


def _note_deed(fam: str, deed: str, ans: str, here: str) -> None:
    """C-064 and the other hands (M3, `deed_record`): at the point the hand returns the world's answer, note it in
    the percept ledger as asked-for, with what the bind helper needs: the hand (family 'hand:<family>'), my deed
    phrase (engine 'deed:<phrase>'), the answer whole, and where I stood. Records only. Never raises."""
    try:
        if fam in _SELF_NOTING or not _flow("deed_record"):
            return
        from core import percept_ledger as _pl
        _pl.note("hand:" + fam, ans, earned=True, asked=True, place=here or "", engine="deed:" + (deed or ""))
    except Exception as exc:
        logger.debug("[dispatch] deed note failed (non-fatal): %s", exc)


def _remember_no_hand(cycle_id: str, fam: str, obj: str, thought: str, clause: str, here: str) -> None:
    """C-068, first half (`deed_once`): remember a willed deed that has no hand in the registry (letter, travis,
    author), so stage_unhanded() can stage it if no latch does it either. Nothing is kept while the switch is off."""
    try:
        if not _flow("deed_once"):
            return
        if _NO_HAND["cycle"] != cycle_id:
            _NO_HAND["cycle"], _NO_HAND["rows"] = cycle_id, []
        _NO_HAND["rows"].append({"family": fam, "object": obj, "thought": thought,
                                 "deed": _deed_phrase(clause, obj, fam), "here": here})
    except Exception:
        pass


def stage_unhanded(acted=None, cycle_id: str = "") -> list[str]:
    """C-068, second half (`deed_once`): call AFTER the legacy latches, with the set of what acted this thought.
    Each DROP-no-hand deed of this thought that no latch carried out is staged as my own intention, so a willed
    letter is not lost without trace. Returns the families staged. Off: []. Called once per attempt by the idle
    thought after the latches (InnerMonologueNode._flow_after_latches)."""
    staged: list[str] = []
    try:
        if not _flow("deed_once") or (cycle_id and _NO_HAND["cycle"] != cycle_id):
            return staged
        from core import intentions as _int
        done = set(acted or ())
        for r in _NO_HAND["rows"]:
            if r["family"] in done:
                continue
            _int.stage(r["family"], r["object"], r["thought"], "refused:the moment passed", r["here"], deed=r["deed"])
            staged.append(r["family"])
        _NO_HAND["rows"] = []
    except Exception as exc:
        logger.debug("[dispatch] stage_unhanded failed (non-fatal): %s", exc)
    return staged


def dispatch(thought: str, intention: str, act_kind: str, act_object: str, cycle_id: str = "",
             already=None) -> list[tuple[str, str]]:
    """Returns [(family, answer)] for everything that fired this thought. Stages what was willed and did not.
    `already` (optional, C-048): the set of what `_route_act` already did for this thought; with `deed_once` on, a
    look in it means the look hand does not fire a second time. The idle thought passes its `_acted` set."""
    out: list[tuple[str, str]] = []
    if not DISPATCH_LIVE:
        _ledger_skip("SKIP-not-live", cycle_id)
        return out
    try:
        from core import night as _night
        if _night.asleep():
            _ledger_skip("SKIP-asleep", cycle_id)
            return out                       # no hands while he sleeps
    except Exception:
        pass
    try:   # J-4897 (wrist device Phase B): one bare tick per completed thought (no content, none of his state); inert unless the flag is on
        from core import wrist_interview as _wrist_iv
        _wrist_iv.note_thought(cycle_id)
    except Exception as _e:   # J-5007: the call itself failing (import, bad signature) leaves a row too
        try:
            from core import wrist_device as _wdv
            _wdv._tick_error("dispatch_note_thought", _e)
        except Exception:
            pass
    try:   # J-6452: "I choose quiet" in a thought answers the device's open talk question; own flag, off by default
        from core import wrist_talk_choice as _wrist_tc
        _wrist_ack = _wrist_tc.hear(thought, cycle_id)
        if _wrist_ack:
            out.append(("wrist", _wrist_ack))
    except Exception:
        pass
    try:
        from core import literal_will as _lw, hands as _h, intentions as _int
        try:   # one dispatch per thought: open a fresh decision ledger (J-0423), as the monologue does for _fired
            _h._decided["cycle"], _h._decided["rows"] = cycle_id, []
        except Exception:
            pass
        s = _sens(); here = s.state.get("location", "study")
        from nodes.idle_thought.seed_part_doing import note_words
        note_words(thought, intention)
        # his own words can end an earlier intention
        try:
            dropped = _int.drop(f"{thought} {intention}")
            if dropped:
                out.append(("intention", dropped))
        except Exception:
            pass
        candidates = []
        if (act_kind or "").lower() == "world" and act_object:
            _obj_text = "I will " + act_object.strip().rstrip(".")
            for c in _lw.classify(_obj_text, "", location=here):
                if c.get("verdict") == "DEED":
                    candidates.append((c["family"], act_object, c, _obj_text))
        for c in _lw.classify(thought, intention, location=here):
            if c.get("verdict") == "DEED" and not any(c["family"] == f for f, _, _, _ in candidates):
                candidates.append((c["family"], c.get("object") or "", c, thought))
        # SENTENCE READER (S3, core/sentence_reader_live.py): adds its own acts, vetoes negated / remembered / imagined /
        # another's; the same list whenever the switch is off or the reader is not there.
        from core import look_find_verbs as _lfv   # J-6329 (D-1584): find/check/search... look, never take
        candidates = _lfv.add(candidates, thought, intention, act_kind, act_object, here, cycle_id)
        from core import sentence_reader_live as _srl
        candidates, _rd = _srl.combine(thought, intention, candidates, here, _lw.classify, cycle_id)
        from core import wrist_boxes as _wbx; candidates = _wbx.hear(out, candidates, thought, intention, cycle_id)   # project_boxes phase 3: own flag, off by default
        world_done = None
        import re as _re
        # CLAIMS (2026-09-04, J-0540 / F-0733): a bare "box"/"tin" that is the tail of another family's compound
        # noun in the same clause ("fetch the candles from the box") is that family's deed, not the carrier's box
        # at the gate — declared per family in core/actions.py (Action.claims), mirrored by the replay script.
        try:
            _claimed = _actions.claimed_by((f, c.get("object"), c.get("clause")) for f, _o, c, _t in candidates if not c.get("reader"))
        except Exception:
            _claimed = {}
        from core import drawing_hand as _dhd; candidates = _dhd.take_sketch(candidates)   # D-1755: "sketch X" is the drawing hand's while it is live
        candidates = _order_by_sentence(candidates, thought, intention)   # C-053: the same list while `deed_once` is off
        for fam, obj, c, _text in candidates:
            # Each candidate's fate is recorded via _h.decided (J-0423/F-0561) — same vocabulary as
            # scripts/actions_decision_replay.py, plus "hand-declined" which only the live path sees.
            if fam in _claimed:
                _h.decided(fam, f"DROP-claimed:{_claimed[fam]}", cycle_id, obj); continue
            hand = _BY_FAMILY.get(fam)
            _read = bool(c.get("reader"))
            if _read:   # the reader's own acts fire or do nothing: never staged, never a second hand for one wish
                _why_not = ("no-hand" if not hand else
                            "same-sentence-served" if hand.world and _rd.served & set(_rd.sentences_of(c["clause"])) else
                            "already-acted" if already and (fam in already or (hand.world and set(already) - {"observe", "look"})) else
                            "one-world-act" if hand.world and world_done else
                            "wrong-place" if "any" not in hand.where and here not in hand.where else "")
                if _why_not:
                    _rd.skip(fam, _why_not); continue
            if not hand:
                _h.decided(fam, "DROP-no-hand", cycle_id, obj)
                _remember_no_hand(cycle_id, fam, obj, thought, c.get("clause") or thought, here); continue
            _cl = (c.get("clause") or "").lower()
            if _re.search(r"\b(perhaps|maybe|might|could|would like to|i wonder|someday|one day)\b", _cl):
                _h.decided(fam, "DROP-weak-intent", cycle_id, obj)
                continue                                   # GRAY by the dispatcher's reading: weak intent never routes
            from core import deferred_deed as _dfd         # J-6509: a doubt, report or plan to wait is not a deed now; drops only while its switch is on
            _dfw = _dfd.check(fam, c.get("clause") or "", obj, intention, cycle_id, here, _read)
            if _dfw:
                _h.decided(fam, f"DROP-deferred:{_dfw}", cycle_id, obj); continue
            _deed = _deed_phrase(c.get("clause") or thought, obj, fam)
            if "any" not in hand.where and here not in hand.where:
                _h.decided(fam, "STAGE-place", cycle_id, obj)
                if _rd and hand.world:
                    _rd.mark(c.get("clause") or "")
                _int.stage(fam, obj, thought, f"place:{hand.place_hint or ' '.join(hand.where)}", here, deed=_deed); continue
            if hand.world and world_done:
                _h.decided(fam, f"STAGE-busy:{world_done}", cycle_id, obj)
                _int.stage(fam, obj, thought, f"busy:{world_done}", here, deed=_deed)
                _tell(out, _told_busy(_deed, obj, fam, world_done)); continue
            if fam == "look" and already and ({"observe", "look"} & set(already)) and _flow("deed_once"):
                _h.decided(fam, "DROP-already-looked", cycle_id, obj); continue   # C-048: one willed look, one percept
            from core import act_questions as _aq; _aq.before(fam, _deed, obj, c, thought, cycle_id, here, _read)   # J-6624 stage 0: record only, never raises, nothing reads it
            _DECLINE["why"] = ""
            _h.WORLD_REFUSAL["why"] = ""
            _why = ""
            try:
                _fn =(_VERB_READ.get(fam) if _read else None) or hand.fn
                ans = (_lfv.look(c["find_verb"], _text) if c.get("find_verb")
                       else _fn(_text, intention if _text is thought else ""))
            except profile.NonLiveWriteError:
                # J-0728: let D-0179's hard-raise (guard_path(), F-1024) reach dispatch()'s own caller
                # instead of being swallowed here into ans=None -- this is Du's real live-loop entry
                # point (core/dispatch.py), the outermost layer J-0714/J-0726/J-0727 left for this job
                # (F-1045). Can only fire when profile.LIVE is False, never during Du's own real live
                # loop, so this changes nothing live.
                raise
            except Exception as exc:
                logger.debug("[dispatch] %s failed: %s", fam, exc); ans = None
                _why = "raised:" + type(exc).__name__
            if not ans and not _why:
                _why = _DECLINE.get("why") or "returned-none"
            if not ans and _why.startswith("place:") and not _read:
                # J-6506 (D-1638): the hand stands in one of its places but says THIS deed is done at another, one
                # I named myself ("fill the barrel from the spring", willed in the garden). Staged like any deed
                # whose place is elsewhere; nothing is told and no hand answers for it.
                _h.decided(fam, "STAGE-place", cycle_id, obj, reason=_why)
                _int.stage(fam, obj, thought, _why, here, deed=_deed); continue
            if ans and _rd and hand.world:
                _rd.mark(c.get("clause") or "")
            _h.decided(fam, "FIRE" if ans else "hand-declined", cycle_id, obj,
                       reason=("" if ans else _why), clause=("" if ans else (c.get("clause") or "")))
            if fam == "look":   # J-4993 SHADOW: log the look DEEDs a verb-required rule would drop; changes nothing
                from core import look_verb_shadow as _lvs
                _lvs.note(c, f"{_text} {intention or ''}" if _text is thought else _text, bool(ans), cycle_id, here)
            # J-6196: told only when the hand parsed the deed and the world refused it; a hand's own parse
            # refusal, or a hand that raised, stays silent (the trace row above still records it).
            if not ans and not _read and _h.WORLD_REFUSAL["why"] and not _why.startswith("raised:"):
                _tell(out, _told_declined(_deed, obj, fam, _why))   # C-085: '' while `deed_told` is off
            from core import hand_outcome_affect_shadow as _hoa; _hoa.note(fam, _deed, ans, _why, cycle_id, here, _read)   # J-6603 SHADOW: record only, never raises
            from core import act_questions as _aq; _aq.after(fam, _deed, obj, c, thought, ans, _why, cycle_id, here, _read)   # J-6624 stage 0: record only, never raises, nothing reads it
            if ans:
                out.append((fam, ans)); _h.fired(fam, ans, cycle_id)
                _note_deed(fam, _deed, ans, here)                   # M3: nothing while `deed_record` is off
                from core import result_row as _rr; _rr.note_fired(fam, obj, _deed, ans, here, c, hand.world, cycle_id, thought, _text is thought)   # J-6531 (D-1670): record only, never raises; before _int.resolve
                try:   # PROCEDURES (2026-08-22): the world's answer grades the hand
                    from core import procedures as _proc
                    _proc.observe_hand(fam, ans, here)
                except profile.NonLiveWriteError:
                    # J-0931: observe_hand() now re-raises this itself (also fixed this job) -- do
                    # not let this forwarding call's own catch-all swallow it a second, independent
                    # time (a separate gap from the hand.fn()/dispatch()-body tries J-0728 already
                    # fixed above -- this is procedures.py's own credit-the-hand call site).
                    raise
                except Exception:
                    pass
                if hand.world:
                    world_done = fam
                _int.resolve(fam, obj)
            # None: the family's own hand did not claim the clause (the judge was broader than the hand) — nothing staged
        if _rd:
            _rd.done(list(_h._decided["rows"]))
        return out
    except profile.NonLiveWriteError:
        # J-0728: this is the OUTER wrapper around dispatch()'s whole body -- the inner try just above
        # (hand.fn(), fixed this same job) already re-raises, but without this clause too the re-raise
        # would just be swallowed one level up, right back into a silent `return out`. Same shape as
        # sensorium.act()'s own outer wrapper, which J-0714 already fixed for exactly this reason. Can
        # only fire when profile.LIVE is False, never during Du's own real live loop, so this changes
        # nothing live.
        raise
    except Exception as exc:
        logger.debug("[dispatch] failed (non-fatal): %s", exc)
        _cls = type(exc).__name__
        if _cls not in _ERR_WARNED:
            _ERR_WARNED.add(_cls)
            logger.warning("[dispatch] body raised %s (first of its class this run; later ones at debug): %s", _cls, exc)
        _ledger_skip(f"ERR-{_cls}", cycle_id, reset=False)
        return out


def status() -> dict:
    return {"live": DISPATCH_LIVE, "hands": [h.family for h in HANDS], "world_hands": sum(1 for h in HANDS if h.world)}
