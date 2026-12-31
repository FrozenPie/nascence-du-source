"""J-5744: the prompt composition census tags text correctly and writes nothing into the data directory."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import prompt_composition_census as pc  # noqa: E402


def test_tags_each_kind():
    tagger = pc.Tagger({"WHAT YOU WERE JUST THINKING:", "A question has risen in you:"},
                       {"I am one self across all my changes."})
    text = ("I am one self across all my changes.\nA question has risen in you:\n"
            "why does rain fall at night\nWHAT YOU WERE JUST THINKING:\nthe thrush draft sang")
    tags = tagger.tag(text, ["why does rain fall at night"], [])
    assert tags[text.index("I am")] == "A"
    assert tags[text.index("A question")] == "K"
    assert tags[text.index("why does")] == "W"
    # a word inside a filled-in value ("draft") does not open a block
    assert tags[text.index("sang")] == "h"
    assert tagger.tag("zebra", [], []) == "UUUUU"


def test_run_reads_data_only(tmp_path):
    repo, data, out = tmp_path / "repo", tmp_path / "data", tmp_path / "out"
    (repo / "core").mkdir(parents=True)
    (repo / "nodes").mkdir()
    (repo / "core" / "p.py").write_text('SYS = "You are the voice of the garden."\n', encoding="utf-8")
    (data / "training").mkdir(parents=True)
    (data / "identity").mkdir()
    row = {"ts": 1000.0, "cycle_id": "c", "raw_input": "hello there friend", "output": "x",
           "system_prompt": "You are the voice of the garden.", "user_prompt": "hello there friend"}
    (data / "training" / "voice.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
    before = sorted(p.relative_to(data) for p in data.rglob("*"))
    assert pc.main(["--repo", str(repo), "--data", str(data), "--out", str(out),
                    "--no-git", "--now", "2000"]) == 0
    assert sorted(p.relative_to(data) for p in data.rglob("*")) == before
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    pooled = report["voice"]["last_30_days"]["pooled"]
    assert pooled["U"] == 0 and pooled["K"] > pooled["W"] > 0
