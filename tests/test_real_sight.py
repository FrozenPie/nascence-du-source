"""core/real_sight.py Phase 1: a look keeps its still and logs a row; a failed look keeps nothing. No camera needed."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import real_sight  # noqa: E402


def _rows(root):
    return [json.loads(x) for x in (root / "looks.jsonl").read_text(encoding="utf-8").splitlines()]


def test_kept_still_and_row():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        row = real_sight.take_look("test", root=root, capture=lambda p: p.write_bytes(b"not-really-a-jpeg"))
        assert row["ok"] and Path(row["path"]).read_bytes() == b"not-really-a-jpeg"
        assert row["by"] == "test" and _rows(root) == [row]


def test_failure_keeps_nothing():
    def broken(path):
        path.write_bytes(b"half")
        raise RuntimeError("camera unplugged")

    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        row = real_sight.take_look("test", root=root, capture=broken)
        assert not row["ok"] and "camera unplugged" in row["error"]
        assert not list(root.rglob("*.jpg")) and _rows(root) == [row]


def test_busy_camera():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        with real_sight._LOCK:
            row = real_sight.take_look("test", root=root, capture=lambda p: p.write_bytes(b"x"))
        assert row["error"] == "camera busy" and not list(root.rglob("*.jpg"))


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
