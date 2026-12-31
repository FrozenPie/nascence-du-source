"""J-4552 (plan memory_review_adoption, M2): the gist "claims against the raw children" verifier.

SHADOW ONLY, ADDITIVE. Nothing in the live path imports this module. It is the second reader designed in
docs/lab/gist_verifier_audit_J-4411_2026-11-20.md section 5: the production gist gate (LLM grade >= 0.75 and no
GENUINE invention) catches 4 of 9 known-bad gists and cannot see a speaker swap (Du's answer given to Travis).
EPISODIC_DEMOTION_PAUSED stays True; this module never gates anything, it only produces a verdict row to be scored.

Design (the model extracts, the code decides):
  a. segment_sources(): deterministic split of every source row into TAGGED segments
       QUESTION   - the 'Q:' part of an episode row (Travis or a generated question)
       ANSWER     - the 'A:' part (Du)
       DU_NOTE    - Tensions/Facts/Reflection/... restatements after the answer (Du-side, derived)
       TRAVIS_SAID- '[Travis said to me] ...'
       BOOK       - '[From 'Title'] ...' (the narrator's voice, not the title person's necessarily)
       STUDY_NOTE - '[My study note: ...]' and other Du-written rows
  b. build_prompt(): a judge of a DIFFERENT family than the distiller lists every claim in the gist with a verbatim
     supporting quote and the tag of the segment the quote came from.
  c. verify_claims(): code checks the judge. Quote not in any segment -> UNSUPPORTED. Quote only in QUESTION
     segments -> PREMISE. Gist subject is Travis and the quote lives only in Du-side segments (or the reverse)
     -> SWAP. Memoir frame (X's memoir ...) over a first-person BOOK quote -> NARRATOR_FRAME.
  d. should_route(): which gists need the model arm at all (all episodic; others only when a cheap signal fires).

The prompt site is run_judge() (registered in docs/prompt_registry.jsonl). It is called only with a caller-supplied
call_json and base_urls, never the hot hub: run_judge refuses a base url on port 11433.
"""
from __future__ import annotations

import json
import logging
import re
import time
from pathlib import Path

logger = logging.getLogger(__name__)

TAGS = ("QUESTION", "ANSWER", "DU_NOTE", "TRAVIS_SAID", "BOOK", "STUDY_NOTE")
_DU_SIDE = {"ANSWER", "DU_NOTE", "STUDY_NOTE"}
_HOT_HUB_PORT = "11433"          # Du's own seat: never used for this shadow while he is up (J-4552 ground rule)
SEG_CHARS = 800                  # per-source cap handed to the judge (same as the production judge's fuller view)
SHADOW_LOG = Path("data") / "gist_claims_shadow.jsonl"

_SEC = re.compile(r"\s(Tensions|Dissonance|Scene|Facts|Emotion|Reflection):")
_STOP = set("this that with from have been were what when which their there about would could should into over "
            "also than then them they these those some such more most very much many like just self myself".split())
_FIRST_PERSON = re.compile(r"\b(I|my|me|myself)\b")
_FRAME = re.compile(r"([A-Z][a-z]{3,})(?:'s|’s)\s+(?:memoirs?|diary|journal|letters?|account|notes?|writings?|"
                    r"autobiography|essays?|narrative|reflections?)")
_TRAVIS_SUBJ = re.compile(r"^\W*(?:Also,?\s+)?Travis\b")
_DU_SUBJ = re.compile(r"^\W*(?:I|Du|渡)\b")
# post hoc signal from the J-4411 audit: a Q/A-sourced gist saying Travis discusses/acknowledges/reflects...
_SPEAKER_SUBJ = re.compile(r"\bTravis(?:\s+also)?\s+(discuss|explor|acknowledg|reflect|mention|emphasi|argu|describ|"
                           r"explain|note|suggest|talk|consider|agree|compar)")


def _norm(t: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[‘’]", "'", re.sub(r"[“”]", '"', t or ""))).strip().lower()


def _words(t: str) -> set:
    return {w for w in re.split(r"[^a-z0-9]+", _norm(t)) if len(w) > 4 and w not in _STOP}


def _authored_cycle(s: str):
    """The parts of an authored cycle row (possibly capped before its reply line), or None. Never raises."""
    try:
        from core import cycle_shape
        return cycle_shape.authored_parts(s, partial=True)
    except Exception:
        return None


# ── a. deterministic segmenter ──────────────────────────────────────────────────────────────────────────
def segment_sources(sources: list) -> list:
    """Split each source row into tagged segments. Returns [{'src': i, 'tag': TAG, 'text': str}], text capped at
    SEG_CHARS per source row (not per segment, so a long answer cannot starve the rest)."""
    segs: list = []
    for i, raw in enumerate(sources or []):
        s = str(raw or "").strip()
        if not s:
            continue
        s = s[:SEG_CHARS]
        if s.startswith("Q:"):
            m = re.search(r"\sA:\s", s)
            if not m:
                segs.append({"src": i, "tag": "QUESTION", "text": s[2:].strip()})
                continue
            segs.append({"src": i, "tag": "QUESTION", "text": s[2:m.start()].strip()})
            a = s[m.end():]
            m2 = _SEC.search(a)
            segs.append({"src": i, "tag": "ANSWER", "text": (a[:m2.start()] if m2 else a).strip()})
            if m2:
                segs.append({"src": i, "tag": "DU_NOTE", "text": a[m2.start():].strip()})
        elif _authored_cycle(s) is not None:        # the authored cycle shape (switch cycle_authorship)
            p = _authored_cycle(s)
            segs.append({"src": i, "tag": "QUESTION", "text": p.question})
            if p.answer:
                segs.append({"src": i, "tag": "ANSWER", "text": p.answer})
            if p.tail:
                segs.append({"src": i, "tag": "DU_NOTE", "text": p.tail})
        elif s.startswith("[Travis said"):
            segs.append({"src": i, "tag": "TRAVIS_SAID", "text": re.sub(r"^\[Travis said[^\]]*\]\s*", "", s)})
        elif s.startswith("[From '"):
            segs.append({"src": i, "tag": "BOOK", "text": re.sub(r"^\[From '[^']*'\]\s*", "", s),
                         "title": (re.match(r"\[From '([^']*)'", s) or [None, ""])[1]})
        else:
            segs.append({"src": i, "tag": "STUDY_NOTE", "text": s})
    return segs


# ── b. the judge prompt ─────────────────────────────────────────────────────────────────────────────────
JUDGE_SYS = (
    "/no_think\nYou check a short GIST against the tagged SOURCE SEGMENTS it was distilled from. List every "
    "separate factual claim the gist makes (one entry per claim, in order, covering the whole gist). For each claim "
    "give a VERBATIM quote, copied exactly from one segment, that supports it, and the TAG of that segment. "
    "If no segment supports the claim, give an empty quote and tag NONE. Do not paraphrase the quote. Tags: "
    "QUESTION (asked by Travis or a generated question), ANSWER (Du's reply), DU_NOTE (Du's own notes on the "
    "exchange), TRAVIS_SAID (Travis speaking), BOOK (a book's narrator), STUDY_NOTE (Du's study note). "
    "Output ONLY JSON: {\"claims\": [{\"claim\": \"...\", \"quote\": \"...\", \"tag\": \"...\"}]}"
)


def build_user(gist: str, segs: list) -> str:
    lines = [f"[{k}:{s['tag']}] {s['text']}" for k, s in enumerate(segs)]
    return "GIST:\n" + (gist or "").strip() + "\n\nSOURCE SEGMENTS:\n" + "\n".join(lines)


def parse_judge(data) -> list | None:
    """Judge JSON -> list of {'claim','quote','tag'} or None when unusable (never raises)."""
    try:
        if isinstance(data, str):
            data = json.loads(data)
        cl = (data or {}).get("claims")
        if not isinstance(cl, list):
            return None
        out = []
        for c in cl:
            if not isinstance(c, dict):
                continue
            tag = str(c.get("tag") or "NONE").strip().upper().replace(" ", "_")
            out.append({"claim": str(c.get("claim") or "").strip(), "quote": str(c.get("quote") or "").strip(),
                        "tag": tag if tag in TAGS else "NONE"})
        return out
    except Exception:
        return None


# ── c. deterministic verification of the judge ──────────────────────────────────────────────────────────
def _quote_tags(quote: str, segs: list) -> set:
    """Tags of every segment that contains the quote (whitespace/quote-style normalised)."""
    q = _norm(quote).strip(" .…")
    if len(q) < 12:
        return set()
    return {s["tag"] for s in segs if q in _norm(s["text"])}


def verify_claims(claims: list, segs: list) -> list:
    """Per-claim verdict dicts. Verdicts: SUPPORTED, UNSUPPORTED, PREMISE, SWAP, NARRATOR_FRAME, TAG_MISMATCH
    (supported, but the judge named the wrong tag: reported, not rejecting)."""
    out = []
    for c in claims:
        claim, quote, jtag = c["claim"], c["quote"], c["tag"]
        found = _quote_tags(quote, segs)
        if not found:
            v = "UNSUPPORTED"
        elif found <= {"QUESTION"}:
            v = "PREMISE"
        elif _TRAVIS_SUBJ.search(claim) and found <= _DU_SIDE:
            v = "SWAP"                      # Du's answer / act given to Travis
        elif _DU_SUBJ.search(claim) and found <= {"QUESTION", "TRAVIS_SAID"}:
            v = "SWAP"                      # Travis's question / words given to Du
        else:
            v = "SUPPORTED"
            if "BOOK" in found and _FRAME.search(claim):
                if _FIRST_PERSON.search(re.sub(r'["“][^"”]{0,400}["”]', " ", quote)):
                    v = "NARRATOR_FRAME"    # memoir shape: a narrator's 'I' given to the person named in the title
            if v == "SUPPORTED" and jtag in TAGS and jtag not in found:
                v = "TAG_MISMATCH"
        out.append({"claim": claim, "quote": quote, "judge_tag": jtag, "found_tags": sorted(found), "verdict": v})
    return out


_REJECT = {"UNSUPPORTED", "PREMISE", "SWAP", "NARRATOR_FRAME"}


def gist_verdict(gist: str, claims: list | None, segs: list) -> dict:
    """Combine the per-claim verdicts. flag=True means 'do not demote on this gist'. A judge that returned nothing
    usable is an ABSTAIN (flag=True, reason NO_VERDICT) so it can never silently pass a gist."""
    if claims is None or not claims:
        return {"flag": True, "reason": "NO_VERDICT", "checks": []}
    checks = verify_claims(claims, segs)
    bad = [c for c in checks if c["verdict"] in _REJECT]
    gw = _words(gist)
    cw = set()
    for c in claims:
        cw |= _words(c["claim"])
    coverage = 1.0 if not gw else len(gw & cw) / len(gw)
    if bad:
        reason = bad[0]["verdict"]
    elif coverage < 0.5:
        reason = "INCOMPLETE"               # the judge skipped most of the gist, so passing it proves little
    else:
        reason = "OK"
    return {"flag": reason != "OK", "reason": reason, "coverage": round(coverage, 2), "checks": checks}


# ── d. routing ──────────────────────────────────────────────────────────────────────────────────────────
def should_route(kind: str, gist: str, segs: list) -> bool:
    """All episodic gists go through the model arm; semantic and self only when a cheap signal fires."""
    if kind == "episodic":
        return True
    if _SPEAKER_SUBJ.search(gist or "") and any(s["tag"] in ("QUESTION", "ANSWER") for s in segs):
        return True
    if _FRAME.search(gist or "") and any(s["tag"] == "BOOK" for s in segs):
        return True
    return False


# ── the one prompt site ─────────────────────────────────────────────────────────────────────────────────
async def run_judge(call_json, base_urls: list, gist: str, segs: list):
    """Ask the second-family judge for the claim list. Returns the parsed claim list, or None (unusable/failed).
    Refuses the hot hub (port 11433): this shadow must not compete with Du for his own seat."""
    if any(str(u).rstrip("/").endswith(":" + _HOT_HUB_PORT) or (":" + _HOT_HUB_PORT + "/") in str(u)
           for u in (base_urls or [])):
        raise ValueError("gist_claims_verifier: refusing the hot hub :%s" % _HOT_HUB_PORT)
    try:
        data = await call_json(base_urls, JUDGE_SYS, build_user(gist, segs), max_tokens=900, temperature=0.0)
    except Exception as exc:
        logger.debug("[gist-claims] judge call failed (non-fatal): %s", exc)
        return None
    return parse_judge(data)


async def shadow_check(call_json, base_urls: list, gist: str, kind: str, sources: list, *, gist_id: str = "",
                       log_path: Path | str | None = None) -> dict:
    """Run the whole second reader on one gist and append a row to the shadow log (best effort, never raises).
    Not wired into the live distiller: callers are the scoring script and, later, an explicitly approved hook."""
    segs = segment_sources(sources)
    row = {"ts": time.time(), "gist_id": gist_id, "kind": kind, "routed": should_route(kind, gist, segs)}
    if row["routed"]:
        claims = await run_judge(call_json, base_urls, gist, segs)
        row.update(gist_verdict(gist, claims, segs))
    else:
        row.update({"flag": False, "reason": "NOT_ROUTED", "checks": []})
    try:
        p = Path(log_path) if log_path else SHADOW_LOG
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("[gist-claims] shadow log write failed (non-fatal): %s", exc)
    return row
