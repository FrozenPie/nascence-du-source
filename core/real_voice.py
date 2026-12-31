"""Whose voice was that: a voiceprint per person, matched on CPU (docs/staged/real_hearing.md, D-1617).

A print is 256 numbers made by a speaker model from someone reading aloud. Only the numbers are kept, never audio.
A match is always a best guess with a score; below THRESHOLD it is "nobody I know".
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

MODEL = os.environ.get("NASCENCE_EAR_VOICE_MODEL") or "C:/llama_models/wespeaker_resnet34/voxceleb_resnet34_LM.onnx"
# Cosine similarity needed to name someone. Starting value, to be checked against the scores in heard.jsonl.
THRESHOLD = float(os.environ.get("NASCENCE_EAR_VOICE_THRESHOLD") or 0.40)
MARGIN = 0.08                 # and this far ahead of the next person, or I do not say who
MIN_SECONDS = 1.0             # shorter than this carries too little of a voice to judge

_SR, _WIN, _HOP, _NFFT, _BINS = 16000, 400, 160, 512, 80


def _mel(f):
    return 1127.0 * np.log1p(np.asarray(f, dtype=np.float64) / 700.0)


def _filterbank() -> np.ndarray:
    edges = np.linspace(_mel(20.0), _mel(_SR / 2), _BINS + 2)
    bins = _mel(np.arange(_NFFT // 2 + 1) * _SR / _NFFT)
    up = (bins[None, :] - edges[:-2, None]) / (edges[1:-1] - edges[:-2])[:, None]
    down = (edges[2:, None] - bins[None, :]) / (edges[2:] - edges[1:-1])[:, None]
    return np.maximum(0.0, np.minimum(up, down))


def features(audio: np.ndarray) -> np.ndarray:
    """80-band log filterbank as the speaker model was trained on it (Kaldi style), mean removed."""
    x = audio.astype(np.float64) * 32768.0
    n = 1 + (len(x) - _WIN) // _HOP
    frames = x[np.arange(_WIN)[None, :] + _HOP * np.arange(n)[:, None]]
    frames = frames - frames.mean(axis=1, keepdims=True)
    frames = frames - 0.97 * np.concatenate([frames[:, :1], frames[:, :-1]], axis=1)
    frames *= np.hamming(_WIN)
    power = np.abs(np.fft.rfft(frames, _NFFT)) ** 2
    feats = np.log(np.maximum(power @ _filterbank().T, np.finfo(np.float32).eps))
    return (feats - feats.mean(axis=0)).astype(np.float32)


class Voices:
    def __init__(self, root: Path, model: str = MODEL, embed=None) -> None:
        self.path = Path(root) / "voices.json"
        if embed is None:
            import onnxruntime as ort

            options = ort.SessionOptions()
            options.intra_op_num_threads = 4
            session = ort.InferenceSession(model, options, providers=["CPUExecutionProvider"])

            def embed(audio):
                return session.run(None, {"feats": features(audio)[None]})[0][0]
        self._embed = embed

    def _print(self, audio: np.ndarray) -> np.ndarray:
        v = np.asarray(self._embed(audio), dtype=np.float64)
        return v / (np.linalg.norm(v) or 1.0)

    def known(self) -> dict:
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return {}

    def learn(self, name: str, stretches: list) -> int:
        """Make `name`'s print from stretches of them talking. Returns how many were long enough to use."""
        usable = [self._print(a) for a in stretches if len(a) >= 2 * _SR]
        if not usable:
            return 0
        mean = np.mean(usable, axis=0)
        known = self.known()
        known[name] = [round(float(v), 6) for v in mean / (np.linalg.norm(mean) or 1.0)]
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(known), encoding="utf-8")
        tmp.replace(self.path)
        return len(usable)

    def who(self, audio: np.ndarray) -> tuple[str | None, dict]:
        """(name or None, the score against everyone known)."""
        known = self.known()
        if not known or len(audio) < MIN_SECONDS * _SR:
            return None, {}
        v = self._print(audio)
        scores = {n: round(float(np.dot(v, p)), 3) for n, p in known.items()}
        ranked = sorted(scores, key=scores.get, reverse=True)
        best = ranked[0]
        clear = len(ranked) == 1 or scores[best] - scores[ranked[1]] >= MARGIN
        return (best if scores[best] >= THRESHOLD and clear else None), scores
