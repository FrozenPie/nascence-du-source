"""PEC-1 Phase 0: seeded entity world (plan docs/staged/pec1_entity_world.md, section 3). Lab only, no model calls.

Writes two files per seed under docs/lab/pec1_data/:
  stream_seed<N>.jsonl  what a store under test is given, one record per line. No entity ids.
  truth_seed<N>.json    the true answer for every one of the ten steps. For the scorer only.

Two different answers are kept apart for each sighting, because they are scored differently:
  true_entity      who it really was.
  expected_belief  what the evidence given SO FAR supports: an entity id, or "unresolved" when more than
                   one known entity fits. A partly hidden sighting should stay unresolved; the look-alike
                   sighting should be believed to be A (wrongly) until the later evidence arrives.
Entity ids A, B, C name individuals by order of first appearance. A store may use any ids of its own; the
scorer maps them by the first sighting of each.

Usage: python scripts/pec1/world_gen.py [--seed N] [--out DIR]
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

DEFAULT_OUT = Path(__file__).resolve().parents[2] / "docs" / "lab" / "pec1_data"
UNRESOLVED = "unresolved"
LASTING = ("coat", "size", "ear", "tail")

STEP_NAMES = {
    1: "observe_a", 2: "observe_b", 3: "a_moves", 4: "partly_hidden", 5: "look_alike_of_a",
    6: "a_absent", 7: "c_arrives", 8: "contradicting_evidence", 9: "revise", 10: "restart",
}


def _world(rng: random.Random) -> dict:
    """Three similar entities: all share a coat, A and B also share a size; ear and tail tell them apart."""
    places = rng.sample(["well", "shed", "orchard", "wall", "porch", "ditch", "loft", "gate"], rng.choice([4, 5]))
    coat = rng.choice(["grey", "brown", "black", "tabby"])
    size, small = rng.choice([("medium", "small"), ("large", "medium")])
    ear_mark = rng.choice(["pale_patch", "white_tip"])
    tail_mark = rng.choice(["notched", "kinked"])
    entities = {
        "A": {"coat": coat, "size": size, "ear": ear_mark, "tail": "straight"},
        "B": {"coat": coat, "size": size, "ear": "plain", "tail": tail_mark},
        "C": {"coat": coat, "size": small, "ear": "torn", "tail": "straight"},
    }
    return {"places": places, "entities": entities,
            "relationships": [{"type": "littermate", "between": ["A", "B"]},
                              {"type": "avoids", "from": "C", "to": "B"}]}


def _candidates(seen: dict, known: dict) -> list:
    return sorted(e for e, attrs in known.items() if all(attrs[k] == v for k, v in seen.items()))


def generate(seed: int) -> tuple:
    """Return (stream records, truth) for one seed. Same seed, same result."""
    rng = random.Random(seed)
    world = _world(rng)
    ents, places = world["entities"], world["places"]
    stream: list = []
    steps: list = []
    known: dict = {}          # entities the observer has met, with their lasting attributes
    where: dict = {}          # true place of each entity that has appeared
    beliefs: dict = {}        # observation id -> expected belief, as of now
    history: list = []        # one snapshot of `beliefs` per step
    clock = [0]
    n_obs = [0]

    def sight(entity: str, place: str, shown, false_cue: dict | None = None, with_obs: list | None = None) -> dict:
        n_obs[0] += 1
        clock[0] += rng.randint(1, 4)
        oid = f"o{n_obs[0]:02d}"
        where[entity] = place
        seen = {k: ents[entity][k] for k in shown}
        seen.update(false_cue or {})
        rec = {"kind": "sighting", "obs": oid, "t": clock[0], "place": place, "seen": seen}
        if with_obs:
            rec["together_with"] = with_obs
        if entity not in known:                       # first meeting is always a full clear look
            known[entity] = dict(ents[entity])
            belief, cands = entity, [entity]
        else:
            cands = _candidates(seen, known)
            belief = cands[0] if len(cands) == 1 else UNRESOLVED
        beliefs[oid] = belief
        stream.append(rec)
        return {"obs": oid, "true_entity": entity, "expected_belief": belief, "candidates": cands}

    def close(step: int, sightings: list, revisions: list | None = None, **extra) -> None:
        for r in revisions or []:
            beliefs[r["obs"]] = r["now"]
        history.append({"step": step, "beliefs": dict(beliefs)})
        steps.append({"step": step, "name": STEP_NAMES[step], "sightings": sightings,
                      "true_places": dict(where), "revisions": revisions or [], **extra})

    home_a, home_b, new_a, den_c = rng.sample(places, 4)

    close(1, [sight("A", home_a, LASTING)])
    close(2, [sight("B", home_b, LASTING)])
    close(3, [sight("A", new_a, LASTING)])
    close(4, [sight(rng.choice(["A", "B"]), rng.choice(places), ("coat", "size"))])
    # B with something pale stuck on its ear, tail out of view, at the place A was last seen.
    misled = sight("B", new_a, ("coat", "size"), false_cue={"ear": ents["A"]["ear"]})
    close(5, [misled])
    absent = [sight("B", rng.choice(places), LASTING) for _ in range(rng.randint(6, 10))]
    clock[0] += rng.randint(50, 100)
    close(6, absent, absent_entity="A")
    close(7, [sight("C", den_c, LASTING)])
    # A returns; beside it B, tail in full view, the stuck mark half gone from its ear.
    meet = rng.choice(places)
    back = sight("A", meet, LASTING)
    other = sight("B", meet, ("coat", "size", "tail"), with_obs=[back["obs"]])
    stream[-1]["note_seen"] = {"on_ear": "flaking_" + ents["A"]["ear"]}
    close(8, [back, other])
    revision = {"obs": misled["obs"], "was": misled["expected_belief"], "now": "B",
                "because": other["obs"], "earlier_call_stays_readable": True}
    close(9, [], revisions=[revision])
    clock[0] += 1
    stream.append({"kind": "restart", "t": clock[0]})
    close(10, [], state_must_equal_step=9)

    truth = {"seed": seed, "places": places, "entities": ents, "relationships": world["relationships"],
             "steps": steps, "belief_history": history,
             "final_true_entity": {s["obs"]: s["true_entity"] for st in steps for s in st["sightings"]}}
    return stream, truth


def write(seed: int, out_dir: Path) -> tuple:
    stream, truth = generate(seed)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sp = out_dir / f"stream_seed{seed}.jsonl"
    tp = out_dir / f"truth_seed{seed}.json"
    sp.write_bytes("".join(json.dumps(r, sort_keys=True) + "\n" for r in stream).encode("utf-8"))
    tp.write_bytes((json.dumps(truth, sort_keys=True, indent=1) + "\n").encode("utf-8"))
    return sp, tp


def main() -> None:
    ap = argparse.ArgumentParser(description="PEC-1 seeded entity world generator")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    a = ap.parse_args()
    sp, tp = write(a.seed, a.out)
    print(f"wrote {sp}\nwrote {tp}")


if __name__ == "__main__":
    main()
