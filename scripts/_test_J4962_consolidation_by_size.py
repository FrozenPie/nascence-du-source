"""J-4962 (founder 2026-11-24): ConsolidationNode batches WHOLE cycles by total size, not count; the shadow judge no longer cuts.
No model, no Ollama, no live data/: call_node_json, log_failure, store_fragment, the dedup probe and judge_panel.rule_detail are stubbed,
the judge log is a temp file. Run: python scripts/_test_J4962_consolidation_by_size.py"""
from __future__ import annotations
import asyncio, json, logging, pathlib, sys, tempfile
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core                                    # noqa: E402  (BEFORE anything lab-ish)
assert str(pathlib.Path(core.__file__).resolve()).lower().startswith(str(ROOT).lower()), core.__file__
import core.node_base as NB                    # noqa: E402
from core import judge_panel                   # noqa: E402
from core.schema import CognitiveState         # noqa: E402
import nodes.consolidation_node as CN          # noqa: E402

ok_all = True
def check(n, c, extra=""):
    global ok_all; ok_all = ok_all and bool(c); print(("  ok   " if c else "  FAIL ") + n + ("" if c else f"   {extra}"))

# ---- stubs: nothing reaches a model or a live store
prompts: list[str] = []
fail_next = [False]
async def fake_call(base_urls, system, prompt, **kw):
    prompts.append(prompt)
    if fail_next[0]:
        raise RuntimeError("lane down")
    return {"wisdom_extracted": "quiet is loud"}
NB.call_node_json = fake_call
NB.log_failure = lambda *a, **k: None
minted: list[dict] = []
CN.store_fragment = lambda **kw: (minted.append(kw) or f"frag-{len(minted)}")
CN.wisdom_dup_rule = lambda w: None
judge_calls: list[tuple] = []
async def fake_judge(system, user, key, context="", **kw):
    judge_calls.append((system, user))
    return {"verdict": True, "how": "agreed", "v1": True, "v2": True, "why1": "", "why2": "", "why": "ok"}
judge_panel.rule_detail = fake_judge
CN._JUDGE_LOG = pathlib.Path(tempfile.mkdtemp()) / "shadow.jsonl"

class Cap(logging.Handler):
    def __init__(self): super().__init__(logging.DEBUG); self.rec = []
    def emit(self, r): self.rec.append((r.levelno, r.getMessage()))
cap = Cap()
logging.getLogger("nascence.node.consolidation").addHandler(cap)
logging.getLogger("nascence.node.consolidation").setLevel(logging.DEBUG)

state = CognitiveState(spirit_name="Du", axiom="A" * 2200)

def new_node():
    n = CN.ConsolidationNode()
    n._log_teacher_example = lambda *a, **k: None
    return n

def txt(tag, size):
    s = f"[{tag}] "
    return s + ("x" * (size - len(s) - 1)) + "."

async def fire(n):
    prompts.clear(); minted.clear(); judge_calls.clear(); cap.rec.clear()
    r = await n.run(state)
    if CN._judge_tasks:
        await asyncio.gather(*list(CN._judge_tasks))
    return r

def has_warn(sub): return any(l == logging.WARNING and sub in m for l, m in cap.rec)

async def main():
    n = new_node()
    B = n._size_budget(state)
    print(f"budget for this state: {B}")

    # 1. budget arithmetic
    print("1. budget arithmetic")
    check("first lane is :11441 with a 4096-token window", "11441" in n.base_urls[0] and CN._num_ctx_for(n.base_urls[0]) == 4096)
    expect = 12288 - len(n.system_prompt) - len(CN.ConsolidationNode._prompt_head(n, state, 99)) + len("Recent experience (99 cycle(s)):\n") \
        - CN._COUNT_LINE_CHARS - n.max_tokens * 3
    check("budget = 12,288 - system - header - count line - answer room", B == expect, f"{B} vs {expect}")
    check("pure helper with the measured constants gives 7,930",
          CN.batch_budget_chars(4096, 512, CN._MEASURED_SYSTEM_CHARS, CN._MEASURED_HEADER_CHARS) == 7930)
    check("plan_size_batch: empty/thin -> None", CN.plan_size_batch([], 100) is None and CN.plan_size_batch([10, 10], 100) is None)

    # 2. three small cycles behave as before
    print("2. three small cycles")
    small = [txt(f"s{i}", 800) for i in range(3)]
    for i, c in enumerate(small): n.add_cycle_summary(c, fragment_id=f"f{i}")
    r = await fire(n)
    expected_prompt = n._prompt_head(state, 3) + "\n---\n".join(small)
    check("fires on 3 small cycles", r is True and len(prompts) == 1)
    check("prompt is head + all three whole cycles", prompts[0] == expected_prompt)
    check("minted with all three lineage ids", len(minted) == 1 and minted[0]["derived_from"] == ["f0", "f1", "f2"])
    check("held list empty after", n._recent_cycles == [] and n._recent_fragment_ids == [] and n._cycle_meta == [])
    check("log line gives taken/chars/held_back",
          any("batch by size: taken=3" in m and "held_back=0" in m and "chars=" in m for _, m in cap.rec), cap.rec)
    old = new_node(); CN.CONSOLIDATE_BY_SIZE_ON = False
    for i, c in enumerate(small): old.add_cycle_summary(c, fragment_id=f"f{i}")
    await fire(old); CN.CONSOLIDATE_BY_SIZE_ON = True
    check("same prompt as the count trigger", prompts[0] == expected_prompt)

    # 3. two small cycles accumulate
    print("3. thin batch accumulates")
    n = new_node()
    for i in range(2): n.add_cycle_summary(txt(f"t{i}", 800), fragment_id=f"t{i}")
    r = await fire(n)
    check("no call for 2 small cycles", r is False and prompts == [] and len(n._recent_cycles) == 2)

    # 4. one big cycle plus small ones: big goes in a pair within budget, the rest stays held
    print("4. big cycle plus small ones")
    n = new_node()
    big = txt("BIG", B - 1000)
    s1, s2 = txt("a", 700), txt("b", 700)
    n.add_cycle_summary(big, fragment_id="fbig"); n.add_cycle_summary(s1, fragment_id="fa")
    n.add_cycle_summary(s2, fragment_id="fb", corrected=True)
    r = await fire(n)
    check("fires on size with the big cycle and one small, whole",
          r is True and prompts[0] == n._prompt_head(state, 2) + big + "\n---\n" + s1, f"{len(prompts[0])}")
    check("prompt within the first lane's window",
          len(prompts[0]) + len(n.system_prompt) + n.max_tokens * 3 <= 12288)
    check("the cycle that did not fit stays held, with its own lineage and correction flag",
          n._recent_cycles == [s2] and n._recent_fragment_ids == ["fb"] and n._batch_corrected is True)
    check("the corrected cycle did not quarantine this batch; derived_from is the batch's own",
          len(minted) == 1 and minted[0]["derived_from"] == ["fbig", "fa"])
    check("log: taken=2 held_back=1", any("taken=2" in m and "held_back=1" in m for _, m in cap.rec))
    check("size batch of 2 is not withheld as thin", len(minted) == 1)
    # a lone big cycle under budget waits
    n = new_node(); n.add_cycle_summary(big, fragment_id="fbig")
    r = await fire(n)
    check("a lone cycle under budget waits (accumulates)", r is False and len(n._recent_cycles) == 1)
    # small, small, big: the smalls go first, big stays
    n = new_node()
    for t, f in ((s1, "fa"), (s2, "fb"), (big, "fbig")): n.add_cycle_summary(t, fragment_id=f)
    r = await fire(n)
    check("oldest-first prefix: the two small go, big stays held whole",
          r is True and prompts[0] == n._prompt_head(state, 2) + s1 + "\n---\n" + s2 and n._recent_cycles == [big])

    # 5. a single over-budget cycle goes alone and whole
    print("5. single over-budget cycle")
    n = new_node()
    huge = txt("HUGE", B + 3000)
    tail = txt("tail", 500)
    n.add_cycle_summary(huge, fragment_id="fh"); n.add_cycle_summary(tail, fragment_id="ft")
    r = await fire(n)
    check("oversize cycle sent alone, whole", r is True and prompts[0] == n._prompt_head(state, 1) + huge)
    check("warning logged", has_warn("exceeds the batch budget"))
    check("wisdom minted (thin-batch gate does not apply to a size batch)", len(minted) == 1 and minted[0]["derived_from"] == ["fh"])
    check("the later cycle remains held", n._recent_cycles == [tail] and n._recent_fragment_ids == ["ft"])
    check("judge saw the oversize cycle whole", len(judge_calls) == 1 and huge in judge_calls[0][1])

    # 6. failure keeps everything held, nothing cut
    print("6. failure path")
    n = new_node()
    for i, c in enumerate((s1, s2, big)): n.add_cycle_summary(c, fragment_id=f"x{i}")
    fail_next[0] = True
    r = await fire(n)
    fail_next[0] = False
    check("failed call returns False, all three still held, in-flight state reset",
          r is False and n._recent_cycles == [s1, s2, big] and n._batch_n is None and n._batch_by_size is False)

    # 7. flag False restores the count trigger exactly
    print("7. flag off = old count trigger")
    CN.CONSOLIDATE_BY_SIZE_ON = False
    try:
        n = new_node()
        h1, h2 = txt("h1", 10000), txt("h2", 10000)
        n.add_cycle_summary(h1); n.add_cycle_summary(h2)
        r = await fire(n)
        check("two huge cycles: no call (count < 3)", r is False and prompts == [])
        n.add_cycle_summary(txt("h3", 6500))
        r = await fire(n)
        check("three cycles: fires with all of them, even over the window (old behaviour)", r is True and len(prompts[0]) > 12288)
        check("old thin gate and full clear apply", n._recent_cycles == [])
        n = new_node()
        many = [txt(f"m{i}", 100) for i in range(25)]
        for c in many: n.add_cycle_summary(c)
        await fire(n)
        check("old prompt shows the last 20 and counts 25",
              prompts[0] == n._prompt_head(state, 25) + "\n---\n".join(many[-20:]))
    finally:
        CN.CONSOLIDATE_BY_SIZE_ON = True

    # 8. judge sources whole
    print("8. judge sources whole")
    cyc = [txt(f"j{i}", 2000) for i in range(25)]
    blk = CN._judge_source_block(cyc)
    check("all 25 cycles present, each whole and uncut", all(c in blk for c in cyc) and "[25] " in blk)
    check("no 600-char or 7,000-char cut", len(blk) > CN.JUDGE_TOTAL_CHARS)
    cap.rec.clear()
    await judge_calls_probe(cyc)
    check("over the judge window: warning logged and still sent whole",
          has_warn("exceeds the judge window") and all(c in judge_calls[-1][1] for c in cyc))
    CN.JUDGE_SOURCES_WHOLE = False
    blk2 = CN._judge_source_block(cyc)
    CN.JUDGE_SOURCES_WHOLE = True
    check("JUDGE_SOURCES_WHOLE False restores the old caps", len(blk2) <= CN.JUDGE_TOTAL_CHARS and "[25]" not in blk2 and "[1] " in blk2)
    row = json.loads(CN._JUDGE_LOG.read_text(encoding="utf-8").splitlines()[-1])
    check("judge row records whole sources", row["caps"] == {"whole": True} and row["source_chars"] == len(blk))

async def judge_calls_probe(cyc):
    judge_calls.clear()
    row = await CN.judge_minted_wisdom("w", cyc, "id", [])
    return row

asyncio.run(main())
print("ALL OK" if ok_all else "FAILED"); sys.exit(0 if ok_all else 1)
