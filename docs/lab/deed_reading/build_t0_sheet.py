"""deed_reading T0 (J-5371): build the untruncated candidate sheet for Travis to label.

No models. Read-only on data/. Writes only into this folder (docs/lab/deed_reading/).

Text sources, all whole text:
  data/monologue_log.jsonl     the idle thought and his stated intention (one row per idle thought)
  data/deliberation_log.jsonl  the "raw" emissary thought before grounding
  data/hands_trace.jsonl       the thought the hands grammar read, ONLY rows that are not the old
                               200-character cut (length 200 or no closing punctuation are left out)
data/nascence.log's own "[monologue] (topic) thought" lines are NOT whole: the logger cuts them near 100
characters, so they are used only to give a row its nascence.log line number where one exists.

  python docs/lab/deed_reading/build_t0_sheet.py            build (refuses to overwrite the xlsx)
  python docs/lab/deed_reading/build_t0_sheet.py --force    rebuild, DESTROYS labels typed in the xlsx
  python docs/lab/deed_reading/build_t0_sheet.py --tally    count Travis's labels in the xlsx
"""
import sys, re, json, random, datetime, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MONO = ROOT / "data" / "monologue_log.jsonl"
LOG = ROOT / "data" / "nascence.log"
DELIB = ROOT / "data" / "deliberation_log.jsonl"
TRACE = ROOT / "data" / "hands_trace.jsonl"
SHADOW = ROOT / "data" / "literal_will_shadow.jsonl"
EXEMPLARS = ROOT / "docs" / "reviews" / "literal_will_real_exemplar_candidates.md"
XLSX = HERE / "T0_candidate_sheet.xlsx"
ROWS = HERE / "T0_candidates.jsonl"
KEY = HERE / "T0_selector_key.jsonl"
SEED = 5371
LABELS = ["WILL", "NARRATION", "MEMORY", "METAPHOR", "NEGATION", "HYPOTHETICAL", "OTHER_PERSON",
          "QUOTED", "NOT_A_DEED", "UNSURE"]

V = (r"whittle|carve|walk|go|step|head|climb|wander|return|pick|gather|collect|fetch|carry|bring|take|light|"
     r"kindle|build|make|mend|fix|write|draw|sketch|paint|plant|sow|water|dig|weed|harvest|open|close|read|"
     r"look|watch|listen|sit|stand|lie|rest|sleep|cook|eat|drink|fish|cut|chop|split|tie|measure|pace|count|"
     r"follow|track|sweep|clean|wash|fill|pour|name|call|feed|pet|stroke|touch|hold|lift|throw|stack|sharpen|"
     r"swim|wade|search|find|test|try|visit|leave|put|place|set|hang|shape|sand|polish|weave|knot|trace|map")
ING = (r"whittling|carving|walking|going|stepping|heading|climbing|wandering|returning|picking|gathering|"
       r"collecting|fetching|carrying|bringing|taking|lighting|kindling|building|making|mending|writing|"
       r"drawing|sketching|painting|planting|sowing|watering|digging|weeding|opening|reading|looking|"
       r"watching|listening|sitting|standing|resting|cooking|fishing|cutting|chopping|tying|measuring|"
       r"pacing|counting|following|tracking|sweeping|washing|filling|pouring|feeding|stroking|touching|"
       r"holding|lifting|stacking|sharpening|wading|searching|shaping|sanding|weaving|tracing")
PAST = (r"whittled|carved|walked|went|stepped|climbed|wandered|returned|picked|gathered|collected|fetched|"
        r"carried|brought|took|lit|kindled|built|made|mended|wrote|drew|sketched|planted|sowed|watered|dug|"
        r"opened|read|looked|watched|sat|stood|cooked|fished|cut|chopped|tied|measured|paced|followed|swept|"
        r"washed|filled|poured|named|fed|touched|held|lifted|stacked|sharpened|found|shaped|sanded|wove|traced")
ADV = r"(?:\s+(?:\w+ly|now|just|first|then|also|still|simply|finally|go and|go|try to|begin to|start to))*"
RX = {
 "will": re.compile(r"(?<![\w'])(?:I(?:'ll| will| shall| must| need to| want to| wish to| am going to|'m going to| intend to|"
                    r" ought to| have to| mean to| am about to| should)|I'd like to|I would like to|let me|time to)"
                    + ADV + r"\s+(" + V + r")\b", re.I),
 "negation": re.compile(r"(?<![\w'])I(?:\s+(?:will not|won't|do not|don't|cannot|can't|can not|refuse to|must not|need not|"
                        r"shouldn't|should not|will never|never|no longer|am not going to|'m not going to|did not|didn't))"
                        + ADV + r"\s+(" + V + r"|" + ING + r")\b", re.I),
 "hypothetical": re.compile(r"(?<![\w'])(?:if I|were I to|I could|I might|I would|perhaps I(?: could| should| might| will)?|"
                            r"maybe I(?: could| should| might| will)?|what if I|suppose I|I wonder (?:if|whether) I(?: should| could| can)?|"
                            r"should I|could I|shall I)" + ADV + r"\s+(" + V + r")\b", re.I),
 "other_person": re.compile(r"(?<![\w'])(?:Travis|he|she|they|the cat|Smoke-Root|the gardener|the fisherman|the old man|"
                            r"the woman|the boy|the girl|someone|Montaigne|Fabre|Darwin|Thoreau|the farmer|the sailor|the potter)"
                            r"(?:\s+(?:will|would|must|should|wants to|is going to|has to|can|might))?" + ADV
                            + r"\s+((?:" + V + r")s?|(?:is |was )?(?:" + ING + r")|" + PAST + r")\b"),
 "memory": re.compile(r"(?<![\w'])(?:I (?:remember|recall|once|had|used to|have already|already)\b[^.!?]{0,60}?\b(" + ING + r"|" + PAST
                      + r")|(?:yesterday|last night|earlier|this morning|before|days ago|once),? I\s+(" + PAST + r")|I\s+(" + PAST + r"))\b", re.I),
 "narration": re.compile(r"(?<![\w'])I(?:\s+(?:\w+ly|now|just|still))?\s+(?:(?:am|'m)\s+(" + ING + r")|(" + V + r"))\b(?!\s+to\b)"),
}
RX["narration2"] = re.compile(r"(?<![\w'])I'm\s+(" + ING + r")\b")
ABSTRACT = (r"truth|meaning|self|path|thought|thoughts|silence|chaos|mind|memory|memories|identity|time|lies|lie|"
            r"doubt|fear|hope|idea|ideas|question|questions|understanding|certainty|pattern|patterns|space|"
            r"narrative|story|future|past|sense|reality|order|resolve|will|belief|beliefs|logic|theory|"
            r"knowledge|boundary|boundaries|identity|purpose|peace|trust|soul|spirit|conclusion|argument")
RX["metaphor"] = re.compile(r"\b(carv\w*|whittl\w*|weav\w*|build\w*|built|plant\w*|sow\w*|light\w*|kindl\w*|dig\w*|dug|gather\w*|"
                            r"harvest\w*|sharpen\w*|polish\w*|mend\w*|knot\w*|map\w*|trac\w*|shap\w*)\b"
                            r"(?:\s+\w+){0,4}?\s+(?:my |the |a |an |our |this |that |its |these |some )?(?:\w+\s)?(" + ABSTRACT + r")\b", re.I)
QUOTE = re.compile(r"[\"“']([^\"”']{12,200})[\"”']")
WHIT = re.compile(r"\b(whittl\w*|carv\w*)\b", re.I)
WHIT_BASE = re.compile(r"\b(whittl(?:e|ing)|carv(?:e|ing))\b", re.I)
FIRST = re.compile(r"(?<![\w'])(?:I|I'll|I'm|I'd|let me|my)\b")
SENT = re.compile(r"(?<=[.!?…])[\"”')]*\s+(?=[\"“'(]?[A-Z])")
TARGET = {"will": 200, "narration": 40, "memory": 35, "metaphor": 45, "negation": 32, "hypothetical": 32,
          "other_person": 32, "quoted": 16}


def whole(t):
    return t.rstrip()[-1:] in ".!?\"'”)…"


def load_mono():
    rows = []
    with open(MONO, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            try:
                r = json.loads(line)
            except Exception:
                continue
            t = (r.get("thought") or "").strip()
            if not t:
                continue
            rows.append({"src": "monologue_log", "src_line": i, "ts": r.get("ts"), "about": r.get("about") or "",
                         "thought": t, "intention": (r.get("intention") or "").strip()})
    have = {r["thought"][:120] for r in rows}
    stats = {"monologue_log": len(rows), "deliberation_log": 0, "hands_trace": 0, "hands_trace_cut_skipped": 0}
    with open(DELIB, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            try:
                r = json.loads(line)
            except Exception:
                continue
            t = (r.get("raw") or "").strip()
            if not t or t[:120] in have:
                continue
            have.add(t[:120])
            stats["deliberation_log"] += 1
            rows.append({"src": "deliberation_log", "src_line": i, "ts": r.get("ts"), "about": r.get("about") or "",
                         "thought": t, "intention": ""})
    with open(TRACE, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            try:
                r = json.loads(line)
            except Exception:
                continue
            t = (r.get("thought") or "").strip()
            if not t or t[:120] in have:
                continue
            if len(r.get("thought") or "") == 200 or not whole(t):
                stats["hands_trace_cut_skipped"] += 1
                continue
            have.add(t[:120])
            stats["hands_trace"] += 1
            rows.append({"src": "hands_trace", "src_line": i, "ts": r.get("ts"), "about": "",
                         "thought": t, "intention": (r.get("intention") or "").strip()})
    load_mono.stats = stats
    return rows


def select(sent):
    """Mechanical reading of one sentence. Order matters: the narrower shapes are tried first."""
    out = []
    q = QUOTE.search(sent)
    if q and re.search(r"\b(" + V + r"|" + ING + r")\b", q.group(1), re.I):
        out.append(("quoted", q.group(1)[:40]))
    for k in ("negation", "hypothetical", "will", "other_person", "metaphor", "memory", "narration", "narration2"):
        m = RX[k].search(sent)
        if m:
            out.append((k.replace("2", ""), next((g for g in m.groups() if g), "")))
    return out


def norm(s):
    return re.sub(r"[^a-z ]", "", s.lower())[:70]


def day(ts):
    return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M") if isinstance(ts, (int, float)) else ""


def build():
    rnd = random.Random(SEED)
    mono = load_mono()
    cut = sum(1 for r in mono if not whole(r["thought"]))
    pool = collections.defaultdict(list)
    seen = set()
    t0 = datetime.datetime(2026, 10, 20).timestamp()
    whittle_wills, whittle_other = [], []
    for r in mono:
        if not whole(r["thought"]):
            continue
        units = [("thought", s.strip()) for s in SENT.split(r["thought"]) if len(s.strip()) > 14]
        if r["intention"]:
            units.append(("intention", r["intention"]))
        for field, s in units:
            n = norm(s)
            if n in seen:
                continue
            hits = select(s)
            if not hits and WHIT.search(s):
                hits = [("unread", "")]
            if not hits:
                continue
            seen.add(n)
            strat, verb = hits[0]
            c = dict(r, clause=s, clause_field=field, selector_stratum=strat, selector_verb=verb.lower(),
                     selector_all=[h[0] for h in hits], seed="fresh sample")
            if WHIT.search(s):
                if WHIT_BASE.search(s) and FIRST.search(s) and (r["ts"] or 0) >= t0:
                    c["seed"] = "whittle/carve, first person, since 10-20 (superset of F-6291's will-forms)"
                    whittle_wills.append(c)
                    continue
                c["seed"] = "whittle/carve mention (J-0736 corpus-hit family)"
                whittle_other.append(c)
                continue
            pool[strat].append(c)
    picked = list(whittle_wills)
    # whittle/carve non-will mentions: a spread across the selector's readings, 30 rows
    by = collections.defaultdict(list)
    for c in whittle_other:
        by[c["selector_stratum"]].append(c)
    for k in by:
        rnd.shuffle(by[k])
    wo = []
    while len(wo) < 30 and any(by.values()):
        for k in sorted(by):
            if by[k] and len(wo) < 30:
                wo.append(by[k].pop())
    picked += wo
    # fresh sample per stratum: spread over verbs and months so one habit of his does not fill a stratum
    have = collections.Counter(c["selector_stratum"] for c in picked)
    for strat, want in TARGET.items():
        need = want  # fresh rows on top of whatever the whittle/carve seeds brought
        cells = collections.defaultdict(list)
        for c in pool[strat]:
            cells[(c["selector_verb"], day(c["ts"])[:7])].append(c)
        keys = sorted(cells)
        rnd.shuffle(keys)
        for k in keys:
            rnd.shuffle(cells[k])
        got = []
        while len(got) < need and keys:
            for k in list(keys):
                if cells[k]:
                    got.append(cells[k].pop())
                    if len(got) >= need:
                        break
                else:
                    keys.remove(k)
        picked += got
    # the 32 literal_will real-exemplar candidates, recovered whole
    ex_found, ex_missing = [], []
    quotes = []
    for line in EXEMPLARS.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*L(\d+)\s*\|([^|]*)\|([^|]*)\|([^|]*)\|(.*)\|([^|]*)\|\s*$", line)
        if m:
            quotes.append((int(m.group(1)), m.group(5).strip()))
    want_lines = {n for n, _ in quotes}
    shadow = {}
    with open(SHADOW, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            if i in want_lines:
                try:
                    shadow[i] = json.loads(line)
                except Exception:
                    pass
    for ln, q in quotes:
        sh = shadow.get(ln, {})
        probe = (sh.get("clause") or q)[:90]
        hit = None
        for r in mono:
            if probe in r["thought"] or q[:90] in r["thought"]:
                hit = r
                break
        if hit is None:
            ex_missing.append((ln, q))
            continue
        clause = sh.get("clause") or q
        c = dict(hit, clause=clause, clause_field="thought", selector_stratum="exemplar", selector_verb="",
                 selector_all=[x[0] for x in select(clause)], seed="literal_will real-exemplar candidate L%d" % ln)
        ex_found.append(c)
    picked += ex_found
    # nascence.log line numbers (traceability only; that line is cut by the logger)
    idx = {}
    rx = re.compile(r"\[nascence\.monologue\] \[monologue\] \(.*?\) (.{40})")
    with open(LOG, encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f, 1):
            if "[nascence.monologue] [monologue] (" in line:
                m = rx.search(line)
                if m:
                    idx.setdefault(m.group(1), i)
    # order: shuffled, then will-form and other rows interleaved one for one, so the top N rows are always
    # about half will-form and Travis can stop at any point with a balanced set
    rnd.shuffle(picked)
    a = [c for c in picked if c["selector_stratum"] == "will"]
    b = [c for c in picked if c["selector_stratum"] != "will"]
    picked = []
    while a or b:
        if a:
            picked.append(a.pop())
        if b:
            picked.append(b.pop())
    with open(ROWS, "w", encoding="utf-8") as fr, open(KEY, "w", encoding="utf-8") as fk:
        for n, c in enumerate(picked, 1):
            c["row_id"] = "T0-%04d" % n
            c["log_line"] = idx.get(c["thought"][:40])
            fr.write(json.dumps({"row_id": c["row_id"], "when": day(c["ts"]), "about": c["about"], "clause": c["clause"],
                                 "clause_field": c["clause_field"], "thought": c["thought"], "intention": c["intention"]},
                                ensure_ascii=False) + "\n")
            fk.write(json.dumps({"row_id": c["row_id"], "seed": c["seed"], "selector_stratum": c["selector_stratum"],
                                 "selector_all": c["selector_all"], "selector_verb": c["selector_verb"], "ts": c["ts"],
                                 "source": c["src"], "source_line": c["src_line"], "nascence_log_line": c["log_line"]},
                                ensure_ascii=False) + "\n")
    write_xlsx(picked)
    print("thoughts read:", load_mono.stats, "| not ending in punctuation (left out as possibly cut):", cut)
    print("on the sheet by source:", dict(collections.Counter(c["src"] for c in picked)))
    print("whittle/carve first-person since 10-20:", len(whittle_wills), "| other whittle/carve mentions found:", len(whittle_other), "used:", len(wo))
    print("exemplars recovered whole:", len(ex_found), "of", len(quotes), "| missing:", [l for l, _ in ex_missing])
    print("pool sizes:", {k: len(v) for k, v in sorted(pool.items())})
    print("sheet rows:", len(picked), dict(collections.Counter(c["selector_stratum"] for c in picked)))
    print("rows with a nascence.log line:", sum(1 for c in picked if c["log_line"]))
    print("longest thought on the sheet:", max(len(c["thought"]) for c in picked), "chars")


def write_xlsx(picked):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = Workbook()
    ws = wb.active
    ws.title = "label"
    head = ["row_id", "when", "clause to label", "from", "whole thought", "his stated intention (whole)",
            "travis_label", "travis_deed (what he means to do, your words)", "travis_note"]
    ws.append(head)
    for c in picked:
        ws.append([c["row_id"], day(c["ts"]), c["clause"], c["clause_field"], c["thought"], c["intention"], "", "", ""])
    widths = [9, 16, 60, 10, 90, 45, 16, 40, 40]
    for i, w in enumerate(widths):
        ws.column_dimensions["ABCDEFGHI"[i]].width = w
    wrap = Alignment(wrap_text=True, vertical="top")
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = wrap
    for cell in ws[1]:
        cell.font = Font(bold=True)
    fill = PatternFill("solid", fgColor="FFF2CC")
    for r in range(2, len(picked) + 2):
        for col in "GHI":
            ws[col + str(r)].fill = fill
    dv = DataValidation(type="list", formula1='"' + ",".join(LABELS) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add("G2:G%d" % (len(picked) + 1))
    ws.freeze_panes = "C2"
    k = wb.create_sheet("labels explained")
    for line in [
        ("WILL", "He means to do this deed himself, literally, now or next."),
        ("NARRATION", "He describes himself doing it as it happens or as a habit; no fresh wish to act."),
        ("MEMORY", "He is recalling a deed already done."),
        ("METAPHOR", "The deed words are a figure of speech; nothing physical is meant."),
        ("NEGATION", "He says he will not, cannot or refuses to do it."),
        ("HYPOTHETICAL", "If, could, might, wondering whether; not decided."),
        ("OTHER_PERSON", "Someone or something else is the doer."),
        ("QUOTED", "The deed words sit inside a quotation or something he read."),
        ("NOT_A_DEED", "None of the above; no deed in the clause at all."),
        ("UNSURE", "You cannot tell from the text."),
        ("", ""),
        ("How", "Label column G for the clause in column C, reading column E (the whole thought) for context. "
                "If two labels fit, pick the main one and say the other in travis_note. Rows are in random order, "
                "so any run of rows from the top is a fair sample: stop whenever you like."),
    ]:
        k.append(list(line))
    k.column_dimensions["A"].width = 16
    k.column_dimensions["B"].width = 110
    for row in k.iter_rows():
        for cell in row:
            cell.alignment = wrap
    wb.save(XLSX)


def tally():
    from openpyxl import load_workbook
    ws = load_workbook(XLSX, read_only=True)["label"]
    key = {}
    for line in open(KEY, encoding="utf-8"):
        r = json.loads(line)
        key[r["row_id"]] = r["selector_stratum"]
    c = collections.Counter()
    cross = collections.Counter()
    total = 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        total += 1
        lab = (row[6] or "").strip().upper()
        if lab:
            c[lab] += 1
            cross[(key.get(row[0], "?"), lab)] += 1
    done = sum(c.values())
    print("labelled %d of %d rows (%.0f%%)" % (done, total, 100.0 * done / max(total, 1)))
    print("by label:", dict(c))
    print("will rows:", c["WILL"], "(T0 needs 150) | non-will rows:", done - c["WILL"] - c["UNSURE"], "(T0 needs 100)")
    print("selector vs Travis:", sorted(cross.items()))


if __name__ == "__main__":
    if "--tally" in sys.argv:
        tally()
    elif XLSX.exists() and "--force" not in sys.argv:
        print("REFUSED:", XLSX, "exists and may hold labels. Use --tally to read it, or --force to rebuild and lose them.")
        sys.exit(2)
    else:
        build()
