"""Record-built prompts, P1 (J-6138, docs/staged/record_built_prompts.md section 3): the pieces a factory shares.

Lab only: nothing in core/ or nodes/ imports this, and it makes no model call. Over the DuX1 N1 lab volumes
(scripts/dux1n):

- wording: one link type's registry entry gives the choices in the prompt, the answer schema and the validator.
  Each verdict's gloss is data on the link type (`body["glosses"]`), so a line can be swapped without code.
  A gloss names the link's ends by role: `{from}`, `{to}` become that call's handles.
- handles: a table valid for one call. The real ids never go into the prompt.
- renderer: every record whole into text, or refused. Nothing here shortens anything.
- parser: a verdict word from the vocabulary and a whole why, or unreadable with the reason. No guessing.
- records: the call record (written before the answer is parsed), the link (if new) and one reading.

The frame wording of a prompt (who is reading, what for) belongs to the factory and is passed in as `intro`.
"""
import hashlib
import json
import re
from collections import namedtuple

from scripts.dux1n import model as M

UNREADABLE = "unreadable"          # a reading's verdict when the answer did not parse; never offered to the model
CALL_T = "CALL/1"

BEARING = "BEARS_ON/1"
# The night pair reading's words (D-1474: each link type keeps its own list). Wording as run in J-5952 P0.
BEARING_GLOSSES = {
    "for": "if {from} is right, {to} holds (or {to}'s leaning is right); {from} gives a reason to believe {to}",
    "against": "if {from} is right, {to} is false or weaker; {from} conflicts with {to} about the same thing (an "
               "opposite side of some other point, or the same subject with a different emphasis, is not against)",
    "partly": "{from} bears on {to} in part, or in some other way, which I say in the why",
    "does_not_bear": "{from} does not bear on {to}, even if both are about a similar subject",
    "unclear": "I cannot tell from these two texts",
}

Answer = namedtuple("Answer", "verdict why error raw")


# ---------------------------------------------------------------- registry to wording

def bearing_type(glosses=None):
    """The BEARS_ON/1 registry block. `glosses` replaces the lines it names and keeps the rest."""
    unknown = set(glosses or ()) - set(BEARING_GLOSSES)
    if unknown:
        raise ValueError("no such verdict: %s" % sorted(unknown))
    rec = M.link_type_block("BEARS_ON", verdicts=[UNREADABLE], lab_only=True)
    rec["body"]["glosses"] = dict(BEARING_GLOSSES, **(glosses or {}))
    return rec


def vocabulary(reg, t):
    """The words a model may answer with for link type `t`."""
    if reg.get(t) is None:
        raise ValueError("link type %s is not in the registry" % t)
    return [w for w in reg.verdicts(t) if w != UNREADABLE]


def _by_role(text, by_role):
    for role, handle in by_role.items():
        text = text.replace("{%s}" % role, handle)
    return text


def choice_lines(reg, t, by_role):
    words = vocabulary(reg, t)
    glosses = reg.get(t).get("glosses") or {}
    missing = [w for w in words if w not in glosses]
    if missing:
        raise ValueError("%s has no gloss for %s" % (t, missing))
    return "\n".join("%s: %s" % (w, _by_role(glosses[w], by_role)) for w in words)


def reply_shape(words):
    return ("I reply in exactly this shape and nothing else:\nverdict: <one of %s>\n"
            "why: <my reason, as long as it needs to be>" % ", ".join(words))


def answer_schema(reg, t):
    """The same vocabulary as a JSON schema, for a server that forces the form (the 26B lane, with thinking off)."""
    return {"type": "object", "properties": {"verdict": {"type": "string", "enum": vocabulary(reg, t)},
                                             "why": {"type": "string"}},
            "required": ["verdict", "why"], "additionalProperties": False}


# ---------------------------------------------------------------- the per-call handle table

def _letters(n):
    """0 -> A, 25 -> Z, 26 -> AA."""
    s = ""
    n += 1
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


class Handles:
    """Short names for the records of one call. Make a new one for every call."""

    def __init__(self):
        self._ids = {}                  # handle -> id
        self._of = {}                   # id -> handle
        self._revs = {}                 # id -> revision rendered

    def add(self, rec):
        rid, rev = rec["id"], rec["rev"]
        if rid in self._of:
            if self._revs[rid] != rev:
                raise ValueError("%s: two revisions in one call" % rid)
            return self._of[rid]
        h = _letters(len(self._ids))
        self._ids[h], self._of[rid], self._revs[rid] = rid, h, rev
        return h

    def id(self, handle):
        return self._ids[handle]

    def handle(self, id):
        return self._of[id]

    @property
    def table(self):
        return dict(self._ids)

    @property
    def revisions(self):
        return dict(self._revs)


# ---------------------------------------------------------------- the renderer

def record_text(rec):
    """The whole body of a record as text. A lone `text` is itself; any other body gives every field."""
    body = rec.get("body")
    if not isinstance(body, dict) or not body:
        raise ValueError("%s has no body to render" % rec.get("id"))
    if list(body) == ["text"]:
        return body["text"]
    return "\n\n".join("%s: %s" % (k, v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, sort_keys=True))
                       for k, v in body.items())


def render_record(rec, handle, label):
    return "RECORD %s (%s):\n\n%s" % (handle, label, record_text(rec))


def render_prompt(reg, t, intro, records):
    """(system, user, Handles). `records` is a list of (role, label, record) in the order they are shown."""
    handles, by_role, shown = Handles(), {}, []
    for role, label, rec in records:
        by_role[role] = handles.add(rec)
        shown.append(render_record(rec, by_role[role], label))
    declared = {r["role"] for r in (reg.get(t) or {}).get("roles", ())}
    if set(by_role) != declared or len(records) != len(declared):
        raise ValueError("%s takes one record for each of %s" % (t, sorted(declared)))
    system = "%s\n\n%s\n\n%s" % (_by_role(intro, by_role), choice_lines(reg, t, by_role),
                                 reply_shape(vocabulary(reg, t)))
    return system, "\n\n".join(shown), handles


# ---------------------------------------------------------------- the answer parser

_VERDICT_LINE = re.compile(r"^[ \t]*\**verdict\**[ \t]*:[ \t*]*([a-z_]+)[ \t*.]*\r?$", re.I | re.M)
_WHY = re.compile(r"^[ \t]*\**why\**[ \t]*:\**", re.I | re.M)
_FENCE = re.compile(r"\A```(?:json)?\s*(.*?)\s*```\Z", re.S)


def parse_answer(text, words, finish=None):
    """An Answer. On failure `verdict` is "unreadable", `error` says why and `raw` keeps the text whole.
    `finish` is the server's finish_reason: an answer cut off at the token limit has no whole why."""
    raw = text or ""

    def bad(error):
        return Answer(UNREADABLE, "", error, raw)

    if finish == "length":
        return bad("cut off at the token limit")
    s = raw.strip()
    fenced = _FENCE.match(s)
    if fenced:
        s = fenced.group(1)
    if s.startswith("{"):
        try:
            obj = json.loads(s)
        except ValueError:
            return bad("broken JSON")
        word, why = obj.get("verdict"), obj.get("why")
    else:
        m = _WHY.search(s)
        found = _VERDICT_LINE.findall(s[:m.start()] if m else s)
        if not found:
            return bad("no verdict line")
        if len(found) > 1:
            return bad("more than one verdict line")
        word, why = found[0], s[m.end():] if m else ""
    if not isinstance(word, str) or word.lower() not in words:
        return bad("verdict %r outside the vocabulary" % (word,))
    if not isinstance(why, str) or not why.strip():
        return bad("no why")
    return Answer(word.lower(), why.strip(), None, raw)


# ---------------------------------------------------------------- records

def _sha(*parts):
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()[:32]


def write_call(writer, call_id, prompt_key, handles, model, lane, env, **more):
    """What the model was given: prompt key, handle table, revisions, model and lane. Write it before parsing."""
    body = dict(more, prompt_key=prompt_key, handles=handles.table, revisions=handles.revisions, model=model,
                lane=lane)
    rec = {"k": "block", "id": call_id, "t": CALL_T, "rev": 1, "body": body}
    rec.update(env)
    writer.append(rec)
    return call_id


def link_id(t, ends):
    return "ln:" + _sha(t, *("%s=%s" % (e["role"], e["id"]) for e in ends))


def write_answer(writer, t, roles, handles, answer, call_id, rater, method, env):
    """One reading of the link over `roles` ({role: handle}), writing the link first if it is new. Handles go back
    to ids here. An unreadable answer is stored too, with its text whole. Returns (link id, reading id)."""
    ends = [{"id": handles.id(h), "role": role} for role, h in sorted(roles.items())]
    lid = link_id(t, ends)
    if not writer.has(lid):
        writer.append(M.link(lid, t, ends, **dict(env, status="candidate")))
    body = {"call": call_id}
    if answer.error:
        body.update(error=answer.error, raw=answer.raw)
    else:
        body["why"] = answer.why
    rid = "rd:" + _sha(lid, rater, method, call_id)
    writer.append(M.reading(rid, lid, rater, method, verdict=answer.verdict, body=body, **env))
    return lid, rid


def read_already(view, records, rater, method):
    """Ask before calling: has `rater`, by `method`, read a link joining these records at these revisions? An
    unreadable reading counts: trying it again is the factory's decision, not this lookup's."""
    want = {r["id"]: r["rev"] for r in records}
    links = None
    for rid in want:
        here = set(view.links(rid).rid.tolist())
        links = here if links is None else links & here
    for lrid in sorted(links or ()):
        rows = view.readings(view.ids([lrid])[0], rater=rater)
        if not len(rows):
            continue
        for rd in view.fetch(view.ids(rows.rid)):
            if rd["method"] != method:
                continue
            call = view.fetch([(rd.get("body") or {}).get("call") or ""])
            if call and call[0]["body"].get("revisions") == want:
                return True
    return False
