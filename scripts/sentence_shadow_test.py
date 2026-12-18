"""Offset / resume / no-double-rows checks for sentence_shadow.py, on temp files with a stand-in reader (no models).
    python scripts/sentence_shadow_test.py"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sentence_shadow as ss  # noqa: E402


class Fake:
    def read(self, items):
        return [dict(purpose="reports", act=[], negated=False, thing=None, sim=None, nearest=None, best_act=None,
                     none_sim=None, mod=None, phrase=None, reader="fake") for _ in items]


def line(ts, text):
    return (json.dumps({"ts": ts, "cycle": "c", "thought": text, "hands": [], "acted": [], "dispatch": [],
                        "location": "study"}) + "\n").encode("utf-8")


def main():
    with tempfile.TemporaryDirectory() as d:
        trace, out = Path(d) / "trace.jsonl", Path(d) / "out.jsonl"
        go = lambda **k: ss.run(trace, out, make_reader=Fake, chunk=2, **k)
        sents = lambda: [json.loads(x)["sentence"] for x in out.read_text(encoding="utf-8").splitlines()]
        third = line(30.0, "I open the door. I watch the bird.")
        trace.write_bytes(line(10.0, "Too old to be read.") + line(20.0, "I light the lamp. It burns well.") + third[:25])
        go(since=15.0)
        assert sents() == ["I light the lamp.", "It burns well."], sents()        # since, and a half line left alone
        go()
        assert len(sents()) == 2                                                 # nothing new, nothing doubled
        with open(trace, "ab") as f:
            f.write(third[25:])
        go()
        assert sents()[2:] == ["I open the door.", "I watch the bird."], sents()  # the finished line, once
        full = out.read_bytes()

        state = Path(str(out) + ".state.json")                                    # killed before the offset was saved
        state.write_text(json.dumps(dict(offset=0, head=ss._head(trace), last_ts=14.9, ctx=[], ctx_ts=0.0)))
        go()
        assert len(sents()) == 4, sents()

        lines = full.splitlines(keepends=True)                                    # killed mid-write of the log
        out.write_bytes(b"".join(lines[:3]) + lines[3][:12])
        s = json.loads(state.read_text())
        s.update(offset=json.loads(lines[1])["ref"]["end"], last_ts=20.0)
        state.write_text(json.dumps(s))
        go()
        assert sents() == ["I light the lamp.", "It burns well.", "I open the door.", "I watch the bird."], sents()

        trace.write_bytes(third + line(40.0, "I walk to the shore."))             # rotated: old rows kept in the tail
        go()
        assert sents()[4:] == ["I walk to the shore."], sents()
        with open(trace, "ab") as f:
            f.write(b"not json\n" + line(50.0, "I sit here quietly."))
        assert go()["bad_lines"] == 1
        assert len(sents()) == 6 and len(set(sents())) == 6, sents()
    print("OK sentence_shadow offset/resume")


if __name__ == "__main__":
    main()
