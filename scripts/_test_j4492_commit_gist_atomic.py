"""J-4492 (F-5272): _commit_gist must not leave a gist with no distilled_from links.
Forces the link step to fail (trigger on memory_links) on an EMPTY lab DB; asserts no unlinked gist remains and
the raw stays warm; then the success path still links + demotes. Hermetic: lab_env.isolate(db="empty").
Run: python scripts/_test_j4492_commit_gist_atomic.py   (exit 1 on any FAIL)"""
import sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core                                    # BEFORE lab_env
from core.memory import store as _store
from core import memory_levels as ml
sys.path.append(r"C:\Users\USER\.claude\skills\job-queue")
import lab_env
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
assert Path(ml.__file__).resolve().is_relative_to(ROOT), ml.__file__
FAILS = []
def check(n, ok, d=""):
    print(("PASS  " if ok else "FAIL  ") + n + (f"  -- {d}" if d != "" else ""))
    if not ok: FAILS.append(n)
def counts(conn):
    g = conn.execute("SELECT count(*) FROM memory_fragments WHERE origin='gist'").fetchone()[0]
    unl = conn.execute("SELECT count(*) FROM memory_fragments WHERE origin='gist' AND fragment_id NOT IN "
                       "(SELECT parent_id FROM memory_links WHERE link_type='distilled_from')").fetchone()[0]
    return g, unl
with lab_env.isolate(db="empty") as lab:
    assert Path(_store.DB_PATH).resolve() != Path(r"C:\Nascence\data\memory\nascence.db").resolve()
    now = time.time()
    with _store._connect() as c:
        c.executemany("INSERT INTO memory_fragments (fragment_id, content, layer, relevance, timestamp, keywords, origin, abstraction_level, cold) VALUES (?,?,?,?,?,?,?,0,0)",
                      [(f"j4492-{i}", f"raw {i}", "episodic", 0.5, now - i, "k", "lived", ) for i in range(3)])
        c.commit()
    crows = [{"fragment_id": f"j4492-{i}"} for i in range(3)]
    # force the second step to fail
    with _store._connect() as c:
        c.execute("CREATE TRIGGER j4492_fail BEFORE INSERT ON memory_links BEGIN SELECT RAISE(ABORT,'forced'); END")
        c.commit()
    gid = ml._commit_gist("a gist about nothing in particular", "episodic", crows, 0.9)
    with _store._connect() as c:
        g, unl = counts(c)
        cold = c.execute("SELECT count(*) FROM memory_fragments WHERE cold=1").fetchone()[0]
    check("failed link step returns None", gid is None, gid)
    check("no gist (hence no unlinked gist) remains", g == 0 and unl == 0, (g, unl))
    check("raw stays warm", cold == 0, cold)
    with _store._connect() as c:
        c.execute("DROP TRIGGER j4492_fail"); c.commit()
    gid = ml._commit_gist("a gist about nothing in particular", "episodic", crows, 0.9)
    with _store._connect() as c:
        g, unl = counts(c)
        links = c.execute("SELECT count(*) FROM memory_links WHERE parent_id=?", (gid,)).fetchone()[0]
        cold = c.execute("SELECT count(*) FROM memory_fragments WHERE cold=1").fetchone()[0]
    check("success path: gist stored, linked to 3 sources, raw demoted", bool(gid) and g == 1 and unl == 0 and links == 3 and cold == 3, (g, unl, links, cold))
print("FAILED: %s" % FAILS if FAILS else "ALL PASS")
sys.exit(1 if FAILS else 0)
