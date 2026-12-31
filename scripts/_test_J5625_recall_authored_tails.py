"""J-5625 (F-6540): Recall's de-echo covers the authored turn-memory shape. Pure text, no model, no store."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import cycle_fragment as cf                  # noqa: E402
from nodes.recall_node import _strip_persisted_tails   # noqa: E402

TAILS = [f.format(text="x | y") for f in (cf.LINE_TENSIONS, cf.LINE_SCENE, cf.LINE_DISSONANCE, cf.LINE_REFLECTION)]
HEADS = [cf.LINE_OTHER.format(label="Travis said this to me", text="hello\nScene: my own words\nsecond line"),
         cf.LINE_OTHER.format(label="someone said this to me", text="hi"),
         cf.LINE_INNER.format(text="a timer")]
for head in HEADS:
    for reply in (cf.LINE_REPLY.format(text="one\n\ntwo"), cf.LINE_NO_REPLY):
        kept = head + "\n" + reply
        assert _strip_persisted_tails(kept) == kept
        for i in range(len(TAILS)):
            assert _strip_persisted_tails(kept + "\n" + "\n".join(TAILS[i:])) == kept
assert _strip_persisted_tails("Q: a\nA: b\nTensions: c\nScene: d") == "Q: a\nA: b"
other = "A dream.\n" + TAILS[0]                         # not a turn memory: left whole
assert _strip_persisted_tails(other) == other
print("OK")
