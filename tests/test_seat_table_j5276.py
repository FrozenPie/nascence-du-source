"""J-5276: seat table P0 offline test, temp-path registry and calls log only (no live data touched)."""
import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import seat_table  # noqa: E402


class SeatTableTest(unittest.TestCase):
    def test_build_and_replay(self):
        d = tempfile.mkdtemp()
        reg = os.path.join(d, "reg.jsonl")
        calls = os.path.join(d, "calls.jsonl")
        rows = [
            {"id": "P-9001", "keys": ["core.x:Foo.run#SYS"], "lane": "hot :11433 qwen3.5:9b", "status": "LIVE"},
            {"id": "P-9002", "keys": ["core.y:go"], "lane": "background :11441 command-r7b (fails over to hot)", "status": "LIVE"},
            {"id": "P-9003", "keys": ["core.z:nolane"], "lane": "", "status": "DORMANT"},
        ]
        open(reg, "w", encoding="utf-8").write("\n".join(json.dumps(r) for r in rows))
        log = [
            {"by": "core.x:10", "fn": "Foo.run", "node": "http://127.0.0.1:11433"},   # ok
            {"by": "core.y:5", "fn": "go", "node": "http://127.0.0.1:11433"},          # background failover ok
            {"by": "core.y:5", "fn": "go", "node": "http://127.0.0.1:11999"},          # mismatch
            {"by": "core.q", "fn": "other", "node": "http://127.0.0.1:11433"},         # unmapped
            {"by": "core.z", "fn": "nolane", "node": "http://127.0.0.1:11433"},        # no seat
        ]
        open(calls, "w", encoding="utf-8").write("\n".join(json.dumps(r) for r in log))
        t = seat_table.build_table(reg)
        self.assertEqual(seat_table.seat_of("P-9001", t), ["11433"])
        self.assertTrue(all(r["mode"] == "inherit" for r in t.values()))
        rep = seat_table.replay(calls, t)
        self.assertEqual((rep["ok"], rep["mismatch"], rep["unmapped"], rep["no_seat"]), (2, 1, 1, 1))


if __name__ == "__main__":
    unittest.main()


def test_single_endpoint_11441_lane_gets_no_hot_fallback_j5659():
    from core.seat_table import _ports_from_lane
    assert _ports_from_lane("witness Ramses :11441 command-r7b") == ["11441"]
    assert _ports_from_lane("background :11441, never spills onto the self lane") == ["11441"]
    assert _ports_from_lane("background :11441 command-r7b") == ["11441", "11433"]
