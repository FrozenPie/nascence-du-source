"""What went into an idle thought (shm_spine section 13, J-5769 and its follow-up; switch `source_record`).

`seed_part_sources` runs once when the seed is assembled (it appends nothing): for each part that is really in the
final list it notes the id the code still holds, or else the name of the source. A part nothing here knows is left
out, and the record stays marked partial. `after_thought_sources` writes the lot once the thought has an id.
Record only.
"""

# (local name in _think, source name): the local IS the part's text.
_WHOLE = (("_scene", "room_scene"), ("_pline", "presence"), ("_zh", "zone_h"), ("_fpl", "felt_preamble"),
          ("_an", "arrival_note"), ("_ah_txt", "ask_history"), ("_trail", "wandering_trail"),
          ("_lline", "listening"), ("_sline", "sound"), ("_fline", "sound_felt"), ("_tline", "thermal"),
          ("_wline", "touch"),
          ("_lgt", "light"), ("_sml", "smell"), ("_tex", "moment_texture"), ("_kn", "learned"),
          ("_sm", "evolved_meaning"), ("_od", "opener_diversity"), ("_ab", "ask_back"), ("_ni", "noted_insight"),
          ("_ts", "travis_said"), ("_om", "own_musing"), ("_cv", "conversation"), ("_cc", "climate_cup"))
# (how the part starts, source name): fixed sentences the code writes itself.
_HEAD = (("Right now: ", "witnessed_event"), ("The last thing discussed", "last_conversation"),
         ("A question lingering in you: ", "lingering_question"), ("Who you are becoming: ", "self_concept"),
         ("Uninvited, from the world outside", "uninvited_page"), ("The book is still warm", "reading_train"))


def _named(name):
    return ("seed_part", name)


def _collect(node, state, parts: list, s: dict) -> list:
    from core import source_record as _srec
    out = []

    def has(text) -> bool:
        t = str(text or "").strip()
        return bool(t) and any(t in p for p in parts)

    def starts(head) -> str:
        return next((p for p in parts if p.startswith(head)), "")

    fl = getattr(node, "_fl_delivered", None)
    if isinstance(fl, dict) and has(fl.get("text")):
        out.append(("question", fl.get("q_id")))
    for var, name in _WHOLE:
        if isinstance(s.get(var), str) and has(s[var]):
            out.append(_named(name))
    for head, name in _HEAD:
        if starts(head):
            out.append(_named(name))
    if has(s.get("_catfelt")):
        out.append(_named("cat"))
    dreams = getattr(state, "recent_dreams", None)
    if has(s.get("_ws")) and not str(s.get("_ws")).startswith("\nWhere the thread"):
        out.append(_named("waking_dream"))
    elif starts("A recent dream: ") and dreams:
        d = dreams[0]
        ident = d.get("dream_id") or d.get("id")
        out.append(("dream", ident) if ident else _named("recent_dream"))
    dm = s.get("_dm")
    if dm and has(dm[1]):
        out.append(_named("deep_memory"))
    ctop = s.get("_ctop")
    if isinstance(ctop, dict) and has(ctop.get("content")):
        out.append(("fragment", ctop.get("fragment_id")) if ctop.get("fragment_id") else _named("curiosity_recall"))
    if starts("WHAT TRAVIS HAS TOLD YOU BEFORE"):
        out += [("fragment", h.get("fragment_id")) for h in (s.get("_hits") or []) if h.get("fragment_id")]
    if s.get("divergent_id") and starts("A different memory, surfacing: "):
        out.append(("fragment", s["divergent_id"]))
    prev = s.get("prev")
    if prev and starts("What you were just thinking: "):
        out.append(_srec.last_thought_ref(prev) or _named("previous_thought"))
    if starts("You are MID-THREAD"):
        out.append(_srec.last_thought_ref(getattr(node, "_train_thread", "")) or _named("thread"))
    if s.get("_mblock") and has(s["_mblock"]):
        out += [("fragment", i) for i in (s.get("_mids") or [])]
    rs = s.get("_rs")
    if rs and has(rs[0]):
        out.append(("pursuit", rs[1]))
    tr = s.get("_tr")
    if tr and has(tr[0]):
        out.append(_named("commitment_trial"))
    bi = s.get("_bi")
    if bi and starts("Still with you from earlier"):
        out.append(_named("broadcast:" + str(bi.get("kind") or "?")))
    pc = s.get("_pc")
    if isinstance(pc, dict) and has(pc.get("text")):
        out.append(_named("concern:" + str(pc.get("source") or "?")))
    q = s.get("_seed")
    if isinstance(q, dict) and has(q.get("q")):
        out.append(_named("open_question"))
    return out


def seed_part_sources(node, state, seed_parts: list, scope: dict) -> None:
    try:
        node._src_seed = []
        from core import source_record as _srec
        _srec.new_thought()
        from core import creation_facts_detail as _cfd; _cfd.thought_began()   # J-5989, record only
        if _srec.on():
            node._src_seed = _collect(node, state, [str(p) for p in seed_parts], scope or {})
    except Exception:
        pass


def after_thought_sources(node, fid, thought: str = "", prompt_key: str = "") -> None:
    try:
        from core import creation_facts_detail as _cfd; _cfd.thought_stored(fid, prompt_key)   # J-5989, record only
    except Exception:
        pass
    try:
        ids = list(getattr(node, "_src_recall_ids", None) or [])
        named = list(getattr(node, "_src_seed", None) or [])
        node._src_recall_ids, node._src_seed = [], []
        from core import source_record as _srec
        if fid and (ids or named):
            _srec.fragment(fid, ids + named, partial=True, confidence=_srec.SURE_GIVEN)
        _srec.thought_stored(fid, thought)
    except Exception:
        pass
