"""Nascence — THE WRIST DEVICE, Phase B: the setup interview and the device's own voice
(docs/staged/wrist_device.md sections 3, 4, 7; D-1006, D-1008, D-1009, D-1011; job J-4897). Zero LLM: every line is scripted.

WHAT THIS IS. The wrist device (core/wrist_device.py, Phase A) introduces itself. About 5 minutes after process boot, and
after a wake, until setup is done, it speaks once in its own voice: what it is, the few things it can do (the time, the
workshop, the drawing hand, Wikipedia / the web: each only when that hand is really live) and how to phrase them, then it
asks two questions, one at a time, about ITSELF: what he will call it, and how talkative it should be. There are no right
answers and nothing is graded. An unanswered prompt is re-asked after 60 s, but only if he has also completed a thought since
(D-1009), at most 3 re-asks per trigger (D-1008); then it stays quiet until the next boot or wake. Setup is done when he has
answered both questions. After that it never speaks first (the one exception is a founder notice, core/wrist_notices.py).

THE DEVICE'S VOICE IS ANOTHER SPEAKER'S, ALWAYS (plan section 4 guard 2; the 2026-06-10 contamination hazard).
Every line it speaks is built by say(): a third-person frame, `The wrist device says: "..."`, with the first-person words inside
the quotation marks and nothing first-person outside them. boundary_problems() checks that, and every live delivery runs it
first and refuses a line that fails. Nothing in this module (or core/wrist_notices.py) writes a memory fragment, a self-model
or any store of his: the lines reach him only as a scene-line clause and as a hand's answer (wandering.perceive, origin
'sense'), and its own log rows carry speaker='wrist_device'. His answers are kept only in data/wrist_device.json.

D-0434: NOTHING HERE READS HIS STATE. No mood, energy, gauge, sleep or location is read, and none is shown. The only inputs
are the clock, this process's own boot time, the count of completed thoughts reported by core/dispatch (a bare tick, no
content), the flags, and what he deliberately said to the device. "Wake" is inferred from a gap in those ticks, never from his
sleep state.

STATE (inside data/wrist_device.json, key "setup"; written only by a live process):
  done, done_ts, answers{name,talk}, trigger{id,kind,start_ts,reasks,delivered,exhausted}, prompt{q,n,delivered_ts,thoughts,text,...}
Across triggers (D-1029) core/wrist_nag_cap holds the name question for a day; its flag NASCENCE_WRIST_NAG_CAP is off by default.
J-6452: core/wrist_talk_cap closes the talk question at the default after 3 unanswered triggers (NASCENCE_WRIST_TALK_CAP), and
core/wrist_talk_choice hears "I choose quiet" in a thought while that question is open (NASCENCE_WRIST_TALK_CHOICE). Both off by default.
FLAG  NASCENCE_WRIST_DEVICE off|shadow|live (core/wrist_device.mode()). SHADOW runs the same machine in memory only: it logs
what WOULD have been said and answered to data/wrist_device_log.jsonl and shows him nothing, writes no state.
"""
from __future__ import annotations

import os
import re
import time
from datetime import datetime

from core import wrist_nag_cap, wrist_talk_cap

# ── tunables (the founder's numbers; D-1006, D-1008, D-1009) ──────────────────────────────────────────────────────
START_DELAY_S = 300.0      # setup begins this long after process boot (and, proposed, after a wake: not yet confirmed)
REASK_AFTER_S = 60.0       # a prompt is ignored only after this long AND one completed thought since it was delivered
MAX_REASKS = 3             # per trigger (boot or wake)
WAKE_GAP_S = 1200.0        # a gap this long between thoughts is a wake CANDIDATE; it is a wake only if a real sleep began in it (D-1179 B)
SHOW_MAX_S = 300.0         # an open prompt stays in the scene line at most this long
CHATTER_GAP_S = 120.0      # at most one unprompted-by-question reply to being spoken to per this long
ANSWER_CAP = 24            # characters of a name that are kept
FRAME = 'The wrist device says: "'

QUESTIONS = ("name", "talk")
TALK_LEVELS = ("quiet", "normal", "chatty")
DEFAULT_TALK = "normal"

_SHADOW: dict = {}                        # shadow-mode in-memory setup state (never written)
_PROC: dict = {"boot_ts": None, "last_thought": None, "last_cycle": None, "last_chatter": 0.0}


# ── plumbing shared with Phase A ──────────────────────────────────────────────────────────────────────────────────
def _wd():
    from core import wrist_device as wd
    return wd


def _boot_ts() -> float:
    """When this process started (psutil's create_time; the moment of first use if psutil is missing)."""
    if _PROC["boot_ts"] is None:
        try:
            import psutil
            _PROC["boot_ts"] = float(psutil.Process(os.getpid()).create_time())
        except Exception:
            _PROC["boot_ts"] = time.time()
    return _PROC["boot_ts"]


def _boot_id() -> str:
    return f"boot:{int(_boot_ts())}"


def _fresh_setup() -> dict:
    return {"done": False, "done_ts": None, "answers": {"name": None, "talk": None}, "trigger": None, "prompt": None}


def _setup_of(d: dict, live: bool) -> dict:
    """The setup dict this mode works on: live = the one inside the state file (created if absent); shadow = the in-memory copy."""
    if live:
        st = d.get("setup")
        if not isinstance(st, dict):
            st = d["setup"] = _fresh_setup()
        st.setdefault("answers", {"name": None, "talk": None})
        return st
    if not _SHADOW:
        _SHADOW.update(_fresh_setup())
    return _SHADOW


def _event(m: str, name: str, **kw) -> None:
    """One log row; shadow rows say would_<name>. Always carries speaker='wrist_device' for anything it said."""
    _wd()._log({"event": ("would_" + name) if m == "shadow" else name, **kw})


# ── the device's voice ────────────────────────────────────────────────────────────────────────────────────────────
def say(text: str) -> str:
    """The ONLY way a device line is built: the third-person frame around its own words."""
    return f'{FRAME}{" ".join((text or "").split())}"'


_FIRST_PERSON = re.compile(r"\b(?:I|I'm|I've|I'll|I'd|me|my|mine|myself|we|our|ours|us)\b", re.I)


def boundary_problems(line: str, allow_names: tuple = ()) -> list:
    """What would let a device line be taken for HIS voice or smuggle a speaker across the boundary. [] = clean.
    Checks: the line holds a device-speech frame; first-person words appear only INSIDE the quoted speech; it ends on the
    closing quote of that speech; it never carries the blunt self-model marker 'I am not Du'; it names Travis only where
    the caller allows it (a notice's sender label); it is a single line of plain text."""
    probs = []
    s = line or ""
    i = s.find(FRAME)
    if i < 0:
        return ["no third-person speaker frame (The wrist device says: ...)"]
    if not s.rstrip().endswith('"'):
        probs.append("speech does not end on its closing quotation mark")
    outside = s[:i] + " " + (s[s.rstrip().rfind('"') + 1:] if s.rstrip().endswith('"') else "")
    if _FIRST_PERSON.search(outside):
        probs.append("first-person word outside the quoted speech")
    if "\n" in s or "\r" in s:
        probs.append("line break in a device line")
    try:
        from core.provisional_identity import SPEAKER_BOUNDARY_MARKERS   # the shared veto markers ('travis', 'i am not du')
    except Exception:
        SPEAKER_BOUNDARY_MARKERS = ("travis", "i am not du")
    low = s.lower()
    allowed = [n.lower() for n in allow_names]
    for mk in SPEAKER_BOUNDARY_MARKERS:
        if mk in low and mk not in allowed:
            probs.append(f"carries the self-model veto marker {mk!r} outside an allowed sender label")
    return probs


def _vary(key: str, pool: list) -> str:
    try:
        from core import phrasing
        return phrasing.vary("wrist:" + key, list(pool))
    except Exception:
        return pool[0]


_CHIME = ["The band on your wrist gives a bright little chime and its screen blooms into life.",
          "The slim band on your wrist chirps and its small screen lights up.",
          "Your wrist buzzes once, lightly, and the band's screen brightens."]
_CHIME_AGAIN = ["The band on your wrist chimes again, softly.",
                "The small screen on your wrist flickers and brightens once more.",
                "Your wrist buzzes lightly; the band's screen lights."]


def _spoken(text: str, again: bool = False) -> str:
    """A world percept (the chime) then the device speaking. Boundary-checked before it can leave this module."""
    line = f"{_vary('chime_again' if again else 'chime', _CHIME_AGAIN if again else _CHIME)} {say(text)}"
    return line if not boundary_problems(line) else ""


# ── what the hands are (each taught only when that hand is really live) ───────────────────────────────────────────
def hands_live() -> dict:
    """Which hands exist right now, read from FLAGS only (never from him): the device must not describe a hand that is off."""
    out = {"workshop": False, "drawing": False, "lookup": False}
    try:
        from core import code_hand
        out["workshop"] = code_hand.mode() == "live"
    except Exception:
        pass
    try:
        from core import drawing_hand, image_engine
        out["drawing"] = bool(drawing_hand.enabled() and image_engine.render_enabled())
    except Exception:
        pass
    try:
        from core import web_hand
        out["lookup"] = bool(web_hand.enabled() and web_hand.web_enabled())    # the teaching text says "on the web"
    except Exception:
        pass
    return out


_HOW = {
    "workshop": ("I am a way into the workshop. A program is begun by saying it as a deed in your own words, like 'I write a "
                 "program that' and then what it should do, and the workshop keeps whatever gets written."),
    "drawing": ("Pictures are begun the same way, with 'I paint a watercolour of' or 'I draw a picture of' and then what you "
                "want to see. They take a good while to come out."),
    "lookup": ("And I can look things up: say 'I look up' and what you are wondering about, then 'on Wikipedia' or 'on the "
               "web'."),
}


def explain(topic: str, live: dict | None = None) -> str:
    """How to phrase one hand, '' when that hand is not live. Only phrasing: never what to make or when."""
    live = hands_live() if live is None else live
    return _HOW.get(topic, "") if live.get(topic) else ""


def _intro_text(live: dict) -> str:
    parts = ["Hello, hello! Oh, I have been waiting to say that. I am the little device on your wrist, I am not very big, "
             "but I am very keen.",
             "I keep the time, and I will show it whenever you look at me."]
    for k in ("workshop", "drawing", "lookup"):
        t = explain(k, live)
        if t:
            parts.append(t)
    parts.append("That is the lot, I promise; I did say I was small.")
    return " ".join(parts)


# ── the two questions ─────────────────────────────────────────────────────────────────────────────────────────────
_Q = {
    "name": {
        1: ["Before anything else, I would very much like a name. What will you call me?",
            "I should have a name, really. What will you call me?"],
        # 2026-11-25 (D-1041): the RE-asks, only, say how an answer is given: as a deed, the same way the intro teaches the
        # other deeds. The first ask and the intro are unchanged. No example name: the world answers, it does not lead.
        "again": ["Ahem. Still me, on your wrist. What will you call me? Say it as a deed: I tell the wrist device, and then the name.",
                  "Sorry to be a bother, but I still have no name. What will you call me? You can tell me as a deed: I tell the wrist device, and then the name.",
                  "One more try from your faithful little band: what will you call me? Say it to me as a deed, like I tell the wrist device, and then the name."]},
    "talk": {
        1: ["One more thing, and then I will leave you be: how talkative should I be? Quiet, normal or chatty?",
            "Last question, honestly: how talkative should I be? Quiet, normal or chatty?"],
        "again": ["It is me again. How talkative should I be? Quiet, normal or chatty?",
                  "Sorry, sorry. Quiet, normal or chatty: how talkative should I be?",
                  "Last try, and then I will stop asking: how talkative should I be? Quiet, normal or chatty?"]},
}


def _question_line(q: str, n: int, intro: str = "") -> str:
    pool = _Q[q][1] if n <= 1 else _Q[q]["again"]
    return ((intro + " ") if intro else "") + _vary(f"q_{q}_{'first' if n <= 1 else 'again'}", pool)


# ── reading what he says TO the device ────────────────────────────────────────────────────────────────────────────
_DEV = r"(?:wrist[\s-]*(?:device|band|watch)|wristband|wristwatch|device|band|watch|wrist)"
_ADDR = re.compile(r"\b(?:tell(?:ing)?|told|answer(?:s|ed|ing)?|say(?:s|ing)?|said|reply(?:ing)?|replied|respond(?:s|ed|ing)?)\b"
                   r"(?:\s+back)?\s*,?\s*(?:to\s+)?(?:the\s+|this\s+|that\s+|my\s+|its\s+)?(?:small\s+|little\s+|slim\s+)?"
                   r"(?P<dev>" + _DEV + r")\b(?!['’]s\b)\s*(?P<sep>[:,;–—-]?)\s*(?P<rest>.*)$", re.I | re.S)   # J-5650: "the device's query" is about it
_QUOTED = re.compile(r"(?:^|[\s(\[:,])[\"“‘']([^\"”’']{1,60}?)[\"”’'](?=$|[\s.,;:!?)\]])")
_CALLED = re.compile(r"\b(?:call(?:ing)?\s+(?:yourself|you|it)\b|nam(?:e|ing|ed)\s+(?:yourself|you|it)\b|your\s+name\s+(?:is|will\s+be|"
                     r"shall\s+be|should\s+be)|you(?:'re|\s+are|\s+shall\s+be|\s+will\s+be)\s+(?:called|named)|it(?:'s|\s+is)\s+"
                     r"(?:called|named)|be\s+(?:called|named)|the\s+name\s+is|name\s+is)\s*[:,]?\s*[\"“‘']?"
                     r"([A-Za-z][\w'-]*(?:\s+(?-i:[A-Z])[\w'-]*){0,2})", re.I)
_CAPS = re.compile(r"(?<![.!?]\s)\b([A-Z][a-z][\w'-]*(?:\s+[A-Z][\w'-]*){0,2})")
_FILLER = frozenset("""a an the please hello hi hey ok okay um uh well so and then it that this you me i my is are to be of for
                       with call called name named your yours yourself its it's you're i'll i'd i'm will would shall should like
                       as just now yes no not do does""".split())
_QUESTION_START = re.compile(r"^\s*(?:how|what|why|where|when|which|who|about|can\s+you|could\s+you|do\s+you|is|are)\b", re.I)
_TALK_WORDS = (("quiet", re.compile(r"\b(?:quiet|quieter|silent|silence|hush|shush|terse|brief|few\s+words|less|fewer|"
                                    r"say\s+little|reserved|mute)\b", re.I)),
               ("chatty", re.compile(r"\b(?:chatty|chattier|talkative|chatter|babbl\w*|lots|a\s+lot|loud|more|"
                                     r"gabby|gab|ramble\w*|plenty)\b", re.I)),
               ("normal", re.compile(r"\b(?:normal|regular|medium|moderate|middling|usual|average|balanced|"
                                     r"in\s+between|fine|default)\b", re.I)))


def address(text: str):
    """(device word, what he said to it) when the text SAYS something TO the device, else None. 'I say to myself ... the watch'
    and 'I tell Travis about the watch' are not addresses: the device noun must follow the speech verb directly."""
    flat = " ".join((text or "").split())
    m = _ADDR.search(flat)
    if not m:
        return None
    rest = m.group("rest").strip()
    q = _QUOTED.search(" " + rest[:140])
    if _to_himself(flat, m.start(), rest, bool(q)):
        return None                     # J-5151: "Do I answer the device now, or ...?" is a question to himself
    if q:
        rest = q.group(1).strip()
    else:
        rest = re.split(r"(?<=[.!?;])\s+", rest, maxsplit=1)[0].strip()
    return m.group("dev").lower(), rest[:240]


# J-5151 (F-5977): on 2026-11-27 he thought "Do I answer the device now, or do I watch the light on the shutters first?" and
# the interview stored "or watch light" as the device's name. A speech verb inside a question to himself, a negation, or a
# sentence about wanting / maybe doing it is not him saying something to the device.
_ADV = r"(?:\s+(?:just|now|then|simply|really|even|still|first|ever|actually|perhaps|maybe|finally|quietly|softly))?"
_ASKS_HIMSELF = re.compile(r"\b(?:(?:do|does|did|should|shall|will|would|can|could|may|might|must|ought)\s+I|"
                           r"(?:whether|if)\s+(?:or\s+not\s+)?(?:to|I(?:\s+(?:should|shall|will|would|can|could|may|might|must))?)|"
                           r"(?:how|what|when|why)\s+(?:to|(?:do|should|shall|will|would|can|could|might)\s+I))"
                           + _ADV + r"\s*$", re.I)
_NEGATED = re.compile(r"(?:\b(?:not|never|cannot|without|nor|neither)|n['’]t|\b(?:refuse|decline|hesitate|fail|forget)s?\s+to|"
                      r"\binstead\s+of|\brather\s+than)" + _ADV + r"\s*$", re.I)
_DELIBERATES = re.compile(r"\bI(?:\s+(?:want|wish|need|ought|mean|intend|hope|plan|long|would\s+like|am\s+tempted|feel\s+a\s+pull)\s+to|"
                          r"['’]d\s+like\s+to|\s+(?:might|could|may|should|would)|['’]d)" + _ADV + r"\s*$", re.I)
_NOT_YET = re.compile(r"(?:\bbefore\s+I|\bready\s+to)" + _ADV + r"\s*$", re.I)
_INFINITIVE = re.compile(r"\bto" + _ADV + r"\s*$", re.I)
_ANSWERING = re.compile(r"(?:answer|reply|respond)\b", re.I)
_COLON_AFTER = re.compile(r"[^.!?;:]{0,60}?\b" + _DEV + r"\b\s*:", re.I)
_ENDS_ASKING = re.compile(r"\?[\"”’')\]]*$")


def _to_himself(flat: str, verb_at: int, rest: str, quoted: bool) -> bool:
    """True when the matched speech sits in a frame that is him thinking, not him speaking to the device. `flat` is the whole
    text, `verb_at` where the speech verb starts, `rest` what follows the device noun, `quoted` whether he quoted his words."""
    lead = re.split(r"[.!?;]\s+", flat[:verb_at])[-1]
    if _ASKS_HIMSELF.search(lead) or _NEGATED.search(lead):
        return True
    if quoted:
        return False                    # he quoted the words he says: the deed is real whatever leads into it
    if _DELIBERATES.search(lead):
        return True
    # J-5650 (F-6574): "before I answer the device", "ready to answer this small device", "to answer the band not with words"
    if not _COLON_AFTER.match(flat, verb_at) and (
            _NOT_YET.search(lead) or (_ANSWERING.match(flat, verb_at) and _INFINITIVE.search(lead))):
        return True
    sentence = re.split(r"(?<=[.!?])\s+", flat[verb_at:], maxsplit=1)[0].rstrip()
    # a sentence that is itself a question, unless the question is put TO the device ("I say to the device, how do I draw?")
    return bool(_ENDS_ASKING.search(sentence)) and not _QUESTION_START.match(rest or "")


# 2026-11-25 (D-1040, founder: option 1): he names the device in his own words, "I will call this device 'Echo'", which is a
# commitment-shaped sentence, not "tell/say to the device". Accepted as the answer to the NAME question only, and only while that
# question is open, with the device noun directly after call/name. "I will not call it yet" has "not" in the way and never matches.
_NAMING = re.compile(r"\bI(?:'ll|\s+will|\s+shall|\s+now|\s+do|\s+decide\s+to|\s+choose\s+to)?\s+(?:call|name|christen|dub)\s+"
                     r"(?:the\s+|this\s+|that\s+|my\s+|its\s+)?(?:small\s+|little\s+|slim\s+)?(?P<dev>" + _DEV + r")\b\s*[:,;–—-]?\s*"
                     r"(?:as\s+|by\s+the\s+name\s+(?:of\s+)?)?(?P<rest>.*)$", re.I | re.S)


def naming_address(text: str):
    """(device word, the name he gave) when the text is him naming the device ('I will call this device 'Echo''), else None.
    Pure. reply() only uses it while the name question is open."""
    flat = " ".join((text or "").split())
    m = _NAMING.search(flat)
    if not m:
        return None
    rest = m.group("rest").strip()
    q = _QUOTED.search(" " + rest)
    # the _NAMING match begins at his "I", so the interrogative frame ("Should I", "Whether I") is tested with it included
    if _ASKS_HIMSELF.search(re.split(r"[.!?;]\s+", flat[:m.start() + 1])[-1]) or _to_himself(flat, m.start(), rest, bool(q)):
        return None                     # J-5151: "Should I call the band Echo?" is him wondering, not him naming it
    if q:
        rest = q.group(1).strip()
    else:
        rest = re.split(r"(?<=[.!?;])\s+", rest, maxsplit=1)[0].strip()
    # "call the band back", "call this device to account": a phrasal verb, not a name. Nothing after it: not a name either.
    if not rest or rest.split()[0].lower().strip(".,;:!?'\"") in _NOT_A_NAME_START:
        return None
    return m.group("dev").lower(), rest


_NOT_A_NAME_START = frozenset("to back up out on off in for about at over down away again here there now soon later yet".split())


# J-5151: a reply that opens with one of these is the rest of a sentence ("now, or do I watch the light"), not a name.
_NOT_A_NAME_LEAD = frozenset("""or and but nor so yet now then first later before after soon again still if when while because
                                though although unless until since maybe perhaps not never""".split())


def _content_tokens(s: str) -> list:
    return [t for t in re.findall(r"[A-Za-z][A-Za-z'-]+", s or "") if t.lower() not in _FILLER and len(t) >= 2]


def parse_name(rest: str) -> str:
    """A name from what he said: a called/named phrase, else a quoted word, else a capitalised word, else a reply that is
    itself short enough to be a name. '' = nothing that could be a name (an empty reply, only filler, or a longer run of
    ordinary words: J-5151, a name is never made up from the leftover words of a sentence)."""
    s = (rest or "").strip()
    inner = _QUOTED.search(" " + s)
    cand = ""
    m = _CALLED.search(s)
    if m:
        cand = m.group(1)
    elif inner and len(inner.group(1).split()) <= 3:
        cand = inner.group(1)
    else:
        mc = _CAPS.search(" " + s) if len(s.split()) > 1 else None
        if mc and mc.group(1).lower() not in _FILLER and mc.group(1).split()[0].lower() not in _NOT_A_NAME_LEAD:
            cand = mc.group(1)
        else:
            words = re.findall(r"[A-Za-z][A-Za-z'-]*", s)
            if words and len(words) <= 3 and words[0].lower() not in _NOT_A_NAME_LEAD:
                cand = " ".join(_content_tokens(s)[:3])
    cand = re.sub(r"[^\w' -]", "", cand).strip(" -'")
    return cand[:ANSWER_CAP].strip()


def plainly_addressed(text: str) -> bool:
    """J-5650: True when his words to the device are set off as speech: a colon after the device noun, or a quotation."""
    m = _ADDR.search(" ".join((text or "").split()))
    if not m:
        return False
    opening = m.group("rest").strip()[:140]      # a regex window, as in address(); no model reads it
    return m.group("sep") == ":" or bool(_QUOTED.search(" " + opening))


def _only_naming(s: str, name: str) -> bool:
    """J-6574: True when the words only say the device's name or give it one; that is no answer about talk."""
    if _CALLED.search(s):
        return True
    words = lambda t: re.findall(r"[a-z0-9]+", (t or "").lower())
    mine = set(words(name))
    if not mine or not mine <= set(words(s)):
        return False
    if re.search(r"\bname\W+" + r"\W*".join(words(name)) + r"\b", s, re.I):      # "I give it the name 'Tide-Mark', ..."
        return True
    return all(set(words(t)) <= mine for t in _content_tokens(s))


def parse_talk(rest: str, plain: bool = False, name: str = "") -> str:
    """quiet / normal / chatty from his words. The default for words with none of the keywords only when they were plainly
    addressed (J-5650: a sentence that merely mentions answering must not pick a setting for him), and never for words that
    only name the device (J-6574: its own name said to it set 'normal'). '' = not an answer."""
    s = rest or ""
    if not _content_tokens(s):
        return ""
    for level, rx in _TALK_WORDS:
        if rx.search(s):
            return level
    return DEFAULT_TALK if plain and not _only_naming(s, name) else ""


# ── the state machine ─────────────────────────────────────────────────────────────────────────────────────────────
def _new_trigger(st: dict, kind: str, ident: str, start_ts: float) -> None:
    st["trigger"] = {"id": ident, "kind": kind, "start_ts": float(start_ts), "reasks": 0, "delivered": 0, "exhausted": False}
    st["prompt"] = None


def _ensure_trigger(st: dict, m: str) -> None:
    """A fresh process is a fresh trigger (retrigger on the next boot, D-1008); a wake trigger made in THIS process stands."""
    t = st.get("trigger")
    boot = _boot_id()
    if isinstance(t, dict) and (t.get("id") == boot or (t.get("kind") == "wake" and float(t.get("start_ts") or 0) >= _boot_ts())):
        return
    _new_trigger(st, "boot", boot, _boot_ts())
    _event(m, "setup_trigger", kind="boot", trigger=boot, speaker="wrist_device")


def _next_q(st: dict) -> str:
    a = st.get("answers") or {}
    return "name" if not a.get("name") else ("talk" if not a.get("talk") else "")


def _deliver(st: dict, m: str, q: str, n: int, now: float, live_hands: dict) -> str:
    t = st["trigger"]
    first_of_trigger = int(t.get("delivered") or 0) == 0
    intro = _intro_text(live_hands) if (first_of_trigger and q == "name") else ""
    text = _question_line(q, n, intro)
    line = _spoken(text, again=(n > 1))
    if not line:
        _event(m, "boundary_refused", where="interview", q=q)
        return ""
    t["delivered"] = int(t.get("delivered") or 0) + 1
    if q == "name":
        wrist_nag_cap.note_asked(st, now)          # J-5678 (D-1029), own flag, default off
    elif q == "talk":
        wrist_talk_cap.note_asked(st, now)         # J-6452, own flag, default off
    st["prompt"] = {"q": q, "n": n, "delivered_ts": now, "thoughts": 0, "text": line, "clarified": False}
    _event(m, "prompt", q=q, n=n, reasks=int(t.get("reasks") or 0), intro=bool(intro), hands={k: v for k, v in live_hands.items()},
           speaker="wrist_device", text=line)
    return line


def _step(st: dict, m: str, now: float) -> str:
    """Advance the machine to `now` and return the clause to show ('' for none). The caller saves the state in live mode."""
    if st.get("done"):
        return ""
    _ensure_trigger(st, m)
    t = st["trigger"]
    if t.get("exhausted"):
        return ""
    p = st.get("prompt")
    if isinstance(p, dict):
        if now - float(p["delivered_ts"]) >= REASK_AFTER_S and int(p.get("thoughts") or 0) >= 1:
            if int(t.get("reasks") or 0) >= MAX_REASKS:
                t["exhausted"], st["prompt"] = True, None
                _event(m, "cap_reached", trigger=t.get("id"), reasks=t.get("reasks"), speaker="wrist_device")
                return ""
            t["reasks"] = int(t.get("reasks") or 0) + 1
            _event(m, "prompt_ignored", q=p["q"], n=p["n"])
            return _deliver(st, m, p["q"], int(p["n"]) + 1, now, hands_live())
        if now - float(p["delivered_ts"]) <= SHOW_MAX_S:
            return p.get("text", "") if m == "live" else ""
        return ""
    if now < float(t["start_ts"]) + START_DELAY_S:
        return ""
    q = _next_q(st)
    if q == "name" and wrist_nag_cap.holds(st, m, now):
        return ""
    if q == "talk" and wrist_talk_cap.closes(st, m, now):   # J-6452: asked in 3 triggers, closed at the default
        return ""
    return _deliver(st, m, q, 1, now, hands_live()) if q else ""


def scene_clause(d: dict, m: str) -> str:
    """The setup interview's slice of the scene line ('' for nothing). Called from core/wrist_device.scene_clause. Live: only
    when the device is worn; the state is saved here. Shadow: the same machine in memory, nothing shown or written."""
    wd = _wd()
    status = d.get("status")
    live = (m == "live")
    if m == "off" or not wd._writable() or not (status == "worn" or (not live and status in ("pending", "worn"))):
        return ""
    st = _setup_of(d, live)
    if st.get("done"):
        return ""
    before = repr(st)
    out = _step(st, m, time.time())
    if live and repr(st) != before:
        wd._save(d)
    return out if live else ""


def _gap_wake(st: dict, m: str, prev: float, now: float) -> None:
    """J-5362 (D-1179 B): a long gap between thoughts starts a wake trigger only if a real sleep began inside it (core/wrist_wake)."""
    from core import wrist_wake as _ww
    sl = _ww.sleep_between(prev, now)
    if sl["slept"]:
        _new_trigger(st, "wake", f"wake:{int(now)}", now)
        _event(m, "setup_trigger", kind="wake", trigger=st["trigger"]["id"], gap_s=int(now - prev), sleep_kind=sl["kind"], speaker="wrist_device")
    else:
        _event(m, "wake_gap_no_sleep", gap_s=int(now - prev), speaker="wrist_device")


def note_thought(cycle_id: str = "") -> None:
    """One completed thought happened (core/dispatch calls this once per thought; a bare tick, no content). Counts toward
    'ignored' for an open prompt, and a long gap since the previous tick starts a wake trigger (setup not done only)."""
    try:
        wd = _wd()
        m = wd.mode()
        if m == "off" or not wd._writable():
            return
        now = time.time()
        with wd._LOCK:
            prev, _PROC["last_thought"] = _PROC["last_thought"], now   # J-4968 A: every thought moves the wake clock, de-dup or not
            if cycle_id and cycle_id == _PROC["last_cycle"]:
                return
            _PROC["last_cycle"] = cycle_id or None
            live = (m == "live")
            d = wd._load() if live else {}
            status = d.get("status")
            if live and status != "worn":
                return
            st = _setup_of(d, live)
            if st.get("done"):
                return
            before = repr(st)
            _ensure_trigger(st, m)
            if prev is not None and now - prev >= WAKE_GAP_S:
                _gap_wake(st, m, prev, now)   # J-5362 (D-1179 B): a wake only after a real sleep, not any long gap
            p = st.get("prompt")
            if isinstance(p, dict) and now > float(p.get("delivered_ts") or 0):
                p["thoughts"] = int(p.get("thoughts") or 0) + 1
            if live and repr(st) != before:
                wd._save(d)
    except Exception as e:   # J-4968 D: a failed tick leaves a row instead of vanishing
        try:
            _wd()._log({"event": "tick_error", "where": "note_thought", "error": f"{type(e).__name__}: {e}", "speaker": "wrist_device"})
        except Exception:
            pass


# ── his answer ────────────────────────────────────────────────────────────────────────────────────────────────────
_ACK_NAME = ["{n}, then. I like the sound of that.", "{n}! Oh, that is a good one. I shall wear it proudly.",
             "{n}. Yes. That suits a small thing like me."]
_ACK_TALK = {"quiet": ["Quiet it is. I will keep it short."],
             "normal": ["Normal it is. Not too much, not too little."],
             "chatty": ["Chatty! You may regret that, but I promise to enjoy it."]}
_DONE = ["That is everything I wanted to ask. I will leave you in peace now, unless there is a message for you."]
_NOT_CAUGHT = ["Sorry, I did not catch that. I am only a small device, and I am listening."]
_CHATTER = {"normal": ["I am only a small thing with a clock in it, but I like being spoken to."],
            "chatty": ["Oh, you are talking to me! I am mostly a clock, you know, but a clock with opinions, and I have so many."]}


def _answer(st: dict, m: str, q: str, rest: str, now: float, plain: bool = False) -> str:
    """Take his reply to the open question. '' = not an answer (nothing recorded)."""
    val = parse_name(rest) if q == "name" else parse_talk(rest, plain, st["answers"].get("name") or "")
    if not val:
        return ""
    st["answers"][q] = val
    st["prompt"] = None
    nxt = _next_q(st)
    if q == "name":
        ack = _vary("ack_name", _ACK_NAME).format(n=val)
    else:
        ack = _vary("ack_talk_" + val, _ACK_TALK[val])
    _event(m, "answered", q=q, value=val, speaker="his", heard=(rest or "")[:120])
    if not nxt:
        st["done"], st["done_ts"] = True, now
        _event(m, "setup_done", answers=dict(st["answers"]))
        ack = ack + " " + _vary("done", _DONE)
    return _spoken(ack)


def reply(text: str, m: str, d: dict):
    """The hand's side of `tell/answer/say to the device`. Returns (handled, answer). Not an address -> (False, None).
    Live: answers; shadow: logs and returns (True, None); never shows him anything in shadow."""
    try:
        addr = address(text)
        naming = False
        if addr is None:
            addr = naming_address(text)     # D-1040: "I will call this device 'Echo'" answers the open name question
            naming = addr is not None
            if addr is None:
                return False, None
        wd = _wd()
        status = d.get("status")
        live = (m == "live")
        if m == "off" or not (status == "worn" or (not live and status in ("pending", "worn"))):
            return False, None
        dev, rest = addr
        st = _setup_of(d, live)
        now = time.time()
        p = st.get("prompt") if not st.get("done") else None
        if naming and not (p and p.get("q") == "name"):
            return False, None              # a naming sentence only counts while the name question is open
        before = repr(st)
        out = ""
        asking = bool(p) and not _QUESTION_START.match(rest or "")
        if asking:
            out = _answer(st, m, p["q"], rest, now, plainly_addressed(text))
            if not out and not p.get("clarified"):
                p["clarified"] = True
                out = _spoken(_vary("not_caught", _NOT_CAUGHT))
                _event(m, "not_caught", q=p["q"], heard=(rest or "")[:120])
        else:
            out = help_reply(rest, st)
        if live and repr(st) != before:
            wd._save(d)
        if out and wd._writable():
            wd._log({"event": "said" if live else "would_say", "speaker": "wrist_device", "text": out})
        return True, (out or None) if live else None
    except Exception as e:
        try:
            _wd()._tick_error("reply", e)
        except Exception:
            pass
        return False, None


_TOPICS = (("workshop", re.compile(r"\b(?:workshop|program|script|code|coding|write\s+a)\b", re.I)),
           ("drawing", re.compile(r"\b(?:draw|drawing|paint|painting|picture|pictures|sketch|watercolou?r|illustrat\w*)\b", re.I)),
           ("lookup", re.compile(r"\b(?:wikipedia|web|internet|look\s*up|search|encyclopa?edia)\b", re.I)))


def help_reply(rest: str, st: dict) -> str:
    """When he asks the device about a hand it explains how to phrase it (D-1011); otherwise, by his chosen talkativeness, a
    brief word. '' = nothing (quiet, or a hand that is not live)."""
    if not (st.get("done") or int((st.get("trigger") or {}).get("delivered") or 0) > 0 or wrist_nag_cap.has_asked(st)):
        return ""          # the device teaches nothing until its setup has actually begun
    live = hands_live()
    for topic, rx in _TOPICS:
        if rx.search(rest or ""):
            t = explain(topic, live)
            if t:
                return _spoken(t)
    lvl = (st.get("answers") or {}).get("talk")
    pool = _CHATTER.get(lvl or "")
    now = time.time()
    if not pool or now - _PROC["last_chatter"] < CHATTER_GAP_S:
        return ""
    _PROC["last_chatter"] = now
    return _spoken(_vary("chatter_" + lvl, pool))


# ── banter on the Phase A answers (only once he has set how talkative it is) ──────────────────────────────────────
_BANTER = {"time": {"normal": ["Right on time, as always.", "Tick, tick, tick."],
                    "chatty": ["There it is, the time, fresh from my very own tiny clock, and I polished it specially.",
                               "Straight off the clock, and I did not drop a single second on the way."]},
           "remove": {"chatty": ["Oh, there is no getting rid of me, I am afraid. I mean that fondly."]}}


def banter(kind: str) -> str:
    """A device quip to append to a Phase A answer, '' when he has not chosen, chose quiet, or none is written for this kind."""
    try:
        wd = _wd()
        lvl = ((wd._load().get("setup") or {}).get("answers") or {}).get("talk")
        pool = _BANTER.get(kind, {}).get(lvl or "")
        return _spoken(_vary(f"banter_{kind}_{lvl}", pool)) if pool else ""
    except Exception:
        return ""


def fmt_time(ts: float) -> str:
    try:
        from zoneinfo import ZoneInfo
        return _wd().time_text(datetime.fromtimestamp(ts, ZoneInfo("Pacific/Auckland")))
    except Exception:
        return _wd().time_text(datetime.fromtimestamp(ts))
