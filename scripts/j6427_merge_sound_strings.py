"""J-6427: add the 15 regenerated sound strings to data/sound_strings_constructed.json.

Adds only keys the sidecar does not hold, keeps a .bak-J-6427 copy, and writes through a temp file.
Run once from the shared tree: python scripts/j6427_merge_sound_strings.py --apply   (without --apply: report only)
"""
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "data" / "sound_strings_constructed.json"
STAGED = ROOT / "docs" / "lab" / "J-6427_sound_strings_15_staged.json"

current = json.loads(TARGET.read_text(encoding="utf-8"))
staged = json.loads(STAGED.read_text(encoding="utf-8"))
new = {k: v for k, v in staged.items() if k not in current}
print(f"sidecar {len(current)} keys, staged {len(staged)}, to add {len(new)}")
if "--apply" in sys.argv and new:
    shutil.copy2(TARGET, TARGET.with_name(TARGET.name + ".bak-J-6427"))
    tmp = TARGET.with_name(TARGET.name + ".tmp")
    tmp.write_text(json.dumps({**current, **new}, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, TARGET)
    print(f"written: {len(current) + len(new)} keys")
