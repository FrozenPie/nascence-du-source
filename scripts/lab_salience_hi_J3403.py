"""
J-3403 / D-0682 -- Salience ablation FOLLOW-UP: the high-urgency stratum only, once there are enough cycles.

Thin wrapper over scripts/lab_salience_ablation_J3164.py (that file is not edited).  It re-points the J-3164 harness at
docs/lab/J-3787_data/, restricts the arms to A1 (as logged), A2 (as logged, 2nd draw = noise-floor CONTROL) and U (urgency
word replaced by the deterministic one), and samples ONLY word-format Executive cycles whose logged urgency word is
"high" or "pressing".  It REFUSES to sample until at least MIN_CYCLES (60) distinct such cycles exist in the (copied) log.

    python scripts/lab_salience_hi_J3403.py count            # how many qualifying cycles exist right now (read-only)
    python scripts/lab_salience_hi_J3403.py sample           # gate: >= 60 distinct cycles, else exit 3 and write nothing
    python scripts/lab_salience_hi_J3403.py gen              # hot lane qwen3.5:9b (:11433), 3 arms per cycle
    python scripts/lab_salience_hi_J3403.py judge falcon     # falcon3:7b on :11440 (different family from the author arm)
    python scripts/lab_salience_hi_J3403.py report           # -> docs/lab/J-3787_data/report.json

Mixtral (Ramses) is deliberately NOT a judge arm here: Ramses is the founder's gaming machine.  A second local judge of a
different family (gemma4:12b on :11439) can be added to JUDGES below.

J-3787 fixes, all made here so the J-3164 file stays as it was:
  * the Salience line may now carry a provenance label in front of it (since 2026-12-03, core/conversation_records.py
    "first_reading"); the anchored J-3164 regex silently skipped every such cycle (counted 43 of 70);
  * the hot lane is llama-server (no /api/chat), so hot calls go to /v1/chat/completions, shaped as
    core.model_client._hot_llama_payload shapes them;
  * prompts are sent WHOLE (the J-3164 _cap_prompt cut anything over 24576 chars).

Live data is only ever COPIED (by the J-3164 helper) into a scratch dir and read from the copy.  Du must be down.
Nothing here writes to C:\\Nascence or calls Ramses.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
import tempfile
import urllib.request
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
MIN_CYCLES = 60
HI_WORDS = ("high", "pressing")

_spec = importlib.util.spec_from_file_location("lab_sal_3164", ROOT / "scripts" / "lab_salience_ablation_J3164.py")
lab = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lab)

# re-point the harness (all phase functions read these module globals at call time)
lab.DATA = ROOT / "docs" / "lab" / "J-3787_data"
lab.SCRATCH = Path(tempfile.gettempdir()) / "J-3787"
lab.ARMS = ("A1", "A2", "U")
lab.PAIRS = (("A1", "A2"), ("A1", "U"))                 # A1-A2 is the control
lab.JUDGES = {"falcon": lab.JUDGES["falcon"]}            # local only, no Ramses
# The line start, or right after a "(...) " provenance label; group numbers stay (1 = word, 2 = focus), and arm U's
# substitution leaves the label in place.
lab._SAL_RE = re.compile(r"(?:^|(?<=fact\) ))Salience: urgency is (\w+), focus=\[(.*)\]$", re.M)
lab._cap_prompt = lambda prompt, num_ctx=0: prompt        # never cut
_ollama_chat = lab._chat


def _chat(url: str, model: str, system: str, user: str, *, opts: dict, fmt: bool = True, timeout: int = 600) -> str:
    if url != lab.HOT:
        return _ollama_chat(url, model, system, user, opts=opts, fmt=fmt, timeout=timeout)
    payload = {"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
               "max_tokens": opts["num_predict"], "temperature": opts["temperature"], "seed": opts["seed"],
               "stream": False, "chat_template_kwargs": {"enable_thinking": False}}
    if fmt:
        payload["response_format"] = {"type": "json_object"}
    req = urllib.request.Request(url + "/v1/chat/completions", json.dumps(payload).encode(),
                                 {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))["choices"][0]["message"].get("content") or ""


lab._chat = _chat


def _isolate_store() -> None:
    """Backstop: nothing here calls a store, but point the one shared choke point away from the live DB anyway.
    (lab_env.isolate() is not used: it takes its own lease when the window's lease record is not on file.)"""
    sys.path.insert(0, str(ROOT))
    import core
    assert Path(core.__file__).resolve().parent == ROOT / "core", core.__file__
    from core.memory import store
    store.DB_PATH = lab.SCRATCH / "never_live.db"


def qualifying(ex: list[dict], sal_by: dict) -> list[dict]:
    """Distinct (first-seen cycle_id) word-format Executive rows whose logged urgency word is high or pressing."""
    seen, out = set(), []
    for r in ex:
        m = lab._SAL_RE.search(r.get("user_prompt", ""))
        if not m or m.group(1) not in HI_WORDS or r["cycle_id"] in seen:
            continue
        seen.add(r["cycle_id"])
        s = sal_by.get(r["cycle_id"])
        r["_word"] = m.group(1)
        r["_model_urgency"] = s["output"].get("urgency") if s and isinstance(s.get("output"), dict) else None
        out.append(r)
    return out


def _load() -> tuple[list[dict], dict]:
    lab._copy_live()
    ex = lab._read_jsonl(lab.SCRATCH / "executive.jsonl")
    sal_by: dict = {}
    for s in lab._read_jsonl(lab.SCRATCH / "salience.jsonl"):
        sal_by.setdefault(s["cycle_id"], s)
    return ex, sal_by


def phase_count() -> int:
    ex, sal_by = _load()
    q = qualifying(ex, sal_by)
    c = Counter((r["input_type"], r["_word"]) for r in q)
    print(f"qualifying distinct word-format high/pressing Executive cycles: {len(q)} (gate {MIN_CYCLES}) {dict(c)}")
    if q:
        print(f"newest qualifying ts: {max(r['ts'] for r in q)}")
    return len(q)


def phase_sample() -> int:
    ex, sal_by = _load()
    q = qualifying(ex, sal_by)
    if len(q) < MIN_CYCLES:
        print(f"GATE NOT MET: {len(q)} < {MIN_CYCLES} qualifying cycles; nothing written.")
        return 3
    _, detect_corr = lab._core_funcs()
    out = lab.DATA / "sample.jsonl"
    if out.exists():
        out.unlink()
    for r in q:
        corr = detect_corr(r["raw_input"]) if r["input_type"] == "human" else None
        word, why = lab.det_urgency(r["input_type"], r["raw_input"], corr)
        lab._append(out, {"cycle_id": r["cycle_id"], "ts": r["ts"], "input_type": r["input_type"], "raw_input": r["raw_input"],
                          "logged_word": r["_word"], "logged_numeric_urgency": r["_model_urgency"],
                          "det_word": word, "det_why": why, "system_prompt": r["system_prompt"],
                          "user_prompt": r["user_prompt"], "logged_output": r["output"]})
    print(f"sampled {len(q)} high/pressing cycles -> {out}")
    return 0


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "help"
    _isolate_store()
    if cmd == "count":
        phase_count()
    elif cmd == "sample":
        return phase_sample()
    elif cmd == "gen":
        lab.phase_gen()
    elif cmd == "judge":
        lab.phase_judge(sys.argv[2] if len(sys.argv) > 2 else "falcon", "--follow" in sys.argv, lab.PAIRS)
    elif cmd == "report":
        lab.phase_report()
    else:
        print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
