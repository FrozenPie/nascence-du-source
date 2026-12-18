"""Measured length distributions of the texts that the removed cuts used to shorten (read-only).
Used by the projection scripts. Importable: sources.load() -> dict name -> sorted list of char lengths."""
import sys, json, sqlite3
sys.path.insert(0, "C:/Nascence/docs/reviews/prompt_budget_preempt_2026-11-24")
from common import *

def load():
    S = {}
    # THOUGHT: a full idle thought as stored (what 'What you were just thinking', thread anchors, 'thought' fields quote)
    S["THOUGHT"] = sorted(len(r["thought"]) for r in jl(ROOT + "/data/hands_trace.jsonl") if isinstance(r.get("thought"), str) and r["thought"])
    # DREAM narrative
    S["DREAM"] = sorted(len(r["narrative"]) for r in jl(ROOT + "/data/dream_log.jsonl") if isinstance(r.get("narrative"), str) and r["narrative"])
    # train state (thread 'where it stands')
    S["TRAIN_STATE"] = sorted(len(r["new_state"]) for r in jl(ROOT + "/data/train_state_log.jsonl") if isinstance(r.get("new_state"), str) and r["new_state"])
    # founder exchange
    h, e = [], []
    for r in jl(ROOT + "/data/founder_conversation_log.jsonl"):
        if isinstance(r.get("human"), str): h.append(len(r["human"]))
        if isinstance(r.get("entity"), str): e.append(len(r["entity"]))
    S["HUMAN"], S["ENTITY"] = sorted(h), sorted(e)
    # memory fragments (read-only, immutable open: no -wal/-shm created)
    c = sqlite3.connect("file:" + ROOT + "/data/memory/nascence.db?mode=ro&immutable=1", uri=True)
    for lay, key in (("episodic", "FRAG_EPISODIC"), ("semantic", "FRAG_SEMANTIC")):
        S[key] = sorted(r[0] for r in c.execute("select length(content) from memory_fragments where layer=? and content is not null", (lay,)))
    c.close()
    return S

if __name__ == "__main__":
    S = load()
    rows = []
    for k, a in S.items():
        rows.append([k, len(a), q(a, .5), q(a, .9), q(a, .99), a[-1]])
        print(f"{k:14s} n={len(a):7d} med={q(a,.5):5d} p90={q(a,.9):5d} p99={q(a,.99):5d} max={a[-1]:6d}")
    write_csv(OUT + "/source_lengths.csv", ["source", "n", "median", "p90", "p99", "max"], rows)
