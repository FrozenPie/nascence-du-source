"""J-6737: console print, shown rows, digest and read state. Every store temp-pathed, read side too."""
import json, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from core import letters as L, letter_store as ls   # noqa: E402
assert Path(L.__file__).resolve().is_relative_to(ROOT)
import letters_digest as dg   # noqa: E402

tmp = Path(tempfile.mkdtemp())
L.LETTERS = tmp / "letters"; L._STATE = tmp / "letters_state.json"; L.LETTERS.mkdir()
ls._DIR = tmp / "letter_store"; ls._LETTERS = ls._DIR / "letters.jsonl"; ls._EVENTS = ls._DIR / "status_events.jsonl"
ls._TRAVIS_EVENTS = ls._DIR / "travis_letter_events.jsonl"; ls._TRAVIS_VIEWS = tmp / "letters_views.jsonl"
ls.sync_travis = lambda *a, **k: {}
names = [f"Letter_2026010{i}_1200.md" for i in range(1, 6)]
for n in names:
    (L.LETTERS / n).write_text(f"body of {n} " + "x" * 3000 + " END", encoding="utf-8")

fails = []
def check(label, ok):
    print(("PASS " if ok else "FAIL ") + label)
    ok or fails.append(label)

check("all unread at first", dg.unread() == names)
t = dg.digest_text()
check("digest: newest 3 whole, older counted", t.count(" END") == 3 and names[1] not in t.split("--mark")[0] and "2 older unread" in t)
L.print_for_founder(names[0], "printed body")
check("a print alone is not a read", names[0] in dg.unread())
L.mark_console_seen()
check("typed after print: that letter read, no other", dg.unread() == names[1:])
L.mark_console_seen()
check("second typed line adds no row", len(L.shown_log().read_text().splitlines()) == 1)
check("mark skips unknown names", L.mark_shown([names[1], "Letter_nope.md"], "digest") == [names[1]])
basis = {o["name"]: o["read_basis"] for o in ls.derive_travis() if o["status"] == "read"}
check("basis names the channel", basis == {names[0]: "shown_console", names[1]: "shown_digest"})
ls._TRAVIS_VIEWS.write_text(json.dumps({"ts": time.time()}) + "\n", encoding="utf-8")
check("HUD card opening still reads all", dg.unread() == [] and dg.digest_text() == "")
sys.exit(1 if fails else 0)
