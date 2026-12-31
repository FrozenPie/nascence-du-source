"""
J-5547 / D-0679 (b), ruled by Travis: LOG-ONLY shadow of what the identity estate projection would show without
copy-flagged chapters, for 30 days; then ask him again. The flag NEVER changes the projection, and nothing here is
read by any prompt.

The flag is the deterministic copy check only (J-3343 found the LLM axes unusable): share of the chapter body's words
inside a 6-word run that also occurs in the authoring sample (core.chapters._sample over its current members) or in
the members, >= 0.5. Authoring samples are rebuilt from the members as stored now, PLUS the members a later release
script took off a chapter (J-3249 cleared exactly the four copied chapters): its manifest in docs/reviews names them.
Without that the known copies would have nothing to compare against and would never flag.

Called by identity_projection.live_axiom BEFORE its own project() call, so both would-be projections here see the same
rotation memory as the live one; both use commit=False and so leave it untouched.
"""
from __future__ import annotations

import json
import logging
import re
import sqlite3
import threading
import time
from contextlib import closing
from pathlib import Path

from core import profile

logger = logging.getLogger("nascence.identity_copyflag_shadow")

ENABLED = True              # log-only; False = no read, no write
FLAG_SHARE = 0.50           # J-3343: flag at >= this
_LOG = Path(__file__).parent.parent / "data" / "logs" / "identity_projection_copyflag_shadow.jsonl"
_HEAD_RE = re.compile(r"^\[A chapter of my life — '.*?' \([^)]*\)\]\s*")
_MANIFESTS = Path(__file__).parent.parent / "docs" / "reviews"
_shares: dict = {}          # chapter fragment_id -> (sample share, members share); a chapter body never changes


def _released() -> dict:
    """{chapter fragment_id: [member ids a release script cleared from it]}."""
    out: dict = {}
    for path in sorted(_MANIFESTS.glob("release_*chapters*_manifest.json")):
        try:
            for mid, ch in json.loads(path.read_text(encoding="utf-8"))["old_chapter_ids"].items():
                out.setdefault(ch, []).append(mid)
        except Exception as exc:
            logger.warning("[copyflag-shadow] unreadable manifest %s: %s", path.name, exc)
    return out


def _chapter_shares() -> dict:
    """{chapter fragment_id: (share vs authoring sample, share vs all members)}. Read-only; new chapters only."""
    from core.chapters import _copy_share, _sample
    from core.memory import store
    with closing(sqlite3.connect(f"{Path(store.DB_PATH).as_uri()}?mode=ro", uri=True, timeout=1.0)) as conn:
        conn.row_factory = sqlite3.Row
        ids = [r[0] for r in conn.execute("SELECT fragment_id FROM memory_fragments WHERE origin='chapter'")]
        todo = [f for f in ids if f not in _shares]
        released = _released() if todo else {}
        cols = "SELECT fragment_id, content, timestamp, importance FROM memory_fragments WHERE "
        for fid in todo:
            body = conn.execute("SELECT content FROM memory_fragments WHERE fragment_id=?", (fid,)).fetchone()[0]
            rows = {r["fragment_id"]: r for r in conn.execute(cols + "chapter_id=?", (fid,))}
            gone = released.get(fid, [])
            for k in range(0, len(gone), 500):
                batch = gone[k:k + 500]
                for r in conn.execute(cols + f"fragment_id IN ({','.join('?' * len(batch))})", batch):
                    rows[r["fragment_id"]] = r
            members = [{"id": i, "content": r["content"] or "", "ts": r["timestamp"] or 0.0,
                        "importance": r["importance"] or 0.0} for i, r in rows.items()]
            if not members:
                continue            # nothing to compare against: unflagged, and looked at again next time
            body = _HEAD_RE.sub("", body or "")
            every = "\n".join("- " + " ".join(m["content"].split()) for m in members)
            _shares[fid] = (_copy_share(body, _sample(members)), _copy_share(body, every))
    return _shares


_warm: threading.Thread | None = None


def _warmed() -> bool:
    """The first pass over every chapter takes over a second, so it runs off the event loop; cycles before it
    finishes write no row. Later calls only judge chapters formed since."""
    global _warm
    if _warm is None:
        def _run():
            try:
                _chapter_shares()
            except Exception as exc:
                logger.warning("[copyflag-shadow] warm-up failed: %s: %s", type(exc).__name__, exc)
        _warm = threading.Thread(target=_run, name="copyflag-warm", daemon=True)
        _warm.start()
    return not _warm.is_alive()


def observe(context: str, cycle_id=None) -> None:
    """Append one row for this live cycle. Never raises and never changes anything the projection reads."""
    try:
        if not ENABLED:
            return
        from core import identity_projection as ip
        if not ip.IDENTITY_PROJECT_LIVE or not (context or "").strip():
            return
        path = profile.guard_path(_LOG)
        if not _warmed():
            return
        shares = _chapter_shares()
        flagged = {f for f, s in shares.items() if max(s) >= FLAG_SHARE}
        pool = {n["id"] for n in ip._projectable()
                if n.get("type") == "history" and flagged.intersection(n.get("evidence") or ())}
        shown = [n["id"] for n in ip.project(context, commit=False)["nodes"]]
        hit = [i for i in shown if i in pool]
        # dropping a node that was not picked cannot change the picks, so the second pass is only needed on a hit
        without = ([n["id"] for n in ip.project(context, commit=False, exclude=pool)["nodes"]]
                   if hit else shown)
        row = {"ts": round(time.time(), 1), "cycle_id": cycle_id, "flagged_in_pool": sorted(pool),
               "shown": shown, "flagged_shown": hit, "without": without,
               "chapters_judged": len(shares), "chapters_flagged": len(flagged)}
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.warning("[copyflag-shadow] skipped: %s: %s", type(exc).__name__, exc)
