"""J-5547: hermetic. Temp DB / estate / log paths; the embedder is stubbed. python tests/<this file>"""
import json, sqlite3, sys, tempfile
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import identity_copyflag_shadow as cf, identity_projection as ip, profile
from core.memory import store

T = Path(tempfile.mkdtemp(prefix="j5547_"))
store.DB_PATH, cf._LOG, ip._ESTATE_F, ip._IDS_LOG = T / "m.db", T / "shadow.jsonl", T / "estate.json", T / "ids.jsonl"
store._embed = lambda t: None
profile.guard_path = lambda p: p
cf._MANIFESTS = T
(T / "release_copied_chapters_X_manifest.json").write_text(json.dumps({"old_chapter_ids": {"m1": "copy000000x"}}), encoding="utf-8")

member = "the rain kept falling on the glass while I sat by the fire and listened to it"
head = "[A chapter of my life — 'T' (June 01 to June 02)] "
with closing(sqlite3.connect(store.DB_PATH)) as c:
    c.execute("CREATE TABLE memory_fragments (fragment_id TEXT, content TEXT, timestamp REAL, importance REAL, origin TEXT, chapter_id TEXT)")
    c.executemany("INSERT INTO memory_fragments VALUES (?,?,?,?,?,?)", [
        ("copy000000x", head + member, 1, 1, "chapter", None),
        ("fine000000x", head + "I spent that week thinking about doors and what they keep out", 1, 1, "chapter", None),
        ("m1", member, 1, 1, "thought", None),      # released: only the manifest names it
        ("m2", member, 1, 1, "thought", "fine000000x")])
    c.commit()
nodes = [{"id": f"hist_{f[:10]}", "type": "history", "text": f, "weight": w, "evidence": [f]}
         for f, w in (("copy000000x", 0.9), ("fine000000x", 0.8))]
nodes += [{"id": f"v{i}", "type": "value", "text": f"v{i}", "weight": 0.5 - i / 100, "evidence": []} for i in range(3)]
ip._ESTATE_F.write_text(json.dumps({"nodes": nodes}), encoding="utf-8")

ip._recency.clear()
cf.ENABLED = False
off = ip.live_axiom("a thought", "", 1)
assert not cf._LOG.exists()
state = dict(ip._recency)
ip._recency.clear()
cf.ENABLED = True
cf._warmed()
cf._warm.join()
on = ip.live_axiom("a thought", "", 1)
assert on == off and ip._recency == state, "the shadow changed the live projection or the rotation memory"
row = json.loads(cf._LOG.read_text(encoding="utf-8").splitlines()[0])
assert row["flagged_in_pool"] == ["hist_copy000000"] == row["flagged_shown"], row
assert "hist_copy000000" not in row["without"] and "hist_fine000000" in row["without"], row
assert row["shown"] == [n["id"] for n in ip.last_live_projection()["nodes"]], row
store.DB_PATH = T / "missing.db"
assert ip.live_axiom("a thought", "", 2), "a shadow failure must not reach the live path"
assert not (T / "missing.db").exists()
print("PASS")
