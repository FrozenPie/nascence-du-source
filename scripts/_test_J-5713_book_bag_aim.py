"""J-5713 (D-1323 row 8a): switch book_bag_no_aim. Temp paths only; no model, no live store."""
import json, os, random, sys, tempfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import book_selection as bs, concerns, frontier, flow_switch, reading_history as rh, weakness_prior as wp  # noqa: E402

fails = []


def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {extra}"))
    ok or fails.append(name)


ROWS = [{"title": t, "language": "['en']", "type": "Text", "downloads": "100", "subjects": "set()"}
        for t in ["Garden Days", "Sea Voyage", "Honest Interiority", "Wholeness", "Iron Bridges",
                  "Copper Mines", "Salt Roads", "Lamp Makers"]]


def old_bag():
    return bs._words("tides and bridges", "What I am working toward: wholeness honest garden sea",
                     "who built the lamp")


with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    (d / "meta.csv").write_text("x", encoding="utf-8")
    shadow = d / "book_aim_shadow.jsonl"
    rows = lambda: [json.loads(x) for x in shadow.read_text(encoding="utf-8").splitlines()] if shadow.exists() else []
    os.environ.pop("NASCENCE_FLOW_BOOK_BAG_NO_AIM", None)
    with mock.patch.object(flow_switch, "_SWITCH_F", d / "switches.json"), \
         mock.patch.object(bs, "META", d / "meta.csv"), mock.patch.object(bs, "LOG", d / "sel.jsonl"), \
         mock.patch.object(bs, "COVERAGE", d / "cov.json"), mock.patch.object(bs, "_rows", lambda: iter(ROWS)), \
         mock.patch.object(concerns, "primary_concern", lambda *a, **k: {"text": "tides and bridges"}), \
         mock.patch.object(concerns, "standing_aim", lambda: "What I am working toward: wholeness honest garden sea"), \
         mock.patch.object(frontier, "top_open", lambda k=4: [{"q": "who built the lamp"}]), \
         mock.patch.object(wp, "apply_to_weighted", lambda w: (w, None)), \
         mock.patch.object(wp, "log_book_pick", lambda *a, **k: None), \
         mock.patch.object(rh, "is_known", lambda t, k: False), \
         mock.patch.object(rh, "read_paths", lambda: ["x/Garden_Days.txt", "x/Iron_Bridges.txt"]), \
         mock.patch.object(rh, "book_stats", lambda p: {"last_read_ts": None}):
        check("off: bag as before", bs._interest_terms() == old_bag())
        same_all = True
        for seed in range(40):
            random.seed(seed)
            got = bs.select_explore(2, exclude_keys=set())
            after = random.random()
            random.seed(seed)
            with mock.patch.object(bs, "_shadow_explore", lambda *a: None):
                ref = bs.select_explore(2, exclude_keys=set())
            same_all &= got == ref and after == random.random()
        check("off: draw and random stream unchanged by the log", same_all)
        r = rows()
        check("off: one row per pick call", len(r) == 40 and all(x["kind"] == "explore" for x in r), len(r))
        check("row names the aim's terms", "wholeness" in r[0]["aim_only_terms"] and r[0]["shift"] > 0, r[0])
        check("some draws differ, some agree", {x["same"] for x in r} == {True, False})
        shadow.unlink()
        rr = bs.suggest_reread()
        r = rows()
        check("reread logged", len(r) == 1 and r[0]["kind"] == "reread" and rr is not None, r)
        check("reread without aim named", r[0]["without_aim"] == "Iron_Bridges", r)
        shadow.unlink()
        logged = []
        random.seed(7)
        with mock.patch.object(bs, "_log_aim_shadow", logged.append):
            bs.select_explore(2, exclude_keys=set())
        (d / "switches.json").write_text('{"book_bag_no_aim": true}', encoding="utf-8")
        flow_switch._cache.update(ts=0.0, path=None)
        check("on: aim left out", bs._interest_terms() == bs._words("tides and bridges", "who built the lamp"))
        random.seed(7)
        on_pick = [x["title"] for x in bs.select_explore(2, exclude_keys=set())]
        check("on: picks what the log said it would", on_pick == logged[0]["without_aim"], (on_pick, logged))
        check("on: reread follows", bs.suggest_reread()["path"] == "x/Iron_Bridges.txt")
        check("on: no shadow rows", not shadow.exists())
        with mock.patch.object(bs, "_interest_terms", lambda: set()):
            bs.select_explore(1, exclude_keys=set())
        check("mocked bag: no row, no error", not shadow.exists())

print("FAILED: %s" % fails if fails else "ALL PASS")
sys.exit(1 if fails else 0)
