"""J-4472: post-D-0577 chunked-note sample builder (used by _lab_J3288_build_sample.py --chunked).
READ-ONLY on live DB (ro immutable URI), data/Study and data/study_note_chunking_log.jsonl.
Recovers, for each chunked study note, the CHUNK its compose call actually saw: rebuild the session passage from the
reading fragments, check its length against the chunking-log row, re-run core.study_note's own _chunk_session/_pick_chunks
(source lifted by ast, no import of core, no side effects), and map the session's notes (by time) onto the chosen chunks."""
from __future__ import annotations
import ast, json, re, collections
from pathlib import Path


def load_chunk_funcs(src_path):
    src = Path(src_path).read_text(encoding="utf-8")
    tree = ast.parse(src)
    keep = {"_cut_point", "_chunk_session", "_pick_chunks"}
    code = "import re\n_CHUNK_CHARS = 5000\n_MAX_NOTES_PER_SESSION = 3\n" + "\n".join(
        ast.get_source_segment(src, n) for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in keep)
    ns = {}
    exec(code, ns)
    return ns["_chunk_session"], ns["_pick_chunks"]


def build(c, parse_note, a, stats):
    chunk_session, pick_chunks = load_chunk_funcs(a.core_study_note)
    log = [json.loads(l) for l in open(a.chunk_log, encoding="utf-8") if l.strip()]
    t0 = log[0]["ts"] - 120
    notes = c.execute("SELECT fragment_id,timestamp,source_id,encounter_id FROM memory_fragments WHERE origin='study' AND "
                      "source_type='study_note' AND timestamp>=? ORDER BY timestamp", (t0,)).fetchall()
    reading = [dict(x) for x in c.execute("SELECT encounter_id,source_id,content,timestamp FROM memory_fragments "
                                          "WHERE origin='reading' AND timestamp>=? ORDER BY timestamp", (t0 - 3600,))]
    enc_first, enc_text = {}, collections.defaultdict(list)
    for f in reading:
        enc_first.setdefault(f["encounter_id"], f)
        enc_text[f["encounter_id"]].append(re.sub(r"^\[From '.*?'\]\s*", "", f["content"], count=1))
    book_encs = collections.defaultdict(list)
    for e, f in enc_first.items():
        book_encs[f["source_id"]].append((f["timestamp"], e))
    for b in book_encs:
        book_encs[b].sort()
    parsed = []
    for r in notes:
        p = Path(r["source_id"])
        parsed.append((r, parse_note(p) if p.exists() else None))
    used = [False] * len(parsed)
    out, st = [], collections.Counter()
    for row in log:
        if row["notes"] < 1 or row["front_matter_skipped"]:
            st["row_skipped_fm_or_zero"] += 1
            continue
        cands = [i for i, (r, n) in enumerate(parsed) if not used[i] and n and 0 <= row["ts"] - r["timestamp"] <= 600
                 and n["book"][:60] == row["book"][:60]]
        if len(cands) < row["notes"]:
            st["row_notes_not_found"] += 1
            continue
        mine = cands[-row["notes"]:]
        for i in mine:
            used[i] = True
        e0 = parsed[mine[0]][0]["encounter_id"]
        if e0 not in enc_first or not row["sittings"]:
            st["no_first_encounter"] += 1
            continue
        bk = enc_first[e0]["source_id"]
        lst = book_encs[bk]
        start = next((k for k, (_, e) in enumerate(lst) if e == e0), None)
        if start is None:
            st["no_start"] += 1
            continue
        encs = [e for _, e in lst[start:start + row["sittings"]]]
        passage = " ".join(" ".join(enc_text[e]) for e in encs)
        if abs(len(passage) - row["chars"]) > max(5, 0.01 * row["chars"]):
            st["len_mismatch"] += 1
            continue
        spans = chunk_session(passage)
        if len(spans) != row["chunks_total"]:
            st["span_count_mismatch"] += 1
            continue
        chosen = pick_chunks(len(spans), 3)
        if len(chosen) != row["chunks_chosen"] or len(chosen) != len(mine):
            st["chosen_mismatch"] += 1
            continue
        st["rows_ok"] += 1
        for idx, ni in zip(chosen, mine):
            r, n = parsed[ni]
            a0, b0 = spans[idx]
            seg = passage[a0:b0].strip()
            ok_chars = n["chars"] is None or abs(n["chars"] - (b0 - a0)) <= max(50, 0.1 * (b0 - a0))
            st["chars_agree" if ok_chars else "chars_disagree"] += 1
            if n["revised"] or not n["key_facts"] or not ok_chars:
                st["note_dropped"] += 1
                continue
            out.append({"fragment_id": r["fragment_id"], "ts": r["timestamp"], "note_file": r["source_id"], **n,
                        "book_path": bk, "session_chars": len(passage), "chunk_idx": idx, "chunks_total": len(spans),
                        "passage_chars": len(seg), "passage_seen": seg})
    stats.update(st)
    return out
