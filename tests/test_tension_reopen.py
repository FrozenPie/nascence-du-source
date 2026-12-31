"""J-5394: the reopen path for a resolved tension (flow switch `tension_reopen`) and the whole resolving thought.
Every path is a tmp_path; the shadow store is never opened (its connection is stubbed to raise); no model call."""
import asyncio
import json
import os
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core import flow_switch, tension_ledger, tension_reopen  # noqa: E402

LONG = ("I have settled this for myself and I will keep the lamp by the window from now on. " * 6).strip()   # > 300


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_") or k.startswith("NASCENCE_TENSION_"):
            monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr(flow_switch, "_SWITCH_F", tmp_path / "flow_switches.json")
    monkeypatch.setattr(tension_reopen, "_REOPEN_LOG", tmp_path / "tension_reopens.jsonl")
    monkeypatch.setattr(tension_ledger, "_ATTEMPTS_LOG", tmp_path / "tension_judge_attempts.jsonl")
    import core.memory.store as store

    def _no_db(*a, **k):
        raise RuntimeError("the live store is not opened in this test")
    monkeypatch.setattr(store, "_connect", _no_db)
    flow_switch._reset_cache()
    yield
    flow_switch._reset_cache()


def _set(tmp_path, **switches):
    (tmp_path / "flow_switches.json").write_text(json.dumps(switches), encoding="utf-8")
    flow_switch._reset_cache()


def _rows(path):
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]


def _unit(i, j=None, w=0.0):
    """A 384-dim unit vector on axis i, tilted toward axis j by weight w (cosine with axis i = 1/sqrt(1+w*w))."""
    v = np.zeros(384, dtype=np.float32)
    v[i] = 1.0
    if j is not None:
        v[j] = w
    return v / np.linalg.norm(v)


REF = _unit(0)                 # the tension's centroid as it stood at the close
NEAR = _unit(0, 1, 0.5)        # cosine 0.894 with REF: my thought is about what was closed
FAR = _unit(0, 1, 1.5)         # cosine 0.555 with REF: in the cluster, but not about what was closed


def _tension(**over):
    t = {"id": "t-1", "label": "unresolved: the lamp by the window", "count": 4, "resolved": True,
         "resolved_ts": 1000.0, "resolving_thought_id": "cyc-7", "resolution_thought": LONG,
         "resolution_sim": 0.81, "member_event_ids": ["e1", "e2", "e3"], "resolved_centroid": REF.tolist()}
    t.update(over)
    return t


def _lookup(table):
    def f(ids):
        return [(i, table[i][0], table[i][1], table[i][2]) for i in ids if i in table]
    return f


MEMBERS = [{"event_id": "e1", "timestamp": 900.0, "vec": REF}, {"event_id": "e2", "timestamp": 950.0, "vec": REF},
           {"event_id": "e3", "timestamp": 990.0, "vec": REF}, {"event_id": "e0", "timestamp": 1400.0, "vec": NEAR},
           {"event_id": "e4", "timestamp": 1500.0, "vec": NEAR}]
TABLE = {"e0": (1400.0, "unresolved_thought", "The lamp again. Am I done with it?"),
         "e4": (1500.0, "unresolved_thought", "I thought the lamp was settled, but it is not. " + LONG)}


def _row(eid, ts, vec, source="unresolved_thought", text=None, blob=False):
    """One shadow_events row as the scan hands it over (a dict here; sqlite3.Row answers the same calls)."""
    r = {"event_id": eid, "timestamp": ts, "source": source,
         "rejected_draft": TABLE[eid][2] if text is None and eid in TABLE else (text or "a thought")}
    if blob:
        r["embedding"] = np.asarray(vec, dtype=np.float32).tobytes()
    else:
        r["vec"] = vec
    return r


ROWS = [_row("e4", 1500.0, NEAR), _row("e0", 1400.0, NEAR), _row("e3", 990.0, REF), _row("e2", 950.0, REF)]


# ── the switch ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_switch_registered_and_off_by_default():
    assert "tension_reopen" in flow_switch.all_switches()
    assert flow_switch.on("tension_reopen") is False
    assert tension_reopen.enabled() is False


def test_off_is_a_no_op(tmp_path):
    t = _tension()
    before = json.dumps(t, sort_keys=True)
    assert tension_reopen.reopen_on_return(t, MEMBERS, set(), 2000.0, lookup=_lookup(TABLE)) is None
    assert tension_reopen.holds_open(dict(t, reopened_ts=1500.0, resolved=False)) is False
    assert json.dumps(t, sort_keys=True) == before
    assert not (tmp_path / "tension_reopens.jsonl").exists()


# ── the reopen ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_my_later_unresolved_thought_reopens(tmp_path):
    _set(tmp_path, tension_reopen=True)
    t = _tension()
    row = tension_reopen.reopen_on_return(t, MEMBERS, {"e1", "e2", "e3"}, 2000.0, lookup=_lookup(TABLE))
    assert row is not None and row["thought_id"] == "e4" and row["trigger"] == tension_reopen.TRIGGER
    assert t["resolved"] is False and t["reopened_ts"] == 2000.0 and t["reopening_thought_id"] == "e4"
    h = t["reopen_history"]
    assert len(h) == 1 and h[0]["thought_id"] == "e4" and h[0]["prior"]["resolved_ts"] == 1000.0
    assert row["thought_ids"] == ["e0", "e4"] and row["thought_sims"]["e4"] == pytest.approx(0.8944, abs=1e-3)
    assert row["rule"] == {"thought_sim": 0.70, "min_thoughts": 2, "needs_question": True,
                           "ref": "resolved_centroid"}
    assert h[0]["prior"]["resolving_thought_id"] == "cyc-7" and h[0]["prior"]["resolution_thought"] == LONG
    assert t["resolution_thought"] == LONG and t["resolved_ts"] == 1000.0      # the originals stay where they were
    logged = _rows(tmp_path / "tension_reopens.jsonl")
    assert len(logged) == 1 and logged[0]["tension_id"] == "t-1"
    assert logged[0]["thought"] == TABLE["e4"][2] and len(logged[0]["thought"]) > 300      # whole
    assert logged[0]["prior"]["resolution_thought"] == LONG
    assert tension_reopen.holds_open(t) is True


def test_what_does_not_reopen(tmp_path):
    _set(tmp_path, tension_reopen=True)
    # a dream or a critic rejection after the close is not my own mark
    for src in ("unresolved_dream", "critic_rejection", "unresolved_dream_rest"):
        t = _tension()
        assert tension_reopen.reopen_on_return(t, MEMBERS, set(), 2000.0,
                                               lookup=_lookup({"e0": (1400.0, src, "x"), "e4": (1500.0, src, "x")})) is None
        assert t["resolved"] is True
    # an unresolved thought from BEFORE the close
    t = _tension()
    old = [{"event_id": "e3", "timestamp": 990.0}]
    assert tension_reopen.reopen_on_return(t, old, set(), 2000.0,
                                           lookup=_lookup({"e3": (990.0, "unresolved_thought", "x")})) is None
    # a later thought that a resolution event has since credited
    assert tension_reopen.reopen_on_return(_tension(), MEMBERS, {"e0", "e4"}, 2000.0, lookup=_lookup(TABLE)) is None
    # a tension that is not resolved, or has no close time
    assert tension_reopen.reopen_on_return(_tension(resolved=False), MEMBERS, set(), 2000.0,
                                           lookup=_lookup(TABLE)) is None
    assert tension_reopen.reopen_on_return(_tension(resolved_ts=None), MEMBERS, set(), 2000.0,
                                           lookup=_lookup(TABLE)) is None
    assert _rows(tmp_path / "tension_reopens.jsonl") == []


# ── the tightened match (J-5403) ─────────────────────────────────────────────────────────────────────────────────────
def _with(vecs):
    """MEMBERS with the two later thoughts' vectors replaced (None = the member carries no vector)."""
    out = [dict(m) for m in MEMBERS]
    for m in out:
        if m["event_id"] in vecs:
            if vecs[m["event_id"]] is None:
                m.pop("vec")
            else:
                m["vec"] = vecs[m["event_id"]]
    return out


def test_the_match_discriminates(tmp_path):
    _set(tmp_path, tension_reopen=True)
    lk = _lookup(TABLE)
    # closed while the switch was off: no kept reference, not reopened
    t = _tension()
    t.pop("resolved_centroid")
    assert tension_reopen.reopen_on_return(t, MEMBERS, set(), 2000.0, lookup=lk) is None and t["resolved"] is True
    assert tension_reopen.reopen_on_return(_tension(resolved_centroid=[]), MEMBERS, set(), 2000.0, lookup=lk) is None
    # one later thought of mine about it is an echo, not a return
    one = [m for m in MEMBERS if m["event_id"] != "e0"]
    assert tension_reopen.reopen_on_return(_tension(), one, set(), 2000.0, lookup=lk) is None
    # two later thoughts in the matched cluster, neither about what was closed
    assert tension_reopen.reopen_on_return(_tension(), _with({"e0": FAR, "e4": FAR}), set(), 2000.0, lookup=lk) is None
    # two later thoughts, only one of them about what was closed
    assert tension_reopen.reopen_on_return(_tension(), _with({"e0": FAR}), set(), 2000.0, lookup=lk) is None
    # a member with no vector, or a vector of another length, cannot count
    assert tension_reopen.reopen_on_return(_tension(), _with({"e0": None}), set(), 2000.0, lookup=lk) is None
    assert tension_reopen.reopen_on_return(_tension(), _with({"e0": np.ones(3, dtype=np.float32)}), set(), 2000.0,
                                           lookup=lk) is None
    assert _rows(tmp_path / "tension_reopens.jsonl") == []
    # the centroid the scan keeps rewriting is NOT what the thought is tested against
    t = _tension(centroid=NEAR.tolist(), resolved_centroid=_unit(5).tolist())
    assert tension_reopen.reopen_on_return(t, MEMBERS, set(), 2000.0, lookup=lk) is None
    # two that pass, one that does not: reopened, and the row names only the two
    three = _with({}) + [{"event_id": "e5", "timestamp": 1600.0, "vec": FAR}]
    table = dict(TABLE, e5=(1600.0, "unresolved_thought", "something near it"))
    row = tension_reopen.reopen_on_return(_tension(), three, set(), 2000.0, lookup=_lookup(table))
    assert row is not None and row["thought_ids"] == ["e0", "e4"] and row["thought_id"] == "e4"


def test_window_gives_each_thought_to_one_tension(tmp_path):
    _set(tmp_path, tension_reopen=True)
    log = tmp_path / "tension_reopens.jsonl"
    other = _unit(7)
    a = _tension()                                                   # reference REF
    b = _tension(id="t-b", label="unresolved: the well", resolved_centroid=_unit(0, 1, 0.6).tolist())
    c = _tension(id="t-c", label="unresolved: the gate", resolved_centroid=other.tolist())
    d = _tension(id="t-d", label="unresolved: old", resolved_centroid=None)          # closed before the switch
    rows = [_row("w1", 1500.0, NEAR, text="one"), _row("w2", 1510.0, NEAR, text="two?"),     # nearest to b
            _row("w3", 1520.0, REF, text="three"),                                           # nearest to a (alone)
            _row("w4", 1530.0, other, source="unresolved_dream", text="a dream"),            # not my mark
            _row("w5", 1540.0, other, text="five"), _row("w6", 1550.0, other, text="six?", blob=True),
            _row("w7", 900.0, other, text="before the close"), _row("w8", 1560.0, _unit(0, 2, 1.5), text="far"),
            {"event_id": "w9", "timestamp": 1570.0}]                                         # a malformed row is skipped
    out = tension_reopen.reopen_from_window([a, b, c, d], rows, {"w5"}, 2000.0)
    assert [r["tension_id"] for r in out] == ["t-b"]
    assert out[0]["thought_ids"] == ["w1", "w2"] and out[0]["thought"] == "two?"
    assert b["resolved"] is False and a["resolved"] is True          # w3 alone is one echo
    assert c["resolved"] is True                                      # w5 credited, w4 a dream, w7 early: only w6
    assert d["resolved"] is True
    # with w5 no longer credited, c has two (one of them read from the embedding blob); w1 and w2 are spent on b
    # and do not fall through to a, their next-best match, now that b is open
    out = tension_reopen.reopen_from_window([a, b, c, d], rows, set(), 2100.0)
    assert [r["tension_id"] for r in out] == ["t-c"] and out[0]["thought_ids"] == ["w5", "w6"]
    assert a["resolved"] is True and len(_rows(log)) == 2


def test_two_returns_that_ask_nothing_do_not_reopen(tmp_path):
    """J-5529 / J-5739: of the matching thoughts, at least one must hold a question mark."""
    _set(tmp_path, tension_reopen=True)
    t = _tension()
    flat = {"e0": (1400.0, "unresolved_thought", "The lamp again."),
            "e4": (1500.0, "unresolved_thought", "The lamp stays by the window.")}
    assert tension_reopen.reopen_on_return(t, MEMBERS, set(), 2000.0, lookup=_lookup(flat)) is None
    assert t["resolved"] is True and _rows(tmp_path / "tension_reopens.jsonl") == []


def test_window_needs_the_credit_list(tmp_path):
    """res_ids left out is read from the store; the store is stubbed to raise here, so nothing is reopened."""
    _set(tmp_path, tension_reopen=True)
    t = _tension()
    assert tension_reopen.reopen_from_window([t], ROWS) == [] and t["resolved"] is True
    assert tension_reopen.reopen_from_window([t], ROWS, set(), 2000.0) != [] and t["resolved"] is False


def test_window_off_is_a_no_op(tmp_path):
    t = _tension()
    before = json.dumps(t, sort_keys=True)
    assert tension_reopen.reopen_from_window([t], ROWS, set(), 2000.0) == []
    assert json.dumps(t, sort_keys=True) == before and not (tmp_path / "tension_reopens.jsonl").exists()


def test_stamp_reference(tmp_path):
    t = {"id": "t-2", "centroid": NEAR.tolist()}
    assert tension_reopen.stamp_reference(t) is False and "resolved_centroid" not in t          # switch off
    _set(tmp_path, tension_reopen=True)
    assert tension_reopen.stamp_reference({"id": "t-3"}) is False                                # nothing to keep
    assert tension_reopen.stamp_reference(t) is True
    assert np.allclose(t["resolved_centroid"], NEAR) and t["resolved_centroid_ts"] > 0
    json.dumps(t)                                                                                # plain floats
    t["centroid"] = FAR.tolist()                                                                 # the scan moves it
    assert np.allclose(t["resolved_centroid"], NEAR)                                             # the copy stays


def test_close_keeps_the_reference(tmp_path, monkeypatch):
    """Both in-memory writers of resolved=True stamp the reference on the open -> resolved step, and only then."""
    _set(tmp_path, tension_reopen=True)
    monkeypatch.setattr(tension_reopen, "_default_lookup", _lookup({}))
    v = _vec()
    # the scan's proportional rule (every member credited)
    t = {"id": "t-4", "label": "x", "count": 4, "centroid": v.tolist(), "member_event_ids": []}
    node = _node([t])

    class _Conn:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def execute(self, q):
            class _R:
                def fetchall(_s):
                    return [{"shadow_event_id": m["event_id"]} for m in MEMBERS]
            return _R()
    import core.memory.store as store
    monkeypatch.setattr(store, "_connect", lambda *a, **k: _Conn())
    node._update_tensions([_cluster(v)])
    assert t["resolved"] is True and np.allclose(t["resolved_centroid"], v)
    first = t["resolved_centroid_ts"]
    node._update_tensions([_cluster(_unit(0, 1, 0.3))])               # still resolved: the copy is not restamped
    assert t["resolved_centroid_ts"] == first and np.allclose(t["resolved_centroid"], v)
    # the save merge of a panel close
    t2 = {"id": "t-5", "label": "y", "centroid": NEAR.tolist()}
    node2 = _node([t2])
    node2._merge_resolved({"t-5": {"resolved_ts": 3000.0, "resolving_thought_id": "cyc-3",
                                   "resolution_thought": "settled", "resolution_sim": 0.8}})
    assert t2["resolved"] is True and np.allclose(t2["resolved_centroid"], NEAR)
    stamp = t2["resolved_centroid_ts"]
    node2._merge_resolved({"t-5": {"resolved_ts": 3000.0, "resolving_thought_id": "cyc-3",
                                   "resolution_thought": "settled", "resolution_sim": 0.8}})
    assert t2["resolved_centroid_ts"] == stamp


def test_close_off_path_keeps_no_reference(tmp_path):
    t2 = {"id": "t-5", "label": "y", "centroid": NEAR.tolist()}
    _node([t2])._merge_resolved({"t-5": {"resolved_ts": 3000.0, "resolving_thought_id": "cyc-3",
                                         "resolution_thought": "settled", "resolution_sim": 0.8}})
    assert t2["resolved"] is True and "resolved_centroid" not in t2


def test_no_record_no_reopen(tmp_path, monkeypatch):
    _set(tmp_path, tension_reopen=True)

    def boom(row, log_path):
        raise OSError("disk full")
    monkeypatch.setattr(tension_reopen, "_write_row", boom)
    t = _tension()
    assert tension_reopen.reopen_on_return(t, MEMBERS, set(), 2000.0, lookup=_lookup(TABLE)) is None
    assert t["resolved"] is True and "reopened_ts" not in t and "reopen_history" not in t


def test_holds_open_until_a_newer_resolution(tmp_path):
    _set(tmp_path, tension_reopen=True)
    t = _tension(resolved=False, reopened_ts=2000.0)
    assert tension_reopen.holds_open(t) is True                       # own resolved_ts 1000 is older
    assert tension_reopen.holds_open(t, 1000.0) is True               # an older disk copy
    assert tension_reopen.holds_open(t, None) is True
    assert tension_reopen.holds_open(t, 2500.0) is False              # a resolution after the reopen wins
    assert tension_reopen.holds_open(_tension()) is False             # never reopened


# ── the subconscious node: scan, save merge, demotion ────────────────────────────────────────────────────────────────
def _node(tensions):
    from nodes.subconscious_node import SubconsciousNode
    n = SubconsciousNode.__new__(SubconsciousNode)
    n._state = {"tensions": tensions}
    return n


def _cluster(vec):
    return {"members": [dict(m) for m in MEMBERS], "centroid": vec, "label": "unresolved: the lamp by the window",
            "first_ts": 900.0, "last_ts": 1500.0, "count": 4}


def _vec():
    v = np.zeros(384, dtype=np.float32)
    v[0] = 1.0
    return v


def test_scan_reopens_and_stays_open(tmp_path, monkeypatch):
    _set(tmp_path, tension_reopen=True)
    monkeypatch.setattr(tension_reopen, "_credited_ids", lambda: set())
    v = _vec()
    t = _tension(centroid=v.tolist())
    node = _node([t])
    node._update_tensions([_cluster(v)])
    assert t["resolved"] is True                                      # the cluster match alone reopens nothing
    node._reopen_returned(ROWS)
    assert t["resolved"] is False and t["reopening_thought_id"] == "e4"
    assert len(_rows(tmp_path / "tension_reopens.jsonl")) == 1
    node._update_tensions([_cluster(v)])                              # a second scan: no second reopen, still open
    node._reopen_returned(ROWS)
    assert t["resolved"] is False and len(t["reopen_history"]) == 1
    assert len(_rows(tmp_path / "tension_reopens.jsonl")) == 1
    # the save merge with the older on-disk resolved copy does not close it again
    node._merge_resolved({"t-1": {"resolved_ts": 1000.0, "resolving_thought_id": "cyc-7",
                                  "resolution_thought": LONG, "resolution_sim": 0.81}})
    assert t["resolved"] is False
    # a resolution newer than the reopen does
    node._merge_resolved({"t-1": {"resolved_ts": t["reopened_ts"] + 60.0, "resolving_thought_id": "cyc-9",
                                  "resolution_thought": "settled again", "resolution_sim": 0.9}})
    assert t["resolved"] is True and t["resolving_thought_id"] == "cyc-9"
    assert t["reopen_history"][0]["prior"]["resolving_thought_id"] == "cyc-7"      # the history is kept


def test_reopened_tension_is_not_demoted(tmp_path, monkeypatch):
    _set(tmp_path, tension_reopen=True)
    monkeypatch.setattr(tension_reopen, "_credited_ids", lambda: set())
    import time as _time
    now = _time.time()
    v = _vec()
    members = [{"event_id": "e1", "timestamp": now - 6 * 86400, "vec": REF},
               {"event_id": "e0", "timestamp": now - 90, "vec": NEAR}, {"event_id": "e4", "timestamp": now - 60, "vec": NEAR}]
    rows = [_row("e4", now - 60, NEAR, text="is it open again for me?"), _row("e0", now - 90, NEAR, text="the lamp, again")]
    t = _tension(centroid=v.tolist(), resolved_ts=now - 5 * 86400, last_ts=now - 6 * 86400, last_decay_ts=now)
    node = _node([t])
    cl = _cluster(v)
    cl["members"], cl["last_ts"] = members, now - 60
    node._update_tensions([cl])
    node._reopen_returned(rows)
    assert t["resolved"] is False
    node._apply_decay()                                               # settled > 3 days would have demoted it
    assert node._state["tensions"] == [t]


def test_scan_off_path_unchanged(tmp_path, monkeypatch):
    monkeypatch.setattr(tension_reopen, "_credited_ids", lambda: set())
    v = _vec()
    t = _tension(centroid=v.tolist())
    node = _node([t])
    node._update_tensions([_cluster(v)])
    node._reopen_returned(ROWS)
    assert t["resolved"] is True and "reopened_ts" not in t and "reopen_history" not in t
    node._merge_resolved({"t-1": {"resolved_ts": 1000.0, "resolving_thought_id": "cyc-7",
                                  "resolution_thought": "x", "resolution_sim": 0.5}})
    assert t["resolved"] is True and t["resolution_thought"] == "x"
    assert not (tmp_path / "tension_reopens.jsonl").exists()


# ── the resolving thought kept whole (core/tension_ledger.py) ────────────────────────────────────────────────────────
def _resolve(tmp_path, monkeypatch, confirmed=True):
    v = _vec()
    state = {"tensions": [{"id": "t-9", "label": "lamp window settled", "centroid": v.tolist(),
                           "member_event_ids": []}]}
    sp = tmp_path / "subconscious_state.json"
    sp.write_text(json.dumps(state), encoding="utf-8")

    async def judge(thought, label):
        return confirmed
    monkeypatch.setattr(tension_ledger, "_judge_resolution", judge)
    out = asyncio.run(tension_ledger.check_and_resolve_internal_tension(
        thought=LONG, about="lamp window", vec=v.tolist(), cycle_id="cyc-1", state_path=sp))
    return out, json.loads(sp.read_text(encoding="utf-8"))["tensions"][0]


def test_resolving_thought_cut_when_off(tmp_path, monkeypatch):
    out, t = _resolve(tmp_path, monkeypatch)
    assert out is not None and t["resolved"] is True
    assert t["resolution_thought"] == LONG[:250]
    assert _rows(tmp_path / "tension_judge_attempts.jsonl")[0]["thought"] == LONG[:300]


def test_resolving_thought_whole_when_on(tmp_path, monkeypatch):
    _set(tmp_path, tension_reopen=True)
    out, t = _resolve(tmp_path, monkeypatch)
    assert out is not None and t["resolution_thought"] == LONG
    assert _rows(tmp_path / "tension_judge_attempts.jsonl")[0]["thought"] == LONG


def test_whole_text_alone_covers_state_but_not_the_attempts_log(tmp_path, monkeypatch):
    _set(tmp_path, whole_text=True)
    out, t = _resolve(tmp_path, monkeypatch)
    assert t["resolution_thought"] == LONG                            # C-014, already covered by whole_text
    assert _rows(tmp_path / "tension_judge_attempts.jsonl")[0]["thought"] == LONG[:300]


def test_refuted_attempt_logged_whole_when_on(tmp_path, monkeypatch):
    _set(tmp_path, tension_reopen=True)
    out, t = _resolve(tmp_path, monkeypatch, confirmed=False)
    assert out is None and not t.get("resolved")
    r = _rows(tmp_path / "tension_judge_attempts.jsonl")[0]
    assert r["verdict"] == "refuted" and r["thought"] == LONG
