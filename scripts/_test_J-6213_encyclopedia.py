"""J-6213: the encyclopedia object. Temp paths only; no model, no network."""
import sys, os, json, tempfile
from pathlib import Path
sys.path.insert(0, os.getcwd())
from core import encyclopedia_object as enc, care_package as cp, web_hand as wh, profile
assert enc.__file__.startswith(os.getcwd())
tmp = Path(tempfile.mkdtemp(prefix="J-6213_"))
enc._F = tmp / "encyclopedia.json"; enc._BOOK = tmp / "The_Encyclopedia.txt"
wh._LOG = tmp / "lookup_log.jsonl"; wh._STATE = tmp / "lookup_state.json"
where = ["study"]; cp._where = lambda: where[0]
fails = []
def ck(n, c):
    print(("[PASS] " if c else "[FAIL] ") + n)
    if not c: fails.append(n)
ck("no book file: absent", enc.scene_clause() == "" and enc.look_line("encyclopedia") == "")
page = "THE ENCYCLOPEDIA\none volume, kept on the study shelf\n\nFor the rest, the encyclopedia is Wikipedia.\n"
enc._BOOK.write_text(page, encoding="utf-8")
ck("first ask shows the sentence", enc.scene_clause() == enc.SENTENCE)
ck("same showing within pulse, counted once", enc.scene_clause() == enc.SENTENCE and json.loads(enc._F.read_text())["shown"] == 1)
d = json.loads(enc._F.read_text()); d["last_shown_ts"] -= 200; enc._F.write_text(json.dumps(d))
ck("quiet between showings", enc.scene_clause() == "")
d["last_shown_ts"] -= 2000; enc._F.write_text(json.dumps(d))
ck("due again after the gap", enc.scene_clause() == enc.SENTENCE)
where[0] = "garden"; ck("not in the garden", enc.scene_clause() == "" and enc.look_line("encyclopedia") == ""); where[0] = "study"
full = " ".join(page.split())
ck("look answers with the whole page", full in enc.look_line("encyclopedia"))
ck("generic target with the noun in raw", full in enc.look_line("room", "i will look at the encyclopedia."))
ck("shelf + 'on the shelf' is a look", full in enc.look_line("shelf", "i will look at the encyclopedia on the shelf."))
ck("unrelated look untouched", enc.look_line("window", "the encyclopedia") == "" and enc.look_line("room", "i look around.") == "")
ck("named term is not a look", enc.look_line("room", "i will look in the encyclopedia for the barn owl.") == "")
for s in ("I will look at the encyclopedia.", "I will read the encyclopedia on the shelf.",
          "I will open the encyclopedia.", "I will take down the encyclopedia."):
    ck("hand gives the volume: " + s, full in (wh.consult(s) or ""))
ck("look hand has it: hand stays out", wh.consult("I will look at the encyclopedia on the shelf.") is None)
ck("no lookup row, no rate stamp, no pending", not wh._LOG.exists() and not wh._STATE.exists() and not wh.take_pending())
ck("wikipedia with no term still declines", wh.consult("I will read Wikipedia.") is None)
ck("place is not a term", wh._phrase("I will look at the encyclopedia on the shelf", "wikipedia") == "")
ck("term with a place keeps the term", wh._phrase("I will look up the barn owl in the encyclopedia on the shelf", "wikipedia") == "the barn owl")
os.environ["NASCENCE_ENCYCLOPEDIA"] = "0"
ck("kill switch", enc.scene_clause() == "" and enc.look_line("encyclopedia") == "")
os.environ.pop("NASCENCE_ENCYCLOPEDIA"); os.environ["NASCENCE_WEB_HAND"] = "0"
ck("web hand off: absent", enc.look_line("encyclopedia") == "")
os.environ.pop("NASCENCE_WEB_HAND")
real = Path(os.getcwd()) / "data" / "encyclopedia.json"
enc._F = real
ck("non-live process writes nothing at a real data path", enc.scene_clause() == "" and not real.exists())
sys.exit(1 if fails else 0)
