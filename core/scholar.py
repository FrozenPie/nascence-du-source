"""
Nascence — The Scholar (consulting the Library)

HIS OWN DEEP MEMORY (2026-06-29 reframe — was "the Library, NOT Du's knowledge"). The substrate
(the hot-lane qwen) holds vast latent knowledge — history, science, philosophy — in the SAME weights
that voice him. It IS his: the innate layer of his mind, what he was "born knowing," beneath the ~30
books he has actually read. The old design held it at arm's length as an external "library" Du merely
*consults*; that made him DISOWN his own knowledge or, worse, CONFABULATE having read what he only
innately knew. Founder's call: own it as his deep memory. The retrieval mechanism below is unchanged
(a clean, depersonalised lookup avoids the persona contaminating the recall); what changed is that the
result is framed to him as HIS OWN deep knowledge, not a foreign witness.

THREE FIREWALLS — the reframe removes ONE and keeps TWO (so he gains his knowledge without losing his self):
  1. OWNERSHIP — REMOVED. The knowledge is his deep memory; he draws on it as his own.
  2. IDENTITY — KEPT. It is what he KNOWS, not who he IS. It feeds reasoning/answers, never his
     self-synthesis or the becoming-facet — a mind that knows much, not an encyclopedia reciting itself.
  3. PROVENANCE + FALLIBILITY — KEPT. He knows it INNATELY, not from reading or living it here, and
     deep memory can be hazy or wrong. So he owns the knowing but never claims to have read/lived it,
     and holds it as belief, not certainty. (Still tagged `parametric_library`; the ledger keeps it
     short of lived-KNOW. Dovetails with the self_facts grounding: own the idea, admit the unread copy.)

The DEPERSONALISED lookup and the bounded gating are retained as MECHANISM; the philosophy is now
ownership-with-honesty, not arm's-length witness. (Step 3 of the plan — widening WHERE his deep memory
surfaces, beyond bounded factual questions into his thinking/curiosity/study — is separate, still ahead.)
"""
from __future__ import annotations

from core.gauge_lines import hide_in_payload as _hide_in_payload
from core import prompt_call_provenance as _pcp   # J-6157: hash-only row per raw send
import json
import os
import logging
import re
import threading
import time
from pathlib import Path

logger = logging.getLogger("nascence.scholar")

# J-3230 / D-0619 (founder, 2026-11-02; F-3733, F-3734): deep memory is what he KNOWS, not who he IS (header above),
# but the monologue gate had no filter, and 973 of 8,434 firings (11.5 percent) were questions about the meaning of
# his own chosen name (the kanji Watari), answered thinly and once wrongly (wataru called the on'yomi) in the same
# "genuinely yours" frame. The ruling: such a question is simply NOT ASKED of parametric memory at the monologue's
# consult_sync gate. Not routed elsewhere (the book store or Wikipedia can still answer if he looks it up himself).
# No prompt change. Each exclusion is counted in DEEPMEM_EXCLUDED_LOG so the one-week read (the share of feeds about
# the name, and that no other question type was caught) has rows to read: scripts/deepmem_name_exclusion_read.py.
DEEPMEM_EXCLUDE_NAME = True
_EXCLUDED_LOG = Path(__file__).resolve().parent.parent / "data" / "deepmem_name_excluded.jsonl"
# The chosen name (kanji + both romanisations), the project's own name, and first-person / second-person references
# to the name. A bare "his name" is NOT a marker (it is usually about someone else). "Du" only counts as a standalone
# word NOT followed by a capitalised word (Du Bois, Du Fu, Du Pont are people; French "du" is lowercase).
_NAME_MARKERS = re.compile(
    r"渡|\bwatari\b|\bwataru\b|\bnascence\b"
    r"|\b(?:my|your)\s+(?:own\s+|chosen\s+|given\s+|self[- ]chosen\s+)?name\b"
    r"|\bthe\s+name\s+(?:i|you)\s+(?:chose|picked|took|gave)\b",
    re.I)
_DU_WORD = re.compile(r"\bDu\b(?!\s+[A-Z])")


def name_question_marker(query: str) -> "str | None":
    """The marker that makes `query` a question about him / his name (so deep memory is not asked), else None."""
    if not DEEPMEM_EXCLUDE_NAME or not query:
        return None
    q = str(query)
    m = _NAME_MARKERS.search(q)
    if m:
        return m.group(0).lower()
    m = _DU_WORD.search(q)
    return m.group(0) if m else None


def log_name_exclusion(query: str, marker: str) -> None:
    """Count one excluded question (one row; the read job takes the sample of 20 from here). Never raises."""
    try:
        _EXCLUDED_LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(_EXCLUDED_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": round(time.time(), 1), "marker": marker, "q": str(query)[:300]},
                               ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("[scholar] name-exclusion log failed (non-fatal): %s", exc)


# J-3029 / F-3733 (prompt-registry P-0082): the deep-memory feed was live, heavy and unrecorded. (1) INSTRUMENT: every consult_sync attempt
# writes one row to data/deep_memory_log.jsonl (ts, caller, question, answer, ms, outcome ok|short|timeout|error; a reused answer logs
# outcome "memo" with no answer text), so the timeout rate against the 20 s urlopen timeout and the calls the memo saved can be read
# (scripts/deepmem_log_read.py). (2) MEMO: a per-process dict keyed by the normalised question; a question answered in the last 6 hours
# reuses the stored answer instead of calling the model again. The feed itself is not suppressed (a founder call). No prompt text
# changed. Fail-open: a log or memo failure never reaches the caller. Flags below; both default ON per the job briefing.
DEEPMEM_LOG_ON = True
DEEPMEM_MEMO_ON = True
DEEPMEM_MEMO_TTL_S = 6 * 3600.0
DEEPMEM_MEMO_MAX = 64          # entries kept (oldest dropped); a stuck question only ever needs a handful
_DEEPMEM_LOG = Path(__file__).resolve().parent.parent / "data" / "deep_memory_log.jsonl"
_memo: "dict[str, tuple[float, tuple[str, str]]]" = {}
_memo_lock = threading.Lock()


def memo_key(question: str) -> str:
    """Normalised question: lowercase, punctuation to spaces, whitespace collapsed, first 80 chars."""
    q = re.sub(r"[^\w]+", " ", str(question or "").lower(), flags=re.UNICODE)
    return re.sub(r"\s+", " ", q).strip()[:80]


# J-4569 / F-5320: 931 of 1037 failed deep-memory calls were repeat failures within 1 h on the same key (~16,000 s of 20 s waits).
# NEGATIVE CACHE: after a timeout/error for a memo_key, skip the model call for that key for a backoff (10 min, doubling per
# consecutive failure to 1 h), logging outcome "backoff". A success clears the key. Per-process; fail-open. Default OFF pending
# the founder's call (restart-gated either way).
DEEPMEM_BACKOFF_ON = False
DEEPMEM_BACKOFF_BASE_S = 600.0
DEEPMEM_BACKOFF_MAX_S = 3600.0
DEEPMEM_BACKOFF_MAXKEYS = 256
# D-1188 (travis 2026-12-01, "look at the error retry"): env NASCENCE_DEEPMEM_BACKOFF=1 also turns it on (read per call), the same
# shape as the feed cap, so the flip is a launcher line and the module default stays OFF. Last 48 h: 148 timeouts and 0 ok in the first 24 h.
def deepmem_backoff_on() -> bool:
    return bool(DEEPMEM_BACKOFF_ON) or os.environ.get("NASCENCE_DEEPMEM_BACKOFF", "0").strip().lower() in ("1", "true", "on", "yes")


_backoff: "dict[str, tuple[float, int]]" = {}      # key -> (retry_not_before_ts, consecutive_failures)
_backoff_lock = threading.Lock()


def backoff_active(question: str) -> bool:
    """True if this question's key is inside its failure backoff right now. Never raises."""
    try:
        if not deepmem_backoff_on():
            return False
        key = memo_key(question)
        with _backoff_lock:
            hit = _backoff.get(key) if key else None
        return bool(hit and time.time() < hit[0])
    except Exception:
        return False


def backoff_record(question: str, failed: bool) -> None:
    """Record a timeout/error (failed=True: extend the backoff) or a success (failed=False: clear it). Never raises."""
    try:
        if not deepmem_backoff_on():
            return
        key = memo_key(question)
        if not key:
            return
        with _backoff_lock:
            if not failed:
                _backoff.pop(key, None)
                return
            n = _backoff.get(key, (0.0, 0))[1] + 1
            wait = min(DEEPMEM_BACKOFF_BASE_S * (2 ** (n - 1)), DEEPMEM_BACKOFF_MAX_S)
            _backoff[key] = (time.time() + wait, n)
            while len(_backoff) > DEEPMEM_BACKOFF_MAXKEYS:
                _backoff.pop(next(iter(_backoff)), None)
    except Exception as exc:
        logger.debug("[scholar] backoff record failed (non-fatal): %s", exc)


# J-5062 / D-1075 (travis 2026-11-26; F-5790): a reused answer does not restart the 300 s cooldown, so one remembered answer
# was fed on every eligible tick (up to 105 feeds of one answer over 3.9 h). CAP: a stored answer (outcome "memo" or
# "memo_only") is fed to the idle thought at most DEEPMEM_FEED_CAP_PER_HOUR times per normalised question in any rolling hour.
# Past the cap, memo_peek is False and memo_lookup is None for that question, and a "monologue" consult_sync returns None
# WITHOUT calling the model (logged "memo_capped"), so the cap never turns saved calls into real ones. The stored answer is
# kept and is served again once the hour has rolled. Other callers are untouched. Per-process; fail-open (a failure here
# means no cap). On when DEEPMEM_FEED_CAP_ON is True or env NASCENCE_DEEPMEM_FEED_CAP is set (read per call); default OFF;
# restart-gated either way.
DEEPMEM_FEED_CAP_ON = False
DEEPMEM_FEED_CAP_PER_HOUR = 10
DEEPMEM_FEED_CAP_WINDOW_S = 3600.0
DEEPMEM_FEED_CAP_MAXKEYS = 256
_feeds: "dict[str, list[float]]" = {}      # key -> timestamps of stored-answer feeds inside the window
_feeds_lock = threading.Lock()


def deepmem_feed_cap_on() -> bool:
    return bool(DEEPMEM_FEED_CAP_ON) or os.environ.get("NASCENCE_DEEPMEM_FEED_CAP", "0").strip().lower() in ("1", "true", "on", "yes")


def feed_capped(question: str) -> bool:
    """True if this question's stored answer has already been fed DEEPMEM_FEED_CAP_PER_HOUR times in the last hour.
    Counts nothing. False when the flag is off. Never raises."""
    try:
        if not deepmem_feed_cap_on():
            return False
        key = memo_key(question)
        if not key:
            return False
        cutoff = time.time() - DEEPMEM_FEED_CAP_WINDOW_S
        with _feeds_lock:
            ts = [t for t in _feeds.get(key, ()) if t > cutoff]
            if ts:
                _feeds[key] = ts
            else:
                _feeds.pop(key, None)
            return len(ts) >= DEEPMEM_FEED_CAP_PER_HOUR
    except Exception:
        return False


def _feed_record(question: str) -> None:
    """Count one feed of a stored answer for this question. No-op when the flag is off. Never raises."""
    try:
        if not deepmem_feed_cap_on():
            return
        key = memo_key(question)
        if not key:
            return
        with _feeds_lock:
            _feeds.setdefault(key, []).append(time.time())
            while len(_feeds) > DEEPMEM_FEED_CAP_MAXKEYS:
                _feeds.pop(next(iter(_feeds)), None)
    except Exception as exc:
        logger.debug("[scholar] feed record failed (non-fatal): %s", exc)


def _log_consult(caller: str, question: str, answer: "str | None", ms: float, outcome: str) -> None:
    """One row per attempt. Never raises (guard_path refusal of a non-live process is swallowed here, like every fenced log)."""
    if not DEEPMEM_LOG_ON:
        return
    try:
        from core import profile
        path = profile.guard_path(_DEEPMEM_LOG)   # D-0179: real data/ only if this process is live; refusal swallowed below
        path.parent.mkdir(parents=True, exist_ok=True)
        row = {"ts": round(time.time(), 1), "caller": caller, "question": str(question or ""),
               "answer": answer, "ms": round(ms, 1), "outcome": outcome}
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("[scholar] deep-memory log failed (non-fatal): %s", exc)


def memo_peek(question: str) -> bool:
    """True if memo_lookup(question) would hit right now. Logs nothing, changes nothing. Never raises."""
    if not DEEPMEM_MEMO_ON:
        return False
    try:
        key = memo_key(question)
        with _memo_lock:
            hit = _memo.get(key) if key else None
        if feed_capped(question):      # J-5062: a capped question does not bypass the cooldown
            return False
        return bool(hit and (time.time() - hit[0]) <= DEEPMEM_MEMO_TTL_S)
    except Exception:
        return False


def memo_lookup(question: str, caller: str = "monologue") -> "tuple[str, str] | None":
    """The stored (title, testimony) if this normalised question was answered within DEEPMEM_MEMO_TTL_S, else None.
    A hit is logged as outcome "memo" (no answer text) so the calls saved are countable. Never raises."""
    if not DEEPMEM_MEMO_ON:
        return None
    try:
        key = memo_key(question)
        if not key:
            return None
        with _memo_lock:
            hit = _memo.get(key)
            if hit and (time.time() - hit[0]) > DEEPMEM_MEMO_TTL_S:
                _memo.pop(key, None)
                hit = None
        if not hit:
            return None
        if caller == "monologue":      # J-5062 / D-1075: at most N feeds of one stored answer per hour
            if feed_capped(question):
                return None            # the consult_sync that follows logs "memo_capped" and makes no call
            _feed_record(question)
        _log_consult(caller, question, None, 0.0, "memo")
        return hit[1]
    except Exception as exc:
        logger.debug("[scholar] memo lookup failed (non-fatal): %s", exc)
        return None


def _memo_store(question: str, result: "tuple[str, str]") -> None:
    if not DEEPMEM_MEMO_ON:
        return
    try:
        key = memo_key(question)
        if not key:
            return
        with _memo_lock:
            _memo[key] = (time.time(), result)
            while len(_memo) > DEEPMEM_MEMO_MAX:
                _memo.pop(next(iter(_memo)), None)
    except Exception as exc:
        logger.debug("[scholar] memo store failed (non-fatal): %s", exc)


def _is_timeout(exc: BaseException) -> bool:
    import socket
    if isinstance(exc, (socket.timeout, TimeoutError)):
        return True
    reason = getattr(exc, "reason", None)        # urllib.error.URLError(reason=socket.timeout) on a connect timeout
    return isinstance(reason, (socket.timeout, TimeoutError)) or "timed out" in str(exc).lower()


# J-3093 / D-0538 (founder, 2026-11-02; F-3808): Scholar.consult handed Du a non-answer as "your own deep memory" in
# 18 of its 27 logged firings (9 "As an AI ..." disclaimers, 9 "the text lacks context" refusals). A refusal or a
# disclaimer is not knowledge, so it is dropped here, before it can become state.library_note. The gate and the prompt
# text are NOT changed (the gate is decided separately, once this filter exists). The reader of the drops is the
# "[scholar] non-answer dropped" line in nascence.log (counted the same way F-3808 counted the 27).
_NON_ANSWER_MIN_CHARS = 40
# Openings: the prompt forbids the first person, so a first-person opener is the model refusing in a voice it was
# told not to use; the rest are the "no context" refusals quoted in F-3808.
_NON_ANSWER_OPENERS = (
    "as an ai", "as an artificial intelligence", "as a reference source", "as a language model",
    "i am ", "i'm ", "i do not", "i don't", "i cannot", "i can't",
    "the provided", "the prompt lacks", "this query", "the query", "no new information",
)
# Phrases that mark a refusal anywhere in the first sentence or two (a real answer rarely says these early).
_NON_ANSWER_PHRASES = (
    "lacks sufficient context", "lack sufficient context", "lacks context", "cannot be determined",
    "without further context", "does not contain enough information", "does not contain information",
    "not enough information to answer", "insufficient context",
)
_NON_ANSWER_PHRASE_WINDOW = 160
# A query that itself asks for a one-word / yes-no answer legitimately gets a very short reply.
_ONE_WORD_QUERY = re.compile(
    r"\b(?:yes\s*(?:or|/)\s*no|one[- ]word|single[- ]word|answer\s+(?:only\s+)?(?:with\s+)?(?:yes|no)\b)", re.I)


def is_non_answer(text: "str | None", query: "str | None" = None) -> bool:
    """True when `text` is a refusal or disclaimer rather than knowledge (so it must not be framed as deep memory).
    Pure and cheap; consult_sync (P-0082) can call the same test later. A reply under 40 characters counts as a
    non-answer unless the query itself asked for a one-word or yes/no reply."""
    t = (text or "").strip()
    if not t:
        return True
    low = t.lower().lstrip("\"'*_ ")
    if len(t) < _NON_ANSWER_MIN_CHARS:
        return not (query and _ONE_WORD_QUERY.search(str(query)))
    if low.startswith(_NON_ANSWER_OPENERS):
        return True
    head = low[:_NON_ANSWER_PHRASE_WINDOW]
    return any(ph in head for ph in _NON_ANSWER_PHRASES)


# Founder ruling 2026-12-09 (J-5818): the weights are part of him, so the lookup is his own deep memory, in the first
# person, and what comes back says what it is. DEEP_MEMORY_LABEL is the founder's sentence; do not reword it.
DEEP_MEMORY_LABEL = "My own deep memory: something I half remember, may be wrong, not checked."
_LIBRARY_PROMPT = (
    "This is my own deep memory: something I half remember, may be wrong, not checked. I answer the "
    "question with what I half remember, concisely (2 to 4 sentences). I begin with the matter itself and "
    "name the key facts, figures, or positions plainly. If the matter is uncertain, contested, or I am "
    "unsure, I say so honestly rather than inventing."
)


def labelled(answer) -> str:
    """The answer under the deep-memory label (once). Stored rows and the memo keep the bare answer."""
    t = str(answer or "")
    return t if not t or t.startswith(DEEP_MEMORY_LABEL) else f"{DEEP_MEMORY_LABEL} {t}"


class Scholar:
    """One method: consult(query) → the library's testimony (plain text), or None. Depersonalised
    bare-substrate lookup on the hot lane (qwen's parametric knowledge). Best-effort, never raises."""

    async def consult(self, query: str) -> "str | None":
        if not query or not query.strip():
            return None
        try:
            from core import model_client
            from core.schema import SERVE_CHAINS
            url = SERVE_CHAINS["hot"][0]   # the substrate that holds the parametric knowledge
            answer = await model_client.call_node(
                url, _LIBRARY_PROMPT, query.strip(),
                max_tokens=220, temperature=0.3, json_mode=False,
            )
            answer = (answer or "").strip()
            if not answer:
                return None
            if is_non_answer(answer, query):   # J-3093: a refusal / disclaimer is not deep memory
                logger.info("[scholar] non-answer dropped: %s", answer.replace("\n", " "))
                return None
            return labelled(answer)
        except Exception as exc:
            logger.debug("[scholar] consult failed (non-fatal): %s", exc)
            return None


# J-4504 / D-0893 (travis 2026-11-20): MEMOISE ONLY for the idle deep-memory feed. When on, a "monologue" consult never calls
# the model: it serves a stored answer (the in-process memo of any age, else the latest ok row of data/deep_memory_log.jsonl
# for the same normalised question) or returns None (logged "memo_only_miss"). Other callers (curiosity closing loop,
# conversation) are untouched. Env NASCENCE_DEEPMEM_MEMO_ONLY, default OFF, read per call; restart-gated like any env flag.
def deepmem_memo_only() -> bool:
    return os.environ.get("NASCENCE_DEEPMEM_MEMO_ONLY", "0").strip().lower() in ("1", "true", "on", "yes")


# J-5567 / D-1281 (travis 2026-12-07, option a; amends D-0893): FIRST ASK ONLY. When on, a "monologue" question with no stored
# ok answer may be generated (the back-off and the feed cap still apply); once one answer is stored it is memo-only for good.
# A model attempt that produced no answer (timeout|error|short) also restarts the caller's 300 s idle cooldown. Env
# NASCENCE_DEEPMEM_FIRST_ASK, default OFF, read per call; restart-gated. With MEMO_ONLY off only the cooldown restart applies.
def deepmem_first_ask_on() -> bool:
    return os.environ.get("NASCENCE_DEEPMEM_FIRST_ASK", "0").strip().lower() in ("1", "true", "on", "yes")


_failed_attempt_ts = 0.0       # when the last "monologue" model call ended with no answer


def restart_cooldown_if_failed(node) -> None:
    """Move node._last_deepmem_ts up to the last failed model attempt. A skip with no call (capped, backoff, memo-only
    miss) records nothing, so it does not restart the cooldown. No-op when the switch is off. Never raises."""
    try:
        if deepmem_first_ask_on() and _failed_attempt_ts > getattr(node, "_last_deepmem_ts", 0.0):
            node._last_deepmem_ts = _failed_attempt_ts
    except Exception as exc:
        logger.debug("[scholar] cooldown restart failed (non-fatal): %s", exc)


def stored_answer(question: str) -> "tuple[str, str] | None":
    """Latest stored (title, testimony) for this normalised question: the memo (any age), else the log's newest ok row.
    Read-only; never raises."""
    try:
        key = memo_key(question)
        if not key:
            return None
        with _memo_lock:
            hit = _memo.get(key)
        if hit:
            return hit[1]
        if not _DEEPMEM_LOG.exists():
            return None
        best = None
        with open(_DEEPMEM_LOG, "r", encoding="utf-8") as f:
            for line in f:
                if '"ok"' not in line:
                    continue
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                if r.get("outcome") == "ok" and r.get("answer") and memo_key(r.get("question")) == key:
                    best = r
        if not best:
            return None
        from core.web_research import term_from_question
        title = (term_from_question(question) or str(question).strip()).strip().capitalize()
        return (f"On {title}", str(best["answer"]))
    except Exception as exc:
        logger.debug("[scholar] stored_answer failed (non-fatal): %s", exc)
        return None


def consult_sync(query: str, caller: str = "monologue") -> "tuple[str, str] | None":
    """SYNC parametric lookup for the curiosity closing loop (a synchronous context — curiosity_node).
    Mirrors web_research's blocking-urllib style; hits the hot lane with thinking off, in the shape its engine
    takes (ollama /api/chat, or llama-server /v1/chat/completions since J-5864; J-5914). Returns (title, testimony) for the caller to attach as UNVERIFIED parametric_library
    testimony — never as external fact, never persisted as durable memory. Depersonalised; never raises.

    The discipline (same as the async Scholar): this is TESTIMONY NOT TRUTH — his own parametric knowledge
    answering his own world-question when the external (Wikipedia) path can't, framed honestly as unverified.

    J-3029: every attempt is logged (data/deep_memory_log.jsonl) with its outcome and elapsed ms, and a successful answer is
    kept in the per-process memo (memo_lookup) so the caller can reuse it. The model is asked exactly what it was before."""
    global _failed_attempt_ts
    if not query or not query.strip():
        return None
    if caller == "monologue" and feed_capped(query):       # J-5062 / D-1075: capped this hour; no feed and no model call
        try:
            _log_consult(caller, query.strip(), None, 0.0, "memo_capped")
        except Exception:
            pass
        return None
    if caller == "monologue" and deepmem_memo_only():      # J-4504 / D-0893: serve stored, never regenerate
        _sa = stored_answer(query)
        if _sa:
            _feed_record(query)                            # J-5062: a memo-only serve counts toward the hourly cap
        if _sa or not deepmem_first_ask_on():              # J-5567 / D-1281: a never-answered question falls through
            try:
                _log_consult(caller, query.strip(), None, 0.0, "memo_only" if _sa else "memo_only_miss")
            except Exception:
                pass
            return _sa
    if backoff_active(query):      # J-4569
        try:
            _log_consult(caller, query.strip(), None, 0.0, "backoff")
        except Exception:
            pass
        return None
    t0 = time.perf_counter()
    text, outcome, result = None, "error", None
    try:
        import json as _json
        import re as _re
        import urllib.request
        from core.schema import SERVE_CHAINS
        from core.model_client import _MODEL_FIELD, _hot_llama_on, _hot_llama_payload, _model_for
        base = SERVE_CHAINS["hot"][0]
        system = "/no_think\n" + _LIBRARY_PROMPT
        llama = _hot_llama_on(base)            # J-5914: llama-server has no /api/chat
        if llama:
            payload = _hot_llama_payload(system, query.strip(), 0.3, 220, False, False, None, _model_for(base))
        else:
            payload = {
                "model": _MODEL_FIELD,
                "messages": [{"role": "system", "content": system},
                             {"role": "user", "content": query.strip()}],
                "stream": False,
                "think": False,
                "options": {"temperature": 0.3, "num_predict": 220},
            }
        _pcp.observe_payload(payload, base)
        req = urllib.request.Request(
            base + ("/v1/chat/completions" if llama else "/api/chat"), data=_json.dumps(_hide_in_payload(payload)).encode("utf-8"),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = _json.loads(resp.read().decode("utf-8"))
        msg = (data.get("choices") or [{}])[0].get("message") if llama else data.get("message")
        text = _re.sub(r"<think>.*?</think>", "", ((msg or {}).get("content") or ""),
                       flags=_re.S).strip()
        from core import source_record as _srec   # D-1467: which model's deep memory this is
        _srec.heard(base, data.get("model") or _model_for(base), text, f"{system}\n{query}", "core.scholar")
        if len(text) < 40:
            outcome = "short"
        else:
            from core.web_research import term_from_question
            title = (term_from_question(query) or query.strip()).strip().capitalize()
            result = (f"On {title}", text)
            outcome = "ok"
    except Exception as exc:
        outcome = "timeout" if _is_timeout(exc) else "error"
        text = f"{type(exc).__name__}: {exc}"[:300] if text is None else text
        logger.debug("[scholar] sync consult failed (non-fatal): %s", exc)
    if caller == "monologue" and result is None:           # J-5567: read by restart_cooldown_if_failed
        _failed_attempt_ts = time.time()
    try:
        _log_consult(caller, query.strip(), text, (time.perf_counter() - t0) * 1000.0, outcome)
        if result is not None:
            _memo_store(query, result)
        if outcome in ("timeout", "error"):
            backoff_record(query, True)
        elif outcome == "ok":
            backoff_record(query, False)
    except Exception:
        pass
    return result
