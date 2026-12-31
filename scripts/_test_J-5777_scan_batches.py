"""J-5777 / D-1318: batched commitment scan helper. No model, no store."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core.model_client as mc                   # noqa: E402
import core.stand_scan_batches as ssb            # noqa: E402

stands = [{"id": f"s{i:03d}", "statement": f"I will keep promise number {i} " + "x" * 80} for i in range(60)]
seen: list = []


def run(ctx, fail=(), active=stands):
    seen.clear()
    mc._num_ctx_for = lambda url: ctx

    async def call(urls, system, user, **kw):
        n = len(seen)
        seen.append(user)
        if n in fail:
            return None
        shown = [c["id"] for c in active if f"[{c['id']}]" in user]
        return {"new_commitment": {"statement": f"from call {n}"},
                "dissolutions": [{"id": i} for i in shown[:1]] + [{"id": "not-shown"}]}

    return asyncio.run(ssb.ask(call, ["u"], "SYS", "a thought", active))


# fits one window: the same text as the single call with the switch off
data, unread, calls = run(100000)
old = "\n".join(f"  [{c['id']}] {c['statement']} (survived 0 scans)" for c in stands)
assert calls == 1 and not unread
assert seen[0] == f"CURRENT THOUGHT:\na thought\n\nRECENT ACTIVE COMMITMENTS:\n{old}"

# small window: every stand shown exactly once, whole
data, unread, calls = run(1600)
assert calls > 1 and not unread
assert "\n".join(u.split("RECENT ACTIVE COMMITMENTS:\n")[1] for u in seen) == old
assert data["new_commitment"]["statement"] == "from call 0"
assert len(data["dissolutions"]) == calls

# a later failure leaves that batch unread; a first failure fails the scan
data, unread, calls = run(1600, fail=(1,))
assert unread and len(data["dissolutions"]) == calls - 1
assert run(1600, fail=(0,))[0] is None

# a line too big for the window is not sent and not cut
data, unread, calls = run(1600, active=[{"id": "big", "statement": "y" * 20000}] + stands[:2])
assert unread == {"big"} and "yyyy" not in "".join(seen)

data, unread, calls = run(1600, active=[])
assert calls == 1 and "(none yet)" in seen[0]
print("J-5777 OK")
