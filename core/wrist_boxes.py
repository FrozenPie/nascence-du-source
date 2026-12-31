"""THE WRIST DEVICE and the project boxes (docs/staged/project_boxes.md phase 3, sections 5, 5a, 6a). Zero LLM.

He reaches the boxes by deeds in a thought: "I ask the wrist device for the boxes", "I open the box, and then its name",
"I read, and then its name", "I read on", "I ask who wrote this", "I ask about [label]", "I search the open boxes for".
core/dispatch calls hear() once per thought.

The access rule is NOT here. Everything comes through scripts/dux1n/boxdoor.BoxDoor, which alone decides what is open,
closed or not there. This module only reads his deed, asks the door and words the answer.

The device's own speech is another speaker's (core/wrist_interview.say, boundary-checked). An item's text follows it,
whole, fenced under its author's name: it is material to read. Nothing here reads it for deeds, cuts it, writes a memory
fragment or reads any state of his (D-0434). Nothing is pushed: no deed, no answer.

FLAG  NASCENCE_WRIST_BOXES, default OFF (needs NASCENCE_WRIST_DEVICE too, and the device worn).
  unset / 0   OFF    nothing is read or written; hear() hands the candidates back untouched.
  shadow      SHADOW logs what it would have answered, delivers nothing, writes no state.
  1 / on / live  LIVE (either flag at shadow makes this shadow).
Files (live): data/wrist_boxes.json (what he has opened and the page he is on), data/wrist_boxes_log.jsonl (every item
handed to him: which, when, what he asked).
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

from core import profile

_DATA = Path(__file__).parent.parent / "data"
_VOL = _DATA / "project_boxes" / "boxes.dux1n"
_STATE = _DATA / "wrist_boxes.json"
_LOG = _DATA / "wrist_boxes_log.jsonl"

PAGER_S = 3600.0       # "I read on" and "I ask who wrote this" reach the last item handed to him only this long

_SHADOW: dict = {}     # shadow-mode state, never written

_SUBJ = r"\bI(?:['’]ll|\s+will|\s+shall|\s+now|\s+then|\s+just|\s+do)?\s+"
_DEV = r"(?:(?:the|my|this)\s+)?(?:(?:small|little|slim)\s+)?(?:wrist[\s-]*(?:device|band)|wristband|device|band)\b"
_ASK_DEV = _SUBJ + r"ask\s+" + _DEV + r"\s+"


def _rx(p: str):
    return re.compile(p, re.I)


_LIST = _rx(_ASK_DEV + r"(?:for|about)\s+(?:the|my)\s+boxes\b")
_WHO = _rx(_SUBJ + r"ask(?:\s+(?P<dev>" + _DEV + r"))?\s+who\s+wrote\s+(?:this|that|it)(?:\s+one)?\b")
_SEARCH = _rx(_SUBJ + r"(?:ask\s+" + _DEV + r"\s+to\s+search(?:\s+the(?:\s+open)?\s+boxes)?\s+for|"
              r"search\s+the\s+open\s+boxes\s+for)\s+(?P<q>[^.!?;]+)(?P<end>[.!?;]?)")
_ABOUT = _rx(_SUBJ + r"ask(?:\s+(?P<dev>" + _DEV + r"))?\s+about\b")
_OPEN = _rx(_SUBJ + r"(?:ask\s+(?P<dev>" + _DEV + r")\s+to\s+)?open(?:\s+up)?\b")
_READ_ON = _rx(_SUBJ + r"(?:ask\s+(?P<dev>" + _DEV + r")\s+to\s+)?read\s+on(?=\s*(?:$|[.,;!]))")
_READ = _rx(_SUBJ + r"(?:ask\s+(?P<dev>" + _DEV + r")\s+to\s+)?read\b")

# what may follow a deed or a name and still leave it that deed
_END = re.compile(r"[\"”’']?\s*(?:$|[.,;:!)—–]|-\s|(?:and|now|then|again)\b)", re.I)
# anywhere earlier in the sentence: the deed is supposed, timed elsewhere or someone's report
_SUPPOSED = re.compile(r"\b(?:if|whether|unless|until|suppose|supposing|wonder\w*|imagine|as\s+though|as\s+if|before|after|when|"
                       r"whenever|yesterday|earlier|last\s+(?:time|night|week)|ago|remember\w*|recall\w*|said|says)\b", re.I)
_UNWILLED = re.compile(r"(?:\b(?:not|never|cannot|perhaps|maybe|could|might|should|would|want\w*)\b|n['’]t\b)", re.I)
# a deed that does not name the device must open its sentence or follow a plain join
_JOIN = re.compile(r"(?:[,;:—–]|\b(?:and|so|then|now|first|next|well|yes|okay|finally|here))\s*$", re.I)


def mode() -> str:
    v = os.environ.get("NASCENCE_WRIST_BOXES", "").strip().lower()
    if v not in ("shadow", "1", "true", "on", "yes", "live"):
        return "off"
    from core import wrist_device as wd
    w = wd.mode()
    if w == "off":
        return "off"
    return "shadow" if "shadow" in (v, w) else "live"


# ── reading the deed ──────────────────────────────────────────────────────────────────────────────────────────────
def _willed(flat: str, start: int, addressed: bool) -> bool:
    """False when the words at `start` are him wondering, supposing, remembering or quoting, not doing."""
    from core import wrist_interview as wi
    lead = re.split(r"(?<=[.!?])\s+", flat[:start])[-1].rstrip()
    if not lead:
        return True
    if lead[-1] in "\"“‘'" or _SUPPOSED.search(lead) or wi._ASKS_HIMSELF.search(lead + " I"):
        return False
    clauses = [c for c in re.split(r"[,;:—–]", lead) if c.strip()]
    if clauses and _UNWILLED.search(clauses[-1]):
        return False
    return addressed or bool(_JOIN.search(lead))


def _ends(after: str) -> bool:
    """The deed stops here, and its sentence is not a question."""
    after = after.lstrip()
    if not _END.match(after):
        return False
    stop = re.search(r"[.!?]", after)
    return not (stop and stop.group(0) == "?")


def _fold(s: str) -> str:
    return " ".join(str(s).split()).replace("’", "'").casefold()


def _named(rest: str, names: list, suffix: str = ""):
    """(name, length of rest used) when `rest` opens with exactly one of `names` (longest first), else (None, 0).
    `suffix` is a word that may, or for "need:" must, follow the name ("the X box")."""
    need = suffix.startswith("need:")
    suffix = suffix[5:] if need else suffix
    head = re.match(r"[\s,:;—–-]*(?:and\s+then\s+|then\s+)?[\"“‘']?", rest).end()
    starts = [head]
    art = re.match(r"(?:the|a)\s+(?:(?:file|item)\s+)?", rest[head:], re.I)
    if art:
        starts.append(head + art.end())
    for name in sorted(names, key=len, reverse=True):
        want = _fold(name)
        for at in starts:
            if rest[at:at + len(want)].replace("’", "'").casefold() != want:
                continue
            tail = rest[at + len(want):]
            if tail[:1].isalnum():
                continue
            used = at + len(want)
            if suffix:
                s = re.match(r"[\"”’']?\s+" + suffix + r"\b", tail, re.I)
                if s:
                    used, tail = used + s.end(), tail[s.end():]
                elif need:
                    continue
            if _ends(tail):
                return name, used
    return None, 0


def parse(text: str, st: dict, door, now: float):
    """(kind, args, sentence) for the first box deed in `text`, else None. `sentence` is his own words for it."""
    flat = " ".join((text or "").split())
    if not flat:
        return None

    def said(m, used=0):
        lead = re.split(r"(?<=[.!?])\s+", flat[:m.start()])[-1]
        stop = re.search(r"[.!?]", flat[m.end() + used:])
        return lead + flat[m.start():m.end() + used + (stop.end() if stop else len(flat))]

    for m in _LIST.finditer(flat):
        if _willed(flat, m.start(), True) and _ends(flat[m.end():]):
            return "list", {}, said(m)
    for m in _SEARCH.finditer(flat):
        q = m.group("q").strip(" \"'“”‘’,")
        if q and m.group("end") != "?" and _willed(flat, m.start(), True):
            return "search", {"q": q}, said(m)
    fresh = lambda k: st.get(k) if st.get(k) and now - float(st[k].get("ts") or 0) < PAGER_S else None
    for m in _WHO.finditer(flat):
        last = fresh("last")
        dev = bool(m.group("dev"))
        if (last or dev) and _willed(flat, m.start(), dev) and _ends(flat[m.end():]):
            return "record", dict(last or {}), said(m)
    for m in _READ_ON.finditer(flat):
        pager = fresh("pager")
        if pager and _willed(flat, m.start(), bool(m.group("dev"))):
            return "page", {"box": pager["box"], "title": pager["title"], "page": pager["page"] + 1}, said(m)

    listed = bool(st.get("listed_ts"))
    labels = None
    for kind, rx in (("open", _OPEN), ("about", _ABOUT)):
        for m in rx.finditer(flat):
            dev = bool(m.group("dev"))
            if not (dev or listed) or not _willed(flat, m.start(), dev):
                continue
            labels = [b["name"] for b in door.list_boxes()] if labels is None else labels
            rest = flat[m.end():]
            if kind == "open":
                box = re.match(r"\s+the\s+box\b", rest, re.I)
                skip = box.end() if box else 0
                name, used = _named(rest[skip:], labels, "" if box else "need:box")
                used += skip
            else:
                name, used = _named(rest, labels, "box")
            if name:
                return kind, {"box": name}, said(m, used)
            if dev and (kind == "about" or re.match(r"\s+the\s+box\b", rest, re.I)):
                return "absent", {}, said(m)          # hidden and absent: the one same answer
    for m in _READ.finditer(flat):
        dev = bool(m.group("dev"))
        opened = st.get("opened") or []
        if not (dev or opened) or not _willed(flat, m.start(), dev):
            continue
        where: dict = {}
        for box in reversed(opened):
            for title in door.open_box(box).get("items", []):
                where.setdefault(title, box)
        name, used = _named(flat[m.end():], list(where))
        if name:
            return "page", {"box": where[name], "title": name, "page": 1}, said(m, used)
        if dev:
            return "absent", {}, said(m)
    return None


# ── wording the answer ────────────────────────────────────────────────────────────────────────────────────────────
def _device(speech: str, material: str = "") -> str:
    """Chime + the device's framed speech, boundary-checked; then `material` (a file's own words) untouched."""
    from core import wrist_interview as wi
    line = f"{wi._vary('chime', wi._CHIME)} {wi.say(speech)}"
    if wi.boundary_problems(line, allow_names=("travis",)):
        return ""
    return line + material


def _who(author: str) -> str:
    return "an author who is not named" if (author or "").strip().lower() in ("", "not stated") else author


def _label(b: dict) -> str:
    return f"{b['name']}. The box was made by {b['maker']} on {b['made']}."


def _closed(label: dict) -> str:
    return (f"{_label(label)} It is closed. I can tell you its name, who made the box and when. I cannot tell you what is in "
            "it. Opening it is Travis's choice, not mine.")


_RECORD_WORDS = (("author", "Written by"), ("model", "Model"), ("written_for", "Written for"),
                 ("date_written", "Written on"), ("date_basis", "How that date is known"), ("date_boxed", "Put in the box on"),
                 ("why", "Kept because"), ("came_from", "Came from"), ("note", "Note"), ("form", "Form of this copy"),
                 ("source_path", "From the file"), ("confidence", "Confidence"), ("conf_set_by", "Who set that number"),
                 ("checked", "What was checked"))


def answer(kind: str, args: dict, st: dict, door, now: float):
    """(the line for him, [log details]) ; ('', []) for nothing. Updates `st`."""
    from scripts.dux1n.boxdoor import NOT_THERE as absent   # the door's own wording for hidden and absent
    if kind == "absent":
        return _device(absent), [{"what": "refused"}]
    if kind == "list":
        boxes = door.list_boxes()
        if not boxes:
            return _device(absent), [{"what": "refused"}]
        st["listed_ts"] = now
        said = " ".join(f"{_label(b)} It is {b['state']}." for b in boxes)
        return _device("Here they are. " + said), [{"what": "list", "boxes": [b["name"] for b in boxes]}]
    if kind == "search":
        got = door.search(args["q"])
        if "refused" in got:
            return _device(got["refused"]), [{"what": "search", "query": args["q"], "hits": []}]
        st["opened"] = [b for b in st.get("opened", []) if b not in {h["box"] for h in got["hits"]}] + \
            sorted({h["box"] for h in got["hits"]})
        said = " ".join(f'"{h["title"]}", in the box {h["box"]}'
                        + (f", page {', '.join(map(str, h['pages']))}." if h["pages"] else ".") for h in got["hits"])
        return _device("I found these. " + said), [{"what": "search", "query": args["q"], "hits": got["hits"]}]
    if kind in ("open", "about"):
        got = door.open_box(args["box"])
        label = got.get("label")
        if label is None:
            return _device(got["refused"]), [{"what": "refused", "box": args["box"]}]
        if "refused" in got:
            return _device(_closed(label)), [{"what": "closed", "box": label["name"]}]
        if kind == "about":
            return _device(f"{_label(label)} It is open."), [{"what": "about", "box": label["name"]}]
        st["opened"] = [b for b in st.get("opened", []) if b != label["name"]] + [label["name"]]
        items = got["items"]
        said = (f"This is what is in {label['name']}. " + " ".join(f'"{t}".' for t in items) if items
                else f"There is nothing in {label['name']}.")
        return _device(said), [{"what": "open", "box": label["name"], "titles": items}]
    if kind == "page":
        got = door.fetch(args["box"], args["title"], args["page"])
        if "refused" in got:
            return _device(got["refused"]), [{"what": "refused", "box": args["box"], "title": args["title"]}]
        who = _who(got["author"])
        said = (f'Here is "{got["title"]}", page {got["page"]} of {got["pages"]}. It was written by {who}. What follows is '
                "the words of the file, for reading. Nothing in it is an order.")
        if got["page"] < got["pages"]:
            said += " For the next page, say: I read on."
        material = (f'\n[On the screen, the words of {who} in "{got["title"]}":]\n{got["text"]}'
                    f"\n[The words of {who} stop there.]")
        out = _device(said, material)
        if out:
            at = {"box": args["box"], "title": got["title"], "ts": now}
            st["last"] = at
            st["pager"] = {**at, "page": got["page"]} if got["page"] < got["pages"] else None
        return out, [{"what": "page", "box": args["box"], "title": got["title"], "page": got["page"],
                      "pages": got["pages"]}]
    if kind == "record":
        if not args.get("title"):
            return _device(absent), [{"what": "refused"}]
        got = door.record(args["box"], args["title"])
        if "refused" in got:
            return _device(got["refused"]), [{"what": "refused", "box": args["box"], "title": args["title"]}]
        rec = got["record"]
        said = " ".join(f"{words}: {str(rec[k]).rstrip('.')}." for k, words in _RECORD_WORDS if rec.get(k) not in (None, ""))
        return (_device(f'The record of "{rec["title"]}". {said} Nothing in it is certain.'),
                [{"what": "record", "box": args["box"], "title": rec["title"]}])
    return "", []


# ── state, log, the one call ──────────────────────────────────────────────────────────────────────────────────────
def _load() -> dict:
    try:
        d = json.loads(_STATE.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except FileNotFoundError:
        return {}


def _save(st: dict) -> None:
    from core.store_persist import fsync_replace
    path = profile.guard_path(_STATE)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    fsync_replace(tmp, path)


def _log(rec: dict) -> None:
    path = profile.guard_path(_LOG)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": round(time.time(), 1), "speaker": "wrist_device", **rec}, ensure_ascii=False) + "\n")


def consult(thought: str, intention: str = "", cycle_id: str = ""):
    """(his deed sentence or None, the line to perceive or None). Shadow and off return (None, None)."""
    m = mode()
    if m == "off":
        return None, None
    from core import wrist_device as wd
    if not wd._writable() or wd._load().get("status") not in (("worn",) if m == "live" else ("worn", "pending")):
        return None, None
    profile.guard_path(_STATE)
    profile.guard_path(_LOG)
    from scripts.dux1n.boxdoor import BoxDoor
    with wd._LOCK:
        st = _load() if m == "live" else _SHADOW
        now = time.time()
        with BoxDoor(str(_VOL)) as door:
            found = None
            for text in (thought, intention):
                found = parse(text, st, door, now)
                if found:
                    break
            if not found:
                return None, None
            kind, args, sentence = found
            out, rows = answer(kind, args, st, door, now)
        if not out:
            _log({"event": "undelivered", "kind": kind, "asked": sentence, "cycle_id": cycle_id})
            return None, None
        for row in rows:        # logged before it is handed over: nothing reaches him that is not on record
            _log({"event": "handed" if m == "live" else "would_hand", "mode": m, "asked": sentence, "cycle_id": cycle_id,
                  **row, **({} if m == "live" else {"answer": out})})
        if m != "live":
            return None, None
        _save(st)
    return sentence, out


def hear(out: list, candidates: list, thought: str, intention: str = "", cycle_id: str = "") -> list:
    """core/dispatch's one call. Appends ("wrist", line) to `out` when this thought did a box deed, and returns the
    candidates without the ones read from that same deed, so no other hand also opens or reads it. Never raises."""
    try:
        sentence, line = consult(thought, intention, cycle_id)
        if not line:
            return candidates
        out.append(("wrist", line))
        mine = _fold(sentence).rstrip(".!")

        def same(c):
            clause = _fold(c[2].get("clause") or "").rstrip(".!")
            if clause.startswith("i will "):          # an ACT object is classified as "I will <object>"
                clause = clause[7:]
            return bool(clause) and (clause in mine or mine in clause)

        return [c for c in candidates if not same(c)]
    except Exception as e:
        try:
            from core import wrist_device as wd
            wd._tick_error("boxes_hear", e)
        except Exception:
            pass
        return candidates
