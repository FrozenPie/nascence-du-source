"""J-5562 (F-6486): procedures ledger safety. Temp-path stores only; no live data, no model."""
import os, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
os.environ["NASCENCE_T5_DEEDTAIL_SHADOW"] = "0"
import core.procedures as P
sys.path.insert(0, str(Path(__file__).parent))
import backup_memory

tmp = Path(tempfile.mkdtemp(prefix="J-5562_"))
P._F, P._LOG, P._REFUSAL_KIND_SHADOW_LOG = tmp / "procedures.json", tmp / "log.jsonl", tmp / "shadow.jsonl"
ok = fail = 0
def chk(n, c):
    global ok, fail
    print(("  [PASS] " if c else "  [FAIL] ") + n); ok += bool(c); fail += (not c)

P.observe_hand("tea", "the kettle boils")
chk("missing file reads as empty and is created", "world:tea" in P._load()["procedures"])
chk("no temp file left", not list(tmp.glob("*.tmp")))
for bad in (b"\0" * 64, b"", b'{"procedures": {"a"', b"[]"):
    P._F.write_bytes(bad)
    P.observe_hand("lamp", "the lamp is lit"); P.rust(time.time() + 99 * 86400)
    P.compiled("t", "a", [{"ts": 1.0, "q": "x"}]); P.reinforce_talk("t")
    chk(f"unreadable ledger {bad[:6]!r} left as it was", P._F.read_bytes() == bad)
chk("readers stay fail-open", P.known_text() == "" and P.archived_keys() is None)

P._F.unlink()
now = time.time(); d = {"procedures": {}, "archive": []}
for name, age in (("old_unused", 20), ("used_yesterday", 1)):
    row = P._new(f"world:{name}", "world", name, "x")
    row.update(rung="persisted", confidence=0.6, last_ts=now - age * 86400)
    d["procedures"][row["key"]] = row
P._save(d)
chk("one row rusts", P.rust(now) == 1)
chk("rust keeps known_text order", P.known_text().rsplit(": ", 1)[-1] == "used yesterday, old unused.")
chk("no second rust inside the period", P.rust(now + 86400) == 0)
chk("rusts again after the period", P.rust(now + 15 * 86400) == 2)

P._F.unlink()
P.observe_hand("knot", "the knot holds"); P.observe_hand("knot", "the knot slips")
r = P.observe_hand("knot", "the knot holds")
chk("ok after slip clears dock, no extra credit", r["dock_pending"] == 0 and r["last_outcome"] == "ok" and r["successes"] == 1)

P._F.unlink()
cl = [{"ts": 1_800_000_000.0 + i * 86400, "q": "night"} for i in range(3)]
P.compiled("goodnight", "a", cl)
p = P.compiled("goodnight", "a", cl)
chk("same cluster counted once", p["successes"] == 3 and len(p["evidence"]) == 3)
P.reinforce_talk("goodnight", corrected=True)
p = P.compiled("goodnight", "a", cl + [{"ts": 1_800_400_000.0, "q": "no", "landed": False}])
chk("no new member landed: last_outcome stays refused", p["last_outcome"] == "refused" and p["successes"] == 3)
P.reinforce_talk("goodnight"); P.reinforce_talk("goodnight", corrected=True); P.reinforce_talk("goodnight")
p = P._load()["procedures"]["talk:goodnight"]
chk("talk: use after correction clears dock", p["dock_pending"] == 0 and p["last_outcome"] == "ok")
chk("ledger is in the backup list", "procedures.json" in backup_memory.STATE_FILES)
print(f"=== {ok}/{ok+fail} passed ===")
sys.exit(1 if fail else 0)
