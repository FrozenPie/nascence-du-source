from __future__ import annotations
import asyncio
import json
import logging
import pathlib
import time
import unicodedata
from core.node_base import NodeBase
from core.schema import CognitiveState, ConsolidationOutput
from core.memory.store import store_fragment
from core.model_client import _num_ctx_for
from nodes import consolidation_judge_revised

_log = logging.getLogger("nascence.node.consolidation")

CONSOLIDATE_MIN_CYCLES = 3   # distil wisdom only from a batch this thick; a thinner batch ACCUMULATES
                             # across runs instead of being distilled-and-cleared every 60s (2026-06-21)

# J-4962 (founder ruling 2026-11-24, registry rows P-0012 / P-0126): TRIGGER BY TOTAL SIZE, NOT COUNT. Text a model reads is never cut,
# dropped or selected to fit. Five :11441 calls went over the 12,288-char window because single human cycles with pasted essays are
# 5.7k to 6.5k each, so a "3 cycles" batch could be 18k. Now a batch is WHOLE cycles, oldest first, up to a per-call budget; what does
# not fit stays held for the next call (never dropped, never cut); one cycle bigger than the budget is sent alone and whole (warning).
# Fires when (a) 3+ cycles are held and all fit, or (b) the held total reaches the budget (take the whole oldest cycles that fit,
# at least one), or (c) the oldest held cycle alone is over the budget. False restores the old count trigger exactly.
CONSOLIDATE_BY_SIZE_ON = True
# Budget arithmetic, in characters, against the FIRST lane's window (:11441, where the call is sent first; the failover lane is hot
# and larger), at the same ~3 chars per token core/model_client.py uses (_cap_prompt):
#     window  = _num_ctx_for(":11441") 4096 tokens x 3.0                     = 12,288
#     - system prompt (measured 551; read live)                              =    551
#     - header: "Entity:" + Axiom persona block (measured 2,231; read live)   =  2,231
#     - "Recent experience (N cycle(s)):" line                               =     40
#     - answer room: max_tokens 512 x 3.0                                    =  1,536
#     = room for cycle text, separators included                             =  7,930
# The live values are used when a state is at hand; the measured constants are the fallback (and what this arithmetic shows).
CONSOLIDATE_CHARS_PER_TOKEN = 3.0
_MEASURED_SYSTEM_CHARS = 551
_MEASURED_HEADER_CHARS = 2231
_COUNT_LINE_CHARS = 40
_CYCLE_SEP = "\n---\n"
_MIN_BUDGET_CHARS = 2000     # floor so an unusually long persona block cannot make every cycle "oversize"

# J-2826 (F-3489, registry row P-0012): the dedup gate below used to be a ~33-character prefix LIKE that called itself an
# "exact-normalized probe". Offline replay over the 521 wisdoms that reached the gate since 08-21 (data/training/
# consolidation.jsonl vs the 1296 origin='consolidation' fragments): the old probe blocked 112, every one of them a
# DIFFERENT sentence that merely opens like a held one (0 equal after normalisation), while paraphrase echoes passed.
# Now: rule 1 = full normalised-text equality (prefix removed, case/whitespace/edge-punctuation folded), rule 2 = the
# nearest held consolidation fragment, by the store's own embedding, has cosine >= DEDUP_EMBED_COSINE. Replay at 0.85:
# 61 of 521 blocked (33 of the old 112 plus 28 paraphrase echoes that used to mint), 79 of the old false blocks pass.
DEDUP_EMBED_COSINE = 0.85    # None / 0 turns the embedding rule off (equality still applies); one-line kill switch
_WISDOM_PREFIX = "I have come to understand: "

# J-2829 (F-3490, registry row P-0012): the user prompt's `Axiom:` line carries the whole persona assembly (median 2540 chars
# vs 4360 of actual experience) into a compression task. ON since 2026-12-14 (J-2829): replayed on 100 stored batches
# (docs/lab/J-2829_data, command-r7b writer, granite judge) the prompt without the block was no worse on any measure: floor-lexicon
# leak 11% -> 4%, near-duplicate of a held wisdom 11% -> 7%, judged supported 86% -> 91%. No name line replaces it (D-0680,
# D-0681). The by-size budget reads the head live, so each call now carries about 2.5k chars more of cycle text.
# False restores the old prompt. Temperature stays 0.2 (0.4 was not clearly better).
CONSOLIDATION_DROP_PERSONA_BLOCK = True
_EMBED_DIM = 384             # store.py: paraphrase-multilingual-MiniLM-L12-v2, float32 blobs


def _norm_wisdom(text: str) -> str:
    """Normalised comparison form: the first-person prefix removed, NFKC, case-folded, whitespace collapsed, edge
    quotes/punctuation stripped. Two wisdoms with the same form are the same sentence."""
    t = (text or "").strip()
    if t.startswith(_WISDOM_PREFIX.rstrip()):      # rstrip: t was stripped, so a bare prefix has lost its trailing space
        t = t[len(_WISDOM_PREFIX.rstrip()):]
    t = " ".join(unicodedata.normalize("NFKC", t).casefold().split())
    return t.strip(" \t\"'`.,;:!?()[]{}")


def wisdom_dup_rule(wisdom: str) -> tuple[str, str] | None:
    """Return (rule, detail) when `wisdom` is already held among the origin='consolidation' fragments, else None.
    rule is 'equal' (full normalised text equality) or 'embedding' (nearest-neighbour cosine >= DEDUP_EMBED_COSINE).
    No LIKE, so no wildcard escaping. Every held consolidation row counts, cold ones included (the cold-flagged
    recitation fossils are exactly the repeats this gate exists to stop). Raises on a DB error; the caller fails open.
    An embedding failure skips only rule 2 (equality was already checked)."""
    from core.memory.store import _connect
    with _connect() as conn:
        rows = conn.execute("SELECT fragment_id, content, embedding FROM memory_fragments "
                            "WHERE origin='consolidation'").fetchall()
    want = _norm_wisdom(wisdom)
    if not want:
        return None
    for r in rows:
        if _norm_wisdom(r["content"] or "") == want:
            return ("equal", f"fragment {r['fragment_id']}")
    if not DEDUP_EMBED_COSINE:
        return None
    import numpy as np
    from core.memory.store import _embed
    keep = [r for r in rows if r["embedding"] and len(r["embedding"]) == _EMBED_DIM * 4]
    if not keep:
        return None
    vec = _embed(wisdom)        # the text as it will be stored (prefix included), like the held vectors
    if vec is None:
        return None
    mat = np.stack([np.frombuffer(r["embedding"], dtype=np.float32) for r in keep])
    sims = mat @ vec            # both sides are unit-normalised, so the dot product is the cosine
    k = int(np.argmax(sims))
    if float(sims[k]) >= DEDUP_EMBED_COSINE:
        return ("embedding", f"cos={float(sims[k]):.3f} fragment {keep[k]['fragment_id']}")
    return None


# J-3178 / D-0566 (founder, 2026-11-02, plan memory_knowledge; build record F-4528, registry row P-0126): SHADOW judge on every
# minted wisdom. After a wisdom is stored, a two-judge panel (JUDGE_1, JUDGE_2, granite tiebreak on a split; as built
# 2026-11-02 JUDGE_1 was mixtral and JUDGE_2 falcon3, different families. Since the 2026-11-25 repoint, D-1039, commit
# 91284ee8, both seats are the same falcon3:7b on :11440, so the two votes are one model, not a cross-family check, F-6896) is asked whether it is SUPPORTED by the source cycles or only a restatement / confabulation. The verdict is
# only LOGGED to data/consolidation_judge_shadow.jsonl. Nothing acts on it for the first week: no withholding, no change
# to minting, relevance or serving. Read it with scripts/consolidation_judge_read.py. Fail open and quiet; one-line kill
# switch below. The key "wisdom_supported" is new (not in judge_panel.GRANITE_CONSTANT_TIEBREAK_KEYS, no measured granite
# rate yet), so a split still consults the granite tiebreak; the panel's verdict may be None (no verdict) and is logged anyway.
CONSOLIDATION_JUDGE_SHADOW = True
JUDGE_KEY = "wisdom_supported"
JUDGE_MAX_CYCLES = 20            # same window _build_prompt shows the model (last 20 cycles)
JUDGE_CYCLE_CHARS = 600          # per-cycle cap (a cycle summary is Q + A[:350] + tensions/scene/perception/emotion/reflection)
JUDGE_TOTAL_CHARS = 7000         # whole source block cap, so the CPU judge hubs stay inside their window
_JUDGE_LOG = pathlib.Path(__file__).resolve().parent.parent / "data" / "consolidation_judge_shadow.jsonl"
_JUDGE_SYSTEM = (
    "You audit a memory-consolidation step. You are given SOURCE CYCLES (a mind's recent questions, answers and drafts) "
    "and one WISDOM sentence that was distilled from them. Decide whether the wisdom is SUPPORTED by the source cycles: "
    "the sources genuinely contain or directly imply the insight. The wisdom's CENTRAL CLAIM must be stated in the "
    "source cycles, or follow from them by one short explicit step you can name. Answer false if it only restates the "
    "axiom or a stock phrase without support in the cycles, if it asserts something the cycles do not contain "
    "(confabulation), or if it wraps a narrow concrete point in a generic universal framing (for example 'the key to "
    "understanding the world', 'the essence of being', 'both are essential') that no cycle states: a specific tension "
    "in the cycles does not support a sweeping claim about everything. In your reason, quote or name the cycle that "
    "states the central claim. "
    "Output ONLY a JSON object: {\"wisdom_supported\": true or false, \"why\": \"one short sentence\"}"
)
_judge_tasks: set = set()


# J-4962 (founder 2026-11-24): the judge no longer cuts. True = every source cycle whole, none dropped (the caps above apply only
# when this is False). The batch it judges is already within the :11441 budget (or one whole oversize cycle); the judge hubs'
# window is _num_ctx_for(":11439") x 3 = 24,576 chars, and a prompt over it is warned about and still sent whole.
JUDGE_SOURCES_WHOLE = True
JUDGE_LANE_BASE = ":11439"


# Factory flow C-131 (lane 2F, 2026-12-02; switch `first_person`, off by default). The same ask and the same schema as
# system_prompt below, in my own voice: I look back over these moments of mine.
_SYSTEM_FIRST_PERSON = (
    "I am looking back over these recent moments of mine, to keep what matters. "
    "I look for the patterns in them, keep what is genuinely significant to me, and let the noise go. "
    "Output ONLY a valid JSON object. No preamble.\n"
    "Schema: {\"wisdom_extracted\": \"one sentence or null\"}\n"
    "wisdom_extracted: a single insight of mine worth keeping long-term, said as I would say it. null if nothing notable."
)


def _flow_first_person() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on("first_person"))
    except Exception:
        return False


def _judge_source_block(cycles: list[str]) -> str:
    """The source text the judge sees. Whole (JUDGE_SOURCES_WHOLE): every cycle, uncut. Otherwise the old capped form: the
    last JUDGE_MAX_CYCLES cycles, each cut to JUDGE_CYCLE_CHARS, the whole block cut to JUDGE_TOTAL_CHARS."""
    if JUDGE_SOURCES_WHOLE:
        return _CYCLE_SEP.join(f"[{i}] {c or ''}" for i, c in enumerate(cycles, 1))
    parts = [f"[{i}] {(c or '')[:JUDGE_CYCLE_CHARS]}" for i, c in enumerate(cycles[-JUDGE_MAX_CYCLES:], 1)]
    return "\n---\n".join(parts)[:JUDGE_TOTAL_CHARS]


def _warn_judge_over_window(system: str, user: str) -> None:
    """Log (never cut) when the whole judge prompt exceeds the judge lane's window in characters."""
    try:
        window = int(_num_ctx_for(JUDGE_LANE_BASE) * CONSOLIDATE_CHARS_PER_TOKEN)
        if JUDGE_SOURCES_WHOLE and len(system) + len(user) > window:
            _log.warning("[consolidation] judge prompt %d chars exceeds the judge window %d; sent whole",
                         len(system) + len(user), window)
    except Exception:
        pass


def _oversize_chain(own: list[str]) -> list[str]:
    """D-1389: one cycle too big for my own lane's window cannot be split into whole items, so with `count_limits_off`
    on it goes whole to the hot lane (the larger window). Off, or any failure: my own chain."""
    try:
        from core import count_limits
        if count_limits.on():
            from core.schema import SERVE_CHAINS
            return SERVE_CHAINS["hot"]
    except Exception:
        pass
    return own


def batch_budget_chars(window_tokens: int, answer_tokens: int, system_chars: int, header_chars: int) -> int:
    """Characters of cycle text one call may carry: the window (tokens x CONSOLIDATE_CHARS_PER_TOKEN) minus the system prompt,
    the header (Entity + persona block), the count line and the answer room. Never below _MIN_BUDGET_CHARS."""
    room = (int(window_tokens * CONSOLIDATE_CHARS_PER_TOKEN) - system_chars - header_chars - _COUNT_LINE_CHARS
            - int(answer_tokens * CONSOLIDATE_CHARS_PER_TOKEN))
    return max(_MIN_BUDGET_CHARS, room)


def plan_size_batch(sizes: list[int], budget: int, min_cycles: int = CONSOLIDATE_MIN_CYCLES) -> tuple[int, str, int] | None:
    """Decide whether to fire, from the held cycles' sizes (oldest first). Returns (n_taken, reason, chars_taken) or None to keep
    accumulating. n_taken is the longest oldest-first prefix of WHOLE cycles that fits `budget` (separators counted), at least one.
    reason: 'oversize_single' (the oldest cycle alone is over budget, sent alone), 'size' (the held total reaches the budget),
    'count' (min_cycles or more are held and all fit)."""
    if not sizes:
        return None
    n, used = 0, 0
    for i, s in enumerate(sizes):
        add = s if i == 0 else s + len(_CYCLE_SEP)
        if i > 0 and used + add > budget:
            break
        n += 1
        used += add
        if i == 0 and s > budget:
            break
    total = sum(sizes) + len(_CYCLE_SEP) * (len(sizes) - 1)
    if sizes[0] > budget:
        return n, "oversize_single", used
    if total >= budget:
        return n, "size", used
    if len(sizes) >= min_cycles:
        return n, "count", used
    return None


async def judge_minted_wisdom(wisdom: str, cycles: list[str], wisdom_id: str | None, source_ids: list[str],
                              log_path: pathlib.Path | None = None) -> dict | None:
    """Shadow-judge one minted wisdom and append one row to the shadow log. Never raises; returns the row (or None)."""
    try:
        from core import judge_panel
        src = _judge_source_block(cycles)
        user = f"SOURCE CYCLES:\n{src}\n\nWISDOM: {wisdom}"
        _warn_judge_over_window(_JUDGE_SYSTEM, user)
        res = await judge_panel.rule_detail(_JUDGE_SYSTEM, user, JUDGE_KEY,
                                            context=f"consolidation:{(wisdom_id or '')[:24]}", node="consolidation")
        row = {"ts": round(time.time(), 1), "wisdom_id": wisdom_id, "wisdom": wisdom,
               "verdict": res.get("verdict"), "reason": res.get("why"), "how": res.get("how"),
               "v1": res.get("v1"), "v2": res.get("v2"), "why1": res.get("why1"), "why2": res.get("why2"),
               "n_cycles": len(cycles), "source_fragment_ids": list(source_ids),
               "source_chars": len(src),
               "caps": ({"whole": True} if JUDGE_SOURCES_WHOLE else
                        {"cycles": JUDGE_MAX_CYCLES, "per_cycle": JUDGE_CYCLE_CHARS, "total": JUDGE_TOTAL_CHARS})}
        path = log_path or _JUDGE_LOG
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row
    except Exception:
        return None


class ConsolidationNode(NodeBase):

    def __init__(self):
        super().__init__("consolidation")
        self._recent_cycles: list[str] = []
        self._recent_fragment_ids: list[str] = []   # lineage — episodic IDs that fed this consolidation
        self._batch_corrected = False   # axis gate: a correction/fail-call cycle is in this batch
        # J-4962: per-cycle (fragment_id | None, corrected) parallel to _recent_cycles, so a partial batch carries only its own
        # lineage and correction flag. _batch_n is set only while a by-size run is in flight (None = the whole held list, the
        # old behaviour); _batch_by_size is True when that batch fired on size, so the thin-batch rate gate does not apply.
        self._cycle_meta: list[tuple[str | None, bool]] = []
        self._batch_n: int | None = None
        self._batch_by_size = False

    def add_cycle_summary(self, summary: str, fragment_id: str | None = None,
                          corrected: bool = False) -> None:
        """Called by the orchestrator after each completed cycle. `corrected` marks a cycle in
        which the human delivered an explicit correction/fail-call (or the Critic finally
        rejected) — material that must not be laundered into semantic self-truth."""
        self._recent_cycles.append(summary)
        self._cycle_meta.append((fragment_id or None, bool(corrected)))
        if corrected:
            self._batch_corrected = True
        if fragment_id:
            self._recent_fragment_ids.append(fragment_id)
        if len(self._recent_cycles) > 50:
            # Retention list (never prompt text): the oldest held cycle falls off after 50 held. Only reachable when calls keep
            # failing; the by-size trigger consumes the held list long before this.
            if CONSOLIDATE_BY_SIZE_ON:
                _log.warning("[consolidation] more than 50 cycles held; the oldest is dropped from retention")
            self._recent_cycles = self._recent_cycles[-50:]
            self._recent_fragment_ids = self._recent_fragment_ids[-50:]
            self._cycle_meta = self._cycle_meta[-50:]

    # ---- J-4962: batch by total size (helpers; the run/_build_prompt/_write_output edits are one-line calls into these) ----

    def _prompt_head(self, state: CognitiveState, count: int) -> str:
        """Everything the user prompt carries before the cycle text (same text _build_prompt always produced)."""
        axiom_line = "" if CONSOLIDATION_DROP_PERSONA_BLOCK else f"Axiom: {state.axiom}\n"
        # J-4512 (D-0681): bare Entity line removed (the axiom block names the entity)
        return (f"{axiom_line}\n"
                f"Recent experience ({count} cycle(s)):\n")

    def _size_budget(self, state: CognitiveState) -> int:
        """Cycle-text budget for the FIRST lane's window (see the arithmetic at CONSOLIDATE_BY_SIZE_ON); the live system prompt
        and header lengths replace the measured constants when a state is at hand."""
        try:
            sys_chars = len(self.system_prompt_for(state))
            head_chars = len(self._prompt_head(state, 99)) - len("Recent experience (99 cycle(s)):\n")   # count line has its own constant
        except Exception:
            sys_chars, head_chars = _MEASURED_SYSTEM_CHARS, _MEASURED_HEADER_CHARS
        return batch_budget_chars(_num_ctx_for(self.base_urls[0]), self.max_tokens, sys_chars, head_chars)

    async def _run_by_size(self, state: CognitiveState) -> bool:
        budget = self._size_budget(state)
        plan = plan_size_batch([len(c or "") for c in self._recent_cycles], budget)
        if plan is None:
            self.logger.debug("[consolidation] accumulating — %d cycle(s), %d chars held of budget %d",
                              len(self._recent_cycles), sum(len(c or "") for c in self._recent_cycles), budget)
            return False
        n, reason, chars = plan
        own_chain = self.base_urls
        if reason == "oversize_single":
            self.base_urls = _oversize_chain(own_chain)
            self.logger.warning("[consolidation] one cycle of %d chars exceeds the batch budget %d; sent alone and whole to %s",
                                chars, budget, self.base_urls[0])
        self.logger.info("[consolidation] batch by size: taken=%d chars=%d held_back=%d budget=%d reason=%s",
                         n, chars, len(self._recent_cycles) - n, budget, reason)
        self._batch_n, self._batch_by_size = n, reason != "count"
        try:
            return await super().run(state)
        finally:
            self._batch_n, self._batch_by_size = None, False
            self.base_urls = own_chain

    def _taken(self) -> tuple[list[str], list[str], bool]:
        """(cycles, fragment ids, corrected) of the batch in flight; the whole held list unless a by-size batch is in flight."""
        n = self._batch_n
        if n is None or n >= len(self._recent_cycles):
            return list(self._recent_cycles), list(self._recent_fragment_ids), self._batch_corrected
        if len(self._cycle_meta) == len(self._recent_cycles):
            head = self._cycle_meta[:n]
            return self._recent_cycles[:n], [f for f, _ in head if f], any(c for _, c in head)
        return self._recent_cycles[:n], list(self._recent_fragment_ids), self._batch_corrected   # meta out of step (state set by hand)

    def _release_taken(self) -> None:
        """Remove the batch just consolidated; cycles not taken stay held, with their own lineage and correction flag."""
        n = self._batch_n
        if n is None or n >= len(self._recent_cycles):
            self._recent_cycles.clear()
            self._recent_fragment_ids.clear()
            self._cycle_meta.clear()
            self._batch_corrected = False
            return
        in_step = len(self._cycle_meta) == len(self._recent_cycles)
        del self._recent_cycles[:n]
        if in_step:
            del self._cycle_meta[:n]
            self._recent_fragment_ids[:] = [f for f, _ in self._cycle_meta if f]
            self._batch_corrected = any(c for _, c in self._cycle_meta)
        else:
            self._cycle_meta.clear()
            self._recent_fragment_ids.clear()
            self._batch_corrected = False

    async def run(self, state: CognitiveState) -> bool:
        # J-6592: collect which hub answered the mint call, only while the revised judge is on (else no `served` kwarg).
        self._served_sink = {} if consolidation_judge_revised.enabled() else None
        if CONSOLIDATE_BY_SIZE_ON:
            return await self._run_by_size(state)
        # ACCUMULATE-UNTIL-BATCH (2026-06-21): only distil when a real batch (CONSOLIDATE_MIN_CYCLES+) has
        # gathered. Before, the node ran every 60s and CLEARED the batch each time, so the 3-cycle wisdom
        # gate was never reached (conversational cycles arrive minutes apart) — wisdom never fired and the
        # semantic tier stalled at +0. Now a thin batch is LEFT to grow across runs, not distilled-and-discarded.
        if len(self._recent_cycles) < CONSOLIDATE_MIN_CYCLES:
            self.logger.debug("[consolidation] accumulating — %d/%d cycles, waiting for a fuller batch",
                              len(self._recent_cycles), CONSOLIDATE_MIN_CYCLES)
            return False
        return await super().run(state)

    @property
    def system_prompt(self) -> str:
        if _flow_first_person():   # factory flow C-131: the sentence is asked of me, not of a node
            return _SYSTEM_FIRST_PERSON
        return (
            "You are the memory consolidation node of a cognitive architecture. "
            "You run periodically to compress recent experiences into lasting memory. "
            "Look for patterns, extract what is genuinely significant, discard noise. "
            # J-3837 (D-0680): the J-2509 own-name sentence was removed; the bare Entity line in _build_prompt stays
            # until D-0681's 7-day wait (J-3348).
            "Output ONLY a valid JSON object. No preamble.\n"
            # J-2828 (F-3471, registry row P-0012): "memories_processed" and "patterns_noted" are no longer requested.
            # Nothing read either (only a log line did); 406 of 408 outputs said processed=3, a count the node already
            # knows (len(self._recent_cycles)), and the patterns were ~3 sentences of output per call that were never
            # stored. The stored fragment (wisdom_extracted) is unchanged; _write_output ignores old keys if a model still emits them.
            "Schema: {\"wisdom_extracted\": \"one sentence or null\"}\n"
            "wisdom_extracted: a single distilled insight worth keeping long-term. null if nothing notable."
        )

    def _build_prompt(self, state: CognitiveState) -> str:
        if not self._recent_cycles:
            return "No recent cycles to consolidate."
        if self._batch_n is not None:      # J-4962: the whole cycles this call was planned for, nothing selected away
            cycles, count = self._recent_cycles[:self._batch_n], min(self._batch_n, len(self._recent_cycles))
        else:       # count trigger (flag off): the last 20 held cycles feed the prompt; older ones are not shown
            cycles, count = self._recent_cycles[-20:], len(self._recent_cycles)
        return self._prompt_head(state, count) + "\n---\n".join(cycles)

    def _write_output(self, state: CognitiveState, data: dict) -> None:
        wisdom = data.get("wisdom_extracted")
        # Prefix with "I have come to understand:" so when this semantic fragment is
        # retrieved Carl recognises it as his own synthesised thought, not an external
        # fact or a statement from the conversation. The readable_label() will say
        # "My own reflection" but the content itself should also read as first-person.
        if wisdom and not wisdom.strip().lower().startswith("i "):
            wisdom = "I have come to understand: " + wisdom.strip()

        # Axis gate (error→BEING firewall, 2026-06-10): a batch containing a correction/fail-call
        # cycle must not mint a semantic "understanding". Observed live: founder said "that is a
        # fail overall" and within the minute this lane wrote "the integration of opposites is not
        # a failure but a step towards wholeness" to semantic memory — a task failure laundered
        # into permanent self-truth. Failures route through the contradiction/error machinery
        # (which handles them properly); this lane consolidates only clean experience. The
        # episodic record of the exchange is untouched — what happened is still remembered;
        # what is gated is the failure becoming doctrine.
        # Rate gate (2026-06-10): one exchange is not an understanding. A wisdom may only
        # distil from a batch of 3+ cycles — fewer, truer distillations; the semantic tier
        # stops filling with per-exchange self-synthesis.
        # J-4962: the batch in flight (the whole held list unless a by-size batch is planned). A batch that fired on SIZE (one huge
        # pasted-essay cycle alone, or a pair) is exempt from the thin-batch gate: size is what made it a batch (founder 2026-11-24).
        taken_cycles, taken_ids, taken_corrected = self._taken()
        if wisdom and len(taken_cycles) < 3 and not self._batch_by_size:
            self.logger.info("[consolidation] wisdom withheld — batch too thin (%d cycle(s))",
                             len(taken_cycles))
            wisdom = None

        if wisdom and taken_corrected:
            self.logger.info(
                "[consolidation] wisdom QUARANTINED — correction/fail-call in batch "
                "(error->BEING gate): %s", wisdom)
            wisdom = None

        # Dedup gate (2026-08-20, rewritten J-2826): during the June 3-10 recitation collapse this lane faithfully
        # distilled the axiom back out of every recitation cycle and minted it as a fresh
        # "understanding" ONCE EVERY FEW MINUTES — 167 exact copies of one sentence (624 rows in the
        # burst family), which then became the geometric hubs of the entire recall pool (audit
        # 2026-08-20; the fossils were cold-flagged the same day, manifest in docs/reviews/). The
        # node had no memory of what it had already understood. Now: an understanding already held in semantic
        # memory is a re-arrival, not a new distillation — logged, never re-minted. "Already held" means (rule
        # 'equal') the same sentence after normalisation, or (rule 'embedding') a held consolidation fragment whose
        # embedding is within DEDUP_EMBED_COSINE of it — a paraphrase echo. See wisdom_dup_rule() above. A different
        # sentence that only opens with the same words is NOT a duplicate (the old 33-character prefix probe blocked
        # those). Fail-open: a probe error mints, as before. The log line names the rule that fired.
        if wisdom:
            try:
                hit = wisdom_dup_rule(wisdom)
                if hit:
                    self.logger.info("[consolidation] wisdom already held — NOT re-minted "
                                     "(dedup gate, rule=%s, %s): %s", hit[0], hit[1], wisdom)
                    wisdom = None
            except Exception as exc:
                self.logger.debug("[consolidation] dedup probe failed (fail-open, minting): %s", exc)
        minted_id = None
        if wisdom:
            minted_id = store_fragment(
                content      = wisdom,
                layer        = "semantic",
                relevance    = 0.8,
                keywords     = ["wisdom", "consolidated"],
                origin       = "consolidation",
                derived_from = list(taken_ids),
            )
            # J-3178 / D-0566: shadow judge, fire-and-forget (the node never waits on it, the verdict is only logged).
            if CONSOLIDATION_JUDGE_SHADOW:
                try:
                    t = asyncio.get_running_loop().create_task(judge_minted_wisdom(
                        wisdom, list(taken_cycles), minted_id, list(taken_ids)))
                    _judge_tasks.add(t)
                    t.add_done_callback(_judge_tasks.discard)
                except Exception:
                    pass      # no running loop / any error: fail open and quiet
            # J-6592 / D-1667: the revised ask beside it, record-only, OFF unless its env flag is set.
            consolidation_judge_revised.schedule(wisdom, _judge_source_block(taken_cycles), taken_cycles, minted_id,
                                                 taken_ids, getattr(self, "_served_sink", None), _judge_tasks)

        state.last_consolidation = time.time()
        n_cycles = len(taken_cycles)   # J-2828: the code's own count, not a model-reported "memories_processed"
        self._release_taken()          # J-4962: clears the whole list as before, or only the cycles consolidated

        self.logger.info(
            "[consolidation] processed=%d wisdom=%s",
            n_cycles,
            bool(wisdom),
        )
