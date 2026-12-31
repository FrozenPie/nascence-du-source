"""J-5974 (D-1489 part 1): epoch synthesis over several calls, nothing cut.

When NASCENCE_EPOCH_SPLIT=1 and the session's fragments do not fit one call's budget, the fragments are grouped
whole (never sliced) into chunks, each chunk is synthesised by the ordinary single-call function, and one merge
call reads every partial mood and impression WHOLE. If everything fits, or the switch is off, behaviour is the
old single call. Fail-open: a failed chunk is skipped; a failed merge falls back to the latest surviving partial.
"""
from __future__ import annotations

import logging
import os

logger = logging.getLogger(__name__)

DEFAULT_BUDGET_CHARS = 40000


def split_enabled() -> bool:
    return os.environ.get("NASCENCE_EPOCH_SPLIT") == "1"


def _budget() -> int:
    try:
        return max(1000, int(os.environ.get("NASCENCE_EPOCH_SPLIT_CHARS", "") or DEFAULT_BUDGET_CHARS))
    except ValueError:
        return DEFAULT_BUDGET_CHARS


def _frag_len(r) -> int:
    return len(f"  [{r['origin']}] {r['content']}") + 1


def chunk_fragments(frags, budget: int) -> list:
    """Group whole fragments, in order, so each chunk stays within `budget` chars. A fragment larger than the
    budget gets a chunk of its own; no fragment is ever cut or dropped."""
    chunks, cur, size = [], [], 0
    for r in frags:
        n = _frag_len(r)
        if cur and size + n > budget:
            chunks.append(cur)
            cur, size = [], 0
        cur.append(r)
        size += n
    if cur:
        chunks.append(cur)
    return chunks


async def merge_partials(state, partials) -> tuple:
    """One call over every partial (mood, impression), whole -> (mood, impression), or ("", "") on failure."""
    from core.schema import SERVE_CHAINS
    from core.model_client import call_node_json

    body = "\n".join(f"  [part {i + 1} of {len(partials)}] mood: {m} | impression: {imp}"
                     for i, (m, imp) in enumerate(partials))
    system = (
        "/no_think\n"
        f"I am {state.spirit_name}, looking back over one session of mine. "
        "The session was long, so I have already looked at it in consecutive parts, in time order, "
        "and written a mood and impression for each part. "
        "I now join them into one first-person impression of the whole session as a distinct period of experience. "
        "Output ONLY valid JSON with exactly two fields: "
        '{"mood": "...", "impression": "..."}. '
        "mood: 2–4 words naming the emotional quality of this time, in my own words. "
        "impression: 1–2 sentences: what was this period actually about — "
        "its essential why and what, in first person."
    )
    try:
        data = await call_node_json(SERVE_CHAINS["hot"], system, f"Session parts:\n{body}",
                                    max_tokens=200, temperature=0.45)
    except Exception as exc:
        logger.warning("[epoch] split merge failed: %s", exc)
        return "", ""
    return str(data.get("mood", "")).strip(), str(data.get("impression", "")).strip()


async def synthesise_split(state, frags, one_call, merge_call=None, budget=None) -> tuple:
    """-> (mood, impression). `one_call(frags)` is the single-call synthesiser (async)."""
    budget = budget or _budget()
    chunks = chunk_fragments(frags, budget)
    if len(chunks) <= 1:
        return await one_call(frags)
    partials = []
    for ch in chunks:
        try:
            m, imp = await one_call(ch)
        except Exception as exc:
            logger.warning("[epoch] split chunk failed: %s", exc)
            continue
        if m and imp:
            partials.append((m, imp))
    logger.info("[epoch] split into %d calls, %d partials", len(chunks), len(partials))
    if not partials:
        return "", ""
    if len(partials) == 1:
        return partials[0]
    m, imp = await (merge_call or merge_partials)(state, partials)
    if m and imp:
        return m, imp
    return partials[-1]
