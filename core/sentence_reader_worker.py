"""The sentence reader as a child process (plan docs/staged/sentence_meaning.md, S3).

Run by core/sentence_reader_live.py under the parser venv (spaCy is only there). Reads one JSON request per line on
stdin, {"id": n, "items": [[sentence, [previous sentences]], ...]}, writes one JSON reply per line. Ends when stdin
closes, so it cannot outlive the process that started it. Imports nothing of Du's: reader C2 is scripts/sentence_shadow.py.
"""
import json
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# Run as a script, this file puts core/ first on the path, where core/profile.py hides the standard library's profile.
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != _HERE]
sys.path.insert(0, str(_HERE.parent / "scripts"))


def read(reader, ss, items):
    """One record per sentence: the reader's own record plus what each clause said, for the veto."""
    out = []
    for s, doc, cl in reader.clauses([(s, ctx) for s, ctx in items]):
        for c in cl:
            reader.score(c)
        clauses = [dict(verb=c["verb"], best=c["best"], neg=bool(c["neg"]), mod=c["mod"], thing=c["thing"],
                        near=bool(c["sim"] >= reader.t - ss.BAND and c["sim"] - c["none"] >= reader.m)) for c in cl]
        rec = reader.decide(s, doc, cl)
        rec["clauses"] = clauses
        rec["other"] = any(t.pos_ == "VERB" and ss.subject(t) == "other" for t in doc)
        out.append(rec)
    return out


def main():
    replies = sys.stdout
    sys.stdout = sys.stderr                      # library chatter must not reach the pipe
    import sentence_shadow as ss
    reader = ss.ReaderC()

    def say(obj):
        replies.write(json.dumps(obj) + "\n")    # ASCII-escaped: safe whatever the pipe's code page
        replies.flush()

    say({"ready": True, "reader": reader.name})
    for line in sys.stdin:
        req = None
        try:
            req = json.loads(line)
            say({"id": req["id"], "records": read(reader, ss, req["items"])})
        except Exception as exc:
            say({"id": req.get("id") if isinstance(req, dict) else None, "error": f"{type(exc).__name__}: {exc}"})


if __name__ == "__main__":
    main()
