"""Is there a voice in this sound at all? Silero VAD (ONNX, MIT), asked before Whisper.

The ear cuts a stretch whenever the room gets louder, and Whisper makes up words ("Thank you.") for a stretch with no
talking in it (founder, 2026-12-24). A stretch with no voice in it is not transcribed; one with a voice goes to Whisper
whole, nothing trimmed. Without the model file the ear hears as before.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np

MODEL = os.environ.get("NASCENCE_VAD_MODEL") or "C:/llama_models/silero_vad/silero_vad.onnx"
_SR = 16000
_CHUNK = 512            # the model's step, 32 ms
_CONTEXT = 64           # samples before each step that it also reads
IS_VOICE = 0.5          # a step this likely to be a voice counts
ENOUGH_S = 0.25         # a stretch with less voice than this in all holds no words


class Speech:
    def __init__(self, model: str = MODEL) -> None:
        import onnxruntime as ort
        options = ort.SessionOptions()
        options.intra_op_num_threads = options.inter_op_num_threads = 1
        self._session = ort.InferenceSession(model, options, providers=["CPUExecutionProvider"])

    def seconds(self, audio: np.ndarray) -> float:
        """How much of the stretch is a voice."""
        state = np.zeros((2, 1, 128), dtype=np.float32)
        context = np.zeros(_CONTEXT, dtype=np.float32)
        rate = np.array(_SR, dtype=np.int64)
        voiced = 0
        for start in range(0, len(audio), _CHUNK):
            chunk = audio[start:start + _CHUNK].astype(np.float32)
            if len(chunk) < _CHUNK:
                chunk = np.pad(chunk, (0, _CHUNK - len(chunk)))
            step = np.concatenate([context, chunk])
            out, state = self._session.run(None, {"input": step[None, :], "state": state, "sr": rate})
            context = step[-_CONTEXT:]
            voiced += float(out[0][0]) >= IS_VOICE
        return voiced * _CHUNK / _SR


def load() -> Speech | None:
    if not Path(MODEL).exists():
        print(f"real_ear: no speech detector at {MODEL}; every loud sound goes to Whisper", flush=True)
        return None
    try:
        return Speech()
    except Exception as exc:
        print(f"real_ear: speech detector did not load ({type(exc).__name__}: {exc})", flush=True)
        return None
