"""Hide stored gauge numbers from what a model reads (D-1364, D-0434). The stored memory is never changed: this runs on
the prompt text only, at the point of sending (core.model_client.call_node and the raw /api/chat senders), so every read
path is covered however it queried the store. Only the three exact written formats are matched."""
import re

_N = r"[+-]?\d+(?:\.\d+)?"
# session_summary memories: "Emotional state at close: valence +0.12, arousal 0.40, surprise 0.10."
_CLOSE = re.compile(rf"[ \t]*Emotional state at close: valence {_N}, arousal {_N}, surprise {_N}\.?")
# older lived memories: "Emotion: curiosity (valence=+0.42)"
_EMOTION = re.compile(rf"(Emotion: \w+) \(valence={_N}\)")
# the stored felt string (memory_epochs.mood, fragment felt): "calm: valence=+0.18 arousal=0.43 joy=... disgust=..."
_FELT = re.compile(rf"\b(\w+): valence={_N} arousal={_N} joy={_N} fear={_N} trust={_N} anger={_N} surprise={_N} disgust={_N}\.?")


def hide(text):
    if not isinstance(text, str) or ("valence" not in text):
        return text
    return _FELT.sub(r"\1", _EMOTION.sub(r"\1", _CLOSE.sub("", text)))


def hide_in_payload(payload: dict) -> dict:
    """A copy of a chat payload with the numbers hidden in every message."""
    msgs = payload.get("messages")
    if not msgs:
        return payload
    return dict(payload, messages=[dict(m, content=hide(m.get("content"))) for m in msgs])
