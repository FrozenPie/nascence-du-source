"""D-1364: stored gauge numbers are hidden from model prompts; other text is untouched. No model, no store."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.gauge_lines import hide, hide_in_payload

a = "Session ended. Topics covered: x. Emotional state at close: valence -0.12, arousal 0.40, surprise 0.10."
assert hide(a) == "Session ended. Topics covered: x."
assert hide("Emotion: trust (valence=+0.42)\nnext") == "Emotion: trust\nnext"
assert hide("calm: valence=+0.18 arousal=0.43 joy=0.1 fear=0.0 trust=0.2 anger=0.0 surprise=0.1 disgust=0.0") == "calm"
assert hide("the valence of an atom is 2") == "the valence of an atom is 2"
p = {"model": "m", "messages": [{"role": "user", "content": a}]}
assert "valence" not in hide_in_payload(p)["messages"][0]["content"] and "valence" in p["messages"][0]["content"]
print("PASS")
