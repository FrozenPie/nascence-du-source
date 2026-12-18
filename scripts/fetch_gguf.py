"""Fetch GGUF files from Hugging Face into one folder, resumable, verifying size and SHA-256 against the LFS record in the HF API.
    python fetch_gguf.py DEST repo:file [repo:file ...]
"""
import hashlib, json, os, sys, time, urllib.request
dest = sys.argv[1]; os.makedirs(dest, exist_ok=True)
UA = {"User-Agent": "nascence-bench"}
for spec in sys.argv[2:]:
    repo, fn = spec.split(":", 1)
    meta = json.load(urllib.request.urlopen(urllib.request.Request(f"https://huggingface.co/api/models/{repo}?blobs=true", headers=UA), timeout=60))
    ent = next(s for s in meta["siblings"] if s["rfilename"] == fn)
    size, sha = ent["size"], (ent.get("lfs") or {}).get("sha256")
    out = os.path.join(dest, os.path.basename(fn)); part = out + ".part"
    if os.path.exists(out) and os.path.getsize(out) == size:
        print("have", out, flush=True)
    else:
        have = os.path.getsize(part) if os.path.exists(part) else 0
        while have < size:
            h = dict(UA); h["Range"] = f"bytes={have}-"
            try:
                r = urllib.request.urlopen(urllib.request.Request(f"https://huggingface.co/{repo}/resolve/{meta['sha']}/{fn}", headers=h), timeout=60)
                with open(part, "ab") as f:
                    while True:
                        b = r.read(1 << 20)
                        if not b: break
                        f.write(b); have += len(b)
            except Exception as e:
                print("retry after", repr(e)[:100], flush=True); time.sleep(5); have = os.path.getsize(part)
        os.replace(part, out)
    got = hashlib.sha256(open(out, "rb").read(1 << 30) and b"").hexdigest()  # placeholder replaced below
    hh = hashlib.sha256()
    with open(out, "rb") as f:
        for blk in iter(lambda: f.read(1 << 24), b""): hh.update(blk)
    ok = hh.hexdigest() == sha
    print(("OK  " if ok else "BAD ") + out, size, "rev", meta["sha"][:8], "sha256", hh.hexdigest()[:16], flush=True)
