"""T4: what the places' vote (core/deed_vote.place_says) would stop, on logged thoughts. Old = the words matched;
new = the vote. Words = every action-table family through core.hands.wants, on the newest distinct thoughts of
data/hands_trace.jsonl. No label: the stopped sentences are printed to be hand-read. Writes only its own output.
usage: python T4_places_replay.py [N thoughts]      (needs the parser venv child and the :11433 lane)
"""
import collections, json, sys, tempfile, time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import maker_trigger_replay_J5962 as replay
replay.launcher_flags()
from core import actions, hands, deed_vote as dv, sentence_reader_live as srl

N = int(sys.argv[1]) if len(sys.argv) > 1 else 600
srl._LOG = Path(tempfile.gettempdir()) / "t4_reader.jsonl"
dv._write = lambda row: None
srl.enabled = lambda: False              # keeps hands.wants itself on the old words while matches are collected

thoughts = []
for line in reversed(open(ROOT / "data" / "hands_trace.jsonl", encoding="utf-8", errors="replace").readlines()):
    try:
        t = (json.loads(line).get("thought") or "").strip()
    except ValueError:
        continue
    if t and t not in thoughts:
        thoughts.append(t)
    if len(thoughts) >= N:
        break

acts = actions.BY_FAMILY
matched = {}                              # (sentence, thought) -> families
for t in thoughts:
    for s in srl._split(t):
        for fam, a in acts.items():
            if hands.wants(s, a.verbs, a.objects):
                matched.setdefault((s, t), []).append(fam)
srl.enabled = lambda: True
for _ in range(600):
    if srl.records_for(["I will go."]):
        break
    time.sleep(0.5)
kinds, stopped, unknown, total = collections.Counter(), [], 0, 0
for (s, t), fams in matched.items():
    recs = srl.records_for([s])
    if not recs or recs[0] is None:
        unknown += 1
        continue
    dv._spent.update(used=0.0)
    total += 1
    v = dv.place_says(s, recs[0], t, "replay")
    unknown += v is None
    if v is False:
        k = dv._kinds.get((s, t), "?")
        kinds[k] += 1
        stopped.append({"kind": k, "families": fams, "sentence": s})
(HERE / "T4_stopped.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in stopped), encoding="utf-8")
print(f"thoughts {len(thoughts)}; sentences the words matched {len(matched)}; judged {total}; not judged {unknown}")
print(f"stopped by the vote {len(stopped)}; model asked {len(dv._kinds)}; kinds {dict(kinds)}")
for x in stopped[::max(1, len(stopped) // 40)][:40]:
    print(f"  {x['kind']:12s} {','.join(x['families'][:3]):22s} {x['sentence']}")
