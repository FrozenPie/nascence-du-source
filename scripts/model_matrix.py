"""Read-only matrix of every model Du can call: where it lives, what it holds in RAM/VRAM, and its last-24h use.
Sources: core/model_client._MODEL_BY_BASE (port -> model), scripts/supervisor._CPU_TIER (idle-unload, threads),
data/llm_latency.jsonl (calls, median/p90 seconds, ok share), psutil (local RSS by listening port), Ramses /api/ps (loaded?).
Usage: python scripts/model_matrix.py [--md PATH]. Calls no model; writes only the --md file."""
from __future__ import annotations
import argparse, json, statistics, subprocess, sys, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))

# where: (host, hardware, what it is for). Hardware text from memory nascence_du_hardware + supervisor comments.
WHERE = {
    "11433": ("local", "GPU 1080 Ti 11 GB", "Du's own thought (hot lane)"),
    "11439": ("local", "CPU Threadripper 3970X", "gist grader, peers, librarian fallback, decomposed critic, Lane 2 tiebreak"),
    "11440": ("local", "CPU Threadripper 3970X", "panel Judge 2"),
    "11442": ("local", "CPU Threadripper 3970X", "dreamer, Darwin/Keats/Lovelace voices"),
    "11445": ("local", "CPU Threadripper 3970X", "Emissary per-turn take (own process on purpose: no shared lock)"),
    "11436": ("Ramses", "CPU i9", "reserve, nothing wired"),
    "11437": ("Ramses", "GPU 1650", "panel tiebreak, curiosity worth-judge"),
    "11438": ("Ramses", "CPU i9", "panel Judge 1, commitment judge, dream primary"),
    "11441": ("Ramses", "GPU 3070 8 GB", "subconscious / background lane (_gen_json)"),
    "11444": ("Ramses", "CPU i9", "Lane 2 the Witness"),
}

def load_map():
    import re
    src = (ROOT / "core" / "model_client.py").read_text(encoding="utf-8")
    block = src[src.index("_MODEL_BY_BASE = {"):]
    block = block[:block.index("\n}\n")]
    return dict(re.findall(r'^\s+"(\d{5})":\s*"([^"]+)"', block, re.M))

def tier_policy():
    import re
    src = (ROOT / "scripts" / "supervisor.py").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r'\("(\w+)",\s*"[\w.]+",\s*"[\w.\-]+",\s*"([^"]+)",\s*(\d{5}),\s*(\d+),\s*(\d+)\)', src):
        out[m.group(3)] = {"alias": m.group(2), "threads": int(m.group(4)), "idle": int(m.group(5))}
    return out

def local_rss():
    try:
        import psutil
    except Exception:
        return {}
    port_pid = {}
    for c in psutil.net_connections("tcp"):
        if c.status == "LISTEN" and c.laddr and c.pid and str(c.laddr.port) in WHERE:
            port_pid[str(c.laddr.port)] = c.pid
    out = {}
    for port, pid in port_pid.items():
        try:
            m = psutil.Process(pid).memory_info()
            out[port] = (m.rss / 1e9, m.vms / 1e9)
        except Exception:
            pass
    return out

def ramses_loaded(port):
    try:
        with urllib.request.urlopen(f"http://LAN-HOST:{port}/api/ps", timeout=4) as r:
            d = json.load(r)
        return "loaded" if d.get("models") else "up, empty"
    except Exception:
        return "no answer"

def usage(hours=24):
    t0 = time.time() - hours * 3600
    by = {}
    for l in open(ROOT / "data" / "llm_latency.jsonl", encoding="utf-8", errors="ignore"):
        try:
            r = json.loads(l)
        except Exception:
            continue
        if float(r.get("ts") or 0) < t0:
            continue
        n = "".join(ch for ch in str(r.get("node")) if ch.isdigit())[-5:]
        by.setdefault(n, []).append((float(r.get("s") or 0), int(r.get("ok") or 0)))
    return by

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--md")
    a = ap.parse_args()
    mp, pol, rss, use = load_map(), tier_policy(), local_rss(), usage()
    rows = []
    for port in sorted(WHERE):
        host, hw, role = WHERE[port]
        model = mp.get(port) or (pol.get(port) or {}).get("alias") or "?"
        u = use.get(port, [])
        calls = len(u)
        med = f"{statistics.median(s for s, _ in u):.1f}" if u else "-"
        p90 = f"{sorted(s for s, _ in u)[int(len(u)*.9)]:.1f}" if u else "-"
        ok = f"{100*sum(o for _, o in u)/len(u):.0f}%" if u else "-"
        if host == "local":
            r = rss.get(port)
            mem = f"{r[0]:.1f} GB in RAM now ({r[1]:.1f} committed)" if r else "not loaded / down"
            if port == "11433": mem = "VRAM ~6.3 GB + host " + (f"{r[0]:.1f} GB" if r else "-")
            pl = pol.get(port)
            keep = "always resident" if pl and pl["idle"] == 0 else (f"lazy, unloads after {pl['idle']} s idle" if pl else "resident (llama-server)")
        else:
            mem = "Ramses: " + ramses_loaded(port); keep = "unknown from here"
        rows.append((port, model, host, hw, mem, keep, calls, med, p90, ok, role))
    hdr = "| Port | Model | Host | Hardware | Memory now | Residency | Calls 24h | Median s | p90 s | OK | Used for |\n|---|---|---|---|---|---|---|---|---|---|---|\n"
    body = "".join("| " + " | ".join(str(x) for x in r) + " |\n" for r in rows)
    import psutil
    vm = psutil.virtual_memory(); sw = psutil.swap_memory()
    foot = f"\nLocal host RAM at {time.strftime('%Y-%m-%d %H:%M')}: {vm.available/1e9:.1f} GB free of {vm.total/1e9:.1f}; swap used {sw.used/1e9:.1f} GB.\n"
    text = f"# Model matrix, {time.strftime('%Y-%m-%d')}\n\nGenerated by scripts/model_matrix.py (read-only). Calls and seconds from data/llm_latency.jsonl, last 24 h; Ramses memory is only loaded/empty because its RAM cannot be read from here.\n\n" + hdr + body + foot
    print(text)
    if a.md:
        Path(a.md).write_text(text, encoding="utf-8")

if __name__ == "__main__":
    main()
