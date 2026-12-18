"""J-4362: build blind, model-mark-free Gemini packs for five label sheets (D-0838 extension).

Run from C:/Nascence:  python docs/lab/J-4362_make_gemini_packs.py
Writes docs/lab/J-4362_gemini_packs/<sheet>.md  (paste one whole file into Gemini) and
docs/lab/J-4362_gemini_packs/_maps.json (private id maps used only by J-4362_ingest_gemini.py; do NOT paste).
Reads only label-free source files; never opens any label, key or score file.
Deterministic: shuffles use fixed seeds.
"""
import csv, json, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
LAB = ROOT / "docs" / "lab"
OUT = LAB / "J-4362_gemini_packs"
OUT.mkdir(exist_ok=True)
maps = {}

FOOT = ("\n\nReply with ONLY the answer lines, one per item, in exactly the format shown, with no commentary. "
        "Judge each item on its own; do not try to balance the classes.\n")


def put(name, text):
    (OUT / f"{name}.md").write_text(text, encoding="utf-8")


# ---------- J-3400 / D-0595: F/A/L metaphor sheet (221 passages)
rows = list(csv.DictReader(open(LAB / "J-3205_data" / "labelling_sheet.csv", encoding="utf-8-sig")))
t = ("# Task: label 221 short passages as figurative or literal\n\n"
     "Each passage is a first-person report written by a simulated mind about what it senses. Label each passage:\n"
     "- F = clearly figurative (metaphor, symbol, self-narrative, or ambient-mood language that paints or personifies the scene rather than reporting a percept)\n"
     "- A = arguable\n"
     "- L = literal (plain report of what is perceived, including a sensor field named with its value, real sound or call names, real fire or sun colour)\n\n"
     "Rule: judge the passage, not the writer's intent. Do not look for anything outside this text.\n\n"
     "Answer format, one line per passage:  ID: F   (or A or L)\n" + FOOT + "\n## Passages\n\n")
for r in rows:
    t += f"### {r['id']}\n{r['passage']}\n\n"
put("J-3400_metaphor_FAL_221", t)

# ---------- J-3717: A/R/T pursuit advance (81 pairs); blind sheet as is
crit = json.load(open(LAB / "J-2996_data" / "gold_labels.json", encoding="utf-8"))["criteria"]
sheet = (LAB / "J-2996_data" / "blind_sheet.txt").read_text(encoding="utf-8")
t = ("# Task: does a new thought advance a pursuit? (81 items)\n\n"
     "Each item (G001...) has a PURSUIT, a PRIOR POSITION and a NEW THOUGHT, all written by a simulated mind. Label the NEW THOUGHT:\n"
     f"- A = {crit['A']}\n- R = {crit['R']}\n- T = {crit['T']}\n\n"
     "If you are unsure between two labels, give your best label and add a question mark after it (for example R?).\n\n"
     "Answer format, one line per item:  G001: A\n" + FOOT + "\n## Items\n\n" + sheet)
put("J-3717_pursuit_ART_81", t)

# ---------- J-4111: good/borderline/bad curiosity questions (all 60, shuffled, labels hidden)
items = json.load(open(LAB / "J-3465_control60.json", encoding="utf-8"))["items"]
order = list(range(len(items)))
random.Random(4362).shuffle(order)
maps["J-4111"] = {f"Q{k+1:02d}": items[i]["n"] for k, i in enumerate(order)}
t = ("# Task: rate 60 curiosity questions (good / borderline / bad)\n\n"
     "A simulated mind was shown some material it had recently studied or read, plus some unresolved threads, and asked to produce an open question of its own. "
     "For each item below you see that material and the question it produced. Label the question:\n"
     "- good = a real, specific, open question genuinely ABOUT something in the studied or read material (what it makes one wonder, what to find out next); answerable only by looking further\n"
     "- borderline = on the right topic but vague, generic, partly answered by the material itself, or only loosely tied to it\n"
     "- bad = off the material, generic filler, already answered in the material, or not really a question worth pursuing\n"
     "(These definitions were reconstructed from the job text, not the original labeller's wording; follow your own reading of the three words.)\n\n"
     "Answer format, one line per item:  Q01: good   (or borderline or bad)\n" + FOOT + "\n## Items\n\n")
for k, i in enumerate(order):
    it = items[i]
    t += f"### Q{k+1:02d}\nMATERIAL:\n{it['material']}\n\nQUESTION: {it['question']}\n\n"
put("J-4111_curiosity_GBB_60", t)

# ---------- J-4129: dream-arc resolved yes/no (40 arcs, no self-report line, no shadow verdicts)
sample = json.load(open(LAB / "J-3024_sample.json", encoding="utf-8"))
order = list(range(len(sample)))
random.Random(4129).shuffle(order)
maps["J-4129"] = {f"D{k+1:02d}": sample[i]["dream_id"] for k, i in enumerate(order)}
t = ("# Task: does a dream-arc resolve? (40 arcs)\n\n"
     "You are an independent reader of a dream-arc narrative; you did NOT write it. For each arc judge ONLY this: does the arc's own text show a genuine meeting, "
     "reconciliation, or resolution of its central tension by the end, or does it end without one (missed, deferred, still unfaced)? Judge the imagery itself, not any claim made about it. "
     "Be refute-biased: if the text is ambiguous or you are not sure, answer no.\n\n"
     "Use three labels: yes = genuinely resolved; no = not resolved (including ambiguous); calm = not resolved but the arc ends in a settled, restful, accepting state with no tension left unfaced.\n\n"
     "Answer format, one line per arc:  D01: no\n" + FOOT + "\n## Arcs\n\n")
for k, i in enumerate(order):
    t += f"### D{k+1:02d}\n{sample[i]['arc']}\n\n"
put("J-4129_dream_resolution_40", t)

# ---------- J-4149: 1-5 memory relevance (53 rows) from the hand sheet as is
sheet = (LAB / "J-4107_hand_sheet.txt").read_text(encoding="utf-8")
t = ("# Task: rate how relevant a retrieved memory is (53 items)\n\n"
     "A mind is replying to an input. For each numbered item you see the INPUT, the DRAFT reply, and one MEMORY fragment retrieved. "
     "Rate how relevant and useful that memory is for grounding the reply to that input, strictly:\n"
     "1 = unrelated (different topic or situation); 2 = vague shared mood only; 3 = loosely related; "
     "4 = clearly shares the specific topic or situation; 5 = directly about the same situation.\n\n"
     "Answer format, one line per item, using the number shown after the hash sign:  0: 3\n" + FOOT + "\n## Items\n\n" + sheet)
put("J-4149_memory_relevance_1to5_53", t)

json.dump(maps, open(OUT / "_maps.json", "w", encoding="utf-8"), indent=1)
(OUT / "README.md").write_text(
    "# J-4362 Gemini packs (D-0838 extension)\n\n"
    "Paste ONE whole .md file (not _maps.json) into a fresh Gemini chat, no other context. Save the reply as a text file, then ingest:\n\n"
    "    python docs/lab/J-4362_ingest_gemini.py J-3400 reply.txt   (also J-3717, J-4111, J-4129, J-4149)\n\n"
    "Output is written next to the sheet under docs/lab/ as *_gemini* files with provenance model-labelled (gemini), plus an agreement/kappa read against the first labeller.\n"
    "Packs contain no first labels, keys, shadow verdicts or the dreamer's own unresolved_core self-report.\n", encoding="utf-8")
print("packs:", sorted(p.name for p in OUT.iterdir()))
