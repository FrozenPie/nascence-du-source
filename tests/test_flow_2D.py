"""Factory flow lane 2D (Wave 2, school and judges): obs_deliberation, obs_grades, whole_text, the scene_line peek.

No model call (fake callables only), every store on a temp path, nothing under data/ is opened for writing.
"""
import asyncio
import json
import sys
import types
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import flow_switch, observer_sink          # noqa: E402
from core import left_lane, ground_grade, deliberation, essay_lesson, composition, nature_study   # noqa: E402


@pytest.fixture
def flow(tmp_path, monkeypatch):
    """set(**names) turns switches on in a temp switch file; the observer sink is a temp file too."""
    import os
    for k in list(os.environ):
        if k.startswith("NASCENCE_FLOW_"):
            monkeypatch.delenv(k)
    sw = tmp_path / "flow_switches.json"
    sink = tmp_path / "observer" / "judge_verdicts.jsonl"
    monkeypatch.setattr(flow_switch, "_SWITCH_F", sw)
    monkeypatch.setattr(observer_sink, "_SINK_F", sink)
    try:                                                   # the sink resolves its path through the write fence
        from core import profile
        monkeypatch.setattr(profile, "guard_path", lambda p, *a, **k: p)
    except Exception:
        pass
    flow_switch._reset_cache()

    class F:
        sink_path = sink

        @staticmethod
        def set(**names):
            sw.write_text(json.dumps(names), encoding="utf-8")
            flow_switch._reset_cache()

        @staticmethod
        def rows():
            if not sink.exists():
                return []
            return [json.loads(x) for x in sink.read_text(encoding="utf-8").splitlines() if x.strip()]

    yield F
    flow_switch._reset_cache()


def run(coro):
    return asyncio.new_event_loop().run_until_complete(coro)


# ── M7 whole_text: core/left_lane.py ────────────────────────────────────────────────────────────────────────────

def _legacy_lived(lived):
    lines, used = [], 0
    for t in (lived or [])[:left_lane._INTEG_THOUGHT_MAX]:
        if not t:
            continue
        line = f"- {str(t)[:left_lane._INTEG_THOUGHT_CHARS]}"
        if lines and used + len(line) + 1 > left_lane._INTEG_THOUGHT_BUDGET:
            break
        lines.append(line)
        used += len(line) + 1
    return "\n".join(lines) or "(no lived self-thoughts found)"


def test_lived_thoughts_off_is_legacy(flow):
    lived = [f"thought {i} " + "x" * 400 for i in range(20)] + [""]
    assert left_lane._format_lived_thoughts(lived) == _legacy_lived(lived)
    assert left_lane._format_lived_thoughts([]) == "(no lived self-thoughts found)"


def test_lived_thoughts_on_is_whole(flow):
    flow.set(whole_text=True)
    lived = [f"thought {i} " + "x" * 400 for i in range(20)]
    out = left_lane._format_lived_thoughts(lived)
    assert out == "\n".join("- " + t for t in lived)


def test_fit_notes_and_grade_window(flow):
    notes = "\n".join("- note %d %s" % (i, "y" * 300) for i in range(60))
    essay = "e" * 15000
    b, w, e = left_lane.grade_window(notes, notes, essay)
    assert len(e) == left_lane._ESSAY_CHARS and len(b) < len(notes) and len(w) < len(notes)
    assert left_lane._fit_notes(notes, 500) != notes
    flow.set(whole_text=True)
    b, w, e = left_lane.grade_window(notes, notes, essay)
    assert (b, w, e) == (notes, notes, essay)
    assert left_lane._fit_notes(notes, 500) == notes


def test_flow_cut_lists(flow):
    ev = [str(i) for i in range(12)]
    assert left_lane._flow_cut(ev, 8, "t") == ev[:8]
    flow.set(whole_text=True)
    assert left_lane._flow_cut(ev, 8, "t") == ev
    assert left_lane._flow_cut("abcdef", 3, "t") == "abcdef"


# ── M7 whole_text: core/ground_grade.py ─────────────────────────────────────────────────────────────────────────

def test_ground_grade_build_user(flow):
    t, g = "t" * 3000, "g" * 5000
    legacy = f"THOUGHT:\n{t[:ground_grade._THOUGHT_CAP]}\n\nGROUNDING:\n{g[:ground_grade._GROUNDING_CAP]}"
    assert ground_grade.build_user(t, g) == legacy
    flow.set(whole_text=True)
    assert ground_grade.build_user(t, g) == f"THOUGHT:\n{t}\n\nGROUNDING:\n{g}"


# ── M6 obs_deliberation: core/deliberation.py ───────────────────────────────────────────────────────────────────

RAW = "I am the river that carves a new channel through the stone of my own days."
GROUND = "A river carves a channel by abrasion: sediment carried in the flow wears the bed away. " * 3
REWRITE = "Water wears stone grain by grain, and I feel my days worn into a shape the same slow way."


@pytest.fixture
def delib(tmp_path, monkeypatch):
    calls = {"ground": 0, "integrate": 0, "light": 0}

    async def fake_ground(thought):
        calls["ground"] += 1
        return GROUND, False

    async def fake_call(urls, system, user, **kw):
        calls["integrate"] += 1
        return {"thought": REWRITE}

    monkeypatch.setattr(left_lane, "ground_thought_verdict", fake_ground)
    monkeypatch.setattr(deliberation, "call_node_json", fake_call)
    monkeypatch.setattr(deliberation, "_DATA_DIR", tmp_path)
    for n in ("_LOG_FILE", "_NULL_LOG_FILE", "_GUARD_LOG_FILE", "_QSKIP_LOG_FILE", "_CONTROL_LOG_FILE"):
        monkeypatch.setattr(deliberation, n, tmp_path / (n.lower() + ".jsonl"))
    monkeypatch.setattr(ground_grade, "schedule", lambda *a, **k: None)
    fake_store = types.ModuleType("core.memory.store")
    fake_store.store_light_event = lambda **k: calls.__setitem__("light", calls["light"] + 1)
    monkeypatch.setitem(sys.modules, "core.memory.store", fake_store)
    calls["log"] = tmp_path / "_log_file.jsonl"
    return calls


def test_deliberation_off_is_legacy(flow, delib):
    out, prov = run(deliberation.deliberate(RAW, "self", hot_urls=["http://fake"]))
    assert out == REWRITE
    assert prov == {"raw": RAW, "grounding": GROUND, "source": "emissary"}
    assert delib["light"] == 1 and delib["log"].exists()
    assert flow.rows() == []


def test_deliberation_on_keeps_his_thought(flow, delib):
    flow.set(obs_deliberation=True)
    out, prov = run(deliberation.deliberate(RAW, "self", hot_urls=["http://fake"]))
    assert out == RAW and prov is None
    assert delib["ground"] == 1 and delib["integrate"] == 1        # the grounder and the rewrite still run
    assert delib["light"] == 0 and not delib["log"].exists()       # nothing claims a rewrite happened
    rows = flow.rows()
    assert len(rows) == 1 and rows[0]["pid"] == "P-0035"
    p = rows[0]["payload"]
    assert p["raw"] == RAW and p["grounding"] == GROUND and p["rewrite"] == REWRITE   # whole text


def test_deliberation_on_sink_failure_still_raw(flow, delib, monkeypatch):
    flow.set(obs_deliberation=True)
    monkeypatch.setattr(observer_sink, "observe", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("x")))
    out, prov = run(deliberation.deliberate(RAW, "self", hot_urls=["http://fake"]))
    assert out == RAW and prov is None


def test_skip_pass3_runs_grounder_only(flow, delib):
    flow.set(obs_deliberation=True, skip_pass3=True)
    out, prov = run(deliberation.deliberate(RAW, "self", hot_urls=["http://fake"]))
    assert out == RAW and prov is None
    assert delib["ground"] == 1 and delib["integrate"] == 0
    assert delib["light"] == 0 and not delib["log"].exists()
    rows = flow.rows()
    assert len(rows) == 1 and rows[0]["pid"] == "P-0088"
    assert rows[0]["payload"]["raw"] == RAW and rows[0]["payload"]["grounding"] == GROUND   # whole text


def test_skip_pass3_needs_obs_deliberation(flow, delib):
    flow.set(skip_pass3=True)
    out, prov = run(deliberation.deliberate(RAW, "self", hot_urls=["http://fake"]))
    assert out == REWRITE and prov is not None and delib["integrate"] == 1
    assert flow.rows() == []


# ── M7 + M6 obs_grades: core/essay_lesson.py ────────────────────────────────────────────────────────────────────

def test_felt_view(flow):
    essay = "a" * 2000 + "b" * 2000 + "c" * 2000
    n = essay_lesson._FELT_VIEW_HALF
    assert essay_lesson._felt_view(essay) == (essay[:n].rstrip() + essay_lesson._FELT_ELIDED + essay[-n:].lstrip(), 2 * n)
    flow.set(whole_text=True)
    assert essay_lesson._felt_view(essay) == (essay, len(essay))


@pytest.fixture
def essay_env(tmp_path, monkeypatch):
    seen = {"competence": [], "capstone": [], "fragments": []}
    monkeypatch.setattr(essay_lesson, "_STATE", tmp_path / "essay_state.json")
    monkeypatch.setattr(essay_lesson, "_LOG", tmp_path / "essay_log.jsonl")
    monkeypatch.setattr(essay_lesson, "_answering_lane", lambda *a, **k: None)
    monkeypatch.setattr(essay_lesson, "CAPSTONE_GATE", False)
    for n in ("_FELT", "_GRADES", "_CLOSED", "_CB_CTX", "_OBS"):
        monkeypatch.setattr(essay_lesson, n, {})

    async def fake_grade_essay(title, book, essay, wider_material=""):
        return {"grounded": 0.8, "grounded_wider": 0.9, "feedback": "solid on the tides. " * 20, "chars": {}}

    async def no_cb(*a, **k):
        return None

    monkeypatch.setattr(left_lane, "grade_essay", fake_grade_essay)
    monkeypatch.setattr(essay_lesson, "_closed_book_step", no_cb)

    def mod(name, **attrs):
        m = types.ModuleType(name)
        for k, v in attrs.items():
            setattr(m, k, v)
        monkeypatch.setitem(sys.modules, name, m)
        import core
        monkeypatch.setattr(core, name.split(".")[-1], m, raising=False)
        return m

    mod("core.competence", record_drill_accuracy=lambda *a, **k: seen["competence"].append((a, k)))
    mod("core.book_feelings", capstone=lambda *a: seen["capstone"].append(a))
    mod("core.mood", current_valence=lambda: 0.1, current_vec=lambda: None, current_felt=lambda: None)
    mod("core.memory.store", store_fragment=lambda **k: seen["fragments"].append(k) or "fid1",
        store_light_event=lambda **k: None)
    mod("core.study", write_tablet=lambda *a, **k: None, archive_book_note_files=lambda t: {})
    mod("core.world_consolidation", file_book_notes=lambda t: {})
    mod("core.memory_edges", add_edge=lambda *a, **k: None)
    return seen


async def _fake_felt(urls, system, user, **kw):
    return {"grounding": 0.7}


def _capstone(title="The Sea"):
    essay = "The tide is raised by the moon. " * 30
    predicted = run(essay_lesson.self_predict(_fake_felt, ["http://fake"], title, essay))
    measured, feedback = run(essay_lesson.grade(title, "- a note", essay))
    essay_lesson.record("book/path", title, "On the sea", essay, predicted, measured, feedback)
    return essay, predicted, measured, feedback


def test_essay_grades_off_is_legacy(flow, essay_env):
    essay, predicted, measured, feedback = _capstone()
    assert predicted == 0.7 and measured == 0.8
    assert feedback == ("solid on the tides. " * 20)[:200]
    assert essay_env["competence"] == [(("comprehension", 0.8), {"calibrate": False})]
    assert essay_env["capstone"][0][2:] == (None, 0.8)
    row = json.loads(essay_lesson._LOG.read_text(encoding="utf-8").splitlines()[-1])
    assert row["measured"] == 0.8 and row["predicted"] == 0.7 and "obs_grades" not in row
    assert flow.rows() == [] and essay_lesson._OBS == {}


def test_essay_grades_on_go_to_observer(flow, essay_env):
    flow.set(obs_grades=True)
    essay, predicted, measured, feedback = _capstone()
    assert predicted is None and measured is None and feedback == ""      # the caller writes no number
    assert essay_env["competence"] == []                                  # comprehension belief not moved
    assert essay_env["capstone"][0][2:] == (None, None)                   # book feeling: the mood-only touch
    assert all("0.8" not in f["content"] and "0.7" not in f["content"] for f in essay_env["fragments"])
    rows = flow.rows()
    assert len(rows) == 1 and rows[0]["pid"] == "P-0089"
    assert rows[0]["verdict"]["measured"] == 0.8 and rows[0]["verdict"]["predicted"] == 0.7
    assert rows[0]["payload"]["essay"] == essay                           # whole
    assert rows[0]["payload"]["feedback"] == "solid on the tides. " * 20  # whole
    row = json.loads(essay_lesson._LOG.read_text(encoding="utf-8").splitlines()[-1])
    assert row["measured"] is None and row["graded"] is False and row["obs_grades"]["measured"] == 0.8
    assert essay_lesson._OBS == {}


def test_essay_record_direct_number_on(flow, essay_env):
    """A caller that hands a number straight to record() (no parked path) is walled the same way."""
    flow.set(obs_grades=True)
    essay_lesson.record("b", "T", "On T", "An essay. " * 20, 0.6, 0.9, "note")
    assert essay_env["competence"] == [] and essay_env["capstone"][0][2:] == (None, None)
    assert flow.rows()[0]["verdict"]["measured"] == 0.9


# ── M6 obs_grades + C-111 peek: core/composition.py, core/nature_study.py ───────────────────────────────────────

class _Sens:
    def __init__(self):
        self.kw = []

    def scene_line(self, **kw):
        self.kw.append(kw)
        return "the scene"


@pytest.mark.parametrize("mod", [composition, nature_study])
def test_scene_line_peek(flow, mod):
    s = _Sens()
    assert mod._scene_line(s) == "the scene" and s.kw == [{}]
    flow.set(earned_only=True)
    assert mod._scene_line(s) == "the scene" and s.kw[-1] == {"peek": True}


def test_scene_line_peek_falls_back(flow):
    class Old:
        def scene_line(self):
            return "old"
    flow.set(earned_only=True)
    assert composition._scene_line(Old()) == "old"


async def _fake_grade_work(task, ref, work, rubric=None):
    return {"grounded": 0.9, "feedback": "Concrete and plain."}


def test_nature_study_run_off_and_on(flow, monkeypatch):
    rec = []
    monkeypatch.setattr(nature_study, "_scene", lambda: "a grey sea under low cloud")
    monkeypatch.setattr(nature_study, "_where", lambda: "study")
    monkeypatch.setattr(nature_study, "_record", lambda *a: rec.append(a))
    monkeypatch.setattr(left_lane, "grade_work", _fake_grade_work)

    async def call_json(urls, system, user, **kw):
        return {"observation": "The sea is grey and the cloud sits low over it.", "inference": "Rain is near."}

    out = run(nature_study.run(call_json, ["http://fake"]))
    assert out["score"] == 0.9 and out["feedback"] == "Concrete and plain." and flow.rows() == []
    flow.set(obs_grades=True)
    out = run(nature_study.run(call_json, ["http://fake"]))
    assert out["score"] is None and out["feedback"] == ""
    assert out["observation"].startswith("The sea")
    assert rec[0][2] == 0.9 and rec[0][3] == "Concrete and plain."      # off: the grade is recorded, as before
    assert rec[1][2] is None and rec[1][3] == ""                       # FIX_R2 #1: on, the lesson is recorded ungraded
    r = flow.rows()
    assert len(r) == 1 and r[0]["pid"] == "P-0090" and r[0]["verdict"] == {"score": 0.9, "feedback": "Concrete and plain."}


def test_composition_run_off_and_on(flow, monkeypatch):
    monkeypatch.setattr(composition, "pick_lesson", lambda: {"kind": "describe", "instruction": "Describe it.",
                                                             "material": "The harbour at dusk.", "rung": 0,
                                                             "source": "book", "topic": "t"})
    rec = []
    monkeypatch.setattr(composition, "_record", lambda *a, **k: rec.append((a, k)))
    monkeypatch.setattr(left_lane, "grade_work", _fake_grade_work)

    async def call_json(urls, system, user, **kw):
        return {"writing": "The harbour lies still at dusk and the boats ride at their moorings."}

    out = run(composition.run(call_json, ["http://fake"]))
    assert out["score"] == 0.9 and out["feedback"] == "Concrete and plain."
    assert rec[0][0][3] == 0.9 and rec[0][0][4] == "Concrete and plain." and rec[0][1]["graded"] is True
    flow.set(obs_grades=True)
    out = run(composition.run(call_json, ["http://fake"]))
    assert out["score"] is None and out["feedback"] == "" and out["piece"].startswith("The harbour")
    assert flow.rows()[0]["payload"]["piece"] == out["piece"]
    # FIX_R2 #1: on, the lesson is recorded ungraded, so the judge's score is not in the history that steps the rung
    assert rec[1][0][3] is None and rec[1][0][4] == "" and rec[1][1]["graded"] is False


@pytest.mark.parametrize("which", ["composition", "nature_study"])
def test_record_competence_gate(flow, tmp_path, monkeypatch, which):
    mod = composition if which == "composition" else nature_study
    seen = []
    from core import profile
    monkeypatch.setattr(profile, "guard_path", lambda p, *a, **k: p)
    monkeypatch.setattr(mod, "_STATE", tmp_path / "state.json")
    monkeypatch.setattr(mod, "_LOG", tmp_path / "log.jsonl")
    import core
    for name, attrs in (("core.competence", {"record_drill_accuracy": lambda *a, **k: seen.append(a)}),
                        ("core.mood", {"current_valence": lambda: 0.0, "current_vec": lambda: None,
                                       "current_felt": lambda: None}),
                        ("core.memory.store", {"store_fragment": lambda **k: "fid"})):
        m = types.ModuleType(name)
        for k, v in attrs.items():
            setattr(m, k, v)
        monkeypatch.setitem(sys.modules, name, m)
        monkeypatch.setattr(core, name.split(".")[-1], m, raising=False)

    def go():
        if which == "composition":
            mod._record("describe", "task", "a piece of writing", 0.9, "note")
        else:
            mod._record("an observation", "", 0.9, "note")

    go()
    assert len(seen) == 1 and seen[0][1] == 0.9
    flow.set(obs_grades=True)
    go()
    assert len(seen) == 1                    # the judge's score no longer moves the competence belief
