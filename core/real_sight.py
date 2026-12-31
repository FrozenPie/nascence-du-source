"""Du's eye on the founder's room: one settled still from the webcam, on request (docs/staged/real_sight.md, Phase 1).

A look runs ffmpeg as its own process (CPU only, no GPU), lets auto exposure settle, and keeps the still he looked at
(D-1611). Nothing is captured between looks. No model reads the still yet and nothing in Du's loop calls this yet.
Every attempt, good or failed, adds one row to data/real_sight/looks.jsonl for instruments to read.

Manual use:  python -m core.real_sight
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

CAMERA = os.environ.get("NASCENCE_EYE_DEVICE") or "Logi C270 HD WebCam"
WIDTH, HEIGHT = 1280, 720
SETTLE_FRAMES = 30          # auto exposure needs about this many
TIMEOUT_S = 20.0
DARK_LUMA, BLOWN_LUMA = 20.0, 235.0   # mean brightness, 0-255; night is fine (D-1616), this is only a measure

_LOCK = threading.Lock()


def _root_dir() -> Path:
    base = os.environ.get("NASCENCE_DATA_DIR") or (Path(__file__).resolve().parent.parent / "data")
    return Path(base) / "real_sight"


def _run_ffmpeg(out: Path) -> None:
    exe = shutil.which("ffmpeg")
    if not exe:
        raise RuntimeError("ffmpeg not found on PATH")
    cmd = [exe, "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
           "-f", "dshow", "-vcodec", "mjpeg", "-video_size", f"{WIDTH}x{HEIGHT}", "-i", f"video={CAMERA}",
           "-frames:v", str(SETTLE_FRAMES), "-update", "1", str(out)]
    done = subprocess.run(cmd, capture_output=True, timeout=TIMEOUT_S,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if done.returncode != 0:
        raise RuntimeError(done.stderr.decode("utf-8", "replace").strip() or f"ffmpeg exit {done.returncode}")


def _mean_luma(path: Path) -> float | None:
    try:
        import cv2
        import numpy as np
        img = cv2.imdecode(np.fromfile(str(path), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
        return None if img is None else round(float(img.mean()), 1)
    except Exception:
        return None


def take_look(by: str, *, root: Path | None = None, capture=_run_ffmpeg) -> dict:
    """Take one still for `by` ('du', 'test', 'manual'). Never raises; the returned row says what happened."""
    root = Path(root) if root else _root_dir()
    now = datetime.now(timezone.utc)
    row = {"ts": now.isoformat(), "by": by, "camera": CAMERA, "ok": False, "seconds": None,
           "path": None, "bytes": None, "luma": None, "exposure": None, "error": None}
    if not _LOCK.acquire(blocking=False):
        row["error"] = "camera busy"
        _log(root, row)
        return row
    started = time.monotonic()
    partial = None
    try:
        day = root / "stills" / now.strftime("%Y-%m-%d")
        day.mkdir(parents=True, exist_ok=True)
        final = day / (now.strftime("%H%M%S_%f") + ".jpg")
        partial = final.with_name(final.stem + ".part.jpg")
        capture(partial)
        if not partial.exists() or partial.stat().st_size == 0:
            raise RuntimeError("no frame written")
        partial.replace(final)
        luma = _mean_luma(final)
        row.update(ok=True, path=str(final), bytes=final.stat().st_size, luma=luma,
                   exposure=None if luma is None else
                   "dark" if luma < DARK_LUMA else "blown" if luma > BLOWN_LUMA else "usable")
    except Exception as exc:
        row["error"] = f"{type(exc).__name__}: {exc}"
        if partial is not None:
            partial.unlink(missing_ok=True)
    finally:
        row["seconds"] = round(time.monotonic() - started, 2)
        _LOCK.release()
    _log(root, row)
    return row


def _log(root: Path, row: dict) -> None:
    try:
        root.mkdir(parents=True, exist_ok=True)
        with open(root / "looks.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
    except OSError as exc:
        print(f"real_sight: could not write look log: {exc}", file=sys.stderr)


if __name__ == "__main__":
    print(json.dumps(take_look("manual"), indent=2))
