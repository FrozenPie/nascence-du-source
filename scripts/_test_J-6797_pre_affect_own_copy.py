"""J-6797 (F-8106): an idle cycle's pre-affect scan must not match the thought's own just-written copies.
Isolated temp DB, stub embedder; no model calls, no live stores."""
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.memory import store   # noqa: E402

store.DB_PATH = Path(tempfile.mkdtemp(prefix="J-6797_")) / "t.db"
THOUGHT = "The garden wall hums and I stay beside it."
OLDER = "The sea was loud last week."
VECS = {THOUGHT: [1.0, 0.0, 0.0], OLDER: [0.8, 0.6, 0.0]}
store._embed = lambda t: np.asarray(VECS.get(t, [0.0, 0.0, 1.0]), dtype=np.float32)


def blob(t):
    return store._embed(t).tobytes()


def add_frag(fid, text, ts, origin):
    with store._connect() as c:
        c.execute("INSERT INTO memory_fragments (fragment_id, content, layer, relevance, timestamp, keywords, "
                  "embedding, origin, importance) VALUES (?,?,'episodic',0.6,?,'[]',?,?,0.8)",
                  (fid, text, ts, blob(text), origin))


def add_shadow(eid, text, ts):
    with store._connect() as c:
        c.execute("INSERT INTO shadow_events (event_id, timestamp, cycle_id, raw_input, rejected_draft, corrections, "
                  "emotion_primary, embedding, source) VALUES (?,?,'monologue','(idle thought about: x)',?,'[]',"
                  "'trust',?,'unresolved_thought')", (eid, ts, text, blob(text)))


store.init_db()
now = time.time()
add_shadow("s_own", THOUGHT, now - 4)
add_frag("f_own", THOUGHT, now - 3, "inner_thought")
add_frag("f_older", OLDER, now - 86400, "inner_thought")

fails = []


def check(cond, name):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


raw = store.emotional_prior_best(THOUGHT)
check(raw is not None and raw[0] > 0.999, "no self_echo (human cycle): scan unchanged, copy still matches")

echo = {"mode": "idle"}
best = store.emotional_prior_best(THOUGHT, self_echo=echo)
check(best is not None and best[5] == OLDER, "idle: own copies left out, older memory wins")
check(abs(echo["raw_best_sim"] - 1.0) < 1e-3, "idle: raw_best_sim still counts the copy")
check(sorted(e["fragment_id"] for e in echo["excluded"]) == ["f_own", "s_own"], "idle: both copies logged")

echo = {"mode": "farewell"}
best = store.emotional_prior_best(THOUGHT, self_echo=echo)
check(best is not None and best[0] > 0.999, "farewell mode: rule does not apply")

store.PRE_AFFECT_OWN_COPY_EXCLUDE_ON = False
best = store.emotional_prior_best(THOUGHT, self_echo={"mode": "idle"})
check(best is not None and best[0] > 0.999, "flag off: pre-J-6797 behaviour")
store.PRE_AFFECT_OWN_COPY_EXCLUDE_ON = True

with store._connect() as c:
    c.execute("UPDATE shadow_events SET timestamp = ?", (now - 3600,))
    c.execute("DELETE FROM memory_fragments WHERE fragment_id = 'f_own'")
best = store.emotional_prior_best(THOUGHT, self_echo={"mode": "idle"})
check(best is not None and best[4] == "shadow" and best[0] > 0.999, "an hour-old same text is a memory, not a copy")

print("FAILED" if fails else "ALL PASS")
sys.exit(1 if fails else 0)
