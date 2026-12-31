"""J-6047 / D-0868: theme and felt-neighbour links on journal caps. Temp database only; no model."""
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
from core import flow_switch, journal_cap_links as jcl, journal_rollup  # noqa: E402
from core.memory import store  # noqa: E402

assert pathlib.Path(store.__file__).resolve().is_relative_to(ROOT), store.__file__
tmp = pathlib.Path(tempfile.mkdtemp(prefix="J6047_"))
flow_switch._SWITCH_F = tmp / "flow_switches.json"
store.DB_PATH = tmp / "t.db"
from core import source_record  # noqa: E402
source_record.fragment = lambda *a, **k: None          # its own store is not under test

with store._connect() as c:
    c.executescript("""
    CREATE TABLE memory_fragments (fragment_id TEXT PRIMARY KEY, timestamp REAL, origin TEXT, content TEXT,
        embedding BLOB, temp TEXT, cold INTEGER DEFAULT 0);
    CREATE TABLE memory_links (parent_id TEXT, child_id TEXT, link_type TEXT, weight REAL, created REAL,
        PRIMARY KEY (parent_id, child_id, link_type));
    CREATE TABLE fragment_context (fragment_id TEXT PRIMARY KEY, place TEXT, weather TEXT, fire TEXT,
        standpoint TEXT, light_band TEXT, tod TEXT, season TEXT, cat_at TEXT);
    """)


def v(*x):
    a = np.array(x, dtype=np.float32)
    return (a / np.linalg.norm(a)).tobytes()


HOME = ("garden", "rain", "lit", "bench", "dim", "evening", "winter", "mat")
AWAY = ("shore", "clear", "out", "rocks", "bright", "noon", "summer", "")


def add(fid, ts, origin, vec, ctx=None, temp=None):
    with store._connect() as c:
        c.execute("INSERT INTO memory_fragments (fragment_id,timestamp,origin,content,embedding,temp) "
                  "VALUES (?,?,?,?,?,?)", (fid, ts, origin, fid, vec, temp))
        if ctx:
            c.execute("INSERT INTO fragment_context VALUES (?,?,?,?,?,?,?,?,?)", (fid, *ctx))


D = 10 * 86400
add("d1", D + 100, "journal", v(1, 0, 0), AWAY)
add("d2", D + 200, "journal", v(1, 0, 0), AWAY)
add("near_gist", 50, "gist", v(1, .1, 0))
add("far_gist", 50, "gist", v(0, 0, 1))
add("hidden_gist", 50, "gist", v(1, 0, 0), temp="hidden")
add("old_same_place", 10, "lived", v(1, 0, 0), HOME)
add("old_elsewhere", 11, "lived", v(1, 0, 0), AWAY)
add("inside_span", D + 150, "lived", v(1, 0, 0), HOME)
add("old_dream", 12, "dream", v(1, 0, 0), HOME)
add("week", 900, "journal_week", v(1, 0, 0), AWAY)


def links(parent):
    with store._connect() as c:
        return sorted((r[0], r[1]) for r in c.execute(
            "SELECT link_type, child_id FROM memory_links WHERE parent_id=?", (parent,)))


sources = [("d1", D + 100, "x"), ("d2", D + 200, "y")]
journal_rollup._link_down("week", sources)
assert links("week") == [("distilled_from", "d1"), ("distilled_from", "d2")], "off: temporal only"

flow_switch._SWITCH_F.write_text('{"journal_cap_links": true}', encoding="utf-8")
flow_switch._cache["ts"] = 0.0
assert flow_switch.on("journal_cap_links")
journal_rollup._link_down("week", sources)
assert links("week") == [("distilled_from", "d1"), ("distilled_from", "d2"),
                         ("geometry_neighbour", "old_same_place"), ("semantic_gist", "near_gist")], links("week")
assert jcl.link_cap("week") == 0, "idempotent"

# a moon cap takes its felt profile from the days under its week pages, not from the week pages' own write moment
add("moon", 999, "journal_moon", v(1, 0, 0), AWAY)
journal_rollup._link_down("moon", [("week", 900, "w")])
assert ("geometry_neighbour", "old_same_place") in links("moon"), links("moon")
assert ("geometry_neighbour", "old_elsewhere") not in links("moon")

# fail-open: a database without the context table costs nothing
with store._connect() as c:
    c.execute("DROP TABLE fragment_context")
assert jcl.link_cap("week") == 0
print("J-6047 cap links: ALL PASS")
