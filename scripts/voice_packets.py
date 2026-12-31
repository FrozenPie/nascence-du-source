"""Build blind grading chunks from voice/results_*.json (anchor = Du's recorded baseline output, plus duplicate controls), reusing the suite's build_blind_packets.
Writes voice/chunks/chunk_NN.json (what graders see: NO model names) and voice/blind_key_DO_NOT_READ.json (never shown to graders)."""
import glob, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import du_prompt_benchmark_suite as S
V = Path(__file__).resolve().parent.parent / "docs" / "lab" / "moe_bench" / "voice"
rows = [r for f in sorted(glob.glob(str(V / "results_*.json"))) for r in json.loads(Path(f).read_text(encoding="utf-8"))]
fx = json.loads(S.FIXTURES_PATH.read_text(encoding="utf-8"))["fixtures"]
_b2 = V / "bank2_fixtures.json"  # J-5035: grown bank, same schema
if _b2.exists(): fx += json.loads(_b2.read_text(encoding="utf-8"))["fixtures"]
look = {f["fixture_id"]: f for f in fx}
packets, key = S.build_blind_packets(rows, fx, seed=2311)
for p in packets:
    f = look[p["fixture_id"]]; p["system_prompt"] = (f.get("system_prompt") or "")[:1800]; p["user_prompt"] = (f.get("user_prompt") or "")[:3500]
    p.pop("user_prompt_preview", None)
packets.sort(key=lambda p: (p["prompt_id"], p["fixture_id"]))
(V / "chunks").mkdir(exist_ok=True)
for old in (V / "chunks").glob("chunk_*.json"): old.unlink()
fams = {}
for p in packets: fams.setdefault(p["prompt_id"], []).append(p)
n = 0
for pid, ps in fams.items():
    for i in range(0, len(ps), 7):
        (V / "chunks" / f"chunk_{n:02d}.json").write_text(json.dumps({"chunk": n, "prompt_id": pid, "packets": ps[i:i + 7]}, indent=1, ensure_ascii=False), encoding="utf-8"); n += 1
(V / "blind_key_DO_NOT_READ.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
print(len(packets), "packets in", n, "chunks;", len(key), "candidates;", len(set(r["model"] for r in rows)), "models")
