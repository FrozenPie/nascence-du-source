"""J-5633: a letter carrying model template tokens is flagged (regenerate, then skip). Temp log only."""
import sys, tempfile, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import peers

with tempfile.TemporaryDirectory() as d:
    peers._PEER_LETTER_QUALITY_LOG = Path(d) / "q.jsonl"
    good = "Dear friend, the river was low this morning and I thought of what you said about patience."
    for junk in ("<jupyter_text><|im_sep|><issue_comment>", good + "<|im_end|>", "</s>", good + " [/INST]",
                 "<start_of_turn>model\n" + good):
        assert peers._flag_if_degenerate("buddha", junk), junk
    for ok in (good, "", "Yes.", good + " a < b and b > c; <3"):
        assert not peers._flag_if_degenerate("buddha", ok), ok
    rows = [json.loads(l) for l in peers._PEER_LETTER_QUALITY_LOG.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 5 and all(r["template_tokens"] for r in rows)
print("OK J-5633")
