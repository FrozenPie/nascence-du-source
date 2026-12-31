"""J-6202 / D-1507: stale stands are set aside, and the reaffirm match is strict. No model, no live data."""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import commitment_ledger as cl   # noqa: E402
from core import stand_aside as sa         # noqa: E402

assert Path(cl.__file__).resolve().is_relative_to(ROOT), cl.__file__

VEC = {"I will keep the fire.": [1.0, 0.0], "I will go on keeping the fire.": [0.9, 0.3],
       "I must listen to the tide.": [0.6, 0.8]}
THOUGHT = "Tonight I will go on keeping the fire. I must listen to the tide."


def embed(text):
    return VEC.get(text)


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    assert cond, name


def rows(path):
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def main():
    held = [{"id": "a", "statement": "I will keep the fire."}]
    check("close restatement matches", sa.retake_match("I will go on keeping the fire.", held, embed)[0]["id"] == "a")
    check("cosine 0.6 no longer matches", sa.retake_match("I must listen to the tide.", held, embed) is None)
    two = [{"id": "b", "statement": "I will go on keeping the fire."}, held[0]]
    check("the closest stand wins, not the first", sa.retake_match("I will keep the fire.", two, embed)[0]["id"] == "a")
    check("no embedder: same words still match", sa.retake_match("I will keep the fire.", held, None)[1] == "jaccard")

    tmp = Path(tempfile.mkdtemp())
    for n in ("_ACTIVE", "_LEDGER", "_OBSERVED", "_SECOND_LOOK_LOG", "_SCAN_RAW_LOG", "_ATTEMPTS_LOG",
              "_ACHIEVED_SHADOW_LOG", "_HOLDRATE_LOG"):
        setattr(cl, n, tmp / getattr(cl, n).name)
    cl._flow_on = lambda name: name == "stand_span"
    cl._spawn_deed_link_shadow = lambda *a, **k: None
    cl._recent_enactments = lambda since: []
    cl._check_achievements = lambda active, *a, **k: active

    async def no_prefetch(active):
        return []
    cl._enactments_prefetch = no_prefetch
    import core.memory.store as store
    store._embed = embed
    side = tmp / "commitment_set_aside.jsonl"

    n = sa.STALE_STAND_SCANS
    stands = [{"id": "old", "statement": "An old stand.", "held_since": 1.0, "scans": n, "load_bearing": True},
              {"id": "kept", "statement": "I will keep the fire.", "held_since": 1.0, "scans": n + 5,
               "retaken_scans": n, "load_bearing": True}]
    cl._save_active(stands)
    reply = {"new_commitment": None, "dissolutions": []}

    async def call_json(*a, **k):
        return reply

    def scan():
        return asyncio.run(cl._scan_shadow_body(call_json, [], THOUGHT, "c1", {}))

    scan()
    check("stale stand leaves, re-taken one stays", [c["id"] for c in cl._load_active()] == ["kept"])
    check("whole stand kept in the side file", rows(side)[0]["statement"] == "An old stand.")
    ev = [r["event"] for r in rows(cl._LEDGER)]
    check("logged as set_aside, not dissolved", ev == ["set_aside"])

    reply = {"new_commitment": {"statement": "I will go on keeping the fire.", "load_bearing": True,
                                "span": "words that are not there"}, "dissolutions": []}
    scan()
    check("no verbatim span: not reaffirmed", "reaffirmed" not in cl._load_active()[0])
    check("and no duplicate formed", len(cl._load_active()) == 1)
    reply["new_commitment"]["span"] = "I will go on keeping the fire"
    scan()
    c = cl._load_active()[0]
    check("with a span: reaffirmed, clock restarted", c["reaffirmed"] == 1 and c["retaken_scans"] == c["scans"])
    check("goals reads set_aside as lapsed", goals_end()[0] == "lapsed")
    print("ALL OK")


def goals_end():
    from core import goals
    ctx = {"ledger": rows(cl._LEDGER)}
    return goals._how_ended({"kind": "stand", "ref": {"key": "old"}}, ctx)


if __name__ == "__main__":
    main()
