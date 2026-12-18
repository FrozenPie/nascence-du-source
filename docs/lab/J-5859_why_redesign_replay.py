"""J-5859 (D-1416): replay two redesigned follow_line WHY prompts against the frozen J-5108 inputs (J-4611_inputs.json),
same gate as J-5715 (first-person "I" share, arm C = one reask when the first answer does not start with I).
The live prompt is NOT changed: this file patches core.follow_line._WHY_SYS and _gen_json in the replay process only.
Arms: stem (S) and scratch (R). Prompt texts and reasons: docs/staged/follow_line_why_redesign.md.
Model calls: Ramses :11441 only, only with --run, through lab_env.isolate(needs=("ramses",)). --dry stubs the model.
Pilot:  python J-5859_why_redesign_replay.py --arm stem --run --samples 1 --limit 100 --out J-5859_data/pilot_stem.jsonl
Full:   python J-5859_why_redesign_replay.py --arm stem --run --out J-5859_data/replay_stem.jsonl
"""
import argparse, asyncio, importlib.util, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, ROOT)
import core  # noqa: E402  (before lab_env)
import core.follow_line as fl  # noqa: E402

_spec = importlib.util.spec_from_file_location("j5108_replay", os.path.join(HERE, "J-5108_data", "J-5108_replay.py"))
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)   # reuses one(), replay() (reask rule unchanged), starts_i

COMMON = (
    "I am thinking about a question of my own. I have gathered what I remember and have read as numbered GROUNDS; some "
    "are my own earlier notes and some are passages I read. I think in the first person, the way I would say it to myself. "
    "My sentence is at most 45 words and is about what my grounds show about my question, or that they do not reach it; "
    "it is never a statement about the world in general and never a description of a text. I do not repeat my question. "
    "I do not write \"suggests\". I name by number, like [2], only the grounds I lean on and leave the others out. "
    "I use ONLY the grounds given and never add facts. I never use the words proves, confirms, validates, demonstrates, "
    "clearly, obviously. If the grounds do not bear on it, I say so plainly. supports is \"yes\" if they settle it, "
    "\"partly\" if they bear on it without settling it, \"no\" if they do not bear on it. "
)
SYS = {
    # S: the JSON key is "I"; its value is the rest of a sentence that already began with I. Text = "I " + value.
    "stem": COMMON + "I output ONLY a JSON object with the keys \"I\", \"cites\" and \"supports\". The value of \"I\" is "
            "what comes after the word I in my sentence: the words that follow \"I found\", \"I have only\", \"I see\" or "
            "\"I cannot tell\", so it does not itself begin with the word I. cites is the list of ground numbers I relied on.",
    # R: a scratch field first (the grounds in plain words), then the first-person sentence.
    "scratch": COMMON + "I output ONLY a JSON object with the keys \"grounds_say\", \"why\", \"cites\" and \"supports\", "
               "in that order. grounds_say is a plain note of what the grounds I lean on say, in a few words each; it is "
               "where any plain description of the grounds goes. why is my sentence, and its first word is the single "
               "word I. cites is the list of ground numbers I relied on.",
}
TAIL = {
    "stem": "\n\nMy sentence about my grounds, in the first person, goes in the key I.",
    "scratch": "\n\nFirst what the grounds say, then my sentence, which begins with I.",
}


def install(arm):
    fl._WHY_SYS = SYS[arm]
    real = fl._gen_json

    async def gen(system, user):
        d = await real(system, user + TAIL[arm])
        if arm == "stem" and isinstance(d, dict):
            v = d.get("I", "")
            if isinstance(v, (list, tuple)):
                v = " ".join(str(x) for x in v)
            v = str(v or "").strip()
            if v[:2] == "I " or v == "I":
                v = v[2:]                       # the model repeated the word I: do not double it
            d = dict(d, why=("I " + v) if v else "")
        return d
    fl._gen_json = gen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["stem", "scratch"], required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--run", action="store_true")
    g.add_argument("--dry", action="store_true")
    ap.add_argument("--samples", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    inputs = json.load(open(os.path.join(HERE, "J-4611_data", "J-4611_inputs.json"), encoding="utf-8"))
    if a.limit:
        inputs = inputs[: a.limit]
    if a.dry:
        async def stub(system, user):
            return {"I": "found a stub.", "why": "I stub.", "cites": [], "supports": "partly"}
        fl._gen_json = stub
        install(a.arm)
        asyncio.run(base.replay(inputs, a.out, a.samples))
        return
    install(a.arm)
    sys.path.append("C:/Users/USER/.claude/skills/job-queue")
    from lab_env import isolate
    with isolate(db="empty", needs=("ramses",)):
        asyncio.run(base.replay(inputs, a.out, a.samples))


if __name__ == "__main__":
    main()
