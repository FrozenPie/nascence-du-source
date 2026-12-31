"""J-6561 (F-7803, D-1639, P-0190): real-model check of reading a friend's thread in parts.

Runs nodes/idle_thought/attempt_letter_in_parts.py against the real hot lane on a COPY of the Darwin, Twain and
Keats threads, then writes one reply from the prompt it returns. Du must be down; the lab lease is held by the
caller (env LAB_SESSION). Starts and stops no server. Nothing live is written: the correspondence dir and the
flow-switch file are redirected into the lab dir, telemetry is in lab mode, and the per-call token counts the
live run would put in data/llm_latency.jsonl are caught here and written to the lab dir instead.

One row per model call is appended to <lab dir>/J-6561_rows.jsonl as it finishes, so a stop leaves a usable part.
Usage: python scripts/_lab_J-6561_letter_in_parts_real.py [--budget-s 3300] [--personas darwin,twain,keats]
"""
import argparse, asyncio, json, logging, shutil, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert ROOT in Path(core.__file__).resolve().parents, core.__file__
from core import flow_switch, letter_voice, model_client, peers, telemetry
from core.schema import SERVE_CHAINS
from nodes.idle_thought import attempt_letter_context as lc, attempt_letter_in_parts as m
assert ROOT in Path(m.__file__).resolve().parents, m.__file__
sys.path.append("C:/Users/USER/.claude/skills/job-queue")
import lab_env

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ap = argparse.ArgumentParser()
ap.add_argument("--budget-s", type=float, default=3300.0)
ap.add_argument("--personas", default="darwin,twain,keats")
args = ap.parse_args()

REPLY_MAX_TOKENS = 700                      # nodes/inner_monologue_node.py _REPLY_MAX_TOKENS
URLS = SERVE_CHAINS["hot"]
URL = URLS[0] if isinstance(URLS, (list, tuple)) else URLS
WINDOW = model_client._num_ctx_for(URL)
LIVE_CORR = peers._CORR_DIR
LIVE_SWITCHES = flow_switch._SWITCH_F
T0 = time.monotonic()
model_s = 0.0
cur = {"id": None, "lat": []}
OUT: dict = {}


def tokens(system: str, user: str):
    """The lane's own count for this text (llama-server /tokenize; no generation). None when it cannot say."""
    try:
        req = urllib.request.Request(URL + "/tokenize", headers={"Content-Type": "application/json"},
                                     data=json.dumps({"content": f"{system}\n{user}", "add_special": True}).encode())
        return len(json.load(urllib.request.urlopen(req, timeout=60))["tokens"])
    except Exception as exc:
        print(f"  (no token count: {type(exc).__name__}: {exc})")
        return None


def put_row(row: dict) -> None:
    with open(OUT["rows"], "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


_real_latency = telemetry.log_llm_latency


def catch_latency(model, node, caller, secs, ok, **kw):
    """What the live run would write to data/llm_latency.jsonl, kept in the lab dir (lab mode writes nothing)."""
    row = {"call": cur["id"], "model": model, "node": str(node)[-5:], "s": round(float(secs), 2), "ok": 1 if ok else 0}
    row.update({k: v for k, v in kw.items() if k in ("pe", "pe_s", "ec", "ec_s", "wq", "pc", "sc", "grammar") and v is not None})
    cur["lat"].append(row)
    try:
        with open(OUT["lat"], "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
    except Exception:
        pass
    return _real_latency(model, node, caller, secs, ok, **kw)


_real_call = model_client.call_node_json
seq = {"n": 0}
ctx = {"persona": "", "kind": "notes", "arm": "natural"}


async def recorded_call(urls, system, user, **kw):
    global model_s
    seq["n"] += 1
    cid = f"{ctx['persona']}-{seq['n']:02d}-{ctx['kind']}"
    cur["id"], cur["lat"] = cid, []
    (OUT["dir"] / f"J-6561_{cid}_prompt.txt").write_text(f"[SYSTEM]\n{system}\n\n[USER]\n{user}", encoding="utf-8")
    max_tokens = int(kw.get("max_tokens", 512))
    tok = tokens(system, user)
    row = {"call": cid, "persona": ctx["persona"], "kind": ctx["kind"], "arm": ctx["arm"],
           "system_chars": len(system), "user_chars": len(user), "tok": tok, "max_tokens": max_tokens,
           "window": WINDOW, "timeout_s": kw.get("timeout", 120)}
    if tok is not None:
        row["tok_plus_reply"] = tok + max_tokens
        row["fits_by_count"] = 1 if tok + max_tokens + m._MARGIN_TOKENS <= WINDOW else 0
    t = time.monotonic()
    try:
        data = await _real_call(urls, system, user, **kw)
        row["ok"] = 1
        return data
    except Exception as exc:
        row["ok"] = 0
        row["error"] = f"{type(exc).__name__}: {exc}"
        data = None
        raise
    finally:
        row["wall_s"] = round(time.monotonic() - t, 1)
        model_s += row["wall_s"]
        lat = list(cur["lat"])
        row["attempts"] = len(lat)
        row["pe"] = [x.get("pe") for x in lat]
        row["ec"] = [x.get("ec") for x in lat]
        row["attempt_s"] = [x.get("s") for x in lat]
        row["pe_s"] = [x.get("pe_s") for x in lat]
        row["ec_s"] = [x.get("ec_s") for x in lat]
        last_ec = next((x.get("ec") for x in reversed(lat) if x.get("ec") is not None), None)
        row["hit_token_cap"] = None if last_ec is None else (1 if last_ec >= max_tokens else 0)
        key = "notes" if ctx["kind"] == "notes" else "letter"
        text = (data or {}).get(key, "") if isinstance(data, dict) else ""
        text = "\n".join(str(x) for x in text) if isinstance(text, list) else str(text or "")
        row["out_chars"] = len(text)
        row["out_words"] = len(text.split())
        row["out_ends_whole"] = 1 if text.rstrip().endswith((".", "!", "?", '"', "”", ")", "渡")) else 0
        (OUT["dir"] / f"J-6561_{cid}_out.txt").write_text(text, encoding="utf-8")
        put_row(row)
        print(f"  {cid}: {row['user_chars']} chars, tok {tok}, pe {row['pe']}, ec {row['ec']}, "
              f"{row['wall_s']} s, ok {row['ok']}, out {row['out_words']} words"
              + (f", ERROR {row['error']}" if row.get("error") else ""), flush=True)


async def one_persona(p: str, force_parts: bool = False) -> dict:
    nm = peers.PERSONAS[p]["name"]
    ctx.update(persona=p, kind="notes", arm="forced_parts" if force_parts else "natural")
    rows = peers._read_thread(p)
    lr = rows[-1]
    summary = {"persona": p, "arm": ctx["arm"], "letters": len(rows), "last_from": lr.get("from"),
               "thread_text_chars": sum(len(str(r.get("text") or "")) for r in rows)}
    if lr.get("from") != p:
        summary["skipped"] = "the thread does not end on the friend's letter: no reply is owed"
        return summary
    system = letter_voice.say("reply_system", name=nm)
    head = ""                                     # no thought of mine is made up for the lab; the node adds one
    block = lc.attempt_letter_context("peer", nm, {"peer_key": p, "omit_last": True})
    block = (block.rstrip("\n") + "\n\n") if isinstance(block, str) and block.strip() else ""
    tail = peers.letter_heading(p, lr) + str(lr["text"]) + letter_voice.say("write_reply")
    whole = head + block + tail
    summary.update(system_chars=len(system), whole_chars=len(whole), whole_tok=tokens(system, whole),
                   room_chars=m._room(URL, REPLY_MAX_TOKENS, system),
                   notes_room_chars=m._room(URL, m._NOTES_TOKENS, m._notes_system(nm, True)))
    real_fits = m._fits
    if force_parts:
        state = {"first": True}

        async def not_the_first(url, sysm, user, reply_tokens):
            if state["first"]:
                state["first"] = False
                return False
            return await real_fits(url, sysm, user, reply_tokens)
        m._fits = not_the_first
    t = time.monotonic()
    try:
        user = await m.attempt_letter_in_parts(URLS, nm, system, head, block, tail, max_tokens=REPLY_MAX_TOKENS,
                                               omit_last=True, route="reply")
    finally:
        m._fits = real_fits
    summary["prompt_build_s"] = round(time.monotonic() - t, 1)
    summary["held"] = user is None
    summary["went_whole"] = user == whole
    if user is None:
        return summary
    summary["letter_prompt_chars"] = len(user)
    try:
        saved = json.loads((peers._CORR_DIR.parent / "my_letter_notes" / f"{p}.json").read_text(encoding="utf-8"))
        summary["notes_sections"] = len(saved["sections"])
        summary["notes_covered"] = saved["covered"]
        summary["section_starts"] = [s["start"] for s in saved["sections"]]
        summary["section_chars"] = [len(s["notes"]) for s in saved["sections"]]
    except Exception:
        summary["notes_sections"] = 0
    ctx["kind"] = "reply"
    try:
        data = await model_client.call_node_json(URLS, system, user, max_tokens=REPLY_MAX_TOKENS, temperature=0.7)
        letter = str((data or {}).get("letter", "") or "")
        summary["reply_chars"] = len(letter)
    except Exception as exc:
        summary["reply_error"] = f"{type(exc).__name__}: {exc}"
    return summary


async def main() -> list:
    out = []
    todo = [p.strip() for p in args.personas.split(",") if p.strip()]
    for p in todo:
        left = args.budget_s - model_s
        if left < 420:
            out.append({"persona": p, "skipped": f"time limit: {round(model_s)} s of model time used"})
            continue
        print(f"--- {p} (model time so far {round(model_s)} s)", flush=True)
        try:
            s = await asyncio.wait_for(one_persona(p), timeout=left)
        except asyncio.TimeoutError:
            s = {"persona": p, "stopped": "time limit reached inside this thread; rows so far are kept"}
        out.append(s)
        with open(OUT["summary"], "a", encoding="utf-8") as f:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")
        print("  " + json.dumps(s, ensure_ascii=False), flush=True)
        if s.get("went_whole") and args.budget_s - model_s > 600:
            print(f"--- {p}, forced through the parts path (the whole prompt fits; this arm is not what Du would do)")
            try:
                s2 = await asyncio.wait_for(one_persona(p, force_parts=True), timeout=args.budget_s - model_s)
            except asyncio.TimeoutError:
                s2 = {"persona": p, "arm": "forced_parts", "stopped": "time limit"}
            out.append(s2)
            with open(OUT["summary"], "a", encoding="utf-8") as f:
                f.write(json.dumps(s2, ensure_ascii=False) + "\n")
            print("  " + json.dumps(s2, ensure_ascii=False), flush=True)
    return out


with lab_env.isolate(also=[(peers, ["_CORR_DIR"]), (flow_switch, ["_SWITCH_F"])], db="empty", telemetry=True,
                     needs=("cpu", "gpu")) as lab_dir:
    lab_dir = Path(lab_dir)
    assert lab_dir in Path(peers._CORR_DIR).resolve().parents, peers._CORR_DIR
    assert Path(flow_switch._SWITCH_F).resolve().parent == lab_dir.resolve(), flow_switch._SWITCH_F
    assert m._data_dir().resolve() == lab_dir.resolve(), m._data_dir()
    OUT.update(dir=lab_dir, rows=lab_dir / "J-6561_rows.jsonl", lat=lab_dir / "J-6561_llm_latency.jsonl",
               summary=lab_dir / "J-6561_summary.jsonl")
    for p in [x.strip() for x in args.personas.split(",") if x.strip()]:
        (peers._CORR_DIR / p).mkdir(parents=True, exist_ok=True)
        shutil.copyfile(LIVE_CORR / p / "thread.jsonl", peers._CORR_DIR / p / "thread.jsonl")
    shutil.copyfile(LIVE_SWITCHES, flow_switch._SWITCH_F)
    flow_switch._reset_cache()
    assert flow_switch.on("letter_context") and not flow_switch.on(m.SWITCH_OFF)
    h = logging.FileHandler(lab_dir / "J-6561_run.log", encoding="utf-8")
    h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    logging.getLogger().addHandler(h)
    logging.getLogger().setLevel(logging.INFO)
    telemetry.log_llm_latency = catch_latency
    model_client.call_node_json = recorded_call
    print(f"lab dir {lab_dir}; lane {URL}; window {WINDOW}; budget {args.budget_s} s", flush=True)
    try:
        res = asyncio.run(main())
    finally:
        telemetry.log_llm_latency = _real_latency
        model_client.call_node_json = _real_call
        held = lab_dir / "letter_held.jsonl"
        n_held = len(held.read_text(encoding="utf-8").splitlines()) if held.exists() else 0
        print(f"hold rows in the copy's letter_held.jsonl: {n_held}")
        print(f"model time {round(model_s)} s; wall {round(time.monotonic() - T0)} s; rows in {OUT['rows']}")
