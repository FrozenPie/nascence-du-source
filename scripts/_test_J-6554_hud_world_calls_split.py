"""J-6554: the HUD world-calls card is two cards, said and held. Temp dir only, no model, no live file."""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")

from hud import server  # noqa: E402

assert Path(server.__file__).resolve().is_relative_to(ROOT), server.__file__


def main():
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        rows = [
            {"ts": 100.0, "moment": "a", "outcome": "heeded", "heeded": 1, "latency_min": 3.0},             # old row: said
            {"ts": 200.0, "moment": "b", "outcome": "ignored", "heeded": 0, "latency_min": 25.0, "told": 1},
            {"ts": 300.0, "moment": "c", "outcome": "heeded", "heeded": 1, "latency_min": 5.0, "told": 0},
            {"ts": 400.0, "moment": "d", "outcome": "ignored", "heeded": 0, "latency_min": 25.0, "told": 0},
            {"ts": 500.0, "moment": "e", "outcome": "ignored", "heeded": 0, "latency_min": 25.0, "told": 0},
        ]
        (d / "social_moves.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        live = server.DATA_DIR
        server.DATA_DIR = d
        try:
            said = server.load_monitor("social_world_school")
            held = server.load_monitor("social_world_school_held")
            index = server.load_monitors_index()
        finally:
            server.DATA_DIR = live
        assert said["kind"] == "vars" and said["heeded"] == [1, 0] and said["ts"] == [100.0, 200.0], said
        assert held["kind"] == "vars" and held["heeded"] == [1, 0, 0] and held["ts"] == [300.0, 400.0, 500.0], held
        assert "told" not in said and "latency_min" not in held
        ids = [c["id"] for c in index["hold"]]
        assert "social_world_school" in ids and "social_world_school_held" in ids, ids
        # A file with no held row yet (today's live shape): the held card is empty, not a copy of the said one.
        (d / "social_moves.jsonl").write_text(json.dumps(rows[0]) + "\n", encoding="utf-8")
        server.DATA_DIR = d
        try:
            assert server.load_monitor("social_world_school_held")["kind"] == "empty"
            assert server.load_monitor("social_world_school")["heeded"] == [1]
        finally:
            server.DATA_DIR = live
    assert len({m[0] for m in server.MONITOR_REGISTRY}) == len(server.MONITOR_REGISTRY), "duplicate monitor id"
    print("OK _test_J-6554_hud_world_calls_split")


if __name__ == "__main__":
    main()
