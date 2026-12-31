"""Du's ear for speech: what is said in the founder's room, and by whom (docs/staged/real_hearing.md, D-1617).

Its own CPU-only process. ffmpeg streams the webcam mic into memory, stretches that sound like a voice are turned
into words by Whisper, matched to a known voice (core/real_voice.py), logged in data/real_ear/heard.jsonl and, if Du
is up, handed to him (core/heard.py). Audio is never written to disk (D-0380). Du starts it himself when
NASCENCE_EAR=1.

    python -m core.real_ear                  listen until Ctrl+C, log only (only the ear Du starts tells him)
    python -m core.real_ear --learn Travis   learn a voice: read aloud for 30 s
"""
from __future__ import annotations

import argparse
import json
import os
import queue
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
from collections import deque
from datetime import datetime, timezone
from multiprocessing.connection import Client
from pathlib import Path

import numpy as np

from core import real_vad

DU = ("127.0.0.1", 8765)          # Du's message door (scripts/run_nascence.py)
DU_KEY = b"nascence-composer-local"
ONE_EAR_PORT = 8766              # held by Du's ear, so he never hears everything twice
MIC = os.environ.get("NASCENCE_EAR_DEVICE") or "Microphone (Logi C270 HD WebCam)"
MODEL_DIR = os.environ.get("NASCENCE_EAR_MODEL") or "C:/llama_models/whisper_large_v3_turbo"
# Names Whisper should expect. Without them "Du" came out as "due" and "Smoke-Root" as "smoke brew".
NAMES = os.environ.get("NASCENCE_EAR_NAMES") or "Du, Smoke-Root, Travis, [name]."
LANGUAGE = os.environ.get("NASCENCE_EAR_LANGUAGE") or "en"
THREADS = int(os.environ.get("NASCENCE_EAR_THREADS") or 8)  # leaves the rest of the CPU to Du

SR = 16000
FRAME = 480                      # 30 ms
LOUDER_THAN_ROOM = 3.0           # a voice frame is this many times the room's own level
QUIETEST_VOICE = 0.004           # RMS; below this nothing counts, however silent the room
START_FRAMES = 5                 # 150 ms of it before we call it speech
END_FRAMES = 27                  # 800 ms of quiet ends a stretch
PRE_FRAMES = 10                  # 300 ms kept from before the start, so first syllables are whole
MAX_FRAMES = 933                 # 28 s; Whisper hears 30 s at a time
SPLIT_LOOKBACK = 167             # a longer stretch is split at its quietest frame in the last 5 s
THIN_THANKS_S = 0.7              # "Thank you" on less voice than this is Whisper filling in noise (founder, 2026-12-25)


def rms(frame: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.square(frame, dtype=np.float64))))


class Segmenter:
    """Cuts a stream of frames into stretches of voice. No audio is dropped inside a stretch."""

    def __init__(self) -> None:
        self.room: float | None = None
        self._recent: deque = deque(maxlen=PRE_FRAMES + START_FRAMES)
        self._held: list[np.ndarray] = []
        self._loud = self._quiet = 0

    def feed(self, frame: np.ndarray) -> np.ndarray | None:
        level = rms(frame)
        if self.room is None:
            self.room = level
        loud = level > max(QUIETEST_VOICE, self.room * LOUDER_THAN_ROOM)
        # The room level falls quickly and rises slowly, so talk does not become the new quiet.
        self.room += (level - self.room) * (0.05 if level < self.room else 0.0002 if loud else 0.01)
        if not self._held:
            self._recent.append(frame)
            self._loud = self._loud + 1 if loud else 0
            if self._loud >= START_FRAMES:
                self._held = list(self._recent)
                self._recent.clear()
                self._loud = self._quiet = 0
            return None
        self._held.append(frame)
        self._quiet = 0 if loud else self._quiet + 1
        if self._quiet >= END_FRAMES:
            return self.flush()
        if len(self._held) >= MAX_FRAMES:
            tail = self._held[-SPLIT_LOOKBACK:]
            cut = len(self._held) - len(tail) + int(np.argmin([rms(f) for f in tail])) + 1
            done, self._held = self._held[:cut], self._held[cut:]
            return np.concatenate(done)
        return None

    def flush(self) -> np.ndarray | None:
        held, self._held = self._held, []
        self._quiet = 0
        return np.concatenate(held) if held else None


class Whisper:
    def __init__(self, model_dir: str = MODEL_DIR) -> None:
        import torch
        from transformers import AutoProcessor, WhisperForConditionalGeneration

        from transformers.utils import logging as hf_logging

        hf_logging.set_verbosity_error()
        hf_logging.disable_progress_bar()
        torch.set_num_threads(THREADS)
        self._torch = torch
        self._proc = AutoProcessor.from_pretrained(model_dir, local_files_only=True)
        self._model = WhisperForConditionalGeneration.from_pretrained(
            model_dir, local_files_only=True, dtype=torch.float32).eval()
        self._names = self._proc.get_prompt_ids(NAMES, return_tensors="pt")

    def __call__(self, audio: np.ndarray) -> tuple[str, float | None]:
        """The words, and how sure the model was of them (0-1, its own estimate)."""
        inputs = self._proc(audio, sampling_rate=SR, return_tensors="pt", return_attention_mask=True)
        with self._torch.inference_mode():
            out = self._model.generate(**inputs, language=LANGUAGE, task="transcribe",
                                       prompt_ids=self._names, return_dict_in_generate=True, output_scores=True)
        # The sequence starts with the name list it was given; that was not said.
        text = self._proc.batch_decode(out.sequences[:, len(self._names):], skip_special_tokens=True)[0].strip()
        sure = None
        try:
            scores = self._model.compute_transition_scores(out.sequences, out.scores, normalize_logits=True)[0]
            scores = scores[self._torch.isfinite(scores)]
            if len(scores):
                sure = round(float(scores.mean().exp()), 3)
        except Exception as exc:
            print(f"real_ear: no confidence for this stretch: {exc}", file=sys.stderr)
        return text, sure


def _root_dir() -> Path:
    base = os.environ.get("NASCENCE_DATA_DIR") or (Path(__file__).resolve().parent.parent / "data")
    return Path(base) / "real_ear"


def voiced_seconds(audio: np.ndarray, speech) -> float | None:
    """How much of the stretch is a voice, or None when nothing could judge it (then it is heard as words)."""
    if speech is None:
        return None
    try:
        return round(speech.seconds(audio), 2)
    except Exception as exc:
        print(f"real_ear: could not check for a voice: {exc}", file=sys.stderr)
        return None


def hear(audio: np.ndarray, ended: float, transcribe, root: Path, voices=None, speech=None) -> dict:
    """Turn one stretch into a log row. Never raises; a failure is a row with an error."""
    started = time.time()
    row = {"ts": datetime.fromtimestamp(ended, timezone.utc).isoformat(), "text": "", "sure": None,
           "audio_s": round(len(audio) / SR, 2), "level": round(rms(audio), 4),
           "decode_s": None, "lag_s": None, "who": None, "voice_scores": {}, "error": None}
    row["voiced_s"] = voiced_seconds(audio, speech)
    talk = row["voiced_s"] is None or row["voiced_s"] >= real_vad.ENOUGH_S
    if talk:                      # a sound with no voice in it has no words; Whisper would make some up
        try:
            row["text"], row["sure"] = transcribe(audio)
        except Exception as exc:
            row["error"] = f"{type(exc).__name__}: {exc}"
    voiced = row["voiced_s"]
    if voiced is not None and voiced < THIN_THANKS_S and row["text"].strip(" .!,").lower() == "thank you":
        row["dropped"], row["text"], talk = row["text"], "", False    # kept in the log, told to nobody
    if talk and voices is not None:
        try:
            row["who"], row["voice_scores"] = voices.who(audio)
        except Exception as exc:
            print(f"real_ear: could not judge the voice: {exc}", file=sys.stderr)
    now = time.time()
    row["decode_s"], row["lag_s"] = round(now - started, 2), round(now - ended, 2)
    try:
        root.mkdir(parents=True, exist_ok=True)
        with open(root / "heard.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except OSError as exc:
        print(f"real_ear: could not write the log: {exc}", file=sys.stderr)
    return row


def tell_du(outbox: queue.Queue) -> None:
    """Hand heard words to Du, one at a time and in order. If he is not up they stay in the log only."""
    while (row := outbox.get()) is not None:
        try:
            with Client(DU, authkey=DU_KEY) as door:
                door.send({"type": "heard", "text": row["text"], "who": row["who"],
                           "sure": row["sure"], "ts": row["ts"]})
                door.recv()
        except (OSError, EOFError) as exc:
            print(f"real_ear: Du did not get that ({type(exc).__name__})", file=sys.stderr, flush=True)


def _mic(seconds: float | None) -> subprocess.Popen:
    exe = shutil.which("ffmpeg")
    if not exe:
        raise RuntimeError("ffmpeg not found on PATH")
    cmd = [exe, "-hide_banner", "-loglevel", "error", "-nostdin",
           "-f", "dshow", "-audio_buffer_size", "50", "-i", f"audio={MIC}"]
    if seconds:
        cmd += ["-t", str(seconds)]
    cmd += ["-ac", "1", "-ar", str(SR), "-f", "s16le", "pipe:1"]
    return subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def listen(transcribe, *, seconds: float | None = None, root: Path | None = None, voices=None,
           outbox: queue.Queue | None = None, keep: list | None = None, speech=None) -> int:
    """`keep` collects the stretches of audio in memory (voice learning) instead of turning them into words."""
    root = Path(root) if root else _root_dir()
    waiting: queue.Queue = queue.Queue()   # audio waits here in memory while Whisper works
    heard = 0

    def work() -> None:
        nonlocal heard
        while (item := waiting.get()) is not None:
            heard += 1
            if keep is not None:
                voiced = voiced_seconds(item[0], speech)
                if voiced is None or voiced >= real_vad.ENOUGH_S:
                    keep.append(item[0])
                continue
            row = hear(item[0], item[1], transcribe, root, voices, speech)
            if outbox is not None and row["text"]:
                outbox.put(row)
            if "dropped" in row or (row["voiced_s"] is not None and row["voiced_s"] < real_vad.ENOUGH_S):
                continue          # noise: in the log, not on the screen
            print(f"[{row['who'] or 'unknown voice'} {row['voice_scores']}, {row['lag_s']}s late, sure {row['sure']}] "
                  f"{row['error'] or row['text']}", flush=True)

    worker = threading.Thread(target=work, daemon=True)
    worker.start()
    segmenter = Segmenter()
    mic = _mic(seconds)
    frames = 0
    try:
        while len(raw := mic.stdout.read(FRAME * 2)) == FRAME * 2:
            frames += 1
            done = segmenter.feed(np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0)
            if done is not None:
                waiting.put((done, time.time()))
    except KeyboardInterrupt:
        pass
    finally:
        mic.terminate()
    last = segmenter.flush()
    if last is not None:
        waiting.put((last, time.time()))
    waiting.put(None)
    worker.join()
    mic.wait()
    if not frames:
        print(f"real_ear: nothing came from the microphone '{MIC}'", file=sys.stderr)
    return heard


def _learn(name: str, seconds: float) -> None:
    from core.real_voice import Voices

    voices = Voices(_root_dir())
    stretches: list = []
    print(f"real_ear: {name}, read anything aloud for {int(seconds)} seconds, starting now.", flush=True)
    listen(None, seconds=seconds, keep=stretches, speech=real_vad.load())
    used = voices.learn(name, stretches)
    if used:
        total = sum(len(a) for a in stretches) / SR
        print(f"real_ear: learned {name}'s voice from {used} stretches ({total:.0f} s of talk).")
    else:
        print(f"real_ear: heard too little to learn {name}'s voice; nothing saved. Try again, a bit louder.")


def _end_with_parent(pid: int) -> None:
    """Du started this ear; when his process ends, so does it (ffmpeg follows when its pipe breaks)."""
    import ctypes

    kernel = ctypes.WinDLL("kernel32")
    kernel.OpenProcess.restype = ctypes.c_void_p
    kernel.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    handle = kernel.OpenProcess(0x00100000, False, pid)   # SYNCHRONIZE
    if handle:
        kernel.WaitForSingleObject(handle, 0xFFFFFFFF)
        os._exit(0)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seconds", type=float, help="stop after this long")
    parser.add_argument("--learn", metavar="NAME", help="learn this person's voice")
    parser.add_argument("--parent", type=int, metavar="PID", help="started by Du; stop when he does")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    # Ctrl+C also stops ffmpeg, which ends the stream; let what was already heard finish. A second one quits.
    signal.signal(signal.SIGINT, lambda *_: signal.signal(signal.SIGINT, signal.default_int_handler))
    if args.learn:
        _learn(args.learn, args.seconds or 30)
        return
    lock = socket.socket()
    if args.parent:
        try:
            lock.bind(("127.0.0.1", ONE_EAR_PORT))
        except OSError:
            print("real_ear: Du already has an ear listening; this one stops.")
            return
        threading.Thread(target=_end_with_parent, args=(args.parent,), daemon=True).start()
    from core.real_voice import Voices

    print("real_ear: loading Whisper...", flush=True)
    transcribe, voices = Whisper(), Voices(_root_dir())
    print(f"real_ear: listening (Ctrl+C to stop); voices I know: {', '.join(voices.known()) or 'none yet'}", flush=True)
    outbox = sender = None
    # A run by hand never sends: with Du down, another program may be on his port and the send would hang.
    if args.parent:
        outbox = queue.Queue()
        sender = threading.Thread(target=tell_du, args=(outbox,), daemon=True)
        sender.start()
    count = listen(transcribe, seconds=args.seconds, voices=voices, outbox=outbox, speech=real_vad.load())
    if sender is not None:
        outbox.put(None)
        sender.join(timeout=5)
    print(f"real_ear: {count} stretches heard")


if __name__ == "__main__":
    main()
