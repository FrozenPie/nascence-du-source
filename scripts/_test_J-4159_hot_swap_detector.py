"""J-4159: hot_model_swap_detector on temp copies; nothing under data/ touched."""
import sys, tempfile, shutil
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "scripts"))
import hot_model_swap_detector as D
fails = []
def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: fails.append(n)
t = Path(tempfile.mkdtemp())
src = t / "mc.py"; shutil.copy(root / "core" / "model_client.py", src)
b, e = t / "b.json", t / "e.jsonl"
cur = D.read_hot_models(src)
check("parses real file", cur["_MODEL_FIELD"] and cur["lane_11433"])
check("first run baselines", D.run(src, b, e) == "BASELINE" and not e.exists())
check("unchanged -> no row", D.run(src, b, e) == "UNCHANGED" and not e.exists())
txt = src.read_text(encoding="utf-8")
src.write_text(txt.replace('"11433": "%s"' % cur["lane_11433"], '"11433": "swapped-model:1b"', 1), encoding="utf-8")
check("lane swap -> SWAP", D.run(src, b, e) == "SWAP")
check("one row", len(e.read_text().splitlines()) == 1)
check("repeat -> no new row", D.run(src, b, e) == "UNCHANGED" and len(e.read_text().splitlines()) == 1)
src.write_text(src.read_text(encoding="utf-8").replace('_MODEL_FIELD = "%s"' % cur["_MODEL_FIELD"], '_MODEL_FIELD = "other:2b"', 1), encoding="utf-8")
check("_MODEL_FIELD swap -> SWAP", D.run(src, b, e) == "SWAP" and len(e.read_text().splitlines()) == 2)
shutil.rmtree(t)
sys.exit(1 if fails else 0)
