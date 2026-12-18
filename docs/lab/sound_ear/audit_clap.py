"""Audit CLAP (laion/larger_clap_general) against Travis's 25 by-ear verdicts (J-2402). Rules fixed before the first run:
  - each clip = mean of its 10 s windows (first 60 s);
  - PRIMARY: captions are the listening sheet's own "Key names" wording; a clip is judged "right file" when its own
    caption ranks in the top 3 of the 25. Bar: agrees on >= 20 of 25 and catches >= 7 of the 10 wrong files.
  - SECONDARY (same rule): captions are "the sound of <key words>".
  - Also reported: how often a right file's own caption outranks a wrong file's (0.5 = chance, 1.0 = perfect).
Lab only: reads data/sound_recordings, writes beside this file."""
import json, subprocess, sys, time
from pathlib import Path

import numpy as np
import torch
from transformers import ClapModel, ClapProcessor

sys.path.insert(0, str(Path(__file__).parent))
from audit12b import ROOT, WRONG, sheet  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
MODEL_DIR = "C:/llama_models/clap_larger_general"
REC = ROOT / "data" / "sound_recordings"
OUT = Path(__file__).parent / "audit_clap_results.json"
SR = 48000


def windows(key):
    src = sorted(REC.glob(f"{key}__*"))[0]
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(src), "-t", "60", "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    w = [a[i:i + 10 * SR] for i in range(0, len(a), 10 * SR)]
    return [x for x in w if len(x) >= SR] or [a]


def unit(t):
    t = getattr(t, "pooler_output", t)
    return t / t.norm(dim=-1, keepdim=True)


def main():
    t0 = time.time()
    torch.set_num_threads(16)
    model = ClapModel.from_pretrained(MODEL_DIR).eval()
    proc = ClapProcessor.from_pretrained(MODEL_DIR)
    S = sheet()
    keys = list(S)
    caps = {"primary": [S[k] for k in keys], "secondary": [f"the sound of {k.replace('_', ' ')}" for k in keys]}
    with torch.no_grad():
        audio = []
        for k in keys:
            inp = proc(audio=windows(k), sampling_rate=SR, return_tensors="pt")
            audio.append(unit(unit(model.get_audio_features(**inp)).mean(0, keepdim=True))[0])
        A = torch.stack(audio)
        result = {"keys": keys, "audio_likeness": (A @ A.T).tolist()}
        for name, texts in caps.items():
            T = unit(model.get_text_features(**proc(text=texts, return_tensors="pt", padding=True)))
            sim = A @ T.T
            ranks = [int((sim[i] > sim[i, i]).sum()) + 1 for i in range(len(keys))]
            right = [k not in WRONG for k in keys]
            agree = sum((r <= 3) == g for r, g in zip(ranks, right))
            caught = sum(r > 3 for r, g in zip(ranks, right) if not g)
            kept = sum(r <= 3 for r, g in zip(ranks, right) if g)
            pairs = [(a, b) for a, ga in zip(ranks, right) if ga for b, gb in zip(ranks, right) if not gb]
            auc = sum(1.0 if a < b else 0.5 if a == b else 0.0 for a, b in pairs) / len(pairs)
            result[name] = dict(zip(keys, ranks))
            print(f"{name}: agree {agree}/25; wrong caught {caught}/10; right accepted {kept}/15; "
                  f"right outranks wrong {auc:.2f}; median rank right {int(np.median([r for r, g in zip(ranks, right) if g]))}")
    OUT.write_text(json.dumps(result), encoding="utf-8")
    for k in ("thunder", "clock_tick", "penguin_bray", "waves_crashing", "fire_crackle"):
        i = keys.index(k)
        near = sorted(((round(float(A[i] @ A[j]), 2), keys[j]) for j in range(len(keys)) if j != i), reverse=True)[:3]
        print(f"  sounds nearest {k}: {near}")
    print(f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
