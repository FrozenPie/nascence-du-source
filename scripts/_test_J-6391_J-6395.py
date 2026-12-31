"""J-6391 (would_verdict on a kind in the verdict field) and J-6395 (D-1599 about-this-thought step).
No model or network calls; every store is temp-pathed."""
import asyncio, json, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import judge_panel, model_client, unread_judges, coupling_rides  # noqa: E402
from core import commitment_ledger as cl, self_interrogation as si  # noqa: E402
sys.path.append("C:/Users/USER/.claude/skills/job-queue")
import lab_env  # noqa: E402  (after core, so its path entry cannot take over the import)

fails = []


def check(ok, name):
    print(("ok   " if ok else "FAIL ") + name)
    ok or fails.append(name)


with lab_env.isolate(db="empty", allow_contention=True):
    TMP = Path(tempfile.mkdtemp())
    cl._SECOND_LOOK_LOG = TMP / "second_look.jsonl"
    si._DATA, si._STATE, si._LOG = TMP, TMP / "si_state.json", TMP / "si_log.jsonl"
    unread_judges.off = lambda judge: False
    published = []
    coupling_rides.publish_si = lambda flag, *a, **k: published.append(flag)

    def look(reply):
        async def stub(*a, **k):
            return reply
        model_client.call_node_json = stub
        asyncio.run(cl._second_look({"id": "s1", "statement": "I will write to him.", "scope": "a promise"}, "c1"))
        return json.loads(cl._SECOND_LOOK_LOG.read_text(encoding="utf-8").splitlines()[-1])

    for word in ("deed", "practice", "value"):
        r = look({"verdict": word, "kind": word, "why": "w"})
        check((r.get("would_verdict"), r.get("would_kind")) == ("stand", word) and r["second_look"] is None
              and "kind" not in r and r["error"] == "unparsed" and r["why"] == "", "would_verdict logged: " + word)
    for reply in ({"verdict": "stand", "kind": "deed"}, {"verdict": "banana"}, {}):
        check("would_verdict" not in look(reply), "no would_verdict: %r" % reply)

    async def gen(*a, **k):
        return {"reflection": "The word window carries the claim and I cannot tell why it should."}
    model_client.call_node_json = gen

    for about, grade, want in ((True, True, True), (True, False, False), (False, True, False),
                               (None, True, None), (True, None, None), (None, False, False)):
        seen = []

        async def panel(system, user, key, **k):
            seen.append(key)
            return {"verdict": about if key == "about" else grade, "how": "agreed"}
        judge_panel.rule_detail = panel
        si._STATE.unlink(missing_ok=True)
        rec = asyncio.run(si.interrogate("I keep returning to the same window every evening, again.",
                                         cycle_id="cyc12345", _sample=lambda: 0.0))
        check(rec["genuine"] is want and rec["about"] is about and seen == ["about", "genuine"]
              and published[-1] is (want is True), "about=%s grade=%s -> genuine=%s" % (about, grade, want))

print("FAILED" if fails else "PASS")
sys.exit(1 if fails else 0)
