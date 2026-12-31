"""DuX1 N1 logical model (spec 4.1): kinds, envelope, link ends, readings, registry, validator rules, the
Du-visibility rule, weight decay, and small constructors. No file access here."""
import base64
import hashlib
import math
import re
from decimal import Decimal, ROUND_FLOOR

from .jcs import canon_jcs

KINDS = ("block", "link", "reading", "bracket", "space", "geom", "vec", "tombstone", "checkpoint", "quarantine")
KIND_CODE = {k: i + 1 for i, k in enumerate(KINDS)}
DEFINING = ("block", "link", "reading", "bracket", "space", "geom", "vec")
NO_TYPE = ("tombstone", "checkpoint", "quarantine")
AUTHORS = ("world", "instrument", "du", "founder", "script", "agent")
VISIBILITY = ("du", "lab")
STATUS = ("candidate", "established", "withdrawn")
ORIGIN = ("measured", "inferred", "guessed", "imported", "generated")
TIERS = ("observed", "asserted", "precedes", "influences", "causes")
TIER_RANK = {"observed": 0, "asserted": 0, "precedes": 1, "influences": 2, "causes": 3}
NUMKINDS = ("probability", "calibrated_probability", "similarity", "distance", "weight", "count", "rank", "score",
            "duration_s")
BASE_VERDICTS = ("for", "against", "partly", "does_not_bear", "unclear")
TYPE_RE = re.compile(r"^[A-Z][A-Z0-9_]*/[0-9]+$")
ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_.\-]*:\S(.*\S)?$", re.S)
METHOD_RE = re.compile(r"^[^/\s][^\s]*/[0-9A-Za-z_.\-]+$")
RATER_RE = re.compile(r"^(du|person:\S.*|model:[^@\s]+@\S+|script:\S+)$")
MEMBER_OF = "MEMBER_OF/1"
LINK_TYPE = "LINK_TYPE/1"
SOURCE = "SOURCE/1"
CLAIM = "CLAIM/1"
EXT_SCHEME = "EXT_SCHEME/1"
# how strongly a scripted join ties its ends: A exact id or existing edge, B same cycle or moment, C time or text
JOIN_CLASSES = ("A", "B", "C")
# who may see an end that points into a store outside the volumes (spec 4.1.3); undeclared means hidden
EXT_CLASSES = ("du", "lab")
# whose a rater identity is (D-1473): Du's own models, a labelled outside source, or a lab judge / instrument
SOURCE_CLASSES = ("own", "outside", "lab")
CLAIM_KINDS = ("block", "link", "reading", "bracket", "geom")       # kinds whose author must be known to the Du view
CONF_ABSENT = 65535
N_ABSENT = 0xFFFFFFFF
MAX_FRAME = 16 * 1024 * 1024
MAX_END_DATA = 1024

ENVELOPE = ("k", "seq", "id", "rev", "t", "by", "who", "via", "visibility", "status", "origin", "conf", "at")
END_KEYS = ("role", "id", "vol", "ord", "pin", "part", "data")
ABOUT_KEYS = ("id", "vol", "pin", "part")
LINK_COLS = ("ends", "tier", "lag_s")
READING_COLS = ("about", "rater", "method", "verdict", "num", "space", "numkind", "n", "taken", "snap")


class Refused(ValueError):
    """The write door refused a record. `rule` is the validator rule (V..) or a short word."""

    def __init__(self, rule, msg):
        ValueError.__init__(self, "%s: %s" % (rule, msg))
        self.rule = rule


def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def check_json(v, where="record"):
    """V25: the text view must be able to carry the value (no null, non-finite number, oversize integer)."""
    if v is None:
        raise Refused("V25", "null at %s" % where)
    if isinstance(v, bool) or isinstance(v, str):
        return
    if isinstance(v, int):
        if abs(v) > 2 ** 53:
            raise Refused("V25", "integer beyond 2^53 at %s" % where)
        return
    if isinstance(v, float):
        if not math.isfinite(v):
            raise Refused("V25", "non-finite number at %s" % where)
        return
    if isinstance(v, (list, tuple)):
        for i, x in enumerate(v):
            check_json(x, "%s/%d" % (where, i))
        return
    if isinstance(v, dict):
        for k, x in v.items():
            if not isinstance(k, str):
                raise Refused("V25", "non-string key at %s" % where)
            check_json(x, "%s/%s" % (where, k))
        return
    raise Refused("V25", "not a JSON value at %s: %r" % (where, type(v)))


def door_conf(x):
    """The write door's treatment of `conf`: round down to 4 decimals, cap at 0.9999 (1.0 cannot be stored)."""
    if not _is_num(x) or x < 0:
        raise Refused("V25", "conf must be a number from 0 to 0.9999")
    d = (Decimal(repr(float(x))) * 10000).to_integral_value(rounding=ROUND_FLOOR)
    code = min(int(d), 9999)
    return code / 10000


def conf_code(x):
    return int(round(x * 10000))


def _conf_ok(x):
    return _is_num(x) and 0 <= x <= 0.9999 and conf_code(x) / 10000 == x


# ---------------------------------------------------------------- registry (4.1.7)

def link_type_block(name, version=1, roles=None, **kw):
    """A LINK_TYPE/1 registry block. `roles` is a list of {role, min, max, ordered}; default from/to, one each."""
    body = {"name": name, "version": version,
            "roles": roles or [{"role": "from", "min": 1, "max": 1, "ordered": False},
                               {"role": "to", "min": 1, "max": 1, "ordered": False}],
            "state": kw.pop("state", "registered")}
    for k in ("inverse", "verdicts", "marks", "chains", "tier_ceiling", "weights", "lab_only", "basis"):
        if k in kw and kw[k] is not None:
            body[k] = kw.pop(k)
    rec = {"k": "block", "id": "linktype:" + name, "t": LINK_TYPE, "rev": 1, "by": "script", "who": "registry",
           "via": "dux1n/1", "src": "registry", "visibility": "lab", "status": "established", "origin": "generated",
           "at": kw.pop("at", 0), "body": body}
    rec.update(kw)
    return rec


def source_block(name, cls, method=None, **kw):
    """A SOURCE/1 registry block: says whose the identity `name` (a rater string) is. `method` narrows it to one
    prompt, because one model on one seat can be Du's own in one prompt and a lab judge in another."""
    body = {"name": name, "class": cls}
    if method is not None:
        body["method"] = method
    rec = {"k": "block", "id": "source:%s%s" % (name, "#" + method if method else ""), "t": SOURCE, "rev": 1,
           "by": "script", "who": "registry", "via": "dux1n/1", "src": "registry", "visibility": "lab",
           "status": "established", "origin": "generated", "at": kw.pop("at", 0), "body": body}
    rec.update(kw)
    return rec


def ext_scheme_block(scheme, cls, **kw):
    """An EXT_SCHEME/1 registry block: ends `ext:<scheme>:<value>` name rows of a store outside the volumes and
    need no record here; `cls` "du" lets the Du view follow them (his own memories), "lab" does not."""
    rec = {"k": "block", "id": "extscheme:" + scheme, "t": EXT_SCHEME, "rev": 1, "by": "script", "who": "registry",
           "via": "dux1n/1", "src": "registry", "visibility": "lab", "status": "established", "origin": "generated",
           "at": kw.pop("at", 0), "body": {"name": scheme, "class": cls}}
    rec.update(kw)
    return rec


def drop_nulls(v, where=""):
    """(copy of `v` without null object members, the pointers dropped). The door still refuses null (V25); a
    producer calls this first and can log what it left out. A null inside a list stays (positions matter)."""
    dropped = []
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            if x is None:
                dropped.append("%s/%s" % (where, k))
                continue
            out[k], d = drop_nulls(x, "%s/%s" % (where, k))
            dropped += d
        return out, dropped
    if isinstance(v, list):
        out = []
        for i, x in enumerate(v):
            y, d = drop_nulls(x, "%s/%d" % (where, i))
            out.append(y)
            dropped += d
        return out, dropped
    return v, dropped


class TypeRegistry:
    """Link types by `NAME/version`, and the declared sources (`SOURCE/1`). MEMBER_OF/1 is built in (spec 4.1.6)."""

    def __init__(self, blocks=()):
        self.types = {}
        self.sources = {}                                   # (identity, method or None) -> class
        self.ext_schemes = {}                               # scheme -> "du" | "lab"
        self.add_body({"name": "MEMBER_OF", "version": 1, "state": "registered", "tier_ceiling": "asserted",
                       "roles": [{"role": "member", "min": 1, "max": 1000000, "ordered": True},
                                 {"role": "group", "min": 1, "max": 1, "ordered": False}]})
        for b in blocks:
            self.add_block(b)

    def add_body(self, body):
        self.types["%s/%s" % (body["name"], body.get("version", 1))] = body

    def add_block(self, rec):
        body = rec.get("body")
        if not isinstance(body, dict) or "name" not in body:
            return
        if rec.get("t") == LINK_TYPE:
            self.add_body(body)
        elif rec.get("t") == SOURCE and body.get("class") in SOURCE_CLASSES:
            self.sources[(body["name"], body.get("method"))] = body["class"]
        elif rec.get("t") == EXT_SCHEME and body.get("class") in EXT_CLASSES:
            self.ext_schemes[body["name"]] = body["class"]

    def external_du(self, id):
        """True if `id` is an external reference whose scheme is declared visible to Du."""
        p = id.split(":", 2)
        return len(p) == 3 and p[0] == "ext" and self.ext_schemes.get(p[1]) == "du"

    def source_class(self, identity, method=None):
        """The declared class of an identity: the entry for this method wins over the identity-wide one."""
        return self.sources.get((identity, method)) or self.sources.get((identity, None))

    def get(self, t):
        return self.types.get(t)

    def registered(self, t):
        b = self.types.get(t)
        return b is not None and b.get("state", "registered") == "registered"

    def lab_only(self, t):
        b = self.types.get(t)
        return bool(b and b.get("lab_only"))

    def verdicts(self, t, marks=False):
        b = self.types.get(t) or {}
        return tuple(b.get("marks", ())) if marks else BASE_VERDICTS + tuple(b.get("verdicts", ()))

    def weight_rule(self, t, space):
        b = self.types.get(t) or {}
        return (b.get("weights") or {}).get(space) or {"decay": "none"}

    def lab_only_types(self):
        return sorted(t for t, b in self.types.items() if b.get("lab_only"))


def current_weight(v0, t0, T, rule):
    """Spec 4.1.5: the value at time T of a snapshot (v0 at t0) under the type's decay rule. Never stored."""
    decay = (rule or {}).get("decay", "none")
    floor = rule.get("floor", 0.0) if rule else 0.0
    if decay == "none":
        return v0
    if decay == "exp":
        return floor + (v0 - floor) * 2.0 ** (-(T - t0) / rule["half_life_s"])
    if decay == "linear":
        return max(floor, v0 - rule["rate_per_s"] * (T - t0))
    raise ValueError("unknown decay rule %r" % decay)


# ---------------------------------------------------------------- validation

def _check_part(part, pin, where):
    if not isinstance(part, dict) or not isinstance(part.get("field"), str) or set(part) - {"field", "span"}:
        raise Refused("V22", "%s: part must be {field} or {field, span}" % where)
    if "span" in part:
        sp = part["span"]
        if not (isinstance(sp, list) and len(sp) == 2 and all(_is_int(x) and x >= 0 for x in sp) and sp[0] <= sp[1]):
            raise Refused("V22", "%s: span must be [start, end]" % where)
        if pin is None:
            raise Refused("V24", "%s: a span requires a pin" % where)


def _check_target(e, keys, where, rule):
    if not isinstance(e, dict) or set(e) - set(keys):
        raise Refused(rule, "%s: must be an object with keys from %s" % (where, list(keys)))
    if not isinstance(e.get("id"), str) or not ID_RE.match(e["id"]):
        raise Refused(rule, "%s: needs an id (prefix:local); bare text or a hash must be minted first" % where)
    if "vol" in e and not (isinstance(e["vol"], str) and e["vol"]):
        raise Refused(rule, "%s: vol must be a non-empty string" % where)
    if "pin" in e and not (_is_int(e["pin"]) and 1 <= e["pin"] < 2 ** 32):
        raise Refused(rule, "%s: pin must be a revision number" % where)
    if "part" in e:
        _check_part(e["part"], e.get("pin"), where)


def validate(rec, registry=None, type_of=None):
    """Stateless checks on one record that already has its `seq`. `type_of(id)` returns the type of an earlier
    record or None (used for a reading's verdict vocabulary). Stateful checks (rev order, id reuse, V11 over link
    ends) are the writer's."""
    if not isinstance(rec, dict):
        raise Refused("V01", "a record is an object")
    check_json(rec)
    k = rec.get("k")
    if k not in KIND_CODE:
        raise Refused("V01", "unknown kind %r" % (k,))
    if not (_is_int(rec.get("seq")) and rec["seq"] >= 1):
        raise Refused("V01", "seq missing")
    if not isinstance(rec.get("id"), str) or not ID_RE.match(rec["id"]):
        raise Refused("V02", "id must be prefix:local, got %r" % (rec.get("id"),))
    if k in DEFINING or "rev" in rec:
        if not (_is_int(rec.get("rev")) and 1 <= rec["rev"] < 2 ** 32):
            raise Refused("V03", "rev must be an integer of 1 or more")
    if k in NO_TYPE:
        if "t" in rec:
            raise Refused("V04", "%s carries no type" % k)
    elif not isinstance(rec.get("t"), str) or not TYPE_RE.match(rec["t"]):
        raise Refused("V04", "t must be NAME/version, got %r" % (rec.get("t"),))
    if rec.get("by") not in AUTHORS:
        raise Refused("V05", "by must be one of %s" % (AUTHORS,))
    for f in ("who", "via"):
        if not isinstance(rec.get(f), str) or not rec[f]:
            raise Refused("V05", "%s must be a non-empty string" % f)
    if rec.get("visibility") not in VISIBILITY:
        raise Refused("V11", "visibility must be du or lab")
    if "status" in rec and rec["status"] not in STATUS:
        raise Refused("V06", "bad status %r" % (rec["status"],))
    if "origin" in rec and rec["origin"] not in ORIGIN:
        raise Refused("V06", "bad origin %r" % (rec["origin"],))
    if "conf" in rec and not _conf_ok(rec["conf"]):
        raise Refused("V25", "conf must be 0 to 0.9999 with at most 4 decimals")
    if not _is_num(rec.get("at")):
        raise Refused("V05", "at must be a number (Unix seconds)")
    if k in DEFINING and rec["by"] not in ("du", "founder") and "src" not in rec:
        raise Refused("V07", "src is required when by is %s" % rec["by"])
    if "src" in rec and not (isinstance(rec["src"], (str, dict)) and rec["src"]):
        raise Refused("V07", "src must be a non-empty string (an object is tolerated for converted records)")
    if "body" in rec and not isinstance(rec["body"], dict):
        raise Refused("V01", "body must be an object")
    if k == "block" and rec["t"] == CLAIM:
        _validate_claim(rec)
    if k in ("link", "reading") and "join" in rec and rec["join"] not in JOIN_CLASSES:
        raise Refused("V27", "join must be one of %s" % (JOIN_CLASSES,))
    if k == "link":
        _validate_link(rec, registry)
    elif k == "reading":
        _validate_reading(rec, registry, type_of)
    elif k == "tombstone":
        if not isinstance(rec.get("of"), str) or not ID_RE.match(rec["of"]):
            raise Refused("V08", "a tombstone names the id it removes in `of`")
    elif k == "quarantine":
        if not (_is_int(rec.get("from_seq")) and _is_int(rec.get("to_seq")) and 1 <= rec["from_seq"] <= rec["to_seq"]):
            raise Refused("V08", "quarantine needs from_seq <= to_seq")
    elif k == "checkpoint":
        cut = rec.get("cut", {})
        if not isinstance(cut, dict) or not all(_is_int(v) and v >= 0 for v in cut.values()):
            raise Refused("V08", "checkpoint cut must be {volume: seq}")
    elif k == "vec":
        if not isinstance(rec.get("of"), str) or not ID_RE.match(rec["of"]):
            raise Refused("V15", "vec needs `of`")
        if not (isinstance(rec.get("space"), str) and rec["space"]):
            raise Refused("V15", "vec needs a space")
        if not (_is_int(rec.get("dim")) and rec["dim"] >= 1):
            raise Refused("V15", "vec needs dim")
        v = rec.get("v")
        try:
            raw = base64.b64decode(v, validate=True) if isinstance(v, str) else None
        except Exception:
            raw = None
        if raw is None or len(raw) != 4 * rec["dim"] or base64.b64encode(raw).decode("ascii") != v:
            raise Refused("V15", "vec v must be canonical base64 of dim float32 values")
    if k == "bracket" and "add" in rec:
        raise Refused("V22", "a bracket carries no member list; membership is a MEMBER_OF/1 link")
    try:
        text = canon_jcs(rec).encode("utf-8")
    except (ValueError, TypeError, UnicodeEncodeError) as e:
        raise Refused("V25", "not expressible in the text view: %s" % e)
    if len(text) > MAX_FRAME:
        raise Refused("V25", "record exceeds one frame (16 MiB)")
    return text


def _validate_claim(rec):
    """V26: a claim is a block that says what kind of claim it is, its words, and the row it mirrors."""
    body = rec.get("body") or {}
    home = body.get("home")
    if not (isinstance(body.get("kind"), str) and body["kind"] and isinstance(body.get("text"), str)):
        raise Refused("V26", "a claim needs body.kind and body.text")
    if not (isinstance(home, dict) and all(home.get(f) not in (None, "") for f in ("path", "key", "id"))):
        raise Refused("V26", "a claim needs body.home with path, key and id")


def _validate_link(rec, registry):
    ends = rec.get("ends")
    if not isinstance(ends, list) or len(ends) < 2:
        raise Refused("V22", "a link has 2 or more ends")
    if rec.get("tier") not in TIERS:
        raise Refused("V09", "tier must be one of %s" % (TIERS,))
    if "lag_s" in rec and not _is_num(rec["lag_s"]):
        raise Refused("V22", "lag_s must be a number of seconds")
    counts = {}
    for i, e in enumerate(ends):
        where = "ends[%d]" % i
        _check_target(e, END_KEYS, where, "V22")
        if not (isinstance(e.get("role"), str) and e["role"]):
            raise Refused("V22", "%s: role missing" % where)
        if "ord" in e and not (_is_int(e["ord"]) and 0 <= e["ord"] < 2 ** 31):
            raise Refused("V22", "%s: ord must be 0 or more" % where)
        if "data" in e:
            if not isinstance(e["data"], dict) or len(canon_jcs(e["data"]).encode("utf-8")) > MAX_END_DATA:
                raise Refused("V22", "%s: data must be an object of at most 1,024 canonical bytes" % where)
        counts[e["role"]] = counts.get(e["role"], 0) + 1
    body = registry.get(rec["t"]) if registry is not None else None
    if body is None or body.get("state", "registered") != "registered":
        if rec.get("status") != "candidate" or rec.get("visibility") != "lab":
            raise Refused("V12", "link type %s is not registered: the link must be status candidate, visibility lab"
                          % rec["t"])
        if body is None:                                    # never declared: there are no roles to check against
            return
    declared = {r["role"]: r for r in body.get("roles", ())}
    for role, n in counts.items():
        if role not in declared:
            raise Refused("V22", "role %r is not declared by %s" % (role, rec["t"]))
    for role, r in declared.items():
        n = counts.get(role, 0)
        if n < r.get("min", 0) or n > r.get("max", 2 ** 31):
            raise Refused("V22", "role %r: %d ends, type %s allows %s..%s" % (role, n, rec["t"], r.get("min", 0),
                                                                             r.get("max")))
    ceil = body.get("tier_ceiling")
    if ceil in TIER_RANK and TIER_RANK[rec["tier"]] > TIER_RANK[ceil]:
        raise Refused("V09", "tier %s is above the ceiling %s of %s" % (rec["tier"], ceil, rec["t"]))


def _validate_reading(rec, registry, type_of):
    _check_target(rec.get("about"), ABOUT_KEYS, "about", "V23")
    if not isinstance(rec.get("rater"), str) or not RATER_RE.match(rec["rater"]):
        raise Refused("V23", "rater must be du, person:<name>, model:<model>@<lane> or script:<name>")
    if not isinstance(rec.get("method"), str) or not METHOD_RE.match(rec["method"]):
        raise Refused("V23", "method must be name/version")
    has_v, has_n = "verdict" in rec, "num" in rec
    if not has_v and not has_n:
        raise Refused("V23", "a reading has a verdict, a number, or both")
    if has_v:
        t = type_of(rec["about"]["id"]) if type_of is not None else None
        mark = rec["method"] == "mark/1"
        words = registry.verdicts(t, marks=mark) if registry is not None else (() if mark else BASE_VERDICTS)
        if not isinstance(rec["verdict"], str) or rec["verdict"] not in words:
            raise Refused("V23", "verdict %r is not in the vocabulary %s" % (rec["verdict"], list(words)))
    if has_n:
        if not _is_num(rec["num"]):
            raise Refused("V23", "num must be a finite number")
        if not (isinstance(rec.get("space"), str) and rec["space"]) or rec.get("numkind") not in NUMKINDS:
            raise Refused("V23", "a num needs space and numkind")
    else:
        if "space" in rec and not (isinstance(rec["space"], str) and rec["space"]):
            raise Refused("V23", "space must be a non-empty string")
        if "numkind" in rec and rec["numkind"] not in NUMKINDS:
            raise Refused("V23", "bad numkind")
    if "n" in rec and not (_is_int(rec["n"]) and 0 <= rec["n"] < N_ABSENT):
        raise Refused("V23", "n must be a count")
    if "taken" in rec and not _is_num(rec["taken"]):
        raise Refused("V23", "taken must be a number")
    if "snap" in rec and rec["snap"] is not True:
        raise Refused("V23", "snap is present only as true")
    if "evidence" in rec and not (isinstance(rec["evidence"], list) and all(isinstance(x, str) for x in rec["evidence"])):
        raise Refused("V23", "evidence is a list of ids")


def source_of(rec, registry=None):
    """Whose a claim is: "own" (Du or a declared model of his), "outside", "lab", or None (undeclared). A reading is
    attributed by its rater and method; any other record by `by`, then `who` and `via`."""
    if rec.get("k") == "reading":
        identity, method = rec.get("rater"), rec.get("method")
        if identity == "du":
            return "own"
    else:
        if rec.get("by") == "du":
            return "own"
        identity, method = rec.get("who") or "", rec.get("via")
        if "@" in identity and not identity.startswith("model:"):
            identity = "model:" + identity                  # `who` names a model as model@lane
    declared = registry.source_class(identity, method) if registry is not None else None
    if declared:
        return declared
    if str(identity).startswith("person:") or (rec.get("k") != "reading" and rec.get("by") == "founder"):
        return "outside"
    return None


def du_rule(rec, registry=None):
    """Spec 4.5 item 1 without the end clauses: may the Du reader receive this record at all (D-1473, D-1475).
    Hidden: declared lab, world truth, instruments about him (D-0434), script or agent candidates, lab-only link
    types, lab judges and undeclared sources. An outside source shows only with its label (`src`) and `conf`."""
    if rec.get("visibility") != "du" or rec.get("by") in ("world", "instrument"):
        return False
    if rec.get("status") == "candidate" and rec.get("by") in ("script", "agent"):
        return False
    k = rec.get("k")
    if k == "quarantine":
        return False
    if registry is not None and rec.get("t") is not None and registry.lab_only(rec["t"]):
        return False
    if k not in CLAIM_KINDS:
        return True
    whose = source_of(rec, registry)
    if whose == "own":
        return True
    return whose == "outside" and bool(rec.get("src")) and "conf" in rec


# ---------------------------------------------------------------- constructors

def text_id(text):
    return "txt:" + hashlib.sha256(text.encode("utf-8")).hexdigest()[:32]


def text_block(text, **env):
    """A TEXT/1 block minting `text` (4.1.3). The writer's `mint_text` makes this idempotent."""
    rec = {"k": "block", "id": text_id(text), "t": "TEXT/1", "rev": 1, "body": {"text": text}}
    rec.update(env)
    return rec


def external_block(scheme, value, **env):
    rec = {"k": "block", "id": "ext:%s:%s" % (scheme, value), "t": "EXTERNAL/1", "rev": 1,
           "body": {"scheme": scheme, "value": value}}
    rec.update(env)
    return rec


def link(id, t, ends, tier="asserted", **env):
    rec = {"k": "link", "id": id, "t": t, "rev": 1, "tier": tier, "ends": ends}
    rec.update(env)
    return rec


def reading(id, about, rater, method, **env):
    rec = {"k": "reading", "id": id, "t": env.pop("t", "READING/1"), "rev": 1,
           "about": about if isinstance(about, dict) else {"id": about}, "rater": rater, "method": method}
    rec.update(env)
    return rec


def member_link(member, group, ord=None, **env):
    """Membership of a bracket as a MEMBER_OF/1 link (4.1.6)."""
    m = {"id": member, "role": "member"}
    if ord is not None:
        m["ord"] = ord
    return link(env.pop("id", "mem:%s:%s" % (group, member)), MEMBER_OF, [m, {"id": group, "role": "group"}], **env)


def tombstone(id, of, why, **env):
    rec = {"k": "tombstone", "id": id, "of": of, "why": why}
    rec.update(env)
    return rec


def revise(prev, **changes):
    """A revision: the full record again with `rev` one higher (no deltas). `seq` is dropped for the writer."""
    rec = {k: v for k, v in prev.items() if k != "seq"}
    rec.update(changes)
    rec["rev"] = prev["rev"] + 1
    return rec
