"""AFTER the pre-registered audit (not part of its bar): can CLAP name a heard-and-passed recording out of all
sound names in core/soundscape.py? Names are the key words only."""
import ast, sys
from pathlib import Path
import torch
sys.path.insert(0, str(Path(__file__).parent))
import audit_clap as A
src = (A.ROOT / "core" / "soundscape.py").read_text(encoding="utf-8")
keys = next(list(ast.literal_eval(n.value)) for n in ast.parse(src).body
            if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "_SOUNDS")
model = A.ClapModel.from_pretrained(A.MODEL_DIR).eval(); proc = A.ClapProcessor.from_pretrained(A.MODEL_DIR)
good = [k for k in A.sheet() if k not in A.WRONG]
with torch.no_grad():
    T = A.unit(model.get_text_features(**proc(text=["the sound of " + k.replace("_", " ") for k in keys], return_tensors="pt", padding=True)))
    ranks = {}
    for k in good:
        a = A.unit(A.unit(model.get_audio_features(**proc(audio=A.windows(k), sampling_rate=A.SR, return_tensors="pt"))).mean(0, keepdim=True))[0]
        s = a @ T.T
        ranks[k] = (int((s > s[keys.index(k)]).sum()) + 1, keys[int(s.argmax())])
print(f"{len(keys)} names; top1 {sum(r==1 for r,_ in ranks.values())}/{len(good)}; top5 {sum(r<=5 for r,_ in ranks.values())}/{len(good)}")
for k, (r, best) in ranks.items():
    print(f"  {k}: rank {r}" + ("" if r == 1 else f" (said {best})"))
