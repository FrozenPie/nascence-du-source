"""J-6540: the rejoin replay on a temp folder with the stub embedder. No model, no live file."""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scripts import own_act_link_rejoin as R   # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


def row(ts, family, text, asked=False):
    return {"ts": ts, "mid": "m", "fid": "f", "family": family, "text": text, "earned": True, "asked": asked,
            "place": "garden", "engine": "x"}


with tempfile.TemporaryDirectory() as d:
    data, out = Path(d) / "data", Path(d) / "out"
    data.mkdir()
    day = 86400.0
    P = [row(100.0, "scene.garden", "The lawn runs down to the fence."),
         row(1100.0, "scene.garden", "The spider sits in the rosemary web."),            # arrives, no deed
         row(2100.0, "hand:look", "The spider keeps to the rosemary web.", True),
         row(3100.0, "told", "I could not find the spider in the rosemary web here."),
         row(2 * day, "scene.garden", "The lawn runs down to the fence.")]
    T = [{"ts": 1000.0, "thought": "The spider keeps its web in the rosemary."},
         {"ts": 2000.0, "thought": "Nothing else comes to me now."},
         {"ts": 3000.0, "thought": "Another thought of mine."},
         {"ts": 4000.0, "thought": "A last thought of mine."}]
    (data / "percepts_by_moment.jsonl").write_text("\n".join(json.dumps(r) for r in P) + "\n", encoding="utf-8")
    (data / "monologue_log.jsonl").write_text("\n".join(json.dumps(r) for r in T) + "\n", encoding="utf-8")
    before = sorted((p.name, p.stat().st_size) for p in data.iterdir())
    new = R.rejoin(data, out, R.stub_encode, strict=True)
    old = R.rejoin(data, out, R.stub_encode, strict=False)
    check("new rule: one link, from the look", new["meeting_links"] == 1)
    check("new rule: the scene and the failed deed are refused",
          new["refused"].get("1 no deed", 0) >= 2 and new["refused"].get("2 failed-deed line") == 1)
    check("per day over two days", new["days"] == 2.0 and new["meeting_per_day"] == 0.5 and not new["over_floor"])
    check("old rule links the scene line", old["meeting_links"] >= 1)
    rows = [json.loads(x) for x in (out / "own_act_rejoin_new.jsonl").read_text(encoding="utf-8").splitlines()]
    check("row is whole and marked", rows[0]["answer"] == P[2]["text"] and rows[0]["rule"] == "J-6540")
    check("data folder untouched", before == sorted((p.name, p.stat().st_size) for p in data.iterdir()))

print("FAILED: " + "; ".join(fails) if fails else "all passed")
sys.exit(1 if fails else 0)
