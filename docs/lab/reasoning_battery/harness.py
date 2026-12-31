"""J-5740: arm runner for the frozen reasoning battery. The loops are defined in LOOP.md. Never reads keys.jsonl.

  python harness.py snapshot SOURCE.db DEST.db
  python harness.py run --snapshot DEST.db --base-url http://HOST:PORT --model qwen3.5:9b --out DIR

`run` must be started from a throwaway git worktree: store.retrieve() writes probe logs next to the code it was
imported from, and from C:/Nascence that is Du's data/.
"""
import argparse
import hashlib
import json
import sqlite3
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE_ROOT = HERE.parents[2]
ARMS = ("arm1", "arm2", "arm3")
SAMPLES = 5
# every model port core/ names for Du, on any host
DU_PORTS = {11433, 11436, 11437, 11438, 11439, 11440, 11441, 11442, 11444, 11445}

SYSTEM = "I answer the question in front of me. I think it through carefully, then give my answer."
NOTHING = "(nothing recalled)"
THINK_USER = "Notes recalled from memory:\n{notes}\n\nQuestion:\n{item}\n\nI work through it step by step."
ANSWER_USER = ("Notes recalled from memory:\n{notes}\n\nQuestion:\n{item}\n\nMy first pass:\n{draft}\n\n"
               "I check my first pass and give my final reply.")


def load_items():
    raw = (HERE / "items.jsonl").read_text(encoding="utf-8")
    want = json.loads((HERE / "MANIFEST.json").read_text(encoding="utf-8"))["sha256"]["items.jsonl"]
    if hashlib.sha256(raw.encode()).hexdigest() != want:
        raise SystemExit("items.jsonl does not match MANIFEST.json")
    return [json.loads(line) for line in raw.splitlines() if line.strip()]


def format_notes(fragments):
    return "\n".join(f"- ({f.layer}, {f.origin}) {f.content}" for f in fragments) or NOTHING


def run_arm(arm, item, notes, call):
    """One sample of one item. `call(system, user)` returns the reply text. Returns (final_text, draft)."""
    if arm == "arm1":
        return call(None, item), None
    notes = notes if arm == "arm3" else NOTHING
    draft = call(SYSTEM, THINK_USER.format(notes=notes, item=item))
    return call(SYSTEM, ANSWER_USER.format(notes=notes, item=item, draft=draft)), draft


def make_call(a, seed):
    def call(system, user):
        messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": user}]
        body = {"model": a.model, "messages": messages, "stream": False}
        if a.api == "ollama":
            url, body["think"] = "/api/chat", a.think
            body["options"] = {"temperature": a.temperature, "seed": seed,
                               "num_ctx": a.num_ctx, "num_predict": a.max_tokens}
        else:
            url = "/v1/chat/completions"
            body.update(temperature=a.temperature, seed=seed, max_tokens=a.max_tokens,
                        chat_template_kwargs={"enable_thinking": a.think})
        req = urllib.request.Request(a.base_url.rstrip("/") + url, json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=a.timeout) as r:
            return reply_text(a.api, json.load(r), a.num_ctx - a.max_tokens)

    return call


def reply_text(api, data, prompt_room):
    """The reply, or an error: a cut or over-window reply is a failed call (re-run, never scored)."""
    if api == "ollama":
        text, stop = data["message"]["content"], data.get("done_reason")
        used = data.get("prompt_eval_count") or 0
    else:
        choice = data["choices"][0]
        text, stop = choice["message"]["content"], choice.get("finish_reason")
        used = (data.get("usage") or {}).get("prompt_tokens") or 0
    if stop == "length":
        raise RuntimeError("reply hit the token cap")
    if used >= prompt_room:
        raise RuntimeError(f"prompt used {used} tokens, room is {prompt_room}: the server may have dropped text")
    if not (text or "").strip():
        raise RuntimeError("empty reply")
    return text


def recall_all(snapshot, items, work):
    """Arm 3's notes: one store.retrieve() per item over a copy of the snapshot, before any model call."""
    live = Path(r"C:\Nascence")
    if CODE_ROOT.resolve() == live.resolve() or (CODE_ROOT / "data" / "memory" / "nascence.db").exists():
        raise SystemExit(f"refused: {CODE_ROOT} has a live-looking data/. Run from a throwaway worktree.")
    copy = work / "snapshot_copy.db"
    copy_db(snapshot, copy)
    import check_novelty
    if check_novelty.main([str(copy)]):
        raise SystemExit("refused: novelty check failed on this snapshot")
    sys.path.insert(0, str(CODE_ROOT))
    (CODE_ROOT / "data").mkdir(exist_ok=True)
    from core.memory import store
    if Path(store.__file__).resolve().parents[2] != CODE_ROOT.resolve():
        raise SystemExit(f"refused: core imported from {store.__file__}, not from {CODE_ROOT}")
    store.DB_PATH = copy
    return recall_with(store, items)


def recall_with(store, items):
    if store._embed("embedding check") is None:
        raise SystemExit("refused: no embedder, recall would fall back to keyword overlap")
    notes = {}
    for it in items:
        frags = store.retrieve([], [], time_bias="all", query_text=it["prompt"])
        if not frags:
            raise SystemExit(f"refused: nothing recalled for {it['item_id']}, arm 3 would equal arm 2")
        notes[it["item_id"]] = format_notes(frags)
    return notes


def copy_db(source, dest):
    dest = Path(dest).resolve()
    if dest.exists():
        raise SystemExit(f"refused: {dest} exists")
    live_data = Path(r"C:\Nascence\data").resolve()
    # data/_lab is the lab scratch area, not Du's stores (J-5740 night run keeps its durable copy there)
    if live_data in dest.parents and (live_data / "_lab") not in dest.parents:
        raise SystemExit("refused: will not write into Du's data/ (only data/_lab is allowed)")
    src = sqlite3.connect(Path(source).resolve().as_uri() + "?mode=ro", uri=True)
    out = sqlite3.connect(dest)
    try:
        src.backup(out)
    finally:
        out.close()
        src.close()


def run_rows(items, arms, notes, out_path, call_for, retries=3, stop=None, samples=None):
    """Appends the missing rows. A sample that keeps failing is left out and counted, so score.py refuses it.
    `stop(failed)` is asked before each missing row; a true value ends the pass early (rows so far are kept).
    `samples` runs only the first N samples (a dry run); the default is all SAMPLES."""
    done = set()
    if out_path.exists():
        with open(out_path, encoding="utf-8") as f:
            done = {(r["arm"], r["item_id"], r["sample"]) for r in map(json.loads, filter(str.strip, f))}
    failed = []
    for sample in range(SAMPLES if samples is None else samples):
        for it in items:
            for arm in arms:
                key = (arm, it["item_id"], sample)
                if key in done:
                    continue
                if stop is not None and stop(failed):
                    return failed
                error = None
                for attempt in range(retries):
                    try:
                        seed = 5740 + sample + 100 * attempt
                        text, draft = run_arm(arm, it["prompt"], notes.get(it["item_id"]), call_for(seed))
                    except (OSError, RuntimeError, KeyError, ValueError) as exc:
                        error = f"{type(exc).__name__}: {exc}"
                        continue
                    row = {"item_id": it["item_id"], "arm": arm, "sample": sample, "text": text,
                           "draft": draft, "seed": seed, "ts": time.time()}
                    with open(out_path, "a", encoding="utf-8") as f:
                        f.write(json.dumps(row, ensure_ascii=False) + "\n")
                    break
                else:
                    failed.append((key, error))
    return failed


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snapshot")
    s.add_argument("source")
    s.add_argument("dest")
    r = sub.add_parser("run")
    r.add_argument("--snapshot", help="needed for arm3")
    r.add_argument("--base-url", required=True)
    r.add_argument("--model", required=True)
    r.add_argument("--api", choices=("ollama", "openai"), default="ollama")
    r.add_argument("--out", required=True, help="rows, settings, notes and the snapshot copy; outside the worktree")
    r.add_argument("--arms", nargs="+", choices=ARMS, default=list(ARMS))
    r.add_argument("--temperature", type=float, default=0.7)
    r.add_argument("--num-ctx", type=int, default=24576)
    r.add_argument("--max-tokens", type=int, default=4096)
    r.add_argument("--think", action="store_true")
    r.add_argument("--timeout", type=float, default=600.0)
    r.add_argument("--du-is-down", action="store_true", help="allow a port Du uses; only when he is not running")
    a = ap.parse_args(argv)
    if a.cmd == "snapshot":
        copy_db(a.source, a.dest)
        return 0
    if urllib.parse.urlsplit(a.base_url).port in DU_PORTS and not a.du_is_down:
        raise SystemExit("refused: that port is one of Du's model lanes")
    if "arm3" in a.arms and not a.snapshot:
        raise SystemExit("refused: arm3 needs --snapshot")
    items = load_items()
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    settings = {k: getattr(a, k) for k in ("model", "api", "base_url", "temperature", "num_ctx", "max_tokens",
                                           "think", "snapshot")}
    settings["system"], settings["think_user"], settings["answer_user"] = SYSTEM, THINK_USER, ANSWER_USER
    settings_path, notes_path = out / "settings.json", out / "notes.json"
    if settings_path.exists() and json.loads(settings_path.read_text(encoding="utf-8")) != settings:
        raise SystemExit("refused: --out holds a run with other settings")
    settings_path.write_text(json.dumps(settings, indent=1), encoding="utf-8")
    notes = {}
    if "arm3" in a.arms:
        if notes_path.exists():
            notes = json.loads(notes_path.read_text(encoding="utf-8"))
        else:
            notes = recall_all(a.snapshot, items, out)
            notes_path.write_text(json.dumps(notes, ensure_ascii=False, indent=1), encoding="utf-8")
    failed = run_rows(items, a.arms, notes, out / "rows.jsonl", lambda seed: make_call(a, seed))
    for key, error in failed:
        print("FAILED", *key, error)
    print(f"rows in {out / 'rows.jsonl'}; {len(failed)} failed (run again to fill them)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
