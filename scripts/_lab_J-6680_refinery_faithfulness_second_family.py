"""J-6680 / D-1675: re-judge the falcon3-passed standing insights with a second model family.

  build OUT_DIR [LIVE_ROOT]   offline, no model: join data/refinery_faithfulness.jsonl (falcon3 passes) to
                              refinery_shadow.jsonl and the member notes (memory database opened read-only).
  run OUT_DIR [HUB_URL]       ONE model call per row, live judge's prompt from core.refinery, every note whole.
                              Default hub: mixtral on Ramses :11438. Needs the model lane. Rerun skips done rows.

Nothing is written under data/. Defeater (D-1675): over 5 percent flagged and a hand read confirms real added
material -> falcon3 is lenient; agreement -> D-0627's over-95-percent arm.
"""
import asyncio, json, pathlib, sqlite3, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parent.parent
HUB = "http://LAN-HOST:11438"


def _rows(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def _versions(live):
    """Every stored text of every level-1+ fragment, from the live database and its backups, all read-only.
    The refinery logs keep only the first 300 characters of an insight, and an evolution overwrites the row."""
    seen = {}
    for p in sorted((live / "data").glob("**/nascence*.db")):
        flag = "?mode=ro" if p.name == "nascence.db" and p.parent.name == "memory" else "?mode=ro&immutable=1"
        try:
            c = sqlite3.connect(p.resolve().as_uri() + flag, uri=True)
            for fid, text in c.execute("SELECT fragment_id, content FROM memory_fragments WHERE abstraction_level>0"):
                seen.setdefault(fid, set()).add(text or "")
            c.close()
        except sqlite3.Error as exc:
            print(f"skipped {p.name}: {exc}")
    return seen


def _whole(versions, fid, head):
    """The one stored text of fid that starts with the logged head; None when there is none or more than one."""
    hits = [t for t in versions.get(fid, ()) if t.startswith(head)]
    return hits[0] if len(hits) == 1 else None


def build(out, live):
    faith = [r for r in _rows(live / "data" / "refinery_faithfulness.jsonl")
             if r.get("supported") is True and str(r.get("hub")) == "11440"]
    # ts is the refinery RUN start, shared by every cluster of that run: the insight text is part of the key.
    shadow = {(r["ts"], r["insight"][:300]): r for r in _rows(live / "data" / "refinery_shadow.jsonl")}
    conn = sqlite3.connect((live / "data" / "memory" / "nascence.db").as_uri() + "?mode=ro", uri=True)
    got, short = [], 0
    versions = _versions(live)
    logged = sorted(_rows(live / "data" / "refinery_faithfulness.jsonl"), key=lambda r: r["ts"])
    for f in faith:
        s = shadow.get((f["ts"], f["insight"])) or {}
        notes = []
        for fid in s.get("member_ids") or []:
            row = conn.execute("SELECT content FROM memory_fragments WHERE fragment_id=?", (fid,)).fetchone()
            if row:
                notes.append(row[0] or "")
        insight = _whole(versions, f["fragment_id"], f["insight"])
        prior = None
        if f.get("prior_included"):   # the log holds the prior's ID; the judge was shown its TEXT at that time
            before = [r for r in logged if r.get("fragment_id") == s.get("prior_insight") and r["ts"] < f["ts"]]
            if before:
                prior = _whole(versions, s["prior_insight"], before[-1]["insight"])
        complete = (bool(notes) and len(notes) == f.get("members_total") and insight is not None
                    and (prior is not None or not f.get("prior_included")))
        short += not complete
        got.append({"ts": f["ts"], "fragment_id": f["fragment_id"], "insight": insight or s.get("insight") or "",
                    "prior": prior, "prior_id": s.get("prior_insight"), "notes": notes,
                    "members_total": f.get("members_total"), "complete": complete})
    out.mkdir(parents=True, exist_ok=True)
    (out / "J-6680_dataset.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in got), encoding="utf-8")
    print(f"{len(got)} falcon3-passed insights; {short} with missing notes, insight text or prior text; "
          f"largest note block {max(sum(map(len, r['notes'])) for r in got)} chars")


def run(out, hub):
    sys.path.insert(0, str(ROOT))
    import core                                      # core BEFORE lab_env
    assert pathlib.Path(core.__file__).resolve().parent.parent == ROOT, core.__file__
    from core import judge_panel as jp
    from core.refinery import _FAITH_SYSTEM
    sys.path.insert(0, "C:/Users/USER/.claude/skills/job-queue")
    from lab_env import isolate
    isolate()
    res = out / "J-6680_results.jsonl"
    done = {(r["ts"], r["fragment_id"]) for r in _rows(res) if not r.get("err")} if res.exists() else set()

    async def main():
        import aiohttp
        async with aiohttp.ClientSession() as session:
            for r in _rows(out / "J-6680_dataset.jsonl"):
                if (r["ts"], r["fragment_id"]) in done or not r["complete"]:
                    continue
                user = ""
                if r["prior"]:
                    user += f"EARLIER STANDING INSIGHT (the text may build on it):\n  {' '.join(r['prior'].split())}\n\n"
                user += "NOTES:\n" + "\n".join(f"  {i}. {' '.join(t.split())}" for i, t in enumerate(r["notes"], 1))
                user += f"\n\nTEXT:\n  {' '.join(r['insight'].split())}\n\nIs the TEXT faithful to the NOTES?"
                v, why, err, el = await jp._ask(session, hub, _FAITH_SYSTEM, user, "supported",
                                                timeout=600, num_predict=300)
                with open(res, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"ts": r["ts"], "fragment_id": r["fragment_id"], "hub": hub, "supported": v,
                                        "why": why, "err": err, "elapsed_s": el,
                                        "prompt_chars": len(_FAITH_SYSTEM) + len(user)}, ensure_ascii=False) + "\n")

    asyncio.run(main())
    rows = list({(r["ts"], r["fragment_id"]): r for r in _rows(res)}.values())
    judged = [r for r in rows if r["supported"] is not None]
    flagged = [r for r in judged if r["supported"] is False]
    print(f"judged {len(judged)}, flagged {len(flagged)}, no verdict {len(rows) - len(judged)}; "
          f"pass rate {(len(judged) - len(flagged)) / max(1, len(judged)):.3f}. Hand-read every flag.")


if __name__ == "__main__":
    cmd, out = sys.argv[1], pathlib.Path(sys.argv[2]).resolve()
    if cmd == "build":
        build(out, pathlib.Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else ROOT)
    else:
        run(out, sys.argv[3] if len(sys.argv) > 3 else HUB)
