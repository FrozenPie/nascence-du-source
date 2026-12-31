"""NIGHT LIKELIHOOD SENSOR, SHADOW ONLY (J-5888; founder ruling D-1429 "Match by meaning at night"; evidence F-6871, F-6875,
docs/lab/J-5887_nightmatch_result.md, prereg docs/lab/J-5868_relatedness_prereg.md).

While he sleeps, after core/night_arrivals.py has recorded and selected by embedding cosine, this module scores a WIDE pool of
tonight's arrival passages against a few open hypotheses with the frozen model's forced choice A/B: score = first-token
logprob(A) - logprob(B) for "does this passage bear on this claim?". The pool per hypothesis is the embedding top-POOL_TOP_K
plus POOL_RANDOM random arrivals (the embedding shortlist loses the true passage 63 percent of the time, so it is never narrow).
Whole passage text goes into the prompt, never cut.

SHADOW ONLY: rows go to data/night_likelihood.jsonl (hypothesis id, passage id, score, cosine, rank by each, ts). Nothing is
shown to Du, nothing feeds selection, no frontier change. Never raises. Fail-open.

Switch NASCENCE_NIGHT_LIKELIHOOD, read per call, default off ("shadow" / "1" / "on" turn it on). It does nothing unless
NASCENCE_NIGHT_ARRIVALS_SHADOW is also on (it is called from that stage). Budget NASCENCE_NIGHT_LIKELIHOOD_BUDGET calls per
night (default 400); wall time box NASCENCE_NIGHT_LIKELIHOOD_SECONDS (default 5400). Stops at once if he wakes. While the lane
scheduler shows other work holding or waiting for the lane it waits for a gap (J-6095, F-7050), bounded only by the time box and
waking. Each call holds a monitor-tier lane slot. One scoring thread at a time: a night that starts while the last one is still
running is skipped. Needs the llama-server hot lane (core/hot_lane_engine.is_llama()).
"""
from __future__ import annotations

import json
import logging
import os
import random
import threading
import time
from pathlib import Path
from core import prompt_call_provenance as _pcp   # J-6157: hash-only row per raw send

logger = logging.getLogger("nascence.night_likelihood")

ENV_SWITCH = "NASCENCE_NIGHT_LIKELIHOOD"
ENV_BUDGET = "NASCENCE_NIGHT_LIKELIHOOD_BUDGET"
ENV_SECONDS = "NASCENCE_NIGHT_LIKELIHOOD_SECONDS"
ENV_URL = "NASCENCE_NIGHT_LIKELIHOOD_URL"
_RUNNING = threading.Lock()   # held by the one background scoring thread
VERSION = 1
POOL_TOP_K = 40
POOL_RANDOM = 10
DEFAULT_BUDGET = 400
DEFAULT_SECONDS = 5400
ENV_QUIET = "NASCENCE_NIGHT_LIKELIHOOD_QUIET_S"  # J-6579: seconds the hot server must have been idle
DEFAULT_QUIET_S = 10
HOT_URL = "http://127.0.0.1:11433"
_DATA = Path(__file__).resolve().parent.parent / "data"


def enabled() -> bool:
    return os.environ.get(ENV_SWITCH, "").strip().lower() in ("1", "true", "on", "yes", "shadow")


def _int_env(name: str, default: int) -> int:
    try:
        return max(0, int(os.environ.get(name, "").strip() or default))
    except Exception:
        return default


def build_prompt(passage: str, claim: str) -> str:
    """The registered instrument prompt (J-5868 stage_s2f, verbatim). Both texts whole."""
    return ("Does this passage bear on this question or claim? Answer A if it does, B if it does not.\n\nPassage:\n"
            + passage + "\n\nQuestion or claim:\n" + claim + "\n\nAnswer with one letter, A or B.")


def _score_via_lane(prompt: str, url: str, timeout: float = 120.0):
    """One forced-choice call on the hot lane (llama-server /v1/chat/completions). Returns (score, la, lb)."""
    import requests
    from core import model_client as mc
    body = {"model": mc._model_for(url), "messages": [{"role": "user", "content": prompt}], "max_tokens": 1,
            "temperature": 0, "logprobs": True, "top_logprobs": 10, "chat_template_kwargs": {"enable_thinking": False}}
    from core import lane_scheduler as ls
    with ls.thread_slot(ls.TIER_MONITOR):
        _pcp.observe_payload(body, url)
        r = requests.post(url + "/v1/chat/completions", json=body, timeout=timeout)
    r.raise_for_status()
    top = {x["token"]: x["logprob"] for x in r.json()["choices"][0]["logprobs"]["content"][0]["top_logprobs"]}
    la, lb = top.get("A", -20.0), top.get("B", -20.0)
    return la - lb, la, lb


def _lane_free(url: str = HOT_URL) -> bool:
    """J-6579 / F-7831: free = nothing in flight on the sensor's own server, none for QUIET seconds, a lane slot to
    spare and nobody waiting. The old "no slot held anywhere" test (a CPU judge holds one most of the night) is kept
    for when the per-server counts cannot be read."""
    try:
        from core import lane_scheduler as ls
        st = ls.status()
        if int(st.get("waiting", 0)) != 0:
            return False
        try:
            from core import lane_server_slots as ss
            q = ss.server_quiet(url)
            idle = q["idle_s"]
            return (q["inflight"] == 0 and (idle is None or idle >= _int_env(ENV_QUIET, DEFAULT_QUIET_S))
                    and int(st.get("active", 0)) < int(st.get("max", 3)))
        except Exception:
            return int(st.get("active", 0)) == 0
    except Exception:
        return True


def _awake() -> bool:
    try:
        from core import night
        return not night.asleep()
    except Exception:
        return False        # cannot tell: treat as not asleep only when a real night check exists; tests pass asleep_fn


def _ranks(vals: list) -> list:
    order = sorted(range(len(vals)), key=lambda i: -vals[i])
    out = [0] * len(vals)
    for r, i in enumerate(order, 1):
        out[i] = r
    return out


def after_night_arrivals_likelihood(*, night_n: int, S, arrival_ids: list, hyp_ids: list, hyp_texts: dict,
                                    passages: dict, priority: list, data: Path | None = None, now: float | None = None,
                                    scorer=None, asleep_fn=None, lane_free_fn=None, force: bool = False,
                                    poll_s: float = 2.0) -> dict:
    """Score pools for as many hypotheses as the budget allows, `priority` ids first. S is the cosine matrix
    (len(arrival_ids) x len(hyp_ids)). Returns a small summary dict (empty when off). Never raises."""
    t_start = time.time()
    summ: dict = {}
    try:
        if not force and not enabled():
            return {}
        summ = {"version": VERSION, "scored": 0, "hyps": 0, "stopped": None, "errors": 0}
        budget = _int_env(ENV_BUDGET, DEFAULT_BUDGET)
        seconds = _int_env(ENV_SECONDS, DEFAULT_SECONDS)
        url = os.environ.get(ENV_URL, "").strip() or HOT_URL
        if scorer is None:
            from core import hot_lane_engine as hle
            if not hle.is_llama():
                summ["stopped"] = "hot lane is not llama-server"
                return summ
            scorer = lambda prompt: _score_via_lane(prompt, url)       # noqa: E731
        asleep_fn = asleep_fn or (lambda: not _awake())
        lane_free_fn = lane_free_fn or (lambda: _lane_free(url))
        if S is None or not len(arrival_ids) or not len(hyp_ids):
            summ["stopped"] = "nothing to compare"
            return summ
        import numpy as np
        S = np.asarray(S)
        hcol = {h: j for j, h in enumerate(hyp_ids)}
        order = [h for h in priority if h in hcol]
        rest = sorted((h for h in hyp_ids if h not in set(order)), key=lambda h: -float(S[:, hcol[h]].max()))
        order += rest
        path = (data or _DATA) / "night_likelihood.jsonl"
        from core import night_arrivals as na
        rng = random.Random(night_n * 7919 + 1)
        now = time.time() if now is None else now
        for h in order:
            if summ["scored"] >= budget:
                summ["stopped"] = "budget"
                break
            col = S[:, hcol[h]]
            emb_order = sorted(range(len(arrival_ids)), key=lambda k: -float(col[k]))
            top = emb_order[:POOL_TOP_K]
            others = emb_order[POOL_TOP_K:]
            pool = top + (rng.sample(others, min(POOL_RANDOM, len(others))) if others else [])
            pool = [k for k in pool if (passages.get(arrival_ids[k]) or "").strip()]
            if not pool or not (hyp_texts.get(h) or "").strip():
                continue
            if summ["scored"] + len(pool) > budget:
                pool = pool[:max(0, budget - summ["scored"])]       # a count, not a text cut
            rows = []
            for k in pool:
                # Wait for a lane gap for as long as the night lasts (F-7050: one 120 s wait ended 8 of 8 nights early).
                while True:
                    if not asleep_fn():
                        summ["stopped"] = "awake"
                    elif time.time() - t_start > seconds:
                        summ["stopped"] = "time box"
                    elif not lane_free_fn():
                        t_wait = time.time()
                        time.sleep(poll_s)
                        summ["lane_waited_s"] = summ.get("lane_waited_s", 0.0) + time.time() - t_wait
                        continue
                    break
                if summ["stopped"]:
                    break
                try:
                    sc, la, lb = scorer(build_prompt(passages[arrival_ids[k]], hyp_texts[h]))
                except Exception as exc:
                    summ["errors"] += 1
                    summ["last_error"] = f"{type(exc).__name__}: {exc}"
                    if summ["errors"] >= 5:
                        summ["stopped"] = "errors"
                        break
                    continue
                rows.append({"hyp_id": h, "passage_id": arrival_ids[k], "score": round(float(sc), 4), "cos": round(float(col[k]), 4),
                             "emb_rank": emb_order.index(k) + 1, "in_top_k": k in top, "night_n": night_n,
                             "priority": h in priority, "ts": round(now, 3), "v": VERSION})
                summ["scored"] += 1
            if rows:
                lr = _ranks([r["score"] for r in rows])
                er = _ranks([r["cos"] for r in rows])
                for r, a, b in zip(rows, lr, er):
                    r["lik_rank_in_pool"], r["emb_rank_in_pool"] = a, b
                na._append_lines(path, rows)
                summ["hyps"] += 1
            if summ["stopped"]:
                break
        if "lane_waited_s" in summ:
            summ["lane_waited_s"] = round(summ["lane_waited_s"], 3)
        summ["seconds"] = round(time.time() - t_start, 1)
    except Exception as exc:
        summ["error"] = f"{type(exc).__name__}: {exc}"
        logger.info("[night_likelihood] failed (%s)", summ["error"])
    return summ


def start_background(**kw) -> dict:
    """Run after_night_arrivals_likelihood on a daemon thread so waiting for a lane gap never delays the dream (the stage is
    awaited inside the sleep sequence). The thread's own summary goes to data/night_likelihood_summary.jsonl. Never raises."""
    if not _RUNNING.acquire(blocking=False):    # nights can start about 75 min apart, inside one 5400 s time box
        return {"version": VERSION, "skipped": "previous night still scoring"}

    def _run():
        try:
            summ = after_night_arrivals_likelihood(**kw)
            data = kw.get("data") or _DATA
            from core import night_arrivals as na
            na._append_lines(Path(data) / "night_likelihood_summary.jsonl",
                             [{"night_n": kw.get("night_n"), "ts": round(time.time(), 3), **(summ or {})}])
        except Exception as exc:
            logger.info("[night_likelihood] background failed (%s)", exc)
        finally:
            _RUNNING.release()

    try:
        threading.Thread(target=_run, name="night_likelihood", daemon=True).start()
        return {"version": VERSION, "background": True}
    except Exception as exc:
        _RUNNING.release()
        return {"version": VERSION, "error": f"{type(exc).__name__}: {exc}"}
