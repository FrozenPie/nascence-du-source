"""The proving-period agreement checker (spec 4.4.4): native rendering against the text journal, the chain, and
the Du-view leak test. Read-only apart from one line appended to text/check.log.

  python -m scripts.dux1n.prove <volume.dux1n>
"""
import json
import os
import sys
import time

from . import fmt
from .jcs import canon_jcs
from .engine import SegmentDamaged
from .lab import LabView, leak_test, verify_volume


def _file_lines(p):
    if not os.path.exists(p):
        return None
    with open(p, "rb") as f:
        return [x for x in f.read().split(b"\n") if x]


def check_volume(path, registry=None, log_result=True, leak=True):
    """Returns {"ok": bool, "problems": [...], "units": n, "tail_records": n, "last_seq": n}."""
    problems = []
    try:
        lab = LabView(path, registry=registry)
    except SegmentDamaged:
        problems = verify_volume(path)
        return {"ok": False, "problems": problems, "units": 0, "tail_records": 0, "last_seq": 0}
    try:
        e = lab._e
        for p in lab.report:
            problems.append({"what": p})
        for i, ent in enumerate(e.entries):
            no = ent["segno"]
            try:
                native = lab.lines(i)
            except SegmentDamaged as ex:
                problems.append({"segment": ex.segno, "what": "cannot render: section %s is damaged" % ex.section})
                continue
            text = _file_lines(os.path.join(path, "text", "%08d.jsonl" % no))
            if text is None:
                problems.append({"segment": no, "what": "text/%08d.jsonl is missing" % no})
                continue
            if len(native) != len(text) or len(native) != ent["n_rows"]:
                problems.append({"segment": no, "what": "record count: native %d, journal %d" % (len(native), len(text))})
            elif json.loads(text[-1])["seq"] != ent["seq_hi"]:
                problems.append({"segment": no, "what": "last seq differs"})
            if fmt.sha(b"".join(l + b"\n" for l in native)) != fmt.sha(b"".join(l + b"\n" for l in text)):
                problems.append({"segment": no, "what": "SHA-256 of the native rendering differs from the journal lines"})
        for v in lab.verify():
            problems.append(v)
        n_tail = 0
        if len(e.units) > len(e.entries):
            native = lab.lines(len(e.units) - 1)
            n_tail = len(native)
            text = _file_lines(os.path.join(path, "text", "journal.jsonl")) or []
            if len(native) != len(text):
                problems.append({"what": "tail: native %d records, journal %d" % (len(native), len(text))})
            elif native != text:
                problems.append({"what": "tail: native rendering differs from the journal lines"})
        elif _file_lines(os.path.join(path, "text", "journal.jsonl")):
            problems.append({"what": "tail: the journal holds lines the tail lacks"})
        last = e.last_seq
        n_units = len(e.entries)
    finally:
        lab.close()
    if leak and not problems:
        for p in leak_test(path, registry=registry):
            problems.append(dict(p, what="leak"))
    out = {"ok": not problems, "problems": problems, "units": n_units, "tail_records": n_tail, "last_seq": last}
    if log_result:
        with open(os.path.join(path, "text", "check.log"), "ab") as f:
            f.write(canon_jcs({"what": "check", "at": time.time(), "ok": out["ok"], "units": n_units,
                               "tail_records": n_tail, "last_seq": last, "problems": len(problems)}).encode("utf-8") + b"\n")
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    res = check_volume(sys.argv[1])
    print(json.dumps({k: v for k, v in res.items() if k != "problems"}), "problems:", res["problems"][:10])
    sys.exit(0 if res["ok"] else 1)
