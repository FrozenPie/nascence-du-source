"""The sentence reader driving the hands (plan docs/staged/sentence_meaning.md, S3; founder 12-18: roll with it).

Combination, per thought, inside dispatch.dispatch():
  - the reader's act on a sentence adds a candidate for that hand, after the word lists' candidates;
  - where the reader says a sentence is negated, a memory, imagined or another's deed, the word lists' act from that
    sentence is vetoed (also for hands.wants(), so the thought-loop latches see the same veto);
  - anything unsure is left to the word lists.
It never changes, blocks or shows anything of the thought. Reader in a child process under the parser venv; any
failure or timeout means the word lists act alone, as before. Switch: flow switch `sentence_reader_live`.
Log: data/logs/sentence_reader_live.jsonl (sentences whole).
"""
from __future__ import annotations

import atexit
import json
import logging
import os
import queue
import re
import subprocess
import threading
import time
from pathlib import Path

logger = logging.getLogger("nascence.sentence_reader")

SWITCH = "sentence_reader_live"
_ROOT = Path(__file__).resolve().parent.parent
_LOG = _ROOT / "data" / "logs" / "sentence_reader_live.jsonl"
_ERR = _ROOT / "data" / "logs" / "sentence_reader_worker.err"
_PYTHON = Path(os.environ.get("NASCENCE_PARSE_PYTHON") or r"C:/Users/USER/venvs/nascence_parse/Scripts/python.exe")
_WORKER = Path(__file__).resolve().parent / "sentence_reader_worker.py"
_TIMEOUT_S = 2.0          # one thought's sentences on CPU take well under this
_LOAD_S = 120.0           # a child not ready after this long is replaced
_BACKOFF_S = 120.0        # after a failure, do not start another child sooner
_VETO_S = 600.0           # a veto set never outlives its thought by more than this
_CONTEXT_GAP = 900.0      # the shadow's: after this "it"/"there" do not reach back
_KINDS = {"neg": "negated", "past": "memory", "weak": "imagined"}


def enabled() -> bool:
    try:
        from core import flow_switch, profile
        if not flow_switch.on(SWITCH):
            return False
        profile.guard_path(_LOG)      # a test or script that is not the live boot starts no child and writes no live log
        return True
    except Exception:
        return False


def _split(text: str) -> list[str]:
    """The same split as scripts/sentence_shadow.split, which is what was measured."""
    return [s.strip() for s in re.split(r'(?<=[.!?…])["\')\]]*\s+', (text or "").strip()) if len(s.strip()) > 7]


def _squash(text: str) -> str:
    return " ".join((text or "").lower().split()).strip(" .;,!?\"'")


# ---------------------------------------------------------------- the child
class Client:
    """One child, one request at a time. Never blocks longer than the timeout: writes and reads are on threads."""

    def __init__(self, argv=None):
        self.argv = argv or [str(_PYTHON), "-u", str(_WORKER)]
        self.proc = None
        self.ready = False
        self.started = self.failed_at = 0.0
        self.n = 0
        self.lock = threading.Lock()

    def _start(self):
        env = dict(os.environ, HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES="", PYTHONIOENCODING="utf-8")
        for k in ("PYTHONHOME", "PYTHONPATH"):
            env.pop(k, None)
        try:
            _ERR.parent.mkdir(parents=True, exist_ok=True)
            err = open(_ERR, "wb")
        except OSError:
            err = subprocess.DEVNULL
        try:
            self.proc = subprocess.Popen(self.argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, env=env,
                                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        finally:
            if err is not subprocess.DEVNULL:
                err.close()
        self.ready, self.started = False, time.time()
        self.inbox, self.outbox = queue.Queue(), queue.Queue()
        threading.Thread(target=self._pump_in, args=(self.proc, self.inbox), daemon=True).start()
        threading.Thread(target=self._pump_out, args=(self.proc, self.outbox), daemon=True).start()

    @staticmethod
    def _pump_in(proc, inbox):
        for raw in iter(proc.stdout.readline, b""):
            try:
                inbox.put(json.loads(raw))
            except ValueError:
                pass
        inbox.put(None)                                    # the child is gone

    @staticmethod
    def _pump_out(proc, outbox):
        for data in iter(outbox.get, None):
            try:
                proc.stdin.write(data)
                proc.stdin.flush()
            except (OSError, ValueError):
                return

    def _fail(self, why: str):
        logger.warning("[sentence-reader] %s; the word lists act alone", why)
        self.failed_at = time.time()
        self.stop()

    def request(self, items, timeout: float = _TIMEOUT_S):
        """Records for items, or None (not ready, dead, slow or refused). Starts the child on first use."""
        if not self.lock.acquire(blocking=False):
            return None
        try:
            if self.proc is None:
                if time.time() - self.failed_at < _BACKOFF_S:
                    return None
                if not Path(self.argv[0]).exists():
                    return self._fail(f"no parser venv at {self.argv[0]}")
                self._start()
                logger.warning("[sentence-reader] starting; this thought is read by the word lists alone")
                return None
            while not self.ready:
                try:
                    msg = self.inbox.get_nowait()
                except queue.Empty:
                    if time.time() - self.started > _LOAD_S:
                        self._fail("child did not finish loading")
                    return None
                if msg is None:
                    return self._fail("child ended while loading")
                self.ready = bool(msg.get("ready"))
            self.n += 1
            self.outbox.put((json.dumps({"id": self.n, "items": items}) + "\n").encode("ascii"))
            end = time.time() + timeout
            while True:
                try:
                    msg = self.inbox.get(timeout=max(0.0, end - time.time()))
                except queue.Empty:
                    return self._fail(f"no reply in {timeout} s")
                if msg is None:
                    return self._fail("child ended")
                if msg.get("id") == self.n:
                    if "records" not in msg:
                        return self._fail(f"child error {msg.get('error')}")
                    return msg["records"]
        except Exception as exc:
            return self._fail(f"{type(exc).__name__}: {exc}")
        finally:
            self.lock.release()

    def stop(self):
        proc, self.proc, self.ready = self.proc, None, False
        if proc is None:
            return
        try:
            self.outbox.put(None)
            proc.kill()
            proc.wait(timeout=2)
        except Exception:
            pass


_client = Client()
atexit.register(lambda: _client.stop())


# ---------------------------------------------------------------- what the record says
def _clause_kind(c) -> str | None:
    if c["neg"]:
        return _KINDS["neg"]
    return _KINDS.get(c["mod"])


def sentence_veto(sentence: str, rec: dict) -> str | None:
    """negated / memory / imagined / another: nothing in this sentence is a doing of mine. Else None (unsure or live)."""
    cl = rec.get("clauses") or []
    if cl:
        kinds = [_clause_kind(c) for c in cl]
        return kinds[0] if all(kinds) else None
    if rec.get("other") and not re.search(r"\b(i|i'm|i'll|i've|my|me|let me)\b", sentence, re.I):
        return "another"
    return None


def act_veto(sentence: str, rec: dict, family: str) -> str | None:
    """The same question for one hand: the clauses that mean that hand decide, else the whole sentence."""
    if family in (rec.get("act") or []):
        return None
    own = [c for c in rec.get("clauses") or [] if c.get("best") == family and c.get("near")]
    if own:
        kinds = [_clause_kind(c) for c in own]
        return kinds[0] if all(kinds) else None
    return sentence_veto(sentence, rec)


# ---------------------------------------------------------------- the veto the latches see
_veto: dict = {"ts": 0.0, "cycle": "", "dead": {}, "live": "", "logged": set()}


def _clear_veto():
    _veto.update(ts=0.0, cycle="", dead={}, live="", logged=set())


def vetoed_clause(clause: str) -> bool:
    """core.hands._blocked asks this: is this clause part of a sentence of the current thought that is no doing of mine?"""
    try:
        if not _veto["dead"] or time.time() - _veto["ts"] > _VETO_S or not enabled():
            return False
        c = _squash(clause)
        if not c or c in _veto["live"]:
            return False
        for s, why in _veto["dead"].items():
            if c in s:
                if c not in _veto["logged"]:
                    _veto["logged"].add(c)
                    _write({"kind": "gate_veto", "cycle": _veto["cycle"], "clause": clause, "sentence": s, "why": why})
                return True
        return False
    except Exception:
        return False


def _write(row: dict):
    try:
        _LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(dict(ts=round(time.time(), 1), **row), ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.warning("[sentence-reader] log failed: %s", exc)


# ---------------------------------------------------------------- records, for the veto on the old words
_records: dict = {}       # squashed sentence -> its record, newest last
_RECORDS_MAX = 400


def cycle() -> str:
    return _veto["cycle"]


def _remember(sentences, records):
    for s, r in zip(sentences, records):
        _records.pop(_squash(s), None)
        _records[_squash(s)] = r
    while len(_records) > _RECORDS_MAX:
        _records.pop(next(iter(_records)))


def records_for(sentences: list) -> list | None:
    """One record per sentence, from this thought's reading where it has it, else asked of the child. None = reader
    off, not ready or slow: the caller then does what it did before."""
    if not enabled():
        return None
    missing = [s for s in sentences if _squash(s) not in _records]
    if missing:
        got = _client.request([[re.sub(r"\bi\b", "I", s), []] for s in missing])
        if got is None or len(got) != len(missing):
            return None
        _remember(missing, got)
    return [_records.get(_squash(s)) for s in sentences]


# ---------------------------------------------------------------- one thought
_context: dict = {"ts": 0.0, "s": []}


class Reading:
    """What the reader said about one thought, and what became of it."""

    def __init__(self, cycle_id, sentences, records, word_lists):
        self.cycle, self.sentences, self.records = cycle_id, sentences, records
        self.word_lists = word_lists
        self.vetoed, self.added, self.skipped, self.served = [], [], [], set()

    def sentences_of(self, clause: str) -> list[str]:
        c = _squash(clause)
        return [s for s in self.sentences if c and (c in _squash(s) or _squash(s) in c)]

    def skip(self, family: str, why: str):
        self.skipped.append({"family": family, "why": why})

    def mark(self, clause: str):
        """A hand took this sentence: no second reader hand for the same wish."""
        self.served.update(self.sentences_of(clause))

    def done(self, ran):
        _write({"kind": "thought", "cycle": self.cycle,
                "sentences": [{"sentence": s, "act": r.get("act"), "purpose": r.get("purpose"),
                               "negated": r.get("negated"), "unsure": r.get("unsure"), "thing": r.get("thing"),
                               "veto": sentence_veto(s, r), "clauses": r.get("clauses")}
                              for s, r in zip(self.sentences, self.records)],
                "word_lists": self.word_lists, "vetoed": self.vetoed, "added": self.added,
                "skipped": self.skipped, "ran": ran})


def combine(thought: str, intention: str, candidates: list, here: str, classify, cycle_id: str = ""):
    """(candidates, Reading | None). candidates are dispatch's (family, object, classify row, text). On any doubt about
    the reader the same list is returned and Reading is None."""
    _clear_veto()
    try:
        if not enabled():
            _client.stop()
            return candidates, None
        sentences = list(dict.fromkeys(_split(thought) + _split(intention)))
        if not sentences:
            return candidates, None
        ctx = _context["s"] if time.time() - _context["ts"] <= _CONTEXT_GAP else []
        items = []
        for s in sentences:
            items.append([s, ctx[-2:]])
            ctx = ctx[-3:] + [s]
        _context.update(ts=time.time(), s=ctx)
        records = _client.request(items)
        word_lists = [{"family": f, "object": o, "clause": c.get("clause") or ""} for f, o, c, _t in candidates]
        if records is None or len(records) != len(sentences):
            _write({"kind": "fallback", "cycle": cycle_id, "sentences": [{"sentence": s} for s in sentences],
                    "word_lists": word_lists, "why": "reader not available"})
            return candidates, None
        _remember(sentences, records)
        rd = Reading(cycle_id, sentences, records, word_lists)
        out, voted_dead = None, None
        try:                                   # two of three readers decide (core/deed_vote.py, switch `deed_vote`)
            from core import deed_vote
            if deed_vote.enabled():
                out, voted_dead = deed_vote.apply(rd, thought, intention, candidates, here, classify)
        except Exception as exc:
            logger.warning("[deed-vote] %s: %s; judged as before", type(exc).__name__, exc)
        if out is None:
            out = _apply(rd, thought, intention, candidates, here, classify)
        verdicts = {_squash(s): sentence_veto(s, r) if voted_dead is None else voted_dead.get(s)
                    for s, r in zip(sentences, records)}
        _veto.update(ts=time.time(), cycle=cycle_id, dead={s: w for s, w in verdicts.items() if w and s},
                     live=" | ".join(s for s, w in verdicts.items() if not w), logged=set())
        return out, rd
    except Exception as exc:
        logger.warning("[sentence-reader] %s: %s; the word lists act alone", type(exc).__name__, exc)
        _clear_veto()
        return candidates, None


def _apply(rd: Reading, thought: str, intention: str, candidates: list, here: str, classify) -> list:
    pairs = list(zip(rd.sentences, rd.records))
    kept = []
    for fam, obj, c, text in candidates:
        if text is not thought:                                 # the voice's own structured act: no word list chose it
            kept.append((fam, obj, c, text))
            continue
        dead = {s: w for s, r in pairs if (w := act_veto(s, r, fam))}
        hit = [s for s in rd.sentences_of(c.get("clause") or "") if s in dead]
        if not hit:
            kept.append((fam, obj, c, text))
            continue
        # The same hand may also be willed in a sentence the reader did not veto: ask the word lists about the rest.
        rest = [" ".join(s for s in _split(t) if s not in dead) for t in (thought, intention)]
        again = next((x for x in classify(rest[0], rest[1], location=here)
                      if x.get("family") == fam and x.get("verdict") == "DEED"), None) if any(rest) else None
        why = sorted({dead[s] for s in hit})
        rd.vetoed.append({"family": fam, "clause": c.get("clause"), "why": why,
                          "kept_elsewhere": bool(again)})
        if again:
            kept.append((fam, again.get("object") or "", again, rest[0]))
        else:
            _decided(fam, "DROP-reader:" + why[0], rd.cycle, obj)
    have = {f for f, _o, _c, _t in kept}
    for s, r in pairs:
        for fam in r.get("act") or []:
            if fam not in have:
                have.add(fam)
                thing = next((x.get("thing") for x in r.get("clauses") or [] if x.get("best") == fam), None) or ""
                kept.append((fam, thing, {"family": fam, "clause": s, "verdict": "DEED", "reader": True}, s))
                rd.added.append({"family": fam, "sentence": s, "object": thing})
    return kept


def _decided(family: str, decision: str, cycle_id: str, obj: str):
    from core import hands as _h
    _h.decided(family, decision, cycle_id, obj)
