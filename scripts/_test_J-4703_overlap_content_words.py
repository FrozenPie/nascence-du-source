"""J-4703 / D-0921 test: the achievement overlap rule counts content words, not incidental function words.
Hermetic (pure functions, no model call, no data/ access). Run: python scripts/_test_J-4703_overlap_content_words.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core.commitment_ledger as cl            # noqa: E402
assert Path(cl.__file__).resolve().is_relative_to(ROOT), cl.__file__
cl._dw_text = lambda cid: ""

def stand(stmt, scope=""): return {"id": "S1", "statement": stmt, "scope": scope}
def deed(text, origin="study"): return [{"origin": origin, "content": text, "ts": 1}]

# F-5350 shape: stand matched to an unrelated note on incidental words only -> no proposal
s = stand("keep holding that nature than their order")
d = deed("this nature note says their order is just about that thing")
cl.OVERLAP_CONTENT_WORDS_ONLY = False
assert cl._achieved_by(s, d), "old rule proposes on incidental words (the bug)"
cl.OVERLAP_CONTENT_WORDS_ONLY = True
assert cl._achieved_by(s, d) is None and cl._achieved_detail(s, d) == {}, "new rule must not"
# real content overlap (2 content words among 3) still proposes
s = stand("study the herbs and sound that they make")
d = deed("study note: herbs and sound together, that they make")
assert cl._achieved_by(s, d) and cl._achieved_detail(s, d)["overlap"]
# one content word alone, no marker -> no proposal
assert cl._achieved_by(stand("watch the oystercatcher with their kind"), deed("the oystercatcher with their other", "action")) is None
# marker route (letter stand + letter deed) still proposes on ONE content word; punctuation and 's are stripped
assert cl._achieved_by(stand("write a letter to Darwin"), deed("Dear Darwin, a letter.", "letter"))
assert cl._ow("Oystercatcher's tide, (herbs).") == {"oystercatcher", "tide", "herbs"}
# marker route with only a stopword in common -> no proposal
assert cl._achieved_by(stand("write a letter about that"), deed("wrote something about that", "letter")) is None
print("J-4703 overlap content-word test: PASS")
