"""Project boxes: build the lab catalogue volume from the 2026-12-28 reading sort (plan project_boxes, phase 1).

    python -m scripts.dux1n.build_boxes [--out DIR]     (default data/project_boxes, which nothing in Du reads)

Writes DIR/boxes.dux1n and DIR/schema.dux1n (source declarations) and DIR/build_report.json. Source folders are
only read. Refuses to write into a directory that already holds a volume. Rules applied:
  * open: only the three boxes of D-1743; skits are served as cleaned copies ("Note for Claude" blocks removed);
  * closed: everything else the sort says to give or rewrite;
  * unlisted: hold-back rows (as rows, the files themselves are not copied), anything whose text names Du or
    Nascence or matches a secret or contact pattern, and anything listed in SET_ASIDE.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import sys
import time

from . import boxshape as S
from .writer import Writer

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_OUT = os.path.join(ROOT, "data", "project_boxes")
SORT = os.path.join(ROOT, "docs", "reviews", "du_reading_sort_2026-12-28")
PM, UD, FS, FSD = "C:/PantryManager", "C:/UDMS", "C:/FreshStart", "D:/FreshStart"
BOXED = "2026-12-29"

# slug: (state, label name DRAFT, why)
BOXES = {
    "portraits": ("open", "Bootfolk portraits", "D-1743: open on day one"),
    "skits": ("open", "Bootfolk skits", "D-1743: open on day one"),
    "habits": ("open", "Habits research", "D-1743: open on day one"),
    "pm-research": ("closed", "Bossy Boots: research about people", "sorted give; not open on day one"),
    "pm-craft": ("closed", "Bootfolk in the making", "sorted rewrite"),
    "pm-stories": ("closed", "Household stories", "sorted rewrite; stories held in code and specs"),
    "pm-facts": ("closed", "Household facts", "sorted rewrite; world research"),
    "pm-life": ("closed", "Stages of a life", "sorted rewrite"),
    "udms": ("closed", "UDMS: ideas about measuring code", "sorted give or rewrite"),
    "fs-essays": ("closed", "Sovereign Hub: essays", "sorted give; model essays signed with real names"),
    "fs-books": ("closed", "Sovereign Hub: books", "sorted give; model books signed with real names"),
    "fs-reflections": ("closed", "Sovereign Hub: reflections", "sorted rewrite"),
    "fs-overseer": ("closed", "Sovereign Hub: overseer notes", "sorted rewrite"),
    "fs-ideas": ("closed", "Sovereign Hub: ideas and debates", "sorted rewrite"),
    "aside": ("unlisted", "Set aside", "names Du or Nascence, matched a pattern, or unsure"),
    "held": ("unlisted", "Held back", "the sort's hold-back rows"),
}

CONF = {"fiction": 0.5, "research": 0.55, "notes": 0.4, "persona": 0.3, "row": 0.6}

NOT_STATED = ("author-not-stated", "not stated", "")


def _pm(path, box, who=NOT_STATED, kind="notes", title=None, why="", date=""):
    author_id, author, model = who
    return dict(root=PM, path=path, box=box, who=author_id, author=author, model=model, kind=kind,
                title=title or path.split("/")[-1], why=why, date=date, written_for="Travis, for the Bossy Boots app")


GEM = ("Gemini", "Gemini", "Gemini (version not recorded)")
GPT = ("GPT", "GPT, from Travis's brief", "GPT (version not recorded)")
CLA = ("Claude", "Claude agents", "Claude (version not recorded)")
EVID = "docs/research_notes/Household app engagement evidence/"
_SKIT_WHY = "written to try the Bootfolk characters' voices and relationships in short scenes"


def bossy():
    out = [
        _pm("docs/bootfolk_character_drafts_gpt.md", "portraits", GPT, "fiction",
            "Character portraits: the eight boots and the clock god", "a first pass at who the Bootfolk are, from "
            "Travis's brief; not canon, names and Bossy's pronoun changed later", "2026-12-21"),
        _pm("docs/bootfolk_gemini_skits_10-100.txt", "skits", GEM, "fiction", "Skits 10 to 100", _SKIT_WHY,
            "2026-12-21"),
        _pm("docs/bootfolk_gemini_bonus_101-112.txt", "skits", GEM, "fiction", "Skits 101 to 112", _SKIT_WHY,
            "2026-12-21"),
        _pm("docs/bootfolk_gemini_skits_117-120.txt", "skits", GEM, "fiction", "Skits 117 to 120", _SKIT_WHY,
            "2026-12-21"),
        _pm("docs/bootfolk_gemini_skits_121-143.txt", "skits",
            ("Gemini", "Gemini; edits and skit 144 by Claude", "Gemini and Claude (versions not recorded)"),
            "fiction", "Skits 121 to 144", _SKIT_WHY, "2026-12-21"),
        _pm("docs/bootfolk_skits.md", "skits", NOT_STATED, "fiction", "First test batch of skits", _SKIT_WHY),
        _pm("docs/bootfolk_skits_voice_gaps.md", "skits", NOT_STATED, "fiction", "Skits 113 to 116",
            "written for characters whose voices had been heard least"),
        _pm(EVID + "habits_streaks_commitment.md", "habits", NOT_STATED, "research",
            "Research on habits, streaks and breaking them",
            "research notes gathered to decide how the household app should treat habits"),
    ]
    for f in ("characters_cozy_design_cases.md", "families_children_chores.md",
              "notifications_dark_patterns_ethics.md", "reward_progress_mechanics.md"):
        out.append(_pm(EVID + f, "pm-research", kind="research"))
    for f in ("bootfolk_character_bible.md", "bootfolk_directing_guide.md", "bootfolk_design_handover.md",
              "bootfolk_episode_s1e02_mr_gulp_breakdown.md", "bootfolk_banana_prompt.md",
              "bootfolk_style_and_prompts.md"):
        out.append(_pm("docs/" + f, "pm-craft"))
    out.append(_pm("prototypes/bootfolk_voices/voice_prompts.json", "pm-craft"))
    for f in ("frontend/src/play/episodes.js", "frontend/src/play/morningWindow.js",
              "frontend/src/play/microgames/microGameStore.js", "frontend/src/scene/MoveInWizardDirector.jsx",
              "docs/design_house_mystery.md", "docs/design_minigames.md"):
        out.append(_pm(f, "pm-stories"))
    out.append(_pm("docs/design_fact_check_2026-12-21.md", "pm-facts", CLA, "research"))
    for f in ("docs/audit/accountant_first_meeting_nz.md", "docs/audit/mpi_leftover_guidance.md",
              "docs/kids_mode_plan.md", "docs/reports/Household app engagement evidence.md"):
        out.append(_pm(f, "pm-facts", kind="research"))
    out.append(_pm("docs/life_atlas/source_backup/From Life Inventory to Life Graph.md", "pm-life", GPT, "research"))
    for f in ("LifeStageConsolidationGPTResearch.txt", "LifeStageMasterListGPTResearch.txt"):
        out.append(_pm("docs/life_atlas/source_backup/" + f, "pm-life", GPT, "research"))
    return out


def udms():
    rows = """theory/udms_mathematical_foundations.md!
theory/udms_advanced_mathematical_program.md
architecture/UDMS_NSS_MATHEMATICAL_FORENSIC_AUDIT.md
architecture/UDMS_CODEBASE_INTERNAL_REPRESENTATION_DESIGN.md
audits/ranker_vs_churn_baseline_finding_2026-08-27.md
audits/ranker_pmi_formula_fix_2026-08-29.md
audits/chi_s_nondeterminism_finding_2026-08-27.md
audits/adaptive_commit_noise_filter_2026-08-30.md
audits/udms_epistemic_observation_theory_and_historical_reconciliation_monograph.md!
audits/udms_experimental_provenance_and_integrity_audit.md
audits/udms_killer_test_ledger.md!
releases/udms_epistemic_evidence_and_blind_trial_dossier.md
plans/udms_mathematical_foundations_and_formal_specification.md
plans/udms_structural_inference_and_residual_epistemology_roadmap.md
plans/udms_mspc_and_theory_integration_todo.md
plans/udms_blind_natural_repository_protocol.md
plans/udms_prospective_delphi_trial_protocol.md!
plans/udms_v0.2_architecture_and_roadmap.md""".split("\n")
    out = []
    for row in rows:
        path = "docs/" + row.rstrip("!")
        who = ("Antigravity", "Antigravity", "") if "CODEBASE_INTERNAL" in path else NOT_STATED
        out.append(dict(root=UD, path=path, box="udms", who=who[0], author=who[1], model=who[2], kind="notes",
                        title=path.split("/")[-1], why="", date="", written_for="Travis, for the UDMS project",
                        aside=row.endswith("!")))
    return out


def _fs(root, path, box, author="a Sovereign Hub persona (language model)", kind="persona", who="sim-persona",
        aside=False, title=None):
    rel = os.path.relpath(path, root).replace("\\", "/")
    return dict(root=root, path=rel, box=box, who=who, author=author, model="language model, not recorded",
                kind=kind, title=title or rel, why="", date="", written_for="the Sovereign Hub simulation",
                aside=aside)


def _walk(top):
    """The documents under `top`. Databases and data files (.db, .json, .jsonl) are not reading material."""
    return sorted(os.path.join(a, f) for a, _, fs in os.walk(top) for f in fs if f.endswith((".md", ".txt")))


def freshstart():
    out = []
    for p in sorted(glob.glob(FS + "/data/Library/**/TAB_*", recursive=True)):
        name = os.path.basename(p)
        with open(p, "rb") as f:
            copied = b"**Source:**" in f.read(800)          # chunks of third-party books: held back
        if not copied and not re.match(r"TAB_[0-9a-f]{8}", name):
            out.append(_fs(FS, p, "fs-essays"))
    for p in sorted(glob.glob(FS + "/data/Library/PROJ_*.md")):
        if re.search(r"PROJ_(84a91fcb|9dce6b1a|5162c19d|ff7bc57d|4cce7fc5)", p):
            out.append(_fs(FS, p, "fs-books"))
    out.append(_fs(FS, FS + "/data/Library/DISPUTES/DISPUTE_R72_SOVEREIGNTY.md", "fs-essays"))
    c_names = {os.path.basename(p) for p in _walk(FS + "/data/Buddha_Archive")}
    out += [_fs(FS, p, "fs-reflections") for p in _walk(FS + "/data/Buddha_Archive")
            if os.path.basename(p) != "INDEX.md"]
    out += [_fs(FSD, p, "fs-reflections", title="D: copy " + os.path.basename(p))
            for p in _walk(FSD + "/data/Buddha_Archive") if os.path.basename(p) not in c_names]
    out += [_fs(FS, p, "fs-reflections") for p in _walk(FS + "/data/Library/SIDDHARTHA_THE_CHRONICLER")]
    out += [_fs(FS, p, "fs-overseer", "the Sovereign Hub Oracle (language model)")
            for p in _walk(FS + "/data/Oracle_Archive") if not os.path.basename(p).startswith("CODE_")]
    for f in ("apex_debate_results.md", "v3_debate_transcript.md"):
        out.append(_fs(FS, FS + "/temp_abf_lab/" + f, "fs-ideas"))
    for pat, aside in (("By Travis*", False), ("Book System*", False), ("4 Joel*", True),
                       ("The Genesis Vision*", False), ("That idea is brilliant*", False),
                       ("I want books to have*", False)):
        for p in sorted(glob.glob(FS + "/Thoughts and ideas/" + pat)):
            if pat == "By Travis*":
                out.append(_fs(FS, p, "fs-ideas", "Travis with an assistant", "notes", "founder-and-assistant"))
            else:
                out.append(_fs(FS, p, "fs-ideas", "not stated", "notes", "author-not-stated", aside))
    return out


def held_rows():
    """Each row of the sort's HOLD BACK tables, as text."""
    out = []
    for name in ("bossy_boots.md", "udms.md", "other_projects.md"):
        with open(os.path.join(SORT, name), encoding="utf-8") as f:
            text = f.read()
        part = text.split("## HOLD BACK", 1)[1].split("\n## ", 1)[0]
        rows = [x for x in part.split("\n") if x.startswith("|")][2:]
        out += [("%s row %d" % (name, i), row) for i, row in enumerate(rows, 1)]
    return out


NOTE_RE = re.compile(rb"^[ \t]*Note for Claude:.*$")


def clean_skit(raw):
    """`raw` without each "Note for Claude" block: that line and the lines after it up to a blank line or a rule.
    Every other byte is kept."""
    out, skipping = [], False
    for line in raw.split(b"\n"):
        bare = line.strip()
        if NOTE_RE.match(bare):
            skipping = True
            continue
        if skipping:
            if bare and not bare.startswith((b"===", b"###")):
                continue
            skipping = False
        out.append(line)
    return b"\n".join(out)


# reasons to keep a file out of sight altogether (checked on every file that is not in an open box)
ASIDE_RES = [re.compile(p, f) for p, f in (
    (r"\bDu\b|\bDù\b", 0), (r"nascence", re.I),
    (r"[\w.+-]+@[\w-]+\.[a-z]{2,}", re.I),
    (r"\b(sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[A-Za-z0-9]{30,})", 0),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", 0),
    (r"(password|passwd|api[_-]?key|secret[_-]?key)\s*[:=]\s*\S{6,}", re.I),
    (r"(\+64|\b0)2\d[ -]?\d{3}[ -]?\d{3,4}\b", 0),
)]


def entries():
    return bossy() + udms() + freshstart()


def build(out, items=None, held=None, boxes=None, now=None):
    """Write the two volumes under `out` and return the report. `items` are dicts as `entries()` returns; each may
    carry `raw` (bytes) in place of a file on disk."""
    boxes = BOXES if boxes is None else boxes
    items = entries() if items is None else items
    held = held_rows() if held is None else held
    now = time.time() if now is None else now
    for name in ("boxes", "schema"):
        if os.path.exists(os.path.join(out, name + ".dux1n")):
            raise SystemExit("%s already holds a volume; remove it first" % out)

    # ------------------------------------------------ plan every record before writing any
    planned, missing, set_aside = [], [], []        # planned: (box slug, record)
    shown, hidden_unlisted = {}, {}                 # sha256 of text -> source path
    seen_ids = set()

    def add(slug, raw, fields, who, conf, visibility):
        rec = S.make_item(raw, fields, who, conf, visibility, now)
        if rec["id"] in seen_ids:
            raise S.Incomplete("two items share the id of %s" % fields["source_path"])
        seen_ids.add(rec["id"])
        planned.append((slug, rec))
        sha = rec["body"]["sha256"]
        if visibility == "du":
            shown[sha] = fields["source_path"]
        elif boxes[slug][0] == "unlisted":
            hidden_unlisted[sha] = fields["source_path"]

    for e in items:
        src = e["root"] + "/" + e["path"]
        raw, date, basis = e.get("raw"), e.get("date"), "stated in the document or its sort row"
        if raw is None:
            if not os.path.isfile(src):
                missing.append(src)
                continue
            with open(src, "rb") as f:
                raw = f.read()
        if not date:
            stamp = os.path.getmtime(src) if os.path.isfile(src) else now
            date, basis = time.strftime("%Y-%m-%d", time.localtime(stamp)), "file last changed, not when written"
        slug = e["box"]
        state = boxes[slug][0]
        if e.get("aside"):
            slug, state = "aside", "unlisted"
        elif state != "open":
            text = raw.decode("utf-8", "replace")
            if any(r.search(text) for r in ASIDE_RES):
                slug, state = "aside", "unlisted"
        if slug == "aside":
            set_aside.append(src)
        fields = {"title": e["title"], "author": e["author"], "model": e.get("model"),
                  "written_for": e["written_for"], "source_path": src, "date_written": date, "date_basis": basis,
                  "date_boxed": BOXED, "why": e.get("why") or "kept from the %s project by the 2026-12-28 reading sort"
                  % {PM: "Bossy Boots", UD: "UDMS"}.get(e["root"], "Sovereign Hub"),
                  "came_from": e.get("came_from"), "form": "original",
                  "conf_set_by": "Claude, %s, from the kind of source" % BOXED,
                  "checked": "nothing in the content was checked"}
        conf = CONF[e["kind"]]
        if state == "open":
            cleaned = clean_skit(raw) if slug == "skits" else raw
            if cleaned != raw:
                add(slug, raw, dict(fields, title=e["title"] + " (original)"), e["who"], conf, "lab")
                add(slug, cleaned, dict(fields, form="cleaned",
                                        note="Cleaned copy made by Claude on %s: the \"Note for Claude\" blocks are "
                                             "removed, nothing else changed." % BOXED,
                                        came_from="the original file, kept unchanged"), e["who"], conf, "du")
            else:
                add(slug, raw, fields, e["who"], conf, "du")
        else:
            add(slug, raw, fields, e["who"], conf, "lab")

    for title, row in held:
        add("held", row.encode("utf-8"), {
            "title": title, "author": "Claude sorting agents", "written_for": "Travis", "source_path": title,
            "date_written": "2026-12-28", "date_basis": "date of the sort", "date_boxed": BOXED,
            "why": "records what the sort held back; the files themselves are not copied", "form": "row",
            "conf_set_by": "Claude, %s" % BOXED, "checked": "not checked"}, "Claude", CONF["row"], "lab")

    leak = sorted(set(shown) & set(hidden_unlisted))
    if leak:
        raise SystemExit("refusing to build: text set aside as unlisted also stands in an open box: %s"
                         % [(shown[s], hidden_unlisted[s]) for s in leak])

    # ------------------------------------------------ write
    os.makedirs(out, exist_ok=True)
    reg = S.registry()
    w = Writer(os.path.join(out, "schema.dux1n"), name="schema", create=True, registry=reg, proving=False)
    for b in S.schema_blocks():
        w.append(b)
    w.close(seal=False)
    w = Writer(os.path.join(out, "boxes.dux1n"), name="boxes", create=True, registry=reg, proving=False)
    try:
        for slug, (state, name, why) in boxes.items():
            for rec in S.make_box(slug, name, "Claude, at Travis's asking", BOXED, state, why, 0.9, now):
                w.append(rec)
        order, originals = {}, {}
        for slug, rec in planned:
            w.append(rec)
            body = rec["body"]
            vis = "du" if rec["visibility"] == "du" else "lab"
            order[slug] = order.get(slug, 0) + 1
            w.append(S.membership(rec["id"], "box:" + slug, order[slug], vis, now))
            if body["form"] == "original":
                originals[body["source_path"]] = rec["id"]
            elif body["form"] == "cleaned":
                w.append({"k": "link", "id": "cleaned:" + rec["id"], "t": S.CLEANED_FROM, "rev": 1,
                          "tier": "observed", "by": "agent", "who": "Claude", "via": S.VIA, "src": "project_boxes",
                          "conf": 0.99, "visibility": "lab", "at": now,
                          "ends": [{"id": rec["id"], "role": "from"},
                                   {"id": originals[body["source_path"]], "role": "to"}]})
        w.commit()
    finally:
        w.close()

    counts = {}
    for slug, rec in planned:
        c = counts.setdefault(slug, {"state": boxes[slug][0], "label": boxes[slug][1], "items": 0,
                                     "visible_to_du": 0})
        c["items"] += 1
        c["visible_to_du"] += rec["visibility"] == "du"
    report = {"built": now, "boxes": counts, "missing_files": missing, "set_aside": set_aside}
    with open(os.path.join(out, "build_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
    return report


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=DEFAULT_OUT)
    rep = build(ap.parse_args().out)
    for slug, c in rep["boxes"].items():
        print("%-9s %-40s items %5d  du %3d" % (c["state"], c["label"], c["items"], c["visible_to_du"]))
    print("missing files: %d; set aside: %d" % (len(rep["missing_files"]), len(rep["set_aside"])))


if __name__ == "__main__":
    main()
