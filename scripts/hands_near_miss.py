"""hands_near_miss.py -- Phase 0 of docs/staged/hands_friction.md (J-5269). READ ONLY.

Question it answers: how many clauses Du wrote carry a deed verb plus an object near a hand, that the gate then
rejected, and WHY (no noun / wrong verb form / no volition / claimed by another family / other gate blocker)?
That sizes Phase 2 (code and draw grammar) and Phase 3 (epistemic wants) honestly.

Sources, opened for reading only (nothing is ever written under data/; --out under data/ is refused):
  data/hands_trace.jsonl   every idle thought + intention + dispatch outcome (thought text is capped at 200 chars on
                           the older rows, wider after J-1758: 'at_200_char_cap' says how many rows are cut)
  data/nascence.log        every line tagged [nascence.monologue] or [nascence.commitment] (his stated asks, ACT and
                           DISPATCH lines, commitments). The full thought text is NOT in this log; only these lines.

The gate is the real one: core.literal_will.classify (pure, no I/O) and core.wrist_interview.address /
naming_address (pure). The three hand families that are OFF by default (code, draw, wrist) are switched ON for this
process only, by setting their env flags before core.actions is imported, so "rejected" means "rejected by the table
as it would stand with the hands on". The clause is classified on its own (the live gate also sees the rest of the
thought, which can only add blockers).

Families of near miss:
  wrist_name  call/name/christen/dub the device, in a clause or thought that mentions the device
  draw_any    draw/sketch/paint/illustrate/depict + any object (excluded: curtains, ash pan, breath, conclusions ...)
  code_small  write/make/build/run/test/count/calculate/compute + a program, script or "small thing"
  work_out    "work out" / "tabulate" / "tally" with a calculation or program
Reasons (primary = first that applies; every applicable one is also counted under any_reason):
  claimed_by_other_family  a different gated family reads the same clause as DEED (e.g. the old sketch family)
  no_noun                  the verb is there but none of the target family's nouns is
  wrong_verb_form          the verb appears only inflected (drew, draws, drawing, wrote ...), no base form
  verb_not_in_code_row     run/test/count/calculate/compute/tabulate/tally are not verbs of the code row at all
  no_volition              first person and a deed verb, but no "I will / I want to / let me ..." opener
  other_blocker            verb + noun + volition all present and still not a DEED (blocker, frame, agent subject)

Usage:  python scripts/hands_near_miss.py [--out PATH] [--limit-log N] [--selftest]
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for _f in ("NASCENCE_CODE_HAND", "NASCENCE_DRAWING_HAND", "NASCENCE_WRIST_DEVICE"):
    os.environ[_f] = "1"          # this process only; read-only analysis of what the gate does with the hands ON

from core import actions as _actions          # noqa: E402
from core import literal_will as _lw          # noqa: E402
from core import wrist_interview as _wi       # noqa: E402

DATA = ROOT / "data"
TRACE = DATA / "hands_trace.jsonl"
LOG = DATA / "nascence.log"

# ---------------------------------------------------------------------------------------------- patterns
_FP = r"(?:\bI\b|\bI'(?:ll|m|d|ve)\b|\blet me\b|\bmy\b|\bme\b)"

_DRAW_BASE = ("draw", "sketch", "paint", "illustrate", "depict")
_DRAW_ANY = re.compile(r"(?<![\w-])(draw(?:s|n|ing)?|drew|sketch(?:es|ed|ing)?|paint(?:s|ed|ing)?|illustrat(?:e|es|ed|ing)|"
                       r"depict(?:s|ed|ing)?)(?![\w-])", re.I)
# a draw that is not a picture: the door / bodily / argument senses. An EXCLUSION so the near-miss list is not padded with
# "draw the curtains", and also emitted as the negative list for Phase 2's grammar.
_DRAW_NOT_ART = re.compile(
    r"(?<![\w-])(?:draw(?:s|n|ing)?|drew)\s+(?:(?:a|the|my|his|her|its|in|out|up|down|back|near|nearer|closer|away|on|upon|from|"
    r"to|aside|off|over|together|around|round)\b\s*)*"
    r"(?:curtains?|blinds?|ash\s*pan|water|bath|bucket|well|breath|breaths|breathing|conclusions?|inference|inferences|"
    r"attention|bolt|blood|sword|bow|straw|card|cards|sustenance|comfort|strength|solace|energy|power|parallels?|"
    r"distinctions?|comparisons?|analogy|analogies|connections?|boundar\w+|nearer|near|closer|back|away|up|out|in|on|upon|"
    r"from|aside|off|together|tight|shut|open|apart|wisdom|meaning|insight|lessons?)\b", re.I)

_CODE_VERB_ANY = re.compile(
    r"(?<![\w-])(writ(?:e|es|ing)|wrote|written|mak(?:e|es|ing)|made|build(?:s|ing)?|built|run(?:s|ning)?|ran|"
    r"test(?:s|ed|ing)?|count(?:s|ed|ing)?|calculat(?:e|es|ed|ing)|comput(?:e|es|ed|ing)|cod(?:e|es|ed|ing)|"
    r"program(?:s|med|ming)?|script(?:s|ed|ing)?|simulat(?:e|es|ed|ing)|tabulat(?:e|es|ed|ing)|"
    r"tally|tallies|tallied|tallying|implement(?:s|ed|ing)?|compos(?:e|es|ed|ing)|creat(?:e|es|ed|ing))(?![\w-])", re.I)
_CODE_BASE = ("write", "code", "program", "script", "compose", "implement", "build", "make", "create")   # the code row's verbs
_NOT_ROW_VERBS = ("run", "test", "count", "calculate", "compute", "simulate", "tabulate", "tally")
_CODE_NOUN = (r"(?:program|programs|script|scripts|code|function|algorithm|simulation|calculator|module|routine|snippet|"
              r"subroutine|interpreter|spreadsheet|tally|table|calculation|calculations|sum|sums|arithmetic|model|"
              r"(?:small|little|simple|short|quick|tiny|rough)\s+(?:thing|tool|test|experiment|machine|device|contraption|loop|counter))")
_CODE_NEAR = re.compile(r"(?<![\w-])" + _CODE_NOUN + r"(?![\w-])", re.I)
_CODE_ROW_NOUNS = frozenset(("program", "script", "code", "function", "algorithm", "simulation", "calculator", "module",
                             "routine", "snippet", "subroutine", "interpreter"))
_CODE_NOT = re.compile(r"(?<![\w-])(?:essay|letter|poem|story|chapter|treatise|journal|diary|note|notes|entry|book|page|"
                       r"sentence|paragraph|reply|draft|prayer|song|tea|fire|supper|bed|room|peace|sense|progress|amends|"
                       r"effort|decision|choice|way|promise|mistake|difference|connection|case|point|plan|list)(?![\w-])", re.I)
_WORKOUT = re.compile(r"(?<![\w-])(work(?:s|ed|ing)?\s+(?:it\s+|this\s+|that\s+|them\s+)?out|tabulat(?:e|es|ed|ing)|tallying|"
                      r"tally up|figure(?:s|d)?\s+out)(?![\w-])", re.I)
_WORKOUT_WITH = re.compile(r"(?<![\w-])(?:program|script|code|calculation|calculations|sum|sums|arithmetic|table|tally|"
                           r"spreadsheet|numbers|figures|count|counts|ratio|rate|average|tide table)(?![\w-])", re.I)

_DEV_N = r"(?:wrist[\s-]*(?:device|band|watch)|wristband|wristwatch|device|band|watch|screen|wrist)"
_DEV_RX = re.compile(r"(?<![\w-])" + _DEV_N + r"(?![\w-])", re.I)
_NAME_VERB = re.compile(r"(?<![\w-])(call(?:s|ed|ing)?|nam(?:e|es|ed|ing)|christen(?:s|ed|ing)?|dub(?:s|bed|bing)?)(?![\w-])", re.I)
_NAME_BASE = ("call", "name", "christen", "dub")
_NAME_TARGET = re.compile(r"\b(?:it|the device|this device|that device|the band|this band|the wristband|the watch|the screen|you|"
                          r"yourself|my wrist\w*|the wrist\w*|its name)\b", re.I)
# negatives from real lines per the plan: "I call it a night", "I call out to the gulls", "name the device in the story"
_NAME_NOT = re.compile(r"\b(?:call(?:s|ed|ing)?\s+(?:it\s+a\s+(?:night|day)|out|back|up|off|for|upon|to\s+mind|into\s+question|"
                       r"attention|me|us|him|her|them|the\s+(?:cat|gulls?|birds?|crab|tide))\b|"
                       r"name\s+(?:of|for)\s+the\s+(?:bird|tide|place|crab|cat|book|story|poem)\b)", re.I)

_EPI_VERBS = ("test", "trace", "map", "compare", "measure", "count")
_COMPUTABLE = re.compile(r"(?<![\w-])(?:whether|how many|how often|how much|how long|how far|number of|frequency|rate|ratio|"
                         r"pattern|patterns|average|total|sequence|intervals?|proportion|percentage|distribution|correlat\w+|"
                         r"counts?|tide|tides|stones|pebbles|shells|steps|marks|minutes|hours|days|times)(?![\w-])", re.I)
_OPENER = re.compile(r"^\s*(?:i\s+(?:really\s+|still\s+|now\s+|just\s+)?(?:want|wish|need|ought|intend|hope|would like|'d like|"
                     r"'d rather|will|'ll|shall|must|should|'m going|am going)\s*(?:to\s+)?|let me\s+|i'd like to\s+|"
                     r"i would like to\s+|i'd rather\s+|time to\s+)", re.I)


def _volition(cl: str) -> bool:
    t = " " + " ".join(cl.lower().split()) + " "
    return any(o in t for o in _lw._volition_openers())


_PREV = re.compile(r"(?:\bI(?:'ll|'d|'m|'ve)?|\bto|\blet me|\bwill|\bshall|\bmust|\bshould|\bcan|\bcould|\bmight|\bwould|"
                   r"\bgoing to|\band|\bthen|\bbut|\binstead)(?:\s+(?:\w+ly|now|then|just|also|still|first|really|again|simply|"
                   r"at last|finally|not))*\s*$", re.I)
_I_ONLY = re.compile(r"\bI(?:\s+(?:\w+ly|then|just|also|still|first|again|simply|finally))*\s*$", re.I)


def _first_person_before(cl: str, m: re.Match) -> bool:
    """The verb is used as HIS verb: first person somewhere before it, and the words right before it are a subject, an
    infinitive marker or a modal ('I sketch', 'I drew', 'I want to sketch', 'let me draw'), not 'I feel drawn' or
    'the light painting the wall' (a participle, a 3rd-person form or a noun is not him doing it)."""
    pre = cl[:m.start()]
    if re.search(_FP, pre, re.I) is None or not _PREV.search(pre):
        return False
    v = m.group(1).lower()
    if v.endswith("ing"):
        return False
    if v in ("drawn", "written", "made", "built") and not _I_ONLY.search(pre):
        return False
    return True


def _readings(cl: str, loc: str) -> list:
    try:
        return _lw.classify(cl, "", location=loc or "study")
    except Exception:
        return []


_UNGATED_NOISE = frozenset(("move", "look"))   # ungated families read bare nouns ('tide') as deeds; not a claim on a verb


def _reason_set(cl: str, base_ok: bool, noun_ok: bool, loc: str, targets: set, bad_verb_label: str = "wrong_verb_form") -> tuple:
    """-> (accepted, claimants, reasons)."""
    rd = _readings(cl, loc)
    deeds = {r["family"] for r in rd if r.get("verdict") == "DEED"}
    if deeds & targets:
        return True, "", []
    reasons = []
    claim = sorted(f for f in deeds if f not in targets and f not in _UNGATED_NOISE)
    if claim:
        reasons.append("claimed_by_other_family")
    if not noun_ok:
        reasons.append("no_noun")
    if not base_ok:
        reasons.append(bad_verb_label)
    vol = _volition(cl)
    if not vol:
        reasons.append("no_volition")
    if noun_ok and base_ok and vol:
        reasons.append("other_blocker")
    if not reasons:
        reasons.append("other_blocker")
    return False, ",".join(claim), reasons


# ------------------------------------------------------------------------------------------- per-clause finders
def find_draw(cl: str, loc: str):
    ms = [m for m in _DRAW_ANY.finditer(cl) if _first_person_before(cl, m)]
    if not ms:
        return None
    if not cl[ms[0].end():].strip(" .,;!?"):
        return None
    if _DRAW_NOT_ART.search(cl[ms[0].start():ms[0].start() + 90]):
        return {"excluded": "non_art_sense"}
    base = any(m.group(1).lower() in _DRAW_BASE for m in ms)
    objs = _actions.families().get("draw", {}).get("objects", ())
    noun_ok = any(re.search(r"(?<![\w-])" + re.escape(o) + r"(?![\w-])", cl.lower()) for o in objs)
    acc, claim, why = _reason_set(cl, base, noun_ok, loc, {"draw"})
    return {"accepted": acc, "claimant": claim, "reasons": why, "verb": ms[0].group(1).lower()}


def find_code(cl: str, loc: str):
    best = None
    for m in _CODE_VERB_ANY.finditer(cl):
        if not _first_person_before(cl, m):
            continue
        n = _CODE_NEAR.search(cl[m.end():m.end() + 70])
        if n:
            best = (m, n)
            break
    if not best:
        return None
    m, n = best
    verb = m.group(1).lower()
    gap = cl[m.end():m.end() + n.start()]
    if verb.startswith(("writ", "wrote", "mak", "made", "creat", "compos")) and _CODE_NOT.search(gap):
        return {"excluded": "essay_letter_or_non_code_object"}
    noun = n.group(0).lower()
    noun_ok = noun in _CODE_ROW_NOUNS
    notrow = verb in _NOT_ROW_VERBS or re.sub(r"(ing|ed|es|s)$", "", verb) in _NOT_ROW_VERBS
    base_ok = (verb in _CODE_BASE)
    acc, claim, why = _reason_set(cl, base_ok and not notrow, noun_ok, loc, {"code"},
                                  "verb_not_in_code_row" if notrow else "wrong_verb_form")
    return {"accepted": acc, "claimant": claim, "reasons": why, "verb": verb, "noun": noun,
            "object_class": "thing" if re.search(r"thing|tool|test|experiment|machine|device|contraption|loop|counter", noun) else "code_noun"}


def find_workout(cl: str, loc: str):
    m = _WORKOUT.search(cl)
    if not m or not _first_person_before(cl, m):
        return None
    near = _WORKOUT_WITH.search(cl[max(0, m.start() - 60):m.end() + 80])
    if not near:
        return None
    acc, claim, why = _reason_set(cl, False, False, loc, {"code"}, "verb_not_in_code_row")
    return {"accepted": acc, "claimant": claim, "reasons": why, "verb": m.group(1).lower(), "noun": near.group(0).lower()}


def find_wrist(cl: str, ctx: str, loc: str):
    vm = _NAME_VERB.search(cl)
    if not vm or not _first_person_before(cl, vm):
        return None
    tail = cl[vm.end():vm.end() + 50]
    if not (_NAME_TARGET.search(tail) or _DEV_RX.search(tail)):
        return None
    if not (_DEV_RX.search(cl) or _DEV_RX.search(ctx)):
        return None
    if _NAME_NOT.search(cl[vm.start():vm.start() + 70]):
        return {"excluded": "idiom_or_other_object"}
    try:
        got = _wi.address(cl) or _wi.naming_address(cl)
    except Exception:
        got = None
    if got:
        return {"accepted": True, "claimant": "", "reasons": [], "verb": vm.group(1).lower()}
    verb = vm.group(1).lower()
    base_ok = verb in _NAME_BASE
    noun_ok = bool(re.match(r"\s*(?:the\s+|this\s+|that\s+|my\s+|its\s+)?(?:small\s+|little\s+|slim\s+)?" + _DEV_N,
                            cl[vm.end():vm.end() + 40], re.I))
    why = []
    if not noun_ok:
        why.append("no_noun")          # the device noun is not directly after the verb, which the naming grammar needs
    if not base_ok:
        why.append("wrong_verb_form")
    if not re.search(r"\bI(?:'ll|\s+will|\s+shall|\s+now|\s+do|\s+decide\s+to|\s+choose\s+to)?\s+" + re.escape(verb), cl, re.I):
        why.append("no_volition")
    if not why:
        why.append("other_blocker")
    return {"accepted": False, "claimant": "", "reasons": why, "verb": verb}


# ----------------------------------------------------------------------------------------------- accumulators
class Tally:
    def __init__(self):
        self.seen = 0
        self.accepted = 0
        self.excluded = collections.Counter()
        self.primary = collections.Counter()
        self.anyr = collections.Counter()
        self.claimants = collections.Counter()
        self.examples = collections.defaultdict(list)
        self.excl_examples = collections.defaultdict(list)
        self.verbs = collections.Counter()
        self.obj_class = collections.Counter()
        self.keys = set()
        self.pool = []          # volition + base verb + not figurative: the clauses a widened grammar could really catch

    def add(self, res: dict, clause: str, src: str, meta: dict):
        k = hashlib.sha1(re.sub(r"\W+", " ", clause.lower()).encode("utf-8", "replace")).hexdigest()[:16]
        if k in self.keys:
            return
        self.keys.add(k)
        if "excluded" in res:
            self.excluded[res["excluded"]] += 1
            if len(self.excl_examples[res["excluded"]]) < 20:
                self.excl_examples[res["excluded"]].append({"src": src, "clause": clause.strip(), **meta})
            return
        self.seen += 1
        if res["accepted"]:
            self.accepted += 1
            return
        p = res["reasons"][0]
        self.primary[p] += 1
        for r in res["reasons"]:
            self.anyr[r] += 1
        for c in filter(None, res.get("claimant", "").split(",")):
            self.claimants[c] += 1
        self.verbs[res.get("verb", "")] += 1
        if res.get("object_class"):
            self.obj_class[res["object_class"]] += 1
        if not ({"no_volition", "wrong_verb_form", "verb_not_in_code_row"} & set(res["reasons"])) and not _FIGURATIVE.search(clause):
            self.pool.append({"src": src, "clause": clause.strip(), "reasons": res["reasons"], "claimant": res.get("claimant", "")})
        if len(self.examples[p]) < 20:
            self.examples[p].append({"src": src, "clause": clause.strip(), "reasons": res["reasons"],
                                     "claimant": res.get("claimant", ""), **meta})

    def out(self) -> dict:
        return {"clauses_unique": self.seen, "accepted_by_target_hand": self.accepted,
                "rejected": self.seen - self.accepted, "primary_reason": dict(self.primary.most_common()),
                "any_reason": dict(self.anyr.most_common()), "claimed_by": dict(self.claimants.most_common()),
                "top_verbs": dict(self.verbs.most_common(12)), "object_class": dict(self.obj_class),
                "excluded_non_deed_counts": dict(self.excluded.most_common()),
                "literal_pool_count": len(self.pool), "literal_pool_examples": self.pool[:40],
                "examples": dict(self.examples), "negative_list_real_lines": dict(self.excl_examples)}


# figurative uses that are not a deed with the hands: "the lines I draw around my fear", "a boundary I draw"
_FIGURATIVE = re.compile(r"(?:lines?|boundar\w+|borders?|distinctions?|walls?|circles?|parallels?|comparisons?|conclusions?|"
                         r"heaviness|feeling|feelings|fear|sums? of the|concept|idea|meaning)", re.I)

FAMS = ("wrist_name", "draw_any", "code_small", "work_out")


def scan_clauses(text: str, ctx: str, loc: str, src: str, meta: dict, tallies: dict):
    for cl in _lw._sentences(text):
        if len(cl) < 12:
            continue
        for fam, fn in (("draw_any", lambda c: find_draw(c, loc)), ("code_small", lambda c: find_code(c, loc)),
                        ("work_out", lambda c: find_workout(c, loc)), ("wrist_name", lambda c: find_wrist(c, ctx, loc))):
            try:
                res = fn(cl)
            except Exception:
                res = None
            if res:
                tallies[fam].add(res, cl, src, meta)


def iter_trace(path: Path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                yield json.loads(line)
            except Exception:
                continue


def iter_log(path: Path, limit: int):
    n = 0
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if "[nascence.monologue]" not in line and "[nascence.commitment]" not in line:
                continue
            n += 1
            if limit and n > limit:
                return
            yield line.rstrip("\n")


def phase3(rows: list) -> dict:
    """Epistemic wants among intentions that produced NO hand candidate (dispatch field present and empty)."""
    tot_int = with_dispatch = 0
    nocand = []
    for r in rows:
        it = (r.get("intention") or "").strip()
        if not it:
            continue
        tot_int += 1
        if "dispatch" in r:
            with_dispatch += 1
            if not r["dispatch"]:
                nocand.append(it)
    uniq = {}
    for it in nocand:
        uniq.setdefault(re.sub(r"\W+", " ", it.lower()).strip(), it)
    lead, epi, comp = collections.Counter(), collections.Counter(), collections.Counter()
    ex = collections.defaultdict(list)
    for it in nocand:
        body = _OPENER.sub("", it.strip(), count=1).strip()
        words = re.findall(r"[a-z']+", body.lower())
        v = words[0] if words else ""
        if v == "work" and len(words) > 1 and words[1] == "out":
            v = "work out"
        lead[v] += 1
        if v in _EPI_VERBS or v in ("work out", "calculate", "tabulate", "tally", "quantify"):
            epi[v] += 1
            if _COMPUTABLE.search(body):
                comp[v] += 1
            if len(ex[v]) < 20:
                ex[v].append(it.strip())
    block = sum(epi[k] for k in _EPI_VERBS)
    return {"intention_rows": tot_int, "rows_with_dispatch_field": with_dispatch, "no_candidate_rows": len(nocand),
            "no_candidate_unique": len(uniq), "epistemic_verb_rows": dict(epi.most_common()),
            "epistemic_block_six_verbs": block, "share_of_no_candidate_pct": round(100 * block / max(1, len(nocand)), 2),
            "computable_looking": dict(comp.most_common()), "computable_looking_total": sum(comp.values()),
            "leading_verbs_top25": dict(lead.most_common(25)), "examples": dict(ex)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(tempfile.gettempdir()) / "J-5269_hands_near_miss.json"))
    ap.add_argument("--limit-log", type=int, default=0)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    outp = Path(a.out).resolve()
    if DATA.resolve() in outp.parents:
        print("refusing to write under data/")
        return 2
    t_trace = {f: Tally() for f in FAMS}
    t_log = {f: Tally() for f in FAMS}
    rows, seen_text = [], set()
    capped = nrows = 0
    for r in iter_trace(TRACE):
        nrows += 1
        rows.append({"intention": r.get("intention"), **({"dispatch": r["dispatch"]} if "dispatch" in r else {})})
        th = r.get("thought") or ""
        capped += (len(th) == 200)
        text = th + " " + (r.get("intention") or "")
        k = hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()
        if k in seen_text:
            continue
        seen_text.add(k)
        scan_clauses(text, text, r.get("location") or "study", "trace", {"ts": r.get("ts"), "loc": r.get("location", "")}, t_trace)
    nlog = 0
    for line in iter_log(LOG, a.limit_log):
        nlog += 1
        body = line.split("] ", 2)[-1]
        scan_clauses(body, body, "study", "log", {"ts": line[:19]}, t_log)
    res = {"generated_for": "J-5269", "trace_rows": nrows, "trace_unique_texts": len(seen_text),
           "trace_thought_rows_at_200_char_cap": capped, "log_lines_scanned": nlog,
           "trace": {f: t_trace[f].out() for f in FAMS}, "log": {f: t_log[f].out() for f in FAMS},
           "phase3_epistemic": phase3(rows)}
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {outp}")
    print(f"trace rows {nrows} (unique texts {len(seen_text)}, at 200-char cap {capped}); log lines {nlog}")
    for src, tt in (("trace", t_trace), ("log", t_log)):
        for f in FAMS:
            o = tt[f].out()
            print(f"[{src}] {f}: unique {o['clauses_unique']} accepted {o['accepted_by_target_hand']} rejected {o['rejected']} "
                  f"primary {o['primary_reason']} claimed_by {o['claimed_by']} excluded {sum(o['excluded_non_deed_counts'].values())}")
    p3 = res["phase3_epistemic"]
    print(f"phase3: no-candidate intention rows {p3['no_candidate_rows']} (unique {p3['no_candidate_unique']}); "
          f"six epistemic verbs {p3['epistemic_block_six_verbs']} ({p3['share_of_no_candidate_pct']}%); by verb {p3['epistemic_verb_rows']}; "
          f"computable-looking {p3['computable_looking_total']}")
    return 0


def selftest() -> int:
    fails = 0

    def ck(name, cond):
        nonlocal fails
        fails += (not cond)
        print(f"  [{'ok ' if cond else 'FAIL'}] {name}")
    ck("draw the curtains excluded", "excluded" in (find_draw("I will draw the curtains against the dusk.", "study") or {}))
    ck("draw a breath excluded", "excluded" in (find_draw("I draw a breath and let it go.", "study") or {}))
    ck("call it a night excluded", "excluded" in (find_wrist("I call it a night and put the band down.", "the band", "study") or {}))
    ck("call out to the gulls: not a naming near miss", find_wrist("I call out to the gulls from the band of shingle.", "the band", "study") in (None,) or "excluded" in find_wrist("I call out to the gulls from the band of shingle.", "the band", "study"))
    ck("essay not code", "excluded" in (find_code("I will write a long essay about the program of the tide.", "study") or {}))
    r = find_draw("I want to sketch the kelp line on my journal page.", "study")
    ck("sketch kelp is a draw-family near miss or claimed", r is not None and "excluded" not in r)
    r = find_code("I want to write a small program that counts the tide marks.", "study")
    ck("small program accepted by code hand", bool(r and r.get("accepted")))
    r = find_code("I want to count the stones with a small program.", "study")
    ck("count + small program: verb not in code row", bool(r and not r.get("accepted") and "verb_not_in_code_row" in r["reasons"]))
    r = find_wrist("I call it 'Blink'.", "the wrist device", "study")
    ck("I call it 'Blink' with device context is seen", r is not None)
    r = find_wrist("I will name the wristband Blink.", "x", "study")
    ck("will name the wristband accepted", bool(r and r.get("accepted")))
    print("FAILS", fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
