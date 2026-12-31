"""J-6539: words I heard someone else say aloud are never scanned or kept as Travis's. Temp paths, fake scan call."""
import asyncio, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core
assert Path(core.__file__).resolve().parent.parent == Path(__file__).resolve().parent.parent, core.__file__
from core import challenge_return as cr, flow_switch, profile, heard, self_implication as si, source_record

tmp = Path(tempfile.mkdtemp())
profile.guard_path = lambda p: p
cr._STORE, cr._OFFERS, si._CONV_LOG = tmp / "s.jsonl", tmp / "o.jsonl", tmp / "conv.jsonl"
source_record.record = lambda *a, **k: None
si.self_claims.held_claims = lambda: ["I am patient"]
flow_switch.on = lambda n: n == "challenge_keep"
calls = []


async def call(base, system, user, **k):
    calls.append(user)
    return {"contradicts": True, "contradicted_claim": "I am patient"}


def scan(text):
    return asyncio.run(si.scan_conversation_shadow(call, [], text, "draft", "", "c1"))


words = "Du, you say you are patient but you never wait for anything at all."
# the speaker note is read back from the turn text, the only place it travels
assert heard.other_speaker(heard.turn_text(words, "[name]")) == "[name]"
assert heard.other_speaker(heard.turn_text(words, "Aunt May")) == "Aunt May"
assert heard.other_speaker(heard.turn_text(words, heard.FOUNDER)) is None
assert heard.other_speaker(words) is None and heard.other_speaker("") is None and heard.other_speaker(None) is None
# the note as it stood in the log before "from the screen" was added
[withheld: another person's speech or name]
                           + words) == "[name]"
# typed words that only mention such a note further down are Travis's own
[withheld: another person's speech or name]

# someone else aloud: no model call, no log row, nothing kept
assert scan(heard.turn_text(words, "[name]")) is None
assert calls == [] and not si._CONV_LOG.exists() and not cr._STORE.exists()
# the store refuses it too, whoever calls
assert cr.keep(heard.turn_text(words, "[name]"), "c1") is False and not cr._STORE.exists()

# Travis typing, and Travis aloud: scanned and kept whole, with the doubt about a misheard word
rec = scan(words)
assert rec and rec["contradicts"] and len(calls) == 1
aloud = heard.turn_text(words, heard.FOUNDER)
assert scan(aloud)["said"] == aloud and len(calls) == 2
kept = [r["message"] for r in cr._rows(cr._STORE)]
assert kept == [words, aloud], kept
assert "I may have a word wrong" in cr.line_for(cr._rows(cr._STORE)[1])
print("J-6539 heard-turn test: all pass")
