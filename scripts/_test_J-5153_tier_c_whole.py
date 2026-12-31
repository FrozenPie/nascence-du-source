"""J-5153: the tier C cuts are byte-identical with `tier_c_whole` off and whole with it on. No models, no live data."""
import os, sys, time, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import flow_switch, goals, night, night_dormant, source_sight, study_note

flow_switch._file_switches = lambda: {}          # never read the live switch file
night_dormant.consume_waking_seed = lambda: ""
LONG = "word " * 2000                            # 10,000 characters
night.load_recent_dreams = lambda: [{"ts": time.time(), "narrative": LONG}]
fails = 0


def check(name, ok):
    global fails
    fails += 0 if ok else 1
    print(("PASS " if ok else "FAIL ") + name)


def run():
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "core"
        d.mkdir()
        (d / "m.py").write_text("# the salience mechanism " + "x" * 500 + "\n", encoding="utf-8")
        old_root = source_sight._ROOT
        source_sight._ROOT = Path(tmp)
        source_sight._MECH_TERMS = {"salience"}
        try:
            hits = source_sight.see_code("salience")
        finally:
            source_sight._ROOT = old_root
    note = study_note._norm({"understanding": LONG, "thoughts": LONG, "question": LONG, "connects_to": LONG,
                             "key_facts": [LONG]})
    return (night.waking_dream_seed(), goals._rec("want", "k", LONG, "held")["text"], note, hits)


assert "tier_c_whole" in flow_switch.all_switches()
os.environ.pop("NASCENCE_FLOW_TIER_C_WHOLE", None)
seed, goal, note, hits = run()
whole = " ".join(LONG.split())
check("off: dream tail", seed.endswith("…" + whole[-260:]))
check("off: goal 400", goal == whole[:400])
check("off: note caps", [len(note[k]) for k in ("understanding", "thoughts", "question", "connects_to")] == [6000, 2000, 300, 300]
      and len(note["key_facts"][0]) == 300)
check("off: code line 200", bool(hits) and len(hits[0]["line"]) == 200)
os.environ["NASCENCE_FLOW_TIER_C_WHOLE"] = "1"
seed, goal, note, hits = run()
check("on: dream whole", seed.endswith(": " + whole) and "…" not in seed)
check("on: goal whole", goal == whole)
check("on: note whole", all(note[k] == whole for k in ("understanding", "thoughts", "question", "connects_to"))
      and note["key_facts"] == [whole])
check("on: code line whole", bool(hits) and len(hits[0]["line"]) > 500)
sys.exit(1 if fails else 0)
