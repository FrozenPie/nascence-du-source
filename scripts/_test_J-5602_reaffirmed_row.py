"""J-5602 / F-6524 test: a reaffirmation whose similarity is numpy float32 (what the real embedder yields) writes its
ledger row, and a failed ledger write leaves a debug line.

Hermetic: every path core.commitment_ledger writes goes to a fresh temp dir; the scan reply, embedder and side effects
are stubbed (no model, no network). Nothing under the real data/ is read or written.
Run:  python scripts/_test_J-5602_reaffirmed_row.py
"""
import asyncio
import json
import logging
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core.commitment_ledger as cl            # noqa: E402
import core.memory.store as store              # noqa: E402

assert Path(cl.__file__).resolve().is_relative_to(ROOT), f"imported commitment_ledger from {cl.__file__}, not {ROOT}"

DATA = Path(tempfile.mkdtemp(prefix="J5602_"))
cl._DIR = DATA
cl._LEDGER = DATA / "commitment_ledger.jsonl"
cl._ACTIVE = DATA / "commitment_active.json"
cl._OBSERVED = DATA / "commitment_observed.jsonl"
cl._HOLDRATE_LOG = DATA / "commitment_holdrate.jsonl"
cl._SCAN_RAW_LOG = DATA / "commitment_scan_raw.jsonl"
cl._SECOND_LOOK_LOG = DATA / "commitment_second_look_shadow.jsonl"
cl._ATTEMPTS_LOG = DATA / "commitment_attempts_shadow.jsonl"
store._embed = lambda s: np.array([0.6, 0.8, 0.0], dtype=np.float32)
cl._stakes = lambda c, event: None

STMT = "I will write the letter to Travis about the lamp on the shore"


async def call_json(*a, **k):
    return {"new_commitment": {"statement": STMT, "scope": "a letter", "load_bearing": True}, "dissolutions": []}


async def main():
    cl._ACTIVE.write_text(json.dumps([{"id": "s1", "statement": STMT, "scope": "a letter", "held_since": 1.0,
                                       "scans": 0, "cycle_id": "c0", "load_bearing": True}]), encoding="utf-8")
    await cl.scan_shadow(call_json, ["u"], "x" * 60, "cyc1")
    rows = [json.loads(l) for l in open(cl._LEDGER, encoding="utf-8") if l.strip()]
    assert [r["event"] for r in rows] == ["reaffirmed"], rows
    r = rows[0]
    assert r["id"] == "s1" and r["n"] == 1 and r["sim_kind"] == "cosine", r
    assert r["sim"] == 1.0 and r["sim_cosine"] == 1.0, r
    print("ok 1: float32 similarity -> reaffirmed row written")

    seen = []
    handler = logging.Handler()
    handler.emit = lambda rec: seen.append(rec.getMessage())
    cl.logger.addHandler(handler)
    cl.logger.setLevel(logging.DEBUG)
    cl._log_event({"event": "reaffirmed", "bad": np.float32(1)})
    assert any("reaffirmed event lost" in m for m in seen), seen
    print("ok 2: unwritable event -> debug line, no raise")


asyncio.run(main())
