"""Drawing-hand engine timing, per docs/staged/drawing_hand.md ("per-image time comes from the seat benchmarks").

Measures, CPU only, nothing served and nothing in Du's stores:
  stage 1: text-encoder load time and per-prompt encode time (embeds saved, then the encoder is freed)
  stage 2: transformer + float32 VAE load time, then per-image render time for each (threads, width x height) case
  peak process working set (sampled every 0.5 s) per phase; images saved for the later "eye" tests.
Pattern follows PantryManager's generate_bonsai_art.py (two-stage split, latent output, float32 VAE decode); no import from it.
Run with system Python (C:\\Python314): the FreshStart venv's torch breaks on float8.

    C:\\Python314\\python.exe scripts\\drawing_bench.py --out docs/lab/moe_bench/drawing --cases 32x512x384,16x512x384,32x384x384
"""
import argparse, gc, json, os, threading, time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"  # CPU lane only (plan constraint 5)
MODEL_ID = "prism-ml/bonsai-image-binary-4B-unpacked"
PROMPTS = [
    "a small ink and watercolour sketch of a grey cat asleep on a windowsill, morning light",
    "a simple pencil drawing of a wooden desk with an open book and a lit candle",
    "a loose watercolour of a green hill under a pale sky with one tree",
]


class Peak:
    def __init__(self):
        import psutil
        self.p, self.peak, self._stop = psutil.Process(), 0, False
        self.t = threading.Thread(target=self._run, daemon=True)
        self.t.start()

    def _run(self):
        while not self._stop:
            try: self.peak = max(self.peak, self.p.memory_info().rss)
            except Exception: pass
            time.sleep(0.5)

    def reset(self): self.peak = 0

    def gb(self): return round(self.peak / 2**30, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--cases", default="32x512x384,16x512x384,32x384x384", help="threads x width x height, comma separated")
    ap.add_argument("--steps", type=int, default=4)
    ap.add_argument("--enc-threads", type=int, default=32)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    import torch
    from diffusers import Flux2KleinPipeline
    pk = Peak(); res = {"model": MODEL_ID, "torch": torch.__version__, "steps": a.steps, "stage1": {}, "stage2": {}, "renders": []}

    torch.set_num_threads(a.enc_threads)
    t0 = time.time(); pe = Flux2KleinPipeline.from_pretrained(MODEL_ID, transformer=None, vae=None, torch_dtype=torch.bfloat16, local_files_only=True)
    res["stage1"]["encoder_load_s"] = round(time.time() - t0, 1); res["stage1"]["encoder_load_peak_gb"] = pk.gb(); print(res["stage1"], flush=True)
    enc = []
    with torch.no_grad():
        for i, p in enumerate(PROMPTS):
            t1 = time.time(); e = pe.encode_prompt(prompt=p, device=torch.device("cpu")); e = e[0] if isinstance(e, tuple) else e
            enc.append(e.cpu()); print(f"encode {i}: {time.time()-t1:.1f}s shape={tuple(e.shape)}", flush=True)
            res["stage1"].setdefault("encode_s", []).append(round(time.time() - t1, 1))
    res["stage1"]["encode_peak_gb"] = pk.gb()
    del pe; gc.collect(); pk.reset()

    t0 = time.time()
    pipe = Flux2KleinPipeline.from_pretrained(MODEL_ID, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16, local_files_only=True)
    pipe.vae.to(dtype=torch.float32)
    res["stage2"]["load_s"] = round(time.time() - t0, 1); res["stage2"]["load_peak_gb"] = pk.gb(); print(res["stage2"], flush=True)

    for ci, case in enumerate(a.cases.split(",")):
        th, w, h = (int(x) for x in case.split("x")); torch.set_num_threads(th); pk.reset()
        for rep in range(2 if ci == 0 else 1):  # first case: cold then warm
            e = enc[(ci + rep) % len(enc)]
            t1 = time.time()
            with torch.no_grad():
                lat = pipe(prompt_embeds=e, width=w, height=h, num_inference_steps=a.steps, guidance_scale=1.0, output_type="latent",
                           generator=torch.Generator("cpu").manual_seed(42 + ci)).images
                t_diff = time.time() - t1
                dec = pipe.vae.decode(lat.to(torch.float32), return_dict=False)[0]
                img = pipe.image_processor.postprocess(dec, output_type="pil")[0]
            tot = time.time() - t1; name = f"t{th}_{w}x{h}_r{rep}.png"; img.save(out / name)
            r = {"threads": th, "w": w, "h": h, "rep": rep, "diffusion_s": round(t_diff, 1), "total_s": round(tot, 1), "peak_gb": pk.gb(), "image": name}
            res["renders"].append(r); print(r, flush=True)
            json.dump(res, open(out / "drawing_bench.json", "w"), indent=1)
    json.dump(res, open(out / "drawing_bench.json", "w"), indent=1); print("DONE", flush=True)


if __name__ == "__main__":
    main()
