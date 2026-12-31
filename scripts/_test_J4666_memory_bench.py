"""J-4666: memory_bench loaders, arms and scoring on tiny made-up files in a temp dir."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import memory_bench as mb


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        lme = Path(tmp) / "lme.json"
        row = {"question_id": "q1", "question_type": "single", "question": "what is the zebra called",
               "answer": "Pip", "question_date": "d", "haystack_session_ids": ["s1", "s2"],
               "haystack_dates": ["d1", "d2"],
               "haystack_sessions": [[{"role": "user", "content": "my zebra is called Pip"}],
                                     [{"role": "user", "content": "rain again today"}]],
               "answer_session_ids": ["s1"]}
        lme.write_text(json.dumps([row, dict(row, question_id="q2_abs")]), encoding="utf-8")
        cases = mb.load_longmemeval(lme)
        assert mb.score(cases, mb.arm_bm25, 1)["overall"] == {"n": 1, "recall": 1.0, "all_found": 1.0}
        assert mb.score(cases, mb.arm_recent, 1)["overall"]["recall"] == 0.0
        assert mb.score(cases, mb.arm_none, 1)["overall"]["recall"] == 0.0
        assert mb.score(cases, mb.arm_full, 1)["overall"]["recall"] == 1.0
        assert mb.score(cases, mb.arm_full, 1)["no_evidence_skipped"] == 1

        loc = Path(tmp) / "locomo.json"
        conv = {"speaker_a": "A", "speaker_b": "B", "session_1_date_time": "t1",
                "session_10": [{"speaker": "B", "dia_id": "D10:1", "text": "later"}],
                "session_2": [{"speaker": "A", "dia_id": "D2:1", "text": "I bought a kite",
                               "blip_caption": "a red kite"}]}
        loc.write_text(json.dumps([{"sample_id": "c", "conversation": conv, "qa": [
            {"question": "kite colour red?", "answer": "red", "category": 1, "evidence": ["D2:1; D10:1"]}]}]),
            encoding="utf-8")
        cases = mb.load_locomo(loc)
        assert [t["uid"] for t in cases[0]["turns"]] == ["D2:1", "D10:1"]
        assert cases[0]["evidence"] == {"D2:1", "D10:1"}
        assert mb.score(cases, mb.arm_bm25, 5)["overall"] == {"n": 1, "recall": 0.5, "all_found": 0.0}
        assert mb.arm_recent(cases[0]["turns"], "q", 0) == []

        out = Path(tmp) / "report.json"
        assert mb.main(["--format", "locomo", "--data", str(loc), "--out", str(out)]) == 0
        assert set(json.loads(out.read_text(encoding="utf-8"))["arms"]) == set(mb.ARMS)
        try:
            mb.main(["--format", "locomo", "--data", str(loc), "--out", str(mb._ROOT / "data" / "x.json")])
        except SystemExit as e:
            assert e.code == 2
        else:
            raise AssertionError("--out under data/ was accepted")
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
