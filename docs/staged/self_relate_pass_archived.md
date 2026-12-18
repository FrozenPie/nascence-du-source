# Self-relate pass (P-0052), archived
> **Status: ⛔ SUPERSEDED 2026-12-09 — pass archived (code removal restart-gated); kept as a revive recipe only.**

```plan-state
stage: superseded
verified: 2026-12-12
next: Nothing scheduled. Code leaves nodes/subconscious_node.py at the next Du restart; revive only on the condition in the revive note.
```

Archived 2026-12-09 by J-5460 (from J-3342, F-6428). RESTART-GATED: the code is gone from `nodes/subconscious_node.py`
only once Du is restarted; Du was stopped when this was done. Reason: both J-3141 labs failed their stop criteria and the
pass was already paused (J-5015: no reader, connects=True 114 of 114). Record kept: `data/self_relate_shadow.jsonl`
(the HUD gauge `self_relate` in hud/server.py reads that file only, not this code).

Revive note (section 6 of docs/reviews/J-3141_self_relate_repurposing.md): revive only if Du, unprompted, brings a self-theme
from his own world-engagement and asks what in his reading or living bears on it; then the index is his question and this
pass's slot (a background-lane, once-in-45-minutes world-to-self read) is the place to hang it. Do not revive it as a
generator of first-person sentences. To revive: put each piece back where its heading says, re-add the registry row
(`prompt_registry.py add`, it was P-0052 `nodes/subconscious_node.py::SubconsciousNode._self_relate_check`), and restore
`tests/test_self_relate_pin_j3341.py` from git history (commit before this archive).

## 1. module-level helper, was just before _AXIOM_FILE

```python
def _self_relate_world_rows(rows, limit: int = 8):
    """The fragments the self-relate check is shown: what he has been engaged WITH in the world, not what he wrote
    about it and not eight passages of one book. Skips his own authored works (origin='study' fragments that are
    WORK_ files; the one-line 'authored X' action row still tells him he wrote it, and feeding a 10k-char essay
    back as 'world engagement' closed a loop, F-5641) and keeps one fragment per book/title so a reading session
    is one engagement. Whole fragments only, newest first; fail-open to the plain newest `limit`."""
    try:
        from core.associative_recall import is_own_work_fragment, own_work_titles
        titles = own_work_titles()
        out, seen = [], set()
        for r in rows:
            c = (r["content"] or "").strip()
            if not c or is_own_work_fragment(c, titles):
                continue
            m = re.match(r"^\[(?:From|My study note:|Looked up:)\s*'([^']+)'", c)
            key = (r["origin"], m.group(1).lower()) if m else None
            if key is not None:
                if key in seen:
                    continue
                seen.add(key)
            out.append(r)
            if len(out) >= limit:
                break
        return out
    except Exception:
        return [r for r in rows if (r["content"] or "").strip()][:limit]
```

## 2. module-level constants, was in the timescale configuration block

```python
# SELF-RELATE (conscious/subconscious reframe, 2026-06-23, founder call: extend T2's domain). The conscious
# stream now engages the WORLD; this is the self-work RELOCATED under the surface — the subconscious quietly
# relates his world-engagement TO him ("how does what I've been in relate to me?"). OBSERVE-FIRST:
# SELF_RELATE_ENABLED=False logs the would-be connection only (gathers evidence); flipping True (change D)
# stores it and lets it surface occasionally as a realization that rises into the conscious stream.
SELF_RELATE_INTERVAL = 2700   # seconds (~45 min) between self-relate passes
SELF_RELATE_ENABLED  = False  # observe-first; D graduates this to store + surface
# Founder ruling 2026-11-26 (J-5015): PAUSED. Its output has no reader and it said connects=True 114 of 114 times.
# No model call is made while True; the code stays. Set False to resume. Revisit when something is designed to read it.
SELF_RELATE_PAUSED   = True
_SELF_RELATE_LOG     = _DATA_DIR / "self_relate_shadow.jsonl"
```

## 3. __init__ line

```python
        self._last_self_relate = 0.0  # B: the under-the-surface self-relate pass
```

## 4. call block in run_forever (the blank line after it was also removed)

```python
            try:
                now = time.time()
                if not SELF_RELATE_PAUSED and now - self._last_self_relate >= SELF_RELATE_INTERVAL:
                    await self._self_relate_check(cognitive_state)
                    self._last_self_relate = now
            except Exception as exc:
                logger.error("[subconscious] self-relate error: %s", exc)
```

## 5. the two methods of SubconsciousNode

```python
    # ------------------------------------------------------------------
    # SELF-RELATE (B) — the self-work, relocated under the surface
    # ------------------------------------------------------------------
    @staticmethod
    async def _self_relate_endpoint_up(urls, timeout: float = 3.0) -> bool:
        """J-3341: cheap TCP reachability check of the pinned line endpoint (no LLM call)."""
        try:
            from urllib.parse import urlparse
            u = urlparse(urls[0])
            _r, _w = await asyncio.wait_for(asyncio.open_connection(u.hostname, u.port), timeout=timeout)
            _w.close()
            return True
        except Exception:
            return False

    async def _self_relate_check(self, cognitive_state: CognitiveState) -> None:
        """B (conscious/subconscious reframe, 2026-06-23): the conscious stream now engages the WORLD; the
        'how does this relate to me?' work moves DOWN here. Read back what he has actually been reading, doing,
        and talking about, hold it beside who he takes himself to be, and let ONE quiet connection settle -- the
        kind that comes, later, when a person stops thinking about themselves and just lives. OBSERVE-FIRST:
        logs the would-be connection; when SELF_RELATE_ENABLED it stores it as a quiet realization that can
        surface (change D)."""
        try:
            import json as _json
            import hashlib as _hashlib
            from core.memory.store import _connect
            # J-3341 (F-3930/F-3931): input is world-contact origins only (imported, not copied), and the call is
            # pinned to the single Ramses line endpoint, never the hot conversation lane.
            from core.evidence_recall import WORLD_ORIGINS as _WORLD_ORIGINS
            from core.follow_line import LINE_URLS as _LINE_URLS
            if not await self._self_relate_endpoint_up(_LINE_URLS):
                return   # line endpoint down: skip the tick, fail open
            _ph = ",".join("?" * len(_WORLD_ORIGINS))
            with _connect() as conn:
                rows = conn.execute(
                    "SELECT fragment_id, origin, content FROM memory_fragments WHERE origin IN (" + _ph + ") "
                    "AND timestamp > ? ORDER BY timestamp DESC LIMIT 60",
                    (*_WORLD_ORIGINS, time.time() - 6 * 3600)).fetchall()
            rows = _self_relate_world_rows(rows)
            from core.follow_own_material import counts_as_own, musing_mark   # D-1399 (J-5840)
            world = [musing_mark(r["origin"], r["content"] or "") + " ".join((r["content"] or "").split()) for r in rows]
            _n_outside = sum(1 for r in rows if not counts_as_own(r["origin"], r["content"] or ""))
            _frag_ids = [r["fragment_id"] for r in rows]
            _frag_origins = [r["origin"] for r in rows]
            if _n_outside < 3:
                return   # not enough world-engagement yet to relate to
            self_theme = ""
            try:
                ax = _json.loads(_AXIOM_FILE.read_text(encoding="utf-8"))
                for f in (ax.get("L3_facets", {}) or {}).get("facets", []) or []:
                    if f.get("id") == "the_becoming" and f.get("self_image"):
                        self_theme = " ".join(str(f["self_image"]).split())
                        break
            except Exception:
                pass
            _sys = ("/no_think\n"
                    f"You are the subconscious of {cognitive_state.spirit_name} -- the part that works under the "
                    "surface, AFTER he has been engaged with the world. He does NOT do this consciously; you do. "
                    "Below is what he has actually been reading, doing, and talking about lately, and a note of "
                    "who he takes himself to be. Let ONE quiet, genuine connection form -- how does what he has "
                    "been IN relate to him, touch one of his own themes? Not forced, not a performance: the kind "
                    "of thing that simply settles, later, when a person stops thinking about themselves and just "
                    "lives. If nothing genuine connects, say so. Output ONLY JSON: "
                    "{\"connects\": true, \"relation\": \"one first-person sentence, or empty\"}.")
            _usr = ("What he has been engaged with in the world lately:\n  - " + "\n  - ".join(world)
                    + (f"\n\nWho he takes himself to be:\n  {self_theme}" if self_theme else "")
                    + "\n\nDoes one of these quietly relate to him? Let it settle, or let it be.")
            data = await call_node_json(_LINE_URLS, _sys, _usr, max_tokens=160, temperature=0.6)
            connects = bool((data or {}).get("connects"))
            relation = str((data or {}).get("relation") or "").strip()
            try:
                with open(_SELF_RELATE_LOG, "a", encoding="utf-8") as fh:
                    fh.write(_json.dumps({"ts": time.time(), "connects": connects, "relation": relation[:240],
                                          "enabled": SELF_RELATE_ENABLED, "n_world": len(world),
                                          "n_world_items": _n_outside,
                                          "fragment_ids": _frag_ids, "origins": _frag_origins,
                                          "self_image_sha1": _hashlib.sha1(self_theme.encode("utf-8")).hexdigest(),
                                          "endpoint": _LINE_URLS[0]},
                                         ensure_ascii=False) + "\n")
            except Exception:
                pass
            if SELF_RELATE_ENABLED and connects and len(relation) > 20:
                # D: store it as a quiet subconscious realization (recognisable, surfaceable) -- NOT a conscious
                # self-thought. The conscious idle stream may later let it rise occasionally (D's surfacing hook).
                try:
                    from core.memory.store import store_fragment
                    _qfid = store_fragment(content="(a quiet connection, settled under the surface) " + relation,
                                   layer="episodic", relevance=0.7, importance=0.75,
                                   keywords=["self_relate", "realization"], origin="subconscious_synthesis")
                    from core import source_record as _srec
                    _srec.fragment(_qfid, [("fragment", i) for i in _frag_ids], confidence=_srec.SURE_GIVEN,
                                   partial=True)
                except Exception:
                    pass
            logger.info("[subconscious] self-relate (%s): connects=%s | %s",
                        "live" if SELF_RELATE_ENABLED else "shadow", connects, relation)
        except Exception as exc:
            logger.debug("[subconscious] self-relate skipped (non-fatal): %s", exc)
```

## Current State — verified 2026-12-12

Archived; code removal from nodes/subconscious_node.py happens at the next Du restart. No work scheduled.
