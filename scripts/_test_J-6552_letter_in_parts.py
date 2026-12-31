"""J-6552 (D-1639): nodes/idle_thought/attempt_letter_in_parts.py on the Darwin thread as it stood on 2026-12-25
(50 letters, 108k characters; read once, read-only, from data/Correspondence, else a made thread of the same shape).

Stub model, temp correspondence dir, temp switches, no lane asked for a token count. Checked: no call over the
hot-lane window, every letter read by exactly one part, the notes kept between letters, and a hold (no prompt, one
logged row) whenever the prompt cannot go whole."""
import asyncio, json, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert ROOT in Path(core.__file__).resolve().parents, core.__file__
from core import flow_switch, model_client, peers, peer_letter_notes as pln
from nodes.idle_thought import attempt_letter_context as lc, attempt_letter_in_parts as m
assert ROOT in Path(m.__file__).resolve().parents, m.__file__

F = []
def check(label, cond):
    print(("  ok   " if cond else "  FAIL ") + label)
    if not cond: F.append(label)

WINDOW = 24576                                   # the hot lane's window (core/model_client.py _NUM_CTX_BY_BASE)
URLS = ["http://127.0.0.1:11433"]
LIVE = Path("C:/Nascence/data/Correspondence/darwin/thread.jsonl")


def _thread():
    try:
        rows = [json.loads(l) for l in LIVE.read_text(encoding="utf-8").splitlines() if l.strip()]
        rows = [{"from": r["from"], "text": r["text"], "ts": r.get("ts", 0)} for r in rows]
        if len(rows) >= 52 and rows[49]["from"] == "darwin":
            return rows[:52], "the real thread"
    except Exception:
        pass
    rows = []
    for i in range(52):
        who = "du" if i % 2 else "darwin"
        rows.append({"from": who, "ts": 1000.0 + i,
                     "text": f"Letter number {i:03d} from {who}. " + (f"The barnacles of week {i:03d} were counted. " * 52)})
    return rows, "a made thread"


ROWS, SOURCE = _thread()
calls = []
reply = {"mode": "ok"}


async def fake_call_node_json(urls, system, user, **kw):
    calls.append({"system": system, "user": user, "max_tokens": kw.get("max_tokens")})
    if reply["mode"] == "empty":
        return {}
    if reply["mode"] == "fail_second" and len(calls) >= 2:
        raise RuntimeError("lane down")
    if reply["mode"] == "cut":
        model_client.LAST_JSON_SALVAGED.set(True)      # what extract_json does for a reply cut at the cap
    return {"notes": f"NOTES-{len(calls)}: " + ("Darwin told me of his barnacles and I told him of the shore. " * 3).strip()}


async def no_count(*a, **k):
    return None


model_client.call_node_json = fake_call_node_json
model_client._num_ctx_for = lambda url: WINDOW
pln._real_tokens = no_count


def write_thread(rows):
    p = peers._thread_path("darwin")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")


def switches(**names):
    flow_switch._SWITCH_F.write_text(json.dumps(names), encoding="utf-8")
    flow_switch._reset_cache()


def held_rows():
    p = peers._CORR_DIR.parent / "letter_held.jsonl"
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


NAME = peers.PERSONAS["darwin"]["name"]
SYSTEM = "I am 渡, writing a letter back to my friend. " * 8          # about the size of the real reply system (399)
HEAD = "What was on my mind just now: \"the tide\"\n\n"


def ask(rows, omit_last=True, max_tokens=700, fallback=""):
    """What the node's _flow_letter_user does: the whole-thread block, then the helper."""
    block = lc.attempt_letter_context("peer", NAME, {"omit_last": True} if omit_last else None)
    block = (block.rstrip("\n") + "\n\n") if block.strip() else ""
    tail = f"{NAME} wrote to me:\n\"{rows[-1]['text']}\"\n\nI write my reply now."
    out = asyncio.run(m.attempt_letter_in_parts(URLS, NAME, SYSTEM, HEAD, block, tail, max_tokens=max_tokens,
                                                omit_last=omit_last, fallback_front=fallback, route="reply"))
    return out, HEAD + (block or fallback) + tail, tail


def times_read(row):
    """How many times this letter was put in front of the notes step, as a letter under its own heading. (In the real
    thread letter 41 is also the closing part of an earlier letter of Darwin's, so the bare text is not counted.)"""
    text = row["text"].strip()
    item = f"I wrote to {NAME}:\n\"{text}\"" if row["from"] == "du" else f"{NAME} wrote to me:\n\"{text}\""
    return sum(c["user"].count(item) for c in calls)


with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    peers._CORR_DIR = d / "Correspondence"
    flow_switch._SWITCH_F = d / "flow_switches.json"
    notes_room = (WINDOW - m._NOTES_TOKENS - m._MARGIN_TOKENS) * 3
    letter_room = (WINDOW - 700 - m._MARGIN_TOKENS) * 3

    print(f"--- the 50-letter thread ({SOURCE}), reply to the newest")
    first50 = ROWS[:50]
    write_thread(first50)
    switches(letter_context=True, whole_text=True)
    check("in-parts is on with no switch set", not flow_switch.on(m.SWITCH_OFF))
    calls.clear()
    out, whole, tail = ask(first50)
    print(f"       whole prompt {len(whole)} chars, room {letter_room - len(SYSTEM)}; {len(calls)} notes calls of "
          f"{[len(c['user']) for c in calls]} chars; letter prompt from notes {len(out or '')} chars")
    check("the whole prompt is over the window (the 12-25 case)", len(whole) + len(SYSTEM) > letter_room)
    check("a prompt came back, not a hold", isinstance(out, str) and bool(out))
    check("one notes call a letter", len(calls) == len(first50) - 1)
    check("no notes call is over the window", all(len(c["system"]) + len(c["user"]) <= notes_room for c in calls))
    check("the letter prompt is within the window", len(SYSTEM) + len(out) <= letter_room)
    check("every earlier letter was read by exactly one call", all(times_read(r) == 1 for r in first50[:-1]))
    check("the newest letter is not read into notes (it is quoted whole in the letter prompt)",
          times_read(first50[-1]) == 0 and out.count(first50[-1]["text"]) == 1)
    check("every note is in the letter prompt", all(f"NOTES-{i + 1}: " in out for i in range(len(calls))))
    check("my own newest letter is in the letter prompt whole", out.count(first50[-2]["text"]) == 1)
    check("head and tail are unchanged", out.startswith(HEAD) and out.endswith(tail))
    check("no call is shown earlier notes", not any("NOTES-" in c["user"] for c in calls))
    check("code heads each note with who wrote the letter",
          all((("I wrote: " if r["from"] == "du" else f"{NAME} wrote: ") + f"NOTES-{i + 1}: ") in out
              for i, r in enumerate(first50[:-1])))
    check("the first word of the note is named, by whose letter it is",
          all(('begins with the word "I"' if r["from"] == "du" else f'begins with the word "{NAME}"') in c["system"]
              and ('never "you".' in c["system"].split("begins with")[1]) == (r["from"] == "du")
              for r, c in zip(first50, calls)))
    check("the notes prompt is in the first person", calls[0]["system"].startswith("I am 渡") and "You " not in calls[0]["system"])
    check("nothing was held", held_rows() == [])
    saved = json.loads((d / "my_letter_notes" / "darwin.json").read_text(encoding="utf-8"))
    check("my notes are kept, covering all 49 letters", saved["covered"] == 49 and len(saved["sections"]) == len(calls))
    n_first = len(calls)

    print("--- the same letter again: the notes are kept")
    calls.clear()
    out2, _, _ = ask(first50)
    check("no new notes call, the same prompt", calls == [] and out2 == out)

    print("--- two letters later (52 letters): only what is new is read")
    write_thread(ROWS)
    calls.clear()
    out3, whole3, tail3 = ask(ROWS)
    check("a prompt came back within the window", bool(out3) and len(SYSTEM) + len(out3) <= letter_room)
    check("one notes call for each new letter", len(calls) == 2)
    check("the two new letters were each read once", times_read(ROWS[49]) == 1 and times_read(ROWS[50]) == 1)
    check("no letter already noted was read again", all(times_read(r) == 0 for r in ROWS[:49]))
    saved3 = json.loads((d / "my_letter_notes" / "darwin.json").read_text(encoding="utf-8"))
    check("the notes now cover 51 letters", saved3["covered"] == 51)
    check("no call over the window", all(len(c["system"]) + len(c["user"]) <= notes_room for c in calls))

    print("--- a letter gives nothing: the letter is held, not sent")
    (d / "my_letter_notes" / "darwin.json").unlink()
    reply["mode"] = "empty"; calls.clear()
    out4, _, _ = ask(ROWS)
    h = held_rows()
    check("no prompt", out4 is None)
    check("one hold row, with the reason and the sizes", len(h) == 1 and h[0]["persona"] == "darwin"
          and "no note" in h[0]["reason"] and h[0]["whole_chars"] == len(whole3) and h[0]["window_tokens"] == WINDOW)

    print("--- the lane fails on the second letter: held, and the first note is kept")
    reply["mode"] = "fail_second"; calls.clear()
    out5, _, _ = ask(ROWS)
    kept = json.loads((d / "my_letter_notes" / "darwin.json").read_text(encoding="utf-8"))
    check("no prompt, a second hold row", out5 is None and len(held_rows()) == 2)
    check("the first note is kept for the next try", len(kept["sections"]) == 1 and 0 < kept["covered"] < 51)
    reply["mode"] = "ok"; calls.clear()
    out6, _, _ = ask(ROWS)
    check("the next try reads only the rest and writes", bool(out6) and all(times_read(r) == 0 for r in ROWS[:kept["covered"]])
          and all(times_read(r) == 1 for r in ROWS[kept["covered"]:51]))

    print("--- the off switch: held and logged, never sent cut")
    switches(letter_context=True, whole_text=True, letter_parts_off=True)
    calls.clear()
    out7, _, _ = ask(ROWS)
    check("no prompt, no model call, a hold row naming the switch", out7 is None and calls == []
          and "letter_parts_off" in held_rows()[-1]["reason"])

    print("--- a thread that fits: exactly as before, one call")
    switches(letter_context=True, whole_text=True)
    write_thread(ROWS[:9])
    calls.clear(); n_held = len(held_rows())
    out8, whole8, _ = ask(ROWS[:9])
    check("the whole prompt is returned unchanged, no notes call, no hold", out8 == whole8 and calls == []
          and len(held_rows()) == n_held and ROWS[0]["text"] in out8)

    print("--- letter_context off: the caller's own front, unchanged")
    switches(whole_text=True)
    out9, whole9, _ = ask(ROWS[:9], fallback="My correspondence lately:\n(two rows)\n\n")
    check("the fallback front stands in place of the thread", out9 == whole9 and "My correspondence lately:" in out9
          and "Every letter between" not in out9)

    print("--- over the window with no thread to read: held")
    switches(whole_text=True)
    n_held = len(held_rows())
    out10 = asyncio.run(m.attempt_letter_in_parts(URLS, NAME, SYSTEM, HEAD, "", "x" * (letter_room + 10), max_tokens=700))
    check("no prompt and a hold row", out10 is None and len(held_rows()) == n_held + 1)

    print("--- J-6590: a notes reply cut at the cap is held, nothing saved")
    switches(letter_context=True, whole_text=True)
    peers._CORR_DIR = d / "cut" / "Correspondence"
    write_thread(first50)
    reply["mode"] = "cut"; calls.clear()
    out11, _, _ = ask(first50)
    check("cut notes: held, one row with the reason", out11 is None and len(calls) == 1
          and "cut or broken" in held_rows()[-1]["reason"])
    check("cut notes: no section saved", not (d / "cut" / "my_letter_notes" / "darwin.json").exists())
    reply["mode"] = "ok"; calls.clear()
    out12, _, _ = ask(first50)                     # the cut flag from before must not carry over
    check("an uncut reply is kept as before", bool(out12) and (d / "cut" / "my_letter_notes" / "darwin.json").exists())

src = (ROOT / "nodes" / "inner_monologue_node.py").read_text(encoding="utf-8")
check("the reply call is skipped when the prompt is held", "_rsys, _ru, max_tokens=_REPLY_MAX_TOKENS, temperature=0.7) if _ru else None" in src)
check("the write-first call is skipped when the prompt is held", "temperature=0.7) if _iu else None" in src)

print("\nFAILED: " + "; ".join(F) if F else "\nALL OK")
sys.exit(1 if F else 0)
