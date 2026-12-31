"""J-5567 (D-1281): with MEMO_ONLY and FIRST_ASK on, a never-answered monologue question is generated once, stored, then
served from store; a failed attempt restarts the idle cooldown; FIRST_ASK off (default) is unchanged. Temp log path;
urlopen is replaced by a fake."""
import io, json, os, sys, tempfile, types
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core
assert Path(__file__).resolve().parent.parent in Path(core.__file__).resolve().parents
from core import scholar as sc
os.environ["NASCENCE_HOT_LLAMA"] = "0"   # J-5914: this test fakes the ollama shape; do not follow the live engine file
from core import model_client as mc
mc._HOT_SELF_CHECKED = True          # J-5914: no lane self-check (it calls the faked urlopen)
import urllib.request
F = []
def check(l, c):
    print(("  ok   " if c else "  FAIL ") + l)
    if not c: F.append(l)
ANS = "Cats purr by rapid twitching of laryngeal muscles, at about 25 to 150 hertz, which opens and closes the glottis."
calls, mode = [], ["ok"]
def fake(*a, **k):
    calls.append(1)
    if mode[0] == "error":
        raise OSError("no model in test")
    text = ANS if mode[0] == "ok" else "No."
    return io.BytesIO(json.dumps({"message": {"content": text}}).encode("utf-8"))
urllib.request.urlopen = fake
with tempfile.TemporaryDirectory() as d:
    sc._DEEPMEM_LOG = Path(d) / "dm.jsonl"
    sc.DEEPMEM_LOG_ON = True
    import core.profile as pr
    pr.guard_path = lambda p: p
    for k in ("NASCENCE_DEEPMEM_FIRST_ASK", "NASCENCE_DEEPMEM_BACKOFF", "NASCENCE_DEEPMEM_FEED_CAP"):
        os.environ.pop(k, None)
    os.environ["NASCENCE_DEEPMEM_MEMO_ONLY"] = "1"
    node = types.SimpleNamespace(_last_deepmem_ts=0.0)
    check("switch off: new question is a miss, no model call", sc.consult_sync("What is a quasar?") is None and not calls)

    os.environ["NASCENCE_DEEPMEM_FIRST_ASK"] = "1"
    r = sc.consult_sync("How do cats purr?")
    check("on: new question generated once", r is not None and r[1] == ANS and len(calls) == 1)
    sc.restart_cooldown_if_failed(node)
    check("on: success leaves the cooldown helper idle", node._last_deepmem_ts == 0.0)
    sc._memo.clear()      # as after a restart: only the log remains
    r = sc.consult_sync("how do cats purr")
    check("on: second ask served from the log, no model call", r is not None and r[1] == ANS and len(calls) == 1)

    os.environ["NASCENCE_DEEPMEM_BACKOFF"] = "1"
    mode[0] = "error"; calls.clear()
    check("on: failed first ask returns None", sc.consult_sync("What is a quasar?") is None and len(calls) == 1)
    sc.restart_cooldown_if_failed(node)
    first = node._last_deepmem_ts
    check("on: failed attempt restarts the cooldown", first > 0.0)
    node._last_deepmem_ts = 0.0; sc._failed_attempt_ts = 0.0
    check("on: back-off still holds the next ask", sc.consult_sync("What is a quasar?") is None and len(calls) == 1)
    sc.restart_cooldown_if_failed(node)
    check("on: a back-off skip does not restart the cooldown", node._last_deepmem_ts == 0.0)
    mode[0] = "short"
    sc.consult_sync("What is a pulsar?")
    sc.restart_cooldown_if_failed(node)
    check("on: a short answer counts as failed", node._last_deepmem_ts > 0.0)

    os.environ["NASCENCE_DEEPMEM_FEED_CAP"] = "1"
    calls.clear(); sc._feeds.clear()
    served = [sc.consult_sync("how do cats purr") for _ in range(sc.DEEPMEM_FEED_CAP_PER_HOUR + 2)]
    check("on: hourly feed cap still applies, no model call",
          sum(x is not None for x in served) == sc.DEEPMEM_FEED_CAP_PER_HOUR and not calls)

    os.environ.pop("NASCENCE_DEEPMEM_FIRST_ASK")
    node._last_deepmem_ts = 0.0
    sc.restart_cooldown_if_failed(node)
    check("switch off: cooldown helper is a no-op", node._last_deepmem_ts == 0.0)
    for k in ("NASCENCE_DEEPMEM_MEMO_ONLY", "NASCENCE_DEEPMEM_BACKOFF", "NASCENCE_DEEPMEM_FEED_CAP"):
        os.environ.pop(k, None)
print("FAILS:", F); sys.exit(1 if F else 0)
