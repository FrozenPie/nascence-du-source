"""J-5631: read, note, write. No model, no live store (temp dirs, call_node stubbed). Run from the repo root."""
import asyncio, json, os, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import peers, flow_switch, model_client, peer_letter_notes as N

tmp = Path(tempfile.mkdtemp())
peers._CORR_DIR = tmp / "Correspondence"
peers._PEER_LETTER_QUALITY_LOG = tmp / "q.jsonl"
flow_switch._SWITCH_F = tmp / "switches.json"
rows = [{"from": "darwin" if i % 2 == 0 else "du", "text": f"letter-{i:02d} " + "word " * 600 + "end.", "ts": i}
        for i in range(30)]
calls, mode, fails = [], {"v": "ok"}, []
seen_kw = {}

async def fake(url, system, user, **kw):
    calls.append(user)
    seen_kw.update(kw)
    if mode["v"] == "boom" and len(calls) == 3:
        raise RuntimeError("500")
    if mode["v"] == "cut":                                    # as long as a reply that used the whole token cap
        return "word " * kw["max_tokens"] + "cut off in the"
    if mode["v"] == "bare":                                   # J-5913: finished, short, no closing punctuation
        return "- Asked about the clematis\n- He never answered"
    return f"Notes after call {len(calls)}."
model_client.call_node = fake
real_count = N._real_tokens                                   # D-1539: the lane's tokenizer, stubbed (no server)
counted = {"v": None, "asked": []}

async def fake_count(url, system, user, timeout):
    counted["asked"].append((system, user))
    return counted["v"]
N._real_tokens = fake_count

def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)

def run(rs, reply=""):
    return asyncio.run(N.thread_for_letter("darwin", rs, "ctx", reply, None, False))

b = run(rows[:2])
check("small thread is whole, no notes call", b.startswith(N.WHOLE_HEAD) and not calls and "letter-01" in b)
mode["v"] = "boom"
try:
    run(rows); check("failed part raises", False)
except N.NotesFailed:
    check("failed part raises", True)
mode["v"] = "ok"; calls.clear()
b = run(rows, reply=rows[-1]["text"])
seen = "".join(calls)
check("resumes after the good parts", "letter-00" not in seen and calls)
check("whole letters only", all(c.count("letter-") == c.count("end.") for c in calls))
check("latest letter of mine whole; reply not doubled", rows[28]["text"] in b and "letter-29" not in b and "letter-26" not in b)
user = peers._build_user(b, "ctx", rows[-1]["text"], None)
check("own heading kept, fits the window", N.NOTES_HEAD in user and len(user) < 8192 * 3)
calls.clear(); run(rows)
check("unchanged thread reuses notes", not calls)

# J-6097 (F-7052): every part's notes survive; the open section absorbs new letters; old rolling notes are read afresh
notes_f = tmp / "peer_notes" / "darwin.json"
secs = json.loads(notes_f.read_text(encoding="utf-8"))["sections"]
check("one section per part, all in the letter block", len(secs) > 2 and all(x["notes"] in b for x in secs))
more = rows + [{"from": "du", "text": "short new letter end.", "ts": 30}]
calls.clear(); b2 = run(more)
after = json.loads(notes_f.read_text(encoding="utf-8"))["sections"]
check("one call for a new letter", len(calls) == 1)
check("earlier sections untouched", after[:len(secs) - 1] == secs[:-1] and all(x["notes"] in b2 for x in secs[:-1]))
check("open section noted again from the originals, no new section",
      len(after) == len(secs) and "short new letter" in calls[0] and f"letter-{secs[-1]['start']:02d}" in calls[0])
held = notes_f.read_text(encoding="utf-8")
mode["v"] = "cut"
try:
    run(more + [{"from": "darwin", "text": "another end.", "ts": 31}]); check("failed re-note raises", False)
except N.NotesFailed:
    check("failed re-note keeps the saved sections", notes_f.read_text(encoding="utf-8") == held)
mode["v"] = "ok"
big = more + [{"from": "darwin", "text": "big " + "word " * 3000 + "end.", "ts": 32}]
calls.clear()
try:
    run(big)
except N.NotesFailed:
    pass
grown = json.loads(notes_f.read_text(encoding="utf-8"))["sections"]
check("a letter that does not fit the open section starts a new one",
      grown[:len(after)] == after and len(grown) == len(after) + 1)
notes_f.write_text(json.dumps({"covered": 30, "digest": N._digest(rows), "notes": "OLD ROLLING PAGE"}), encoding="utf-8")
calls.clear(); b3 = run(rows)
check("old-format notes are read afresh", calls and "letter-00" in calls[0] and "OLD ROLLING PAGE" not in b3 + "".join(calls))
(tmp / "peer_notes" / "darwin.json").unlink(); mode["v"] = "cut"
try:
    run(rows); check("cut-off notes raise", False)
except N.NotesFailed:
    check("cut-off notes raise", True)

# J-5913: a short reply that ends without punctuation finished on its own; it is kept
(tmp / "peer_notes" / "darwin.json").unlink(missing_ok=True); mode["v"] = "bare"
try:
    check("short unpunctuated notes are kept", "He never answered" in run(rows))
except N.NotesFailed as exc:
    check(f"short unpunctuated notes are kept ({exc})", False)
check("notes cap raised past 900", seen_kw["max_tokens"] >= 1800)
check("notes call gets twice the letter timeout", seen_kw["timeout"] == 2 * peers._compose_timeout_s("darwin"))
(tmp / "peer_notes" / "darwin.json").unlink(missing_ok=True); mode["v"] = "cut"

# D-1539 (J-6221): the lane's own count is asked before a size refusal, and only then
def forget():
    (tmp / "peer_notes" / "darwin.json").unlink(missing_ok=True)
    calls.clear(); counted["asked"].clear(); mode["v"] = "ok"

def refused(rs, ctx="ctx"):
    try:
        asyncio.run(N.thread_for_letter("darwin", rs, ctx, "", None, False))
        return False
    except N.NotesFailed:
        return True

window = model_client._num_ctx_for(peers.PERSONAS["darwin"]["url"])
limit = window - N._LETTER_TOKENS - N._MARGIN_TOKENS
huge_ctx = "world " * 5000                                    # over the estimate whatever the notes are
forget(); counted["v"] = None
check("no count from the lane: refused as before", refused(rows, huge_ctx) and len(counted["asked"]) == 1)
forget(); counted["v"] = limit
b4 = asyncio.run(N.thread_for_letter("darwin", rows, huge_ctx, "", None, False))
check("estimate over, lane count fits exactly: not refused", b4.startswith(N.NOTES_HEAD))
system, user = counted["asked"][-1]
check("the count is of the whole letter prompt as sent",
      system == peers.PERSONAS["darwin"]["system"] and user == peers._build_user(b4, huge_ctx, "", None, no_reply=False))
forget(); counted["v"] = limit + 1
check("lane count one over the window: refused", refused(rows, huge_ctx))
forget(); counted["v"] = None
run(rows[:2])
check("a thread that fits by estimate asks no tokenizer", not counted["asked"])
long_letter = [{"from": "darwin", "text": "big " + "word " * 4000 + "end.", "ts": 0}]
forget(); counted["v"] = None
check("one letter over the estimate, no count: refused, no notes call", refused(long_letter) and not calls)
forget(); counted["v"] = 4500
asyncio.run(N.thread_for_letter("darwin", long_letter, "ctx", "", None, False))
check("one letter the lane counts as fitting is noted whole", len(calls) == 1 and long_letter[0]["text"] in calls[0])
N._real_tokens = real_count
check("a lane that is not llama-server is not asked",
      asyncio.run(N._real_tokens("http://127.0.0.1:11440", "s", "u", 1)) is None)
N._real_tokens = fake_count
forget(); counted["v"] = None; mode["v"] = "cut"

# deliver_daily: a failed part sends nothing and sets the cooldown (switch on)
peers._thread_path("darwin").parent.mkdir(parents=True)
peers._thread_path("darwin").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
flow_switch._SWITCH_F.write_text('{"peer_notes": true, "peer_wall": true}', encoding="utf-8"); flow_switch._reset_cache()
from core import peer_metrics
peer_metrics.freeze_baseline_if_absent = lambda: None
peers._du_world_context = lambda: "ctx"
sent = []
from core import sensorium
sensorium.deliver_letter = lambda *a: sent.append(a)
calls.clear()
ok = asyncio.run(peers.deliver_daily("darwin", force=True))
check("no letter, nothing appended", ok is False and not sent and len(peers._read_thread("darwin")) == 30)
check("cooldown set", peers._on_degenerate_cooldown("darwin"))
# J-6437 (F-7639): with no fresh letter of his to answer, his last letter is marked as already answered, and kept whole
import time as _t
forget(); counted["v"] = None
def at(day):                                                  # a thread row time in local December 2026
    return _t.mktime((2026, 12, day, 12, 0, 0, 0, 0, -1))
nr_rows = [dict(r) for r in rows[:26]]                        # rows[25] is his, the last from him
for k, r in enumerate(nr_rows):
    r["ts"] = at(1) - (26 - k) * 86400
nr_rows += [{"from": "darwin", "text": f"later-{k} " + "word " * 600 + "end.", "ts": at(3 + k)} for k in range(3)]
def run_nr(rs, no_reply=True, reply=""):
    return asyncio.run(N.thread_for_letter("darwin", rs, "ctx", reply, None, no_reply))
b5 = run_nr(nr_rows)
his_day = N._day(nr_rows[25]["ts"])
check("no reply: his last letter is said to be already answered, with the count and the days",
      "You have ALREADY answered it: you have written to him 3 times since, first on 3 December and most recently on "
      "5 December, and he has not written back." in b5 and f"written on {his_day}" in b5 and his_day)
check("no reply: the plain latest-exchange heading is not used", N.LATEST_HEAD not in b5)
check("no reply: his letter and my newest letter are both whole, his first",
      nr_rows[25]["text"] in b5 and nr_rows[28]["text"] in b5 and b5.index("letter-25") < b5.index("later-2")
      and "later-1" not in b5 and b5.startswith(N.NOTES_HEAD))
check("no reply: the letter prompt keeps the block's own heading and the ask for something new",
      peers._NO_REPLY_LINE in peers._build_user(b5, "ctx", "", None, no_reply=True)
      and peers._NO_REPLY_THREAD_LABEL not in peers._build_user(b5, "ctx", "", None, no_reply=True))
one = nr_rows[:27]
b6 = run_nr(one)
check("one letter since: said as once, with its day", "you have written to him once since, on 3 December, and" in b6)
b7 = run_nr(nr_rows[:26], no_reply=False, reply=nr_rows[25]["text"])
check("he has just written: plain heading, nothing marked", "ALREADY" not in b7 and N.LATEST_HEAD in b7)
only_mine = [dict(r, **{"from": "darwin"}) for r in nr_rows]
forget(); b8 = run_nr(only_mine)
check("he has never written: plain heading, nothing marked", "ALREADY" not in b8 and N.LATEST_HEAD in b8)
undated = [dict(r, ts=None) for r in nr_rows]
forget(); b9 = run_nr(undated)
check("rows without times: still marked, no day invented",
      "You have ALREADY answered it: you have written to him 3 times since, and he has not" in b9 and " on " not in
      b9[b9.index("His last letter"):b9.index("letter-25")])
flow_switch._SWITCH_F.write_text(json.dumps({N.ANSWERED_OFF: True}), encoding="utf-8"); flow_switch._reset_cache()
forget(); b10 = run_nr(nr_rows)
check("switch peer_answered_mark_off: the plain block comes back, both letters whole",
      "ALREADY" not in b10 and N.LATEST_HEAD in b10 and nr_rows[25]["text"] in b10 and nr_rows[28]["text"] in b10)
flow_switch._SWITCH_F.unlink(); flow_switch._reset_cache()
check("the off switch is a known switch", N.ANSWERED_OFF in flow_switch.all_switches())
print("FAILED" if fails else "ALL PASS")
sys.exit(1 if fails else 0)
