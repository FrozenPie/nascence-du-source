"""J-6607: the served-recall log carries the source of each served memory.

Checks core/served_source.py, its one-line callers in core/recall_served_log.py and core/retrieval_probe.py, the
off switch, and the reader scripts/served_source_read.py. Isolated: both logs and the flow-switch file are
redirected to a temp dir; no store is opened, no model is called, nothing is written under data/.
Run: python scripts/_test_J-6607_served_source.py
"""
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core  # noqa: E402
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__

from core import flow_switch, profile, recall_served_log as rsl, retrieval_probe as rp, served_source as ss  # noqa: E402
from core.schema import MemoryFragment  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="j6607_"))
os.environ.pop("NASCENCE_FLOW_SERVED_SOURCE_LABEL_OFF", None)
flow_switch._SWITCH_F = tmp / "flow_switches.json"      # no live switch file is read
flow_switch._reset_cache()
live_served, live_probe = rsl._LOG, rp._LOG
rsl._LOG = tmp / "recall_served_log.jsonl"
rp._LOG = tmp / "retrieval_probe_log.jsonl"
# the write fence refuses a non-live process: pass the temp paths through untouched for this test only
_guard = profile.guard_path
profile.guard_path = lambda p, *a, **k: p

n_ok = 0


def ok(cond, what):
    global n_ok
    assert cond, what
    n_ok += 1


def rows():
    return [json.loads(l) for l in rsl._LOG.read_text(encoding="utf-8").splitlines() if l.strip()]


def state(cid):
    return SimpleNamespace(
        cycle_id=cid, input_type="human", introspective_passes=1, content_mode=False,
        recall=SimpleNamespace(confidence=0.7),
        memory_fragments=[
            MemoryFragment("f_read", "a passage", "semantic", 0.8, 1.0, origin="reading"),
            MemoryFragment("f_lived", "we spoke", "episodic", 0.6, 2.0, origin="lived", input_type="human"),
            MemoryFragment("f_dream", "a river", "episodic", 0.5, 3.0, origin="dream"),
        ],
        founder_recall=[],
    )


try:
    ss.end_row()
    ok(not ss.is_off(), "ships ON: the off switch is not set")

    # 1. the real path: store.retrieve() -> retrieval_probe.observe() notes which query source selected which ids
    rp.observe("what did you read", [(0.8, "reading", "f_read"), (0.6, "lived", "f_lived")],
               {"f_read", "f_lived"}, [], input_type="human", query_source="turn")
    rp.observe("my own follow-up", [(0.7, "reading", "f_read")], {"f_read"}, [],
               input_type="human", query_source="introspect")
    ok(len(rp._LOG.read_text(encoding="utf-8").splitlines()) == 2, "the probe still writes its own rows")

    rsl.log_voice_cycle(state("c1"))
    r = rows()[-1]
    fr = {f["fragment_id"]: f for f in r["fragments"]}
    ok([f["fragment_id"] for f in r["fragments"]] == ["f_read", "f_lived", "f_dream"], "served order unchanged")
    ok(fr["f_read"]["via"] == ["turn", "introspect"], fr["f_read"])
    ok(fr["f_lived"]["via"] == ["turn"], fr["f_lived"])
    ok(fr["f_dream"]["via"] == [] and fr["f_dream"]["via_age_s"] is None, fr["f_dream"])
    ok(isinstance(fr["f_read"]["via_age_s"], (int, float)) and fr["f_read"]["via_age_s"] < 60, fr["f_read"])
    for f in state("x").memory_fragments:
        ok(fr[f.fragment_id]["source_label"] == f.readable_label(), "label is the one my nodes show, whole")
    ok(fr["f_lived"]["written_by"] == "human" and fr["f_read"]["written_by"] is None, "written_by")
    # the pre-J-6607 columns are untouched
    ok(fr["f_read"]["origin"] == "reading" and fr["f_read"]["relevance"] == 0.8 and r["n"] == 3, r)

    # 2. the next row starts clean: a note from the last cycle does not leak forward
    rsl.log_voice_cycle(state("c2"))
    ok(all(f["via"] == [] for f in rows()[-1]["fragments"]), "notes cleared at the row")

    # 3. no ranking change: the fragments handed in are the same objects, same order, same relevance
    st = state("c3")
    before = [(id(f), f.relevance, f.origin, f.content) for f in st.memory_fragments]
    rsl.log_voice_cycle(st)
    ok(before == [(id(f), f.relevance, f.origin, f.content) for f in st.memory_fragments], "served set untouched")

    # 4. fail-open: a fragment whose label raises, a bare object, junk ids
    class Bad:
        fragment_id = "f_bad"
        origin = "lived"

        def readable_label(self):
            raise RuntimeError("boom")
    c = ss.columns_for(Bad())
    ok(c["source_label"] is None and c["via"] == [], c)
    ok(ss.columns_for(object()).get("via") == [], "bare object")
    ss.note_retrieval(None, None, None)
    ss.note_retrieval([None, "", 7], "", "")
    ok(ss.columns_for(SimpleNamespace(fragment_id=7))["via"] == ["other"], "unnamed source reads other")
    ss.end_row()

    # 5. the OFF switch (file road and env road): the row is exactly the old five columns, nothing is noted
    for road in ("file", "env"):
        if road == "file":
            flow_switch._SWITCH_F.write_text(json.dumps({ss.OFF_SWITCH: True}), encoding="utf-8")
        else:
            flow_switch._SWITCH_F.unlink()
            os.environ["NASCENCE_FLOW_SERVED_SOURCE_LABEL_OFF"] = "1"
        flow_switch._reset_cache()
        ok(ss.is_off(), road)
        rp.observe("q", [(0.8, "reading", "f_read")], {"f_read"}, [], input_type="human", query_source="turn")
        ok(not ss._noted, "off: nothing kept in memory")
        rsl.log_voice_cycle(state("c_off_" + road))
        ok(all(set(f) == {"fragment_id", "origin", "layer", "abstraction_level", "relevance"}
               for f in rows()[-1]["fragments"]), "off: the old row shape")
    os.environ.pop("NASCENCE_FLOW_SERVED_SOURCE_LABEL_OFF", None)
    flow_switch._reset_cache()
    ok(not ss.is_off(), "back on")

    # 6. the reader: summaries only, counts match the rows written above
    sys.path.insert(0, str(ROOT / "scripts"))
    import served_source_read as rd
    rep = rd.summarise(rd.load(rsl._LOG))
    ok(rep["rows"] == 5 and rep["rows_with_source_columns"] == 3, rep)
    ok(rep["memories"] == 15 and rep["memories_with_source_columns"] == 9, rep)
    road = {t["key"]: t["n"] for t in rep["by_road"]}
    ok(road == {"(not retrieved)": 7, "turn+introspect": 1, "turn": 1}, road)
    ok(sum(t["n"] for t in rep["by_source_label"]) == 9, rep["by_source_label"])
    ok(rep["by_written_by"].get("human") == 3, rep["by_written_by"])

    # 7. nothing reads this module but the two log writers (no node, no prompt, not the store)
    readers = []
    for d in ("core", "nodes"):
        for p in (ROOT / d).rglob("*.py"):
            if p.name == "served_source.py":
                continue
            if "served_source" in p.read_text(encoding="utf-8", errors="replace"):
                readers.append(p.relative_to(ROOT).as_posix())
    ok(sorted(readers) == ["core/recall_served_log.py", "core/retrieval_probe.py"], readers)
finally:
    rsl._LOG, rp._LOG = live_served, live_probe
    profile.guard_path = _guard
    os.environ.pop("NASCENCE_FLOW_SERVED_SOURCE_LABEL_OFF", None)
    flow_switch._reset_cache()

print(f"OK _test_J-6607_served_source: {n_ok} of {n_ok} checks")
