"""J-5215: offline A/B of the collision dream (nodes.dream_node.DREAM_COLLISION_ON False vs True), same seeds,
commit=False. Pattern of scripts/dream_experiment_a.py. NOT RUN YET: it needs Du down and the :11442 dreamer.

RUN FROM A THROWAWAY WORKTREE ONLY (the script refuses the live tree). core/ finds data/ next to its own code, so
in a worktree every log the engine writes lands in the worktree's data/; the DB is a lab_env.isolate() copy.

    git worktree add -q <scratch>/wt_ab HEAD && cd <scratch>/wt_ab
    python scripts/dream_collision_ab.py --freeze-only          # no model calls: freeze the seeds, print the plan
    python scripts/dream_collision_ab.py --run --seeds 0-2      # one wave (a collision arc takes 30-52 min live)
    python scripts/dream_collision_ab.py --run --seeds 3-7      # next wave; finished (seed, arm) pairs are skipped
    python scripts/dream_collision_ab.py --sheet                # blind sheet for hand labels, key in a second file

A seed is: up to three tensions touched in the last --window-days (a sliding window over the ranked list) plus one
frozen draw of loose thoughts. Both arms read a state file holding only those tensions, so the off arm's lead
tension is the on arm's first. The on arm gets the frozen loose thoughts. Differences from a live night, on purpose:
no carried arc (the lab dream_log starts empty), always a night (never a nap), and no charge floor on tensions.
Both arms are then judged by the same after-dream call on the same pulls: `two` = the first two tensions' pulls
(the off arm was only handed the first), `lead` = the first tension's pulls when it has two.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import random
import re
import shutil
import sqlite3
import sys
import time
from pathlib import Path

_TREE = Path(__file__).resolve().parent.parent
_SKILL = r"C:\Users\USER\.claude\skills\job-queue"
ARMS = ("off", "on")
ASKED_WORDS = (60, 120)     # the job's original ask; recorded only, the live prompt no longer limits length
_STAND = re.compile(r"\bI\s+(?:stand|find\s+myself)\b", re.I)
_WORD = re.compile(r"[^\W\d_]+")
_STOP = frozenset("the a an and of to in on is am are was i my it its that this with as at but not for from".split())
_CONTAINED: dict = {}


def refuse_live_tree(tree: Path, live: Path) -> None:
    data = (tree / "data").resolve()
    live_data = (live / "data").resolve()
    if tree.resolve() == live.resolve() or data == live_data or live_data in data.parents:
        raise SystemExit(f"REFUSED: {tree} is (or writes into) the live tree. Run from a throwaway worktree.")


def seed_tree_data(tree: Path, live: Path) -> int:
    """Copy the live top-level data/*.json and *.txt (tension state, switches, engine files) into the worktree's
    data/. Must happen before core is imported: several modules read these at import."""
    (tree / "data").mkdir(exist_ok=True)
    n = 0
    for pat in ("*.json", "*.txt", "*.patterns.delta.jsonl"):
        for f in (live / "data").glob(pat):
            if f.is_file() and ".corrupt." not in f.name:
                shutil.copy2(f, tree / "data" / f.name)
                n += 1
    return n


def load_modules(live: Path):
    """core first (from this tree), then lab_env; assert both resolve where they must."""
    os.environ["NASCENCE_ROOT"] = str(live)
    sys.path.insert(0, str(_TREE))
    import core
    assert str(_TREE).lower() in core.__file__.lower(), f"core resolved outside this tree: {core.__file__}"
    import nodes.dream_node as dn
    from core import dream_probe, judge_panel, night
    sys.path.append(_SKILL)
    import lab_env
    assert str(_TREE).lower() in dn.__file__.lower(), f"dream_node resolved outside this tree: {dn.__file__}"
    _CONTAINED.update(dn=dn, probe=dream_probe, judge=judge_panel, night=night, lab_env=lab_env)
    return dn


def seat_judge_on_gemma() -> str:
    """A lab holding only the gemma lane: point both panel seats at :11442 (one voter, asked once). The verdict is
    then the DREAMER'S OWN MODEL reading under the judge's prompt, not the live panel; judge_user is kept in every
    row so the live panel can be replayed over the same text."""
    j, engine = _CONTAINED["judge"], _CONTAINED["dn"]._dreamer
    url = f"http://127.0.0.1:{engine.PORT}"
    j.JUDGE_1 = j.JUDGE_2 = j.TIEBREAK = url
    j.JUDGE_1_MODEL = j.JUDGE_2_MODEL = engine.GEMMA_TAG
    assert j.seats_are_one_voter()
    return engine.GEMMA_TAG


def leave_lease_alone() -> None:
    """The window that starts this lab owns the lease: isolate() still checks for another window's lab, but
    neither acquires nor releases one of its own."""
    sys.path.append(_SKILL)
    import claims
    claims.lab = lambda *a, **k: (True, "lease left to the window")


def isolation(needs):
    m = _CONTAINED
    dn = m["dn"]
    return m["lab_env"].isolate(
        also=[(dn, ["_SC_STATE_PATH", "_DREAM_LOG", "_DREAM_STATE_LOG", "_MET_CARRY_SHADOW_LOG"]),
              (m["probe"], ["_PROBE_LOG"]), (m["judge"], ["_LOG", "_INPUTS_LOG"])],
        telemetry=True, needs=needs,
        allow_contention=None if needs else True)   # --freeze-only runs no model, so it never waits for a lab


def identity(live: Path) -> tuple[str, str]:
    """(name, axiom text) as the live dream is given them, read from the live identity file (read only)."""
    f = live / "data" / "identity" / "axiom.json"
    if not f.exists():
        return "Du", ""
    from core import axiom_layers as al
    ax = json.loads(f.read_text(encoding="utf-8"))
    if al.is_multilevel(ax):
        return al.compose_floor(ax)
    return str(ax.get("name") or "Du"), str(ax.get("core_axiom", ""))


def live_counts(live: Path) -> dict:
    out: dict = {}
    db = live / "data" / "memory" / "nascence.db"
    con = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    try:
        out["memory_fragments"] = con.execute("SELECT COUNT(*) FROM memory_fragments").fetchone()[0]
    finally:
        con.close()
    for name in ("dream_log.jsonl", "logs/dream_state.jsonl", "logs/dream_assoc_probe.jsonl"):
        p = live / "data" / name
        out[name] = sum(1 for _ in open(p, "rb")) if p.exists() else 0
    return out


def write_state(state_path: Path, base: dict, tensions: list) -> None:
    state_path.write_text(json.dumps(dict(base, tensions=tensions), ensure_ascii=False), encoding="utf-8")


def freeze_seeds(n: int, live: Path, window_days: float, spirit: str, rng_seed: int = 5215) -> list[dict]:
    """No model calls. Reads the live tension state (copied into the tree) and the isolated DB copy."""
    dn = _CONTAINED["dn"]
    from core import gauge_tension, store_persist
    from nodes.dream_episode.seed_part_loose_thoughts import build_loose_pool, draw_loose
    from nodes.dream_episode.seed_part_tensions import rank_tensions, seed_part_tensions

    source = _TREE / "data" / "subconscious_state.json"
    base = json.loads(source.read_text(encoding="utf-8"))
    base["integration_patterns"] = store_persist.load_integration_patterns(source, base)
    cutoff = time.time() - window_days * 86400.0
    recent = [t for t in base.get("tensions", []) if float(t.get("last_ts", 0) or 0) >= cutoff]
    write_state(Path(dn._SC_STATE_PATH), base, recent)
    node = dn.DreamNode()
    ranked = gauge_tension.eligible(rank_tensions(node, False))
    if not ranked:
        raise SystemExit(f"no eligible tension in the last {window_days} days")
    random.seed(rng_seed)          # draw_loose; the pool's own SQL ORDER BY RANDOM is why the draw is frozen
    seeds = []
    for i in range(n):
        window = [ranked[j] for j in sorted({(i + k) % len(ranked) for k in range(3)})]
        tensions, _ = seed_part_tensions(node, spirit, n=3, _ranked=window)
        if not tensions:
            print(f"[freeze] seed {i}: no usable tension label in its window, skipped")
            continue
        pools, _ = build_loose_pool(spirit)
        loose = draw_loose(pools, 5, random.Random(rng_seed + i))
        src = {t: s for s, items in pools.items() for t in items}
        by_label = {" ".join(str(t.get("label", "")).split()).lower().strip(" ."): t for t in window}
        lead = by_label.get(tensions[0]["label"].lower().strip(" ."))
        raw = ([lead] + [t for t in window if t is not lead]) if lead else window
        seeds.append({"seed": i, "tensions": tensions, "raw_tensions": raw, "loose": loose,
                      "loose_sources": [src.get(t, "") for t in loose]})
    return seeds


def scene_metrics(narrative: str, sentence_ends: tuple) -> dict:
    words = narrative.split()
    letters = [c for c in narrative if c.isalpha()]
    toks = [w.lower() for w in _WORD.findall(narrative)]
    non_latin = sum(1 for c in letters if ord(c) > 0x24F) / max(1, len(letters))
    stop_share = sum(1 for t in toks if t in _STOP) / max(1, len(toks))
    return {"words": len(words), "in_asked_range": ASKED_WORDS[0] <= len(words) <= ASKED_WORDS[1],
            "mid_sentence_end": not narrative.rstrip().endswith(sentence_ends),
            "stand_or_find": bool(_STAND.search(narrative)),
            "non_english": bool(non_latin > 0.02 or (len(toks) >= 20 and stop_share < 0.15))}


def pair_metrics(scenes: list[str]) -> list[dict]:
    """Consecutive scenes: text repeat (difflib) and embedding cosine (a low cosine is a candidate story switch;
    read those by hand, no threshold is claimed here)."""
    import difflib
    from core.memory import store
    out = []
    for a, b in zip(scenes, scenes[1:]):
        va, vb = store._embed(a), store._embed(b)
        cos = None if va is None or vb is None else round(float(store._cosine(va, vb)), 4)
        ratio = difflib.SequenceMatcher(None, a, b).ratio()
        out.append({"similarity": round(ratio, 4), "repeat": ratio >= 0.85, "cosine": cos})
    return out


async def run_arm(seed: dict, arm: str, who: tuple, state_base: dict) -> dict:
    from types import SimpleNamespace
    dn = _CONTAINED["dn"]
    from nodes.dream_episode import after_dream_extract, attempt_collision_scene as acs

    write_state(Path(dn._SC_STATE_PATH), state_base, seed["raw_tensions"])
    pools: dict = {}
    for text, src in zip(seed["loose"], seed["loose_sources"]):
        pools.setdefault(src or "recent", []).append(text)
    saved = (dn.DREAM_COLLISION_ON, dn.TENSION_CHARGE_FLOOR, acs.build_loose_pool, acs.draw_loose,
             _CONTAINED["night"].sleep_kind)
    node = dn.DreamNode()
    captured: list[dict] = []
    original = node._gen_episode

    async def recording(*a, **kw):
        t0 = time.time()
        data = await original(*a, **kw)
        if data is not None:
            captured.append(dict(data, seconds=round(time.time() - t0, 1)))
        return data

    node._gen_episode = recording
    try:
        dn.DREAM_COLLISION_ON = arm == "on"
        dn.TENSION_CHARGE_FLOOR = 0.0
        acs.build_loose_pool = lambda name="", *a, **k: (dict(pools), {})
        acs.draw_loose = lambda p, n, rng=None: list(seed["loose"][:n])
        _CONTAINED["night"].sleep_kind = lambda: "night"
        state = SimpleNamespace(spirit_name=who[0], axiom=who[1], background_curiosities=[])
        t0 = time.time()
        await node.synthesise(state, commit=False)
        seconds = round(time.time() - t0, 1)
    finally:
        (dn.DREAM_COLLISION_ON, dn.TENSION_CHARGE_FLOOR, acs.build_loose_pool, acs.draw_loose,
         _CONTAINED["night"].sleep_kind) = saved

    scenes = [c.get("narrative") or "" for c in captured]
    row = {"seed": seed["seed"], "arm": arm, "seconds": seconds, "n_scenes": len(scenes),
           "scenes": [dict(scene_metrics(s, acs._SENTENCE_ENDS), narrative=s, movement=c.get("movement"),
                           seconds=c.get("seconds")) for s, c in zip(scenes, captured)],
           "pairs": pair_metrics(scenes), "met": {}}
    if arm == "on":
        run = getattr(node, "_collision_run", None) or {}
        row["prompts"] = [e.get("user_prompt") for e in run.get("scene_log", [])]
        row["scene_log"] = [{k: v for k, v in e.items() if k != "user_prompt"} for e in run.get("scene_log", [])]
    lead = seed["tensions"][0]["poles"]
    both = [p for t in seed["tensions"][:2] for p in t["poles"]]
    text = "  ...  ".join(scenes)
    for key, poles in (("two", both), ("lead", lead)):
        if scenes and len(poles) >= 2:
            ex = await after_dream_extract.extract_after_dream(text, poles, dream_key=f"J-5215-{seed['seed']}-{arm}-{key}")
            row["met"][key] = {k: ex.get(k) for k in
                               ("poles_met", "judged", "met_reasons", "met_how", "extraction", "judge_user")}
    return row


def summarise(rows: list[dict]) -> dict:
    out = {}
    for arm in ARMS:
        rs = [r for r in rows if r["arm"] == arm]
        sc = [s for r in rs for s in r["scenes"]]
        pr = [p for r in rs for p in r["pairs"]]
        n = len(sc) or 1
        met = {}
        for key in ("two", "lead"):
            v = [r["met"][key]["poles_met"] for r in rs if key in r["met"] and r["met"][key]["judged"]]
            met[key] = f"{sum(1 for x in v if x)}/{len(v)}"
        out[arm] = {"arcs": len(rs), "scenes": len(sc), "mean_words": round(sum(s["words"] for s in sc) / n, 1),
                    **{k: sum(1 for s in sc if s[k]) for k in
                       ("in_asked_range", "mid_sentence_end", "stand_or_find", "non_english")},
                    "repeats": sum(1 for p in pr if p["repeat"]), "met": met}
    return out


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def write_sheet(out: Path, rows: list[dict]) -> None:
    order = list(rows)
    random.Random(5215).shuffle(order)
    sheet, key = ["# Blind dream sheet (J-5215). Label each arc before opening the key file.\n"], {}
    for i, r in enumerate(order, 1):
        key[f"arc {i}"] = {"seed": r["seed"], "arm": r["arm"]}
        sheet.append(f"\n## arc {i}\n\n" + "\n\n".join(s["narrative"] for s in r["scenes"]) + "\n")
    (out / "blind_sheet.md").write_text("".join(sheet), encoding="utf-8")
    (out / "blind_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")


def parse_seeds(spec: str, n: int) -> set[int]:
    if not spec:
        return set(range(n))
    out: set[int] = set()
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out.update(range(int(a), int(b or a) + 1))
    return out


async def amain(args) -> int:
    live = Path(args.live_root)
    out = Path(args.out) if args.out else live / "docs" / "lab" / "J-5215_data"
    results = out / "results.jsonl"
    if args.sheet:
        write_sheet(out, read_rows(results))
        print(f"wrote {out / 'blind_sheet.md'} and blind_key.json")
        return 0
    refuse_live_tree(_TREE, live)
    sys.path.insert(0, str(_TREE / "scripts"))
    import _du_up
    if args.run and _du_up.du_is_up(live / "data" / "sleep_pressure_log.jsonl"):
        raise SystemExit("REFUSED: Du is up (fresh heartbeat). This run needs him down and the hubs idle.")
    print(f"copied {seed_tree_data(_TREE, live)} data files into the worktree")
    load_modules(live)
    judge_model = seat_judge_on_gemma() if getattr(args, "judge", "panel") == "gemma" else "live panel"
    if getattr(args, "keep_lease", False):
        leave_lease_alone()
    out.mkdir(parents=True, exist_ok=True)
    before = live_counts(live)
    who = identity(live)
    with isolation(("cpu",) if args.run else ()) as lab_dir:
        seeds_f = out / "seeds.json"
        if seeds_f.exists():
            seeds = json.loads(seeds_f.read_text(encoding="utf-8"))
            print(f"reusing {len(seeds)} frozen seeds from {seeds_f}")
        else:
            seeds = freeze_seeds(args.n_seeds, live, args.window_days, who[0])
            seeds_f.write_text(json.dumps(seeds, ensure_ascii=False, indent=1), encoding="utf-8")
        leads = {s["tensions"][0]["label"] for s in seeds}
        print(f"seeds={len(seeds)} distinct_lead_tensions={len(leads)} lab_dir={lab_dir}")
        if args.run:
            from core.store_persist import load_integration_patterns
            src = _TREE / "data" / "subconscious_state.json"
            base = json.loads(src.read_text(encoding="utf-8"))
            base["integration_patterns"] = load_integration_patterns(src, base)
            done = {(r["seed"], r["arm"]) for r in read_rows(results)}
            wanted = parse_seeds(args.seeds, args.n_seeds)
            for seed in (s for s in seeds if s["seed"] in wanted):
                # alternate which arm goes first, so slow drift in the hub does not sit on one arm
                for arm in (ARMS if seed["seed"] % 2 == 0 else ARMS[::-1]):
                    if (seed["seed"], arm) in done:
                        continue
                    row = dict(await run_arm(seed, arm, who, base), judge_model=judge_model, ts=time.time())
                    with open(results, "a", encoding="utf-8") as f:
                        f.write(json.dumps(row, ensure_ascii=False) + "\n")
                    print(f"seed {seed['seed']} {arm}: scenes={row['n_scenes']} {row['seconds']}s", flush=True)
            summary = summarise(read_rows(results))
            (out / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
            print(json.dumps(summary))
    after = live_counts(live)
    print(f"live counts before={before} after={after} unchanged={before == after}")
    return 0 if before == after else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--freeze-only", action="store_true", help="freeze seeds, no model calls")
    mode.add_argument("--run", action="store_true", help="run both arms (MODEL CALLS; Du down)")
    mode.add_argument("--sheet", action="store_true", help="write the blind label sheet from results.jsonl")
    ap.add_argument("--n-seeds", type=int, default=8)
    ap.add_argument("--seeds", default="", help="wave, e.g. 0-2 or 3,5")
    ap.add_argument("--window-days", type=float, default=14.0)
    ap.add_argument("--live-root", default=r"C:\Nascence")
    ap.add_argument("--out", default="")
    ap.add_argument("--judge", choices=("panel", "gemma"), default="panel", help="gemma: both seats on :11442")
    ap.add_argument("--keep-lease", action="store_true", help="never acquire/release a lab lease (the window holds it)")
    return asyncio.run(amain(ap.parse_args(argv)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
