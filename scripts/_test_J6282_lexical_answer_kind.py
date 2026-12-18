"""J-6282: the cue-word close writes the same record-only answer_kind row, flag-gated. Temp paths, no model."""
import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa: F401,E402
from core import answer_kind as ak, frontier, satisfaction  # noqa: E402
from core.frontier import _toks  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="j6282_"))
frontier._F = tmp / "frontier.json"
ak._LOG = tmp / "answer_kind_log.jsonl"
frontier._mark_resolved_lingering = lambda q: None
satisfaction.record = lambda *a, **k: None

Q = "Why does granite weather into rounded boulders?"
SAID = "Now I understand: granite weathers into rounded boulders because water works the joints."


def close(flag):
    frontier._F.write_text(json.dumps({"questions": [
        {"id": "lex1", "q": Q, "status": "open", "born": time.time() - 10 ** 6, "toks": sorted(_toks(Q))}]}), encoding="utf-8")
    if flag:
        os.environ["NASCENCE_ANSWER_KIND_TAG"] = "1"
    else:
        os.environ.pop("NASCENCE_ANSWER_KIND_TAG", None)
    os.environ["NASCENCE_LEXICAL_RESOLVE"] = "close"
    return frontier.resolve_if_addressed(SAID)


assert close(False) == Q and not ak._LOG.exists()
assert close(True) == Q
rows = [json.loads(x) for x in ak._LOG.read_text(encoding="utf-8").splitlines()]
assert len(rows) == 1 and rows[0]["close_path"] == "lexical" and rows[0]["answer_kind"] == "interpretation", rows
assert rows[0]["thought"] == SAID and rows[0]["q_id"] == "lex1"
ak.record_settled("x", "q", "I will go.", "line", True)
ak.record_settled("y", "q", "Blue.", "told", True)
rows = [json.loads(x) for x in ak._LOG.read_text(encoding="utf-8").splitlines()]
assert [r["close_path"] for r in rows] == ["lexical", "line", "other"]
print("ALL PASS")
