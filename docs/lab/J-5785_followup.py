"""J-5785 follow-up arm: Qwen (hot lane :11433) meets a "did not settle it" return with (A) the voice's real reason,
(B) another item's reason, (C) the bare label. Base = real captured idle prompts that carried a follow_line return;
only the return segment is replaced ("full"). "alone" = the same system prompt with the return
as the only seed (the reason's best chance). Ground texts are read whole and read-only from his memory. Resumable.
usage: python J-5785_followup.py build | run [--reps N] [--limit N]"""
import sys, json, asyncio, sqlite3, time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import core
from core import follow_line, telemetry
from core.model_client import call_node_json
from nodes.idle_thought.first_person import seed_part_first_person
assert Path(core.__file__).resolve().parent.parent == ROOT
sys.path.insert(0, r"C:\Users\USER\.claude\skills\job-queue")
from lab_env import isolate

D = Path(__file__).parent / "J-5785_data"
URL = "http://127.0.0.1:11433"
HEAD_END = "You went looking in what you have lived and read."
CLOSE = follow_line.RETURN_CLOSING
REASON = " Looking at it again, this is what seemed not to carry it, and I may be wrong: {}"   # the design's words
MIDTRAIN_TOKENS = 400                                    # TRAIN_MIDTRAIN_TOKENS, TRAIN_HOLD on (inner_monologue_node)


def jl(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def build():
    items = json.loads((D / "items.json").read_text(encoding="utf-8"))
    voice = {r["n"]: r for r in jl(D / "voice_whole.jsonl") if r["arm"] == "real"}
    nos = [n for n in sorted(voice) if voice[n]["out"].get("answer") == "no"]
    rows = {(r.get("q_id"), r.get("ts")): r for r in jl(ROOT / "data/logs/follow_line_shadow.jsonl")
            if r.get("kind") == "would_return"}
    db = sqlite3.connect((ROOT / "data/memory/nascence.db").as_uri() + "?mode=ro", uri=True)
    bases = [r for r in jl(ROOT / "data/idle_prompt_samples.jsonl")
             if r.get("user_prompt") and "went looking in what I" in r["user_prompt"] and '"settled"' in r["system_prompt"]]
    out = []
    for k, n in enumerate(nos):
        it = items[n]
        row = rows[(it["q_id"], it["ts"])]
        c = row["cargo"]
        parts = c["why"].get("parts") or []
        idx = parts[0].get("grounds") if parts and parts[0].get("text") else None
        lines = []
        for i, g in enumerate(c["grounds"], 1):
            if idx and i not in idx:
                continue
            full = db.execute("select content from memory_fragments where fragment_id=?", (g["fragment_id"],)).fetchone()[0]
            lines.append(f"In {g.get('origin') or 'something you read'}, {g.get('age') or 'some time ago'}: "
                         f"{follow_line._snippet(full, 200)}")     # _snippet strips the store label, never cuts
        rt = it["return_text"]
        head = rt[:rt.index(HEAD_END) + len(HEAD_END)]
        body = " ".join([head] + lines + [follow_line.NOT_SETTLED_LABEL])
        other = nos[(k + len(nos) // 2) % len(nos)]
        base = bases[k % len(bases)]
        u = base["user_prompt"]
        at = u.index("went looking in what I")
        start = u.rfind("\nSomething I ", 0, at) + 1
        start = start or u.index("Something I ")
        end = u.index(CLOSE, at) + len(CLOSE)
        fp = seed_part_first_person(body)
        assert "went looking in what I have lived" in fp and follow_line.NOT_SETTLED_LABEL.replace("you", "I") in fp, n
        a0 = u.index("\n\n") + 2                        # the wrapper's first line; the closing line is the last paragraph
        frames = {"full": (u[:start], u[end:]), "alone": (u[:a0], "\n\nWhat moves in me now? One quiet thought.")}
        reasons = {"real": voice[n]["out"]["missing"], "unrelated": voice[other]["out"]["missing"], "bare": None}
        for arm, why in reasons.items():
            ret = fp + (REASON.format(why) if why else "") + " " + CLOSE
            for ctx, (pre, post) in frames.items():
              out.append({"n": n, "ctx": ctx, "arm": arm, "other": other, "base_ts": base["ts"], "mid": bool(base["mid_thread"]),
                        "wandering": bool(base["wandering"]), "reason": why, "claim": head[head.index('"') + 1:head.index('". You went')],
                        "system": base["system_prompt"], "user": pre + ret + post})
    (D / "followup_prompts.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    sizes = [len(o["system"]) + len(o["user"]) for o in out]
    print("real-no items", len(nos), "prompts", len(out), "bases", len(bases), "chars min/max", min(sizes), max(sizes))


async def run(reps, limit):
    prompts = json.loads((D / "followup_prompts.json").read_text(encoding="utf-8"))
    path = D / "followup.jsonl"
    done = {(r["n"], r["ctx"], r["arm"], r["rep"]) for r in jl(path) if "error" not in r["out"]} if path.exists() else set()
    todo = [(p, rep) for rep in range(reps) for p in prompts if (p["n"], p["ctx"], p["arm"], rep) not in done][:limit]
    with path.open("a", encoding="utf-8") as fh:
        for p, rep in todo:
            t = time.time()
            try:
                out = await call_node_json(URL, p["system"], p["user"], max_tokens=MIDTRAIN_TOKENS if p["mid"] else 256,
                                           temperature=0.8 if p["wandering"] else 0.75, timeout=600)
            except Exception as e:
                out = {"error": repr(e)}
            fh.write(json.dumps({"n": p["n"], "ctx": p["ctx"], "arm": p["arm"], "rep": rep, "out": out, "s": round(time.time() - t, 1)},
                                ensure_ascii=False) + "\n")
            fh.flush()
    print("ran", len(todo))


if __name__ == "__main__":
    with isolate():
        telemetry.enter_lab_mode()
        if sys.argv[1] == "build":
            build()
        else:
            arg = lambda k, d: int(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
            asyncio.run(run(arg("--reps", 3), arg("--limit", 10 ** 6)))
