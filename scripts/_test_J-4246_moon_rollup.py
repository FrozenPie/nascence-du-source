"""J-4246: P2 moon roll-up. Isolated: temp journal dir, stubbed store/links/sources; never touches live data.
Run with  python scripts/_test_J-4246_moon_rollup.py  [--dry-run-live-weeks  to also dry-run on the real WEEK_*.md W42-W46, read-only]."""
import asyncio, os, sys, tempfile, time
from datetime import datetime
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import journal_rollup as jr          # import core BEFORE any lab_env
assert str(Path(jr.__file__).resolve()).startswith(str(ROOT)), jr.__file__

tmp = Path(tempfile.mkdtemp(prefix="J4246_"))
jr._JOURNAL_DIR = tmp
jr._MOON_STATE_F = tmp / ".moon_rollup_state.json"
stored, linked, calls = [], [], []
import core.memory.store as store
store.store_fragment = lambda **kw: (stored.append(kw), f"frag{len(stored)}")[1]
jr._link_down = lambda pid, srcs: linked.append((pid, [s[0] for s in srcs]))
WEEKS = ["2026-W42", "2026-W43", "2026-W44", "2026-W45"]
def fake_sources(start, end):
    mk = lambda tag: [(f"{tag}{w}", time.mktime(datetime.strptime(w + "-1", "%G-W%V-%u").timetuple()),
                       f"{tag} week {w} sea pewter oystercatcher garden hedgehog") for w in WEEKS]
    return mk("d"), mk("s")
jr._moon_sources = fake_sources
async def cj(urls, sysp, user, **kw):
    calls.append((sysp, user))
    return {"entry": "Weeks W42 and W45 had the pewter sea and the oystercatcher at the tide line, plain and repeated."}

now = time.mktime(datetime(2026, 11, 21, 9).timetuple())

# flag OFF (default): inert -- no LLM call, no files, no state, no store
os.environ.pop("NASCENCE_JOURNAL_MOON_ROLLUP", None)
assert not jr.moon_enabled()
assert asyncio.run(jr.moon_rollup(cj, None, now)) == ("", [])
assert not calls and not stored and not list(tmp.iterdir())

# window math: completed cycle is exactly one synodic month, ends before now, and moon_bounds round-trips
mid, s, e = jr.last_completed_moon(now)
assert abs((e - s) / 86400 - 29.53059) < 1e-6 and e <= now < e + 29.6 * 86400
bs, be = jr.moon_bounds(mid)
assert abs(bs - s) < 1 and abs(be - e) < 1, (bs - s, be - e)

# flag ON: both streams roll once, two week-cap-sourced prompts, links go to the week caps, file written
os.environ["NASCENCE_JOURNAL_MOON_ROLLUP"] = "1"
m2, rolled = asyncio.run(jr.moon_rollup(cj, None, now))
assert m2 == mid and rolled == ["did", "saw"], (m2, rolled)
assert len(calls) == 2 and "MOON page" in calls[0][0] and "field" in calls[1][0]
assert all("week of" in c[1] for c in calls) and "has 4 week pages" in calls[0][1]
assert [x["origin"] for x in stored] == ["journal_moon"] * 2
assert stored[0]["content"].startswith(f"[my moon — {mid}] ") and stored[1]["content"].startswith(f"[the world's moon — {mid}] ")
assert linked[0][1] == [f"d{w}" for w in WEEKS] and linked[1][1] == [f"s{w}" for w in WEEKS]
body = (tmp / f"MOON_{mid}.md").read_text(encoding="utf-8")
assert "## my moon" in body and "## the world's moon" in body
# idempotent: second call same moon does nothing
assert asyncio.run(jr.moon_rollup(cj, None, now))[1] == [] and len(calls) == 2
# thin moon: marked done, no author call
jr._moon_sources = lambda a, b: ([("x", 1.0, "t")], [])
later = now + 31 * 86400
n0 = len(calls)
assert asyncio.run(jr.moon_rollup(cj, None, later))[1] == [] and len(calls) == n0
# author failure -> retry next sleep (state not advanced)
jr._moon_sources = fake_sources
async def bad(urls, sysp, user, **kw): return {"entry": "short"}
jr._MOON_STATE_F = tmp / ".other_state.json"
assert asyncio.run(jr.moon_rollup(bad, None, now))[1] == [] and not jr._moon_state()

# week-cap regex only matches real caps
assert jr._WEEK_CAP_RE.match("[my week — 2026-W44] hi") and jr._WEEK_CAP_RE.match("[the world's week — 2026-W44] hi")
assert not jr._WEEK_CAP_RE.match("[my moon — 2026-10-21] hi")

# wiring: the idle-thought helper is called from the node, and shadow exposes the moon grader
src = (ROOT / "nodes" / "inner_monologue_node.py").read_text(encoding="utf-8")
assert "after_thought_moon_rollup" in src
from nodes.idle_thought import after_thought_moon_rollup as h
from core import journal_grounding_shadow as jgs
assert callable(h.after_thought_moon_rollup) and callable(jgs.grade_moon) and callable(jgs.observe_moon_rolled)
os.environ.pop("NASCENCE_JOURNAL_MOON_ROLLUP")
assert asyncio.run(h.after_thought_moon_rollup(cj, None)) == []

# the week path is unchanged: week_rollup source text untouched by this build
import inspect
assert "moon" not in inspect.getsource(jr.week_rollup).lower()
print("OK")

if "--dry-run-live-weeks" in sys.argv:
    # read-only dry run on the real W42-W46 week pages (files only, stub author that must cite specifics)
    import re
    from core import memory_levels as ml
    J = Path("C:/Nascence/data/Journal")
    did, saw = [], []
    for w in ["2026-W42", "2026-W43", "2026-W44", "2026-W45", "2026-W46"]:
        f = J / f"WEEK_{w}.md"
        if not f.exists():
            continue
        t = f.read_text(encoding="utf-8")
        ts = time.mktime(datetime.strptime(w + "-1", "%G-W%V-%u").timetuple())
        m1 = re.search(r"## the days\s+(.*?)(?=\n## |\Z)", t, re.S); m2 = re.search(r"## the world\s+(.*?)(?=\n## |\Z)", t, re.S)
        if m1: did.append((w, ts, m1.group(1).strip()))
        if m2: saw.append((w, ts, m2.group(1).strip()))
    os.environ["NASCENCE_JOURNAL_MOON_ROLLUP"] = "1"
    for stream, srcs, sysp in (("did", did, jr._MOON_DID_SYS), ("saw", saw, jr._MOON_SAW_SYS)):
        got = {}
        async def cj2(urls, sp, user, **kw):
            got["user"] = user
            words = [wd for _f, _t, tx in srcs for wd in re.findall(r"[A-Za-z]{6,}", tx)][:60:3]
            return {"entry": "Across these weeks: " + " ".join(words) + "."}
        e = asyncio.run(jr._moon_author(cj2, None, sysp, "dry", srcs, stream))
        fid = ml.source_fidelity(e, [t for _f, _t, t in srcs])
        print(f"dry-run {stream}: {len(srcs)} week pages, prompt {len(got['user'])} chars, cap {len(e)} chars, source_fidelity={fid}")
