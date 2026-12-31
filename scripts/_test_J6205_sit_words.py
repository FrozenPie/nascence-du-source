"""J-6205 / D-1511 (a): a "self-claim" sit's steer carries Travis's whole words and name, no claim name, no score.

Hermetic: sitting._STATE/_RELEASE_LOG and self_implication._CONV_LOG go to a temp dir outside data/; the model call,
held claims, challenge_return.keep, flow switches and provenance.tag are stubbed. Run from the worktree:
  python scripts/_test_J6205_sit_words.py
"""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core.sitting as sitting                 # noqa: E402
import core.self_implication as si             # noqa: E402
import core.self_claims as self_claims         # noqa: E402
import core.challenge_return as cr             # noqa: E402
import core.flow_switch as fs                  # noqa: E402
import core.provenance as prov                 # noqa: E402
import core.orchestrator as orch               # noqa: E402

for m in (sitting, si, orch):
    assert Path(m.__file__).resolve().is_relative_to(ROOT), f"imported from {m.__file__}, not {ROOT}"

TMP = Path(tempfile.mkdtemp(prefix="J6205_"))
sitting._STATE = TMP / "raw_difficulty.json"
sitting._RELEASE_LOG = TMP / "dwell_release.jsonl"
si._CONV_LOG = TMP / "conv.jsonl"
self_claims.held_claims = lambda *a, **k: ["CLAIM-NAME I am patient"]
cr.keep = lambda *a, **k: True
SWITCH = {"label_seed": True}
fs.on = lambda name: SWITCH.get(name, False)
OBSERVED = []


def fake_tag(surface, text, source_class, *a, **k):
    if SWITCH["label_seed"]:
        OBSERVED.append(text)
        return ""
    return text


prov.tag = fake_tag
WORDS = "I do not think you are patient. " + "You cut me off again, three times this week. " * 20 + 'You said "soon".'


async def call(urls, sys_prompt, user_prompt, **kw):
    return {"contradicts": True, "contradicted_claim": "CLAIM-NAME I am patient", "directness": 0.93,
            "retreat_in_draft": False}


for seed in (True, False):
    SWITCH["label_seed"] = seed
    sitting._save({})
    r = asyncio.run(si.scan_conversation_shadow(call, [], "  " + WORDS + "  ", "draft", "", "c1"))
    assert r["said"] == WORDS
    orch._conv_scan_apply(object(), r)
    steer = sitting.dwell_steer()
    assert f'Travis said to me: "{WORDS}"' in steer, steer[:200]
    for banned in ("CLAIM-NAME", "contradicted", "0.93", "you", "You "):
        assert banned not in steer.replace(WORDS, ""), banned
    assert sitting._load()["text"].endswith("CLAIM-NAME I am patient"), "the release judge and log keep the claim"
assert any("CLAIM-NAME" in t for t in OBSERVED), "the verdict line still goes to the observer"
assert all("said" not in json.loads(x) for x in si._CONV_LOG.read_text(encoding="utf-8").splitlines())

# the ceiling row says which kind of sit it was and whether words were shown
for _ in range(sitting.MAX_DWELL_CYCLES):
    sitting.dwell_tick()
row = json.loads(sitting._RELEASE_LOG.read_text(encoding="utf-8").splitlines()[-1])
assert row["reason"] == "safety_ceiling" and row["kind"] == "self-claim" and row["with_words"] is True
assert sitting.dwell_steer() == ""

# a self-claim sit with no words kept stays silent under label_seed; other kinds are unchanged
SWITCH["label_seed"] = True
sitting._save({})
sitting.note_difficulty("Travis contradicted a stand you hold: CLAIM-NAME", kind="self-claim")
assert sitting.dwell_steer() == ""
sitting._save({})
sitting.note_difficulty("you let go of a stand", kind="loss", said="ignored")
assert "Something hard has just happened: you let go of a stand" in sitting.dwell_steer()
assert "ignored" not in sitting.dwell_steer()
print("PASS J-6205 sit words")
