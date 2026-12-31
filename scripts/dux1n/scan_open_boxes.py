"""Project boxes: pattern scan for personal data and secrets over every source file of the three open boxes.

    python -m scripts.dux1n.scan_open_boxes

Writes docs/reviews/project_boxes_open_scan.md: file, line and kind of each hit. Matched values are never written.
"""
import os
import re
import sys

from .build_boxes import BOXES, ROOT, bossy

OUT = os.path.join(ROOT, "docs", "reviews", "project_boxes_open_scan.md")

PATTERNS = (
    ("email address", r"[\w.+-]+@[\w-]+\.[a-z]{2,}", re.I),
    ("API key or token", r"\b(sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|"
                         r"gh[pousr]_[A-Za-z0-9]{30,}|xox[abprs]-[A-Za-z0-9-]{10,})", 0),
    ("private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", 0),
    ("password or secret assignment", r"(password|passwd|api[_-]?key|secret|token)\s*[:=]\s*\S{6,}", re.I),
    ("phone number", r"(\+64|\b0)[2-9]\d?[ -]?\d{3}[ -]?\d{3,4}\b", 0),
    ("bank or card number", r"\b\d{2}-\d{4}-\d{7}-\d{2,3}\b|\b(?:\d[ -]?){15,16}\b", 0),
    ("street address", r"\b\d{1,4}[A-Za-z]?\s+[A-Z][a-z]+\s+(Street|Road|Avenue|Drive|Lane|Crescent|Terrace|Place)\b",
     0),
    ("IRD or date of birth", r"\b(IRD number|date of birth|DOB)\b", re.I),
    ("PIN or access code", r"\b(PIN|alarm code|door code)\b", 0),
    ("local path or user name", r"[A-Za-z]:[\\/](Users|PantryManager)|USER", 0),
    ("web address", r"https?://", re.I),
    ("Travis named", r"\b(Travis|founder)\b", re.I),
    ("Du or Nascence named", r"\bDu\b|\bDù\b|[Nn]ascence", 0),
    ("text addressed to an assistant", r"\b(Claude|Gemini|ChatGPT|GPT)\b", 0),
    ("app instruction line", r"^\s*App action:", 0),
)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    open_boxes = {s for s, v in BOXES.items() if v[0] == "open"}
    lines = ["# Project boxes: pattern scan of the three open boxes (source files, before cleaning)", "",
             "Made by `python -m scripts.dux1n.scan_open_boxes`. File, line and kind only; no matched text.", ""]
    totals, detail = {}, []
    for e in (x for x in bossy() if x["box"] in open_boxes):
        path = e["root"] + "/" + e["path"]
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read().split("\n")
        hits = {}
        for kind, pat, flags in PATTERNS:
            rx = re.compile(pat, flags)
            found = [n for n, line in enumerate(text, 1) if rx.search(line)]
            if found:
                hits[kind] = found
                totals[kind] = totals.get(kind, 0) + len(found)
        detail += ["## %s (%d lines)" % (path, len(text)), ""]
        detail += ["- %s: line %s" % (k, ", ".join(map(str, v))) for k, v in hits.items()] or ["- no hits"]
        detail.append("")
    lines += ["| Kind | Lines hit |", "|---|---|"] + ["| %s | %d |" % kv for kv in totals.items()] + [""] + detail
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(totals)


if __name__ == "__main__":
    main()
