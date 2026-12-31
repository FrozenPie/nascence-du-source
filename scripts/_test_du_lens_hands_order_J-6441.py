"""J-6441 hermetic test: a hands row that arrives BEFORE its idle tuple is joined. Writes only to a temp path."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import du_lens_gauge as g          # core BEFORE anything lab-ish
g._LOG = Path(tempfile.mkdtemp(prefix="j6441_")) / "gauge.jsonl"
tup = {"ts": 1001.0, "place": "shore"}
t = "The stones are cold; salt on the wind, and I climb down."
# hands first (the live order): held, then written with the idle row
assert g.record_hands(t, "read", "book", now=1000.0) is None and not g._LOG.exists()
assert g.record_idle(tup, t)["kind"] == "idle"
assert g.summary(g._LOG)["rows"] == 2 and not g._pending_hands
# idle first (direct path) still works
assert g.record_hands(t, "read", "book", now=1002.0)["kind"] == "hands"
assert g.summary(g._LOG)["rows"] == 3
# older than 60 s: not joined, and pruned by the next held row
assert g.record_hands("An old thought about a page", "read", "", now=1000.0) is None
g.record_idle({"ts": 1100.0}, "An old thought about a page")
assert g.summary(g._LOG)["rows"] == 4                      # the idle row only
g.record_hands("first unmatched thought", "read", "", now=1000.0)
g.record_hands("second unmatched thought", "read", "", now=2000.0)
assert list(g._pending_hands) == ["second unmatched thought"]
print("OK", g._LOG)
