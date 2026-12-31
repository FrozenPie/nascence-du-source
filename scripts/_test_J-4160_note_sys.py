"""J-4160: _NOTE_SYS keeps the 'The passage discusses' negation, no quoted opener examples, and asks for a subject-first opening."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa
from core import study_note as sn
s = sn._NOTE_SYS
assert "Do NOT write 'The passage discusses'" in s
assert "Open the understanding with the subject matter itself" in s
assert "I see that" not in s and "what strikes me" not in s and "I understand that" not in s
assert "first person singular" in s and "Output ONLY JSON" in s
print("ok")
