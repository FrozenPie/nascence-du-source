"""J-4552 tests: pure code, no model, no live data."""
import asyncio, json, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
from core import gist_claims_verifier as g

Q = ("Q: How do words shape relationships? A: Travis, you ask how proper words influence us. I have spent my life "
     "in symbols where meaning flows like water between shores. Tensions: relationships as a crucible")
SRC = [Q, "[Travis said to me] Go and feed the cat before bed tonight.", "[From 'Memoirs of X'] I walked to the harbour and I wept at the quay."]
segs = g.segment_sources(SRC)
tags = [s["tag"] for s in segs]
assert tags == ["QUESTION", "ANSWER", "DU_NOTE", "TRAVIS_SAID", "BOOK"], tags

def v(claim, quote, tag, gist="Travis words relationships"):
    return g.gist_verdict(gist, [{"claim": claim, "quote": quote, "tag": tag}], segs)

assert v("Du spent life in symbols", "I have spent my life in symbols where meaning flows", "ANSWER", "Du spent life symbols")["reason"] == "OK"
assert v("Travis spent his life in symbols", "I have spent my life in symbols where meaning flows", "ANSWER")["reason"] == "SWAP"
assert v("Words shape relationships", "How do words shape relationships?", "QUESTION")["reason"] == "PREMISE"
assert v("Words are a bridge", "words are a bridge and a wall", "ANSWER")["reason"] == "UNSUPPORTED"
assert v("I was told to feed the cat", "Go and feed the cat before bed tonight.", "TRAVIS_SAID")["reason"] == "SWAP"
assert v("Marcus's memoir says he wept", "I walked to the harbour and I wept at the quay.", "BOOK")["reason"] == "NARRATOR_FRAME"
assert g.gist_verdict("x", None, segs)["reason"] == "NO_VERDICT"
assert g.gist_verdict("x", [], segs)["flag"] is True
assert g.parse_judge("not json") is None and g.parse_judge({"claims": [{"claim": "a", "quote": "b", "tag": "zzz"}]})[0]["tag"] == "NONE"
assert g.should_route("episodic", "anything", segs) and not g.should_route("self", "plain", segs)
assert g.should_route("semantic", "Travis discusses a bridge.", segs)

async def fake(urls, sys_, usr, max_tokens=0, temperature=0):
    return {"claims": [{"claim": "Du spent life in symbols", "quote": "I have spent my life in symbols where meaning flows", "tag": "ANSWER"}]}
try:
    asyncio.run(g.run_judge(fake, ["http://127.0.0.1:11433"], "g", segs)); raise SystemExit("hot hub not refused")
except ValueError:
    pass
with tempfile.TemporaryDirectory() as td:
    lp = Path(td) / "log.jsonl"
    row = asyncio.run(g.shadow_check(fake, ["http://ramses:11438"], "Du spent life symbols", "episodic", SRC, log_path=lp))
    assert row["reason"] == "OK" and len(lp.read_text().splitlines()) == 1

# every real J-4411 item segments without error and yields at least one segment
items = json.loads((ROOT / "docs/lab/J-4411_data/J-4411_items.json").read_text(encoding="utf-8"))
assert all(g.segment_sources(x["sources"]) for x in items), "empty segmentation"
print("OK", len(items), "items segmented")
