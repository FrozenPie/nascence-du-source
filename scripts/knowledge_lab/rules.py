"""Join rules that propose links to claims. Script only: no model, no text similarity beyond exact equality.

Strength classes (each link and reading carries its class, and class C carries weak: true):
  A  exact id or an edge that already exists in a store
  B  same cycle or same moment: an id on the claim side names a cycle or an observation, and the memory is
     reached through that cycle's or observation's own row. Where the last step to the memory is a timestamp
     match, the link says so (bridge) and gives the gap in seconds (dt_s)
  C  time window or text, with no id on either side. The weakest class

Every rule has one line (`why`) that says what it joins on. A rule yields
    (claim_id, (other_kind, other_id), flags)
where other_kind is "memfrag" (a memory fragment id), "claim" (another claim record) or "epoch".
"""
import bisect
import json
import re

EVIDENCE, MIRROR, GROUP = "K1_EVIDENCE/1", "K1_MIRROR_OF/1", "K1_GROUP_EVIDENCE/1"
STRENGTH = {"A": "exact_id_or_existing_edge", "B": "same_cycle_or_moment", "C": "time_window_or_text"}
THOUGHT_ORIGINS = ("inner_thought", "night_thought", "active_imagination", "subconscious_synthesis")
VECTOR_KEYS = ("centroid", "recent_vecs", "toks", "embedding", "last_synthesis_emb")

RULES = []


def rule(name, version, cls, link_type, why):
    def deco(fn):
        fn.rule = {"name": name, "version": str(version), "cls": cls, "strength": STRENGTH[cls],
                   "link_type": link_type, "why": why}
        RULES.append(fn)
        return fn
    return deco


# D-1499 (fix and re-read): what is not a claim, what is not evidence.
NOT_CLAIM_WORDS = ("", "none", "null", "n/a")
TALLY = re.compile(r"— \d+ time\(s\), most recent ")
MIN_COPY = 20


def is_claim(text):
    """False for no statement at all, and for a whole prompt scene stored where a finding should be."""
    t = (text or "").strip()
    if t.lower().rstrip(".") in NOT_CLAIM_WORDS:
        return False
    return not (t.startswith("Something you ") and "You went looking in what you have lived and read" in t)


def _flat(s):
    return " ".join((s or "").split()).lower()


def is_self_copy(claim_text, memory_text):
    """The memory is the claim said again: either one holds the other word for word (spacing and case aside)."""
    a, b = _flat(claim_text), _flat(memory_text)
    if not a or not b:
        return False
    if a == b:
        return True
    short, long = sorted((a, b), key=len)
    return len(short) >= MIN_COPY and short in long


class Ctx:
    """What the rules read: the claims and lazily loaded, read-only views of the memory tables."""

    def __init__(self, st, claims):
        self.st = st
        self.claims = claims
        self.by_store = {}
        for c in claims:
            self.by_store.setdefault(c["store"], []).append(c)
        self.frag_claim = {c["_fragment_id"]: c for c in claims if "_fragment_id" in c}
        self._frags = self._lived = self._light = None

    @property
    def frags(self):
        """fragment_id -> (timestamp, origin)."""
        if self._frags is None:
            self._frags = {}
            if self.st.has_table("memory_fragments"):
                self._frags = {f: (t, o) for f, t, o in
                               self.st.q("select fragment_id,timestamp,origin from memory_fragments")}
        return self._frags

    def content(self, fid):
        got = list(self.st.q("select content from memory_fragments where fragment_id=?", (fid,)))
        return (got[0][0] or "") if got else ""

    def sorted_ts(self, origins=None):
        rows = sorted((t, f) for f, (t, o) in self.frags.items()
                      if isinstance(t, (int, float)) and (origins is None or o in origins))
        return [t for t, _ in rows], [f for _, f in rows]

    @property
    def lived(self):
        if self._lived is None:
            self._lived = self.sorted_ts(("lived",))
        return self._lived

    @property
    def light(self):
        """cycle_id -> timestamp, only for cycles with exactly one light event (so the moment is not ambiguous)."""
        if self._light is None:
            self._light = {}
            if self.st.has_table("light_events"):
                self._light = dict(self.st.q("select cycle_id,min(timestamp) from light_events where cycle_id is not "
                                             "null and cycle_id<>'' group by cycle_id having count(*)=1"))
        return self._light


def nearest(index, t, before, after):
    """The fragment of a (times, ids) index nearest to t within [t - before, t + after], with its signed gap."""
    ts, ids = index
    lo, hi = bisect.bisect_left(ts, t - before), bisect.bisect_right(ts, t + after)
    if lo >= hi:
        return None
    i = min(range(lo, hi), key=lambda k: abs(ts[k] - t))
    return ids[i], round(ts[i] - t, 2)


def strings(o, path=""):
    if isinstance(o, str):
        yield path, o
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in VECTOR_KEYS:
                yield from strings(v, path + "/" + str(k))
    elif isinstance(o, list):
        for v in o:
            yield from strings(v, path + "[]")


# ---------------------------------------------------------------- class A

@rule("row_names_fragment", 1, "A", EVIDENCE, "a field of the claim's home row holds this memory's fragment_id")
def row_names_fragment(cx):
    fr = cx.frags
    for c in cx.claims:
        if c["store"] in ("fragments", "themes"):
            continue
        seen = set()
        for path, s in strings(c["_row"]):
            if s in fr and s not in seen:
                seen.add(s)
                yield c["id"], ("memfrag", s), {"field": path}


@rule("distilled_from_link", 1, "A", EVIDENCE,
      "memory_links has a distilled_from row from the claim fragment (parent) to this memory (child)")
def distilled_from_link(cx):
    if not cx.st.has_table("memory_links"):
        return
    fr = cx.frags
    for parent, child, w in cx.st.q("select parent_id,child_id,weight from memory_links where link_type='distilled_from'"):
        c = cx.frag_claim.get(parent)
        if c is not None and child in fr and child != parent:
            yield c["id"], ("memfrag", child), ({"home_weight": w} if isinstance(w, (int, float)) else {})


@rule("derived_from_column", 1, "A", EVIDENCE,
      "the claim fragment's derived_from column lists this memory's fragment_id")
def derived_from_column(cx):
    fr = cx.frags
    for fid, c in cx.frag_claim.items():
        d = c["_row"].get("derived_from")
        if not d or not d.startswith("["):
            continue
        try:
            items = json.loads(d)
        except ValueError:
            continue
        for x in dict.fromkeys(i for i in items if isinstance(i, str)):
            if x in fr and x != fid:
                yield c["id"], ("memfrag", x), {}


@rule("study_note_sitting", 1, "A", EVIDENCE,
      "the study note and this reading memory carry the same encounter_id (the note's first sitting)")
def study_note_sitting(cx):
    notes = {}
    for c in cx.by_store.get("fragments", []):
        if c["kind"] == "study_note" and c["_row"].get("encounter_id"):
            notes.setdefault(c["_row"]["encounter_id"], []).append(c)
    if not notes or not cx.st.has_table("memory_fragments"):
        return
    for fid, enc in cx.st.q("select fragment_id,encounter_id from memory_fragments where origin='reading' "
                            "and encounter_id is not null and encounter_id<>''"):
        for c in notes.get(enc, ()):
            yield c["id"], ("memfrag", fid), {"encounter_id": enc}


@rule("frontier_edge", 1, "A", EVIDENCE,
      "memory_edges has an edge from this memory to the question that holds the finding")
def frontier_edge(cx):
    qs = {c["home"]["id"]: c for c in cx.by_store.get("frontier", [])}
    if not qs or not cx.st.has_table("memory_edges"):
        return
    fr = cx.frags
    for src, dst, et in cx.st.q("select src_id,dst_id,edge_type from memory_edges where src_kind='fragment' "
                                "and dst_kind in ('question','frontier')"):
        if dst in qs and src in fr:
            yield qs[dst]["id"], ("memfrag", src), {"edge_type": et}


@rule("estate_home_id", 1, "A", MIRROR,
      "the estate node's id ends in the id of the stand or guidance belief its source field names")
def estate_home_id(cx):
    homes = {("guidance", c["home"]["id"]): c for c in cx.by_store.get("guidance", [])}
    homes.update({("commitment", c["home"]["id"]): c for c in cx.by_store.get("stands", [])})
    for c in cx.by_store.get("estate", []):
        src = c["_row"].get("source")
        tail = c["home"]["id"].split("_", 1)[-1]
        h = homes.get((src, tail))
        if h is not None:
            yield h["id"], ("claim", c["id"]), {"home_store": h["store"]}


@rule("theme_member_epoch", 1, "A", GROUP,
      "the theme row lists this epoch in member_epoch_ids (a group of memories, not one memory)")
def theme_member_epoch(cx):
    for c in cx.by_store.get("themes", []):
        for e in dict.fromkeys(c["_row"].get("member_epoch_ids") or []):
            yield c["id"], ("epoch", e), {"group_level": True}


# ---------------------------------------------------------------- class B

def _cycles(c):
    # D-1499 / F-3700: a pursuit's cycle_id is the conversation cycle that was current, not the cycle that made
    # the thought, so it joins nothing
    if c["store"] == "pursuits":
        return []
    out = []
    if c["_row"].get("cycle_id"):
        out.append(("cycle_id", c["_row"]["cycle_id"]))
    for x in c["_row"].get("cycle_ids") or []:
        if isinstance(x, str) and x != c["_row"].get("cycle_id"):
            out.append(("cycle_ids", x))
    return out


@rule("cycle_edge", 2, "B", EVIDENCE,
      "memory_edges says this memory was made from the cycle whose id the claim carries")
def cycle_edge(cx):
    by_cycle = {}
    for store in ("stands", "pursuits"):
        for c in cx.by_store.get(store, []):
            for field, cyc in _cycles(c):
                by_cycle.setdefault(cyc, []).append((c, field))
    if not by_cycle or not cx.st.has_table("memory_edges"):
        return
    fr = cx.frags
    for src, dst, et in cx.st.q("select src_id,dst_id,edge_type from memory_edges where src_kind='fragment' "
                                "and dst_kind='cycle'"):
        if src in fr:
            for c, field in by_cycle.get(dst, ()):
                yield c["id"], ("memfrag", src), {"cycle_field": field, "edge_type": et}


LIGHT_BEFORE_S, LIGHT_AFTER_S = 5.0, 60.0


@rule("cycle_light_lived", 2, "B", EVIDENCE,
      "the claim's cycle_id has one light event; this is the nearest lived memory from 5 s before to 60 s after it")
def cycle_light_lived(cx):
    light = cx.light
    if not light:
        return
    for store in ("stands", "pursuits"):
        for c in cx.by_store.get(store, []):
            for field, cyc in _cycles(c):
                t = light.get(cyc)
                if t is None:
                    continue
                got = nearest(cx.lived, t, LIGHT_BEFORE_S, LIGHT_AFTER_S)
                if got:
                    yield c["id"], ("memfrag", got[0]), {"cycle_field": field, "bridge": "timestamp", "dt_s": got[1],
                                                         "window_s": [-LIGHT_BEFORE_S, LIGHT_AFTER_S]}


OBS_WINDOW_S = 5.0


@rule("hypothesis_observation_moment", 1, "B", EVIDENCE,
      "a supporting observation id of the hypothesis has a timestamp; an observe or look activity event within "
      "5 s of it names this memory")
def hypothesis_observation_moment(cx):
    hyps = cx.by_store.get("hypotheses", [])
    if not hyps or not cx.st.has_table("activity_events"):
        return
    fr = cx.frags
    for c in hyps:
        for oid, t in (c.get("_obs_ts") or {}).items():
            if not isinstance(t, (int, float)):
                continue
            for ts, fid in cx.st.q("select ts,fragment_id from activity_events where ts between ? and ? and "
                                   "action_type in ('observe','look') and fragment_id is not null",
                                   (t - OBS_WINDOW_S, t + OBS_WINDOW_S)):
                if fid in fr:
                    yield c["id"], ("memfrag", fid), {"observation_id": oid, "bridge": "timestamp",
                                                      "dt_s": round(ts - t, 2), "window_s": [-OBS_WINDOW_S, OBS_WINDOW_S]}


# ---------------------------------------------------------------- class C (weakest)

MIN_TEXT, MAX_TEXT_MATCHES = 40, 5


@rule("pursuit_thought_text_equal", 1, "C", EVIDENCE,
      "an entry of the pursuit's thoughts list equals this thought memory's whole content, character for character")
def pursuit_thought_text_equal(cx):
    want = {}
    for c in cx.by_store.get("pursuits", []):
        for t in c["_row"].get("thoughts") or []:
            if isinstance(t, str) and len(t.strip()) >= MIN_TEXT:
                want.setdefault(t.strip(), []).append(c)
    if not want or not cx.st.has_table("memory_fragments"):
        return
    hits = {}
    marks = ",".join("?" * len(THOUGHT_ORIGINS))
    for fid, content in cx.st.q("select fragment_id,content from memory_fragments where origin in (%s)" % marks,
                                THOUGHT_ORIGINS):
        k = (content or "").strip()
        if k in want:
            hits.setdefault(k, []).append(fid)
    for k, fids in hits.items():
        if len(fids) > MAX_TEXT_MATCHES:
            continue
        for c in want[k]:
            for fid in fids:
                yield c["id"], ("memfrag", fid), {"join": "text_equal", "matches": len(fids)}


GUIDANCE_WINDOW_S = 60.0


@rule("guidance_first_ts_window", 1, "C", EVIDENCE,
      "this is the lived memory nearest in time to the belief's first_ts, within 60 s; no id joins them")
def guidance_first_ts_window(cx):
    for c in cx.by_store.get("guidance", []):
        t = c["_row"].get("first_ts")
        if isinstance(t, (int, float)):
            got = nearest(cx.lived, t, GUIDANCE_WINDOW_S, GUIDANCE_WINDOW_S)
            if got:
                yield c["id"], ("memfrag", got[0]), {"join": "time_window", "dt_s": got[1],
                                                     "window_s": [-GUIDANCE_WINDOW_S, GUIDANCE_WINDOW_S]}


PROC_WINDOW_S = 5.0


@rule("procedure_evidence_ts", 2, "C", EVIDENCE,
      "nearest lived memory within 5 s of a procedure evidence entry, holding its question if it has one; no id")
def procedure_evidence_ts(cx):
    procs = cx.by_store.get("procedures", [])
    if not procs:
        return
    index = cx.lived
    for c in procs:
        for n, e in enumerate(c["_row"].get("evidence") or []):
            t = e.get("ts") if isinstance(e, dict) else None
            if isinstance(t, (int, float)):
                got = nearest(index, t, PROC_WINDOW_S, PROC_WINDOW_S)
                q = _flat(e.get("q") if isinstance(e.get("q"), str) else "")
                if got and (not q or q in _flat(cx.content(got[0]))):
                    flags = {"join": "time_window", "dt_s": got[1], "window_s": [-PROC_WINDOW_S, PROC_WINDOW_S],
                             "evidence_index": n}
                    if isinstance(e.get("outcome"), str):
                        flags["home_outcome"] = e["outcome"]
                    yield c["id"], ("memfrag", got[0]), flags


@rule("guidance_understanding_text", 1, "C", MIRROR,
      "the guidance-understanding fragment's content contains the belief's whole principle text")
def guidance_understanding_text(cx):
    pr = [(c["text"].strip().lower(), c) for c in cx.by_store.get("guidance", []) if len(c["text"].strip()) >= MIN_TEXT]
    for c in cx.by_store.get("fragments", []):
        if c["kind"] != "guidance_understanding":
            continue
        low = c["text"].lower()
        got = [g for p, g in pr if p in low]
        if len(got) == 1:
            yield got[0]["id"], ("claim", c["id"]), {"join": "text_contains"}


def run(cx, only=None):
    """All proposals: {(link_type, claim_id, other_kind, other_id): [(rule, flags), ...]} and per-rule counts."""
    out, counts = {}, {}
    text = {c["id"]: c.get("text") for c in cx.claims}
    for fn in RULES:
        r = fn.rule
        if only and r["name"] not in only:
            continue
        seen = set()
        for cid, other, flags in fn(cx):
            key = (r["link_type"], cid, other[0], other[1])
            if key in seen:
                continue
            if r["link_type"] == EVIDENCE and other[0] == "memfrag":
                # a counter line ("observe the trap — 24 time(s)") says nothing; a copy of the claim is the claim
                mem = cx.content(other[1])
                if TALLY.search(mem) or is_self_copy(text.get(cid), mem):
                    continue
            seen.add(key)
            out.setdefault(key, []).append((r, flags))
        counts[r["name"]] = len(seen)
    return out, counts
