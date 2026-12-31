"""Mixtral-replacement speed benchmark, SELF-CONTAINED (J-5036, plan docs/staged/moe_seat_benchmark.md sections 3 and 7, thresholds D-1000).

Python 3.8+ standard library only. No Nascence imports, no repo files, nothing installed. Copy this one file to the machine under test
(Ramses: via the share or by hand), run it, copy the one result JSON back. It is a CLIENT: it sends chat requests to a server that is
already running and never starts, stops, binds or reconfigures anything. It writes only the --out file (and --out minus .json + _requests.csv).

What it reproduces from scripts/moe_seat_benchmark.py `speed` + `verdict`:
  - prompt-shape replay at 560 / 1900 / 4000 input tokens (judge / idle thought / condensed thought max), temperature 0, output cap 128,
    a different text slice every repetition so a prefix cache cannot help (the text is a built-in pool: no file needed);
  - per shape: p50 / p90 / p99 / max wall seconds, TTFT p90, decode and prefill tok/s, errors, and the SHARE OVER THE CLIENT LIMIT (default 90 s,
    the left-lane grounder's real timeout; an error or timeout counts as over);
  - one row per request in the result JSON AND in a CSV: phase, role, base, port, shape, rep, answered (a TCP/HTTP answer came back),
    http_status, timed_out, error, wall_s, token counts;
  - idle phase, then (if --contend N) a contended phase with N background generators running while the measured requests go;
  - header: host, OS, CPU, RAM, GPU, and the BIOS RAM / PBO strings you pass in (they are NOT detectable by a script; the header says NOT RECORDED if absent);
  - the D-1000 verdict (candidate vs incumbent, same machine) when --incumbent-base is given.

D-1000 as code (same constants as moe_seat_benchmark.py): candidate p90 wall <= 0.67x incumbent at each shape; over-client-limit share < 5%;
candidate TTFT p90 <= incumbent TTFT p90 (hard gate); tie class "background seat only" when best ratio <= 0.5 but another rule failed.
QUALITY IS NOT JUDGED HERE (needs the Defeater / Pursuits banks on the Nascence box): a PASS from this script is a SPEED pass only, screening, label `inferred`.

Typical run on Ramses (candidate and incumbent both already serving; idle means Du is down / nothing else generating):
    python mixtral_replacement_bench.py --backend openai --base http://127.0.0.1:8080 --model cand-name --tag ramses_cand \\
        --incumbent-backend ollama --incumbent-base http://127.0.0.1:11438 --incumbent-model mixtral:8x7b \\
        --bios "DDR4 3200 CL16 1.35V" --pbo "PBO off" --out ramses_result.json
    # contended (the real hubs generating, or 2 background generators aimed at the candidate = worst case):
    python mixtral_replacement_bench.py ... --contend 2 --out ramses_result_contended.json
    python mixtral_replacement_bench.py --selftest      # no server needed: checks stats / verdict arithmetic

Backends: ollama (/api/chat, durations from the reply) or openai (llama-server /v1/chat/completions, `timings` block).
This script changes nothing it serves; to stop it press Ctrl+C (the partial result is still written).
"""
import argparse, csv, json, os, platform, re, socket, statistics as st, subprocess, sys, threading, time
import urllib.error, urllib.parse, urllib.request

SHAPES = [560, 1900, 4000]
HUB_PORTS = [11433, 11436, 11437, 11438, 11439, 11440, 11441, 11442, 11445]
# D-1000 thresholds (plan 10.1), same as scripts/moe_seat_benchmark.py
SPEED_RATIO, OVER_LIMIT_MAX, TIE_SPEED = 0.67, 0.05, 0.5

_PARAS = [
    "The harbour town kept its records in a stone room above the customs house, where the ledgers were stacked by year and the oldest ones had begun to curl at the corners.",
    "A tide table was pinned beside the door, and every clerk who came in checked it before taking off a coat, because the water decided what kind of day the work would be.",
    "Nobody remembered who had first proposed moving the archive inland; the idea resurfaced each winter and was each spring set aside for the more pressing matter of the roof.",
    "In the margins of one ledger a former clerk had kept a second account, not of cargo but of weather, and the two columns together told a story neither would alone.",
    "When the new surveyor arrived he asked for the plain facts first: how many berths, how deep the channel, how often the silt had to be dredged and at whose cost.",
    "The answers were given politely and out of order, and he learned more from what was left unsaid than from the figures, which disagreed with one another by small, stubborn amounts.",
    "A lamp-maker on the east quay supplied the whole waterfront; his accounts were the only ones that balanced, a fact the town regarded with a mixture of pride and suspicion.",
    "Through the summer the ferry ran on a schedule that existed mainly in the ferryman's head, and the passengers had long since learned to read his mood instead of the clock.",
    "By autumn the survey was half done, the maps were covered in corrections, and the surveyor had adopted the local habit of answering every question with a question of his own.",
    "The council met on the first Thursday of each month and discussed the harbour for eleven minutes and the festival for two hours, which everyone agreed was the correct proportion.",
    "On the hill above the town an old signal mast still stood, unused since the telegraph, and children dared one another to climb the first ten rungs and no further.",
    "A shipment of salt arrived short by a barrel, and the inquiry that followed produced three explanations, two apologies, and one cat that nobody could quite account for.",
]
_TEXT = "\n\n".join(_PARAS)


def text_slice(tokens, rep):
    n = int(tokens * 3.7)
    big = (_TEXT + "\n\n") * (n // len(_TEXT) + 3)
    start = (rep * 7919 * 13) % max(1, len(big) - n - 1)
    return big[start:start + n]


def post(url, payload, timeout):
    req = urllib.request.Request(url, json.dumps(payload).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, json.loads(r.read().decode())


def port_of(base):
    u = urllib.parse.urlparse(base)
    return u.port or (443 if u.scheme == "https" else 80)


def one(backend, base, model, ctx, timeout, tokens, rep):
    """One request. Always returns a row; never raises. `answered` = the server sent an HTTP response; `timed_out` = client gave up."""
    msgs = [{"role": "system", "content": "You are a concise assistant."},
            {"role": "user", "content": "Read this excerpt, then answer in two sentences what it is mostly about.\n\n" + text_slice(tokens, rep)}]
    row = {"base": base, "port": port_of(base), "shape": tokens, "rep": rep, "answered": False, "http_status": None, "timed_out": False}
    t0 = time.time()
    try:
        if backend == "ollama":
            body = {"model": model, "stream": False, "keep_alive": "5m", "think": False, "messages": msgs,
                    "options": {"temperature": 0, "num_predict": 128, "num_ctx": ctx}}
            try:
                status, d = post(base.rstrip("/") + "/api/chat", body, timeout)
            except urllib.error.HTTPError as e:
                if e.code != 400:
                    raise
                body.pop("think"); status, d = post(base.rstrip("/") + "/api/chat", body, timeout)  # model has no thinking switch
            wall = time.time() - t0
            pe, pd = d.get("prompt_eval_count") or 0, (d.get("prompt_eval_duration") or 1) / 1e9
            ge, gd = d.get("eval_count") or 0, (d.get("eval_duration") or 1) / 1e9
            row.update(prompt_tokens=pe, prefill_tps=round(pe / pd, 1), decode_tps=round(ge / gd, 1) if ge else None, gen_tokens=ge,
                       ttft_s=round((d.get("load_duration") or 0) / 1e9 + pd, 2))
        else:
            body = {"model": model, "temperature": 0, "max_tokens": 128, "messages": msgs, "chat_template_kwargs": {"enable_thinking": False}}
            status, d = post(base.rstrip("/") + "/v1/chat/completions", body, timeout)
            wall = time.time() - t0
            tm = d.get("timings") or {}
            row.update(prompt_tokens=tm.get("prompt_n"), prefill_tps=round(tm.get("prompt_per_second") or 0, 1),
                       decode_tps=round(tm.get("predicted_per_second") or 0, 1), gen_tokens=tm.get("predicted_n"),
                       ttft_s=round((tm.get("prompt_ms") or 0) / 1000, 2))
        row.update(answered=True, http_status=status, wall_s=round(wall, 2))
    except urllib.error.HTTPError as e:
        row.update(answered=True, http_status=e.code, error=f"HTTP {e.code}", wall_s=round(time.time() - t0, 2))
    except Exception as e:  # URLError (refused/reset), socket.timeout, JSON errors
        txt = repr(e)
        row.update(error=txt[:150], wall_s=round(time.time() - t0, 2), timed_out=("timed out" in txt.lower() or isinstance(e, socket.timeout)))
    return row


def pct(xs, q):
    if not xs:
        return None
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(round(q * (len(xs) - 1))))], 2)


def stats(rows, limit):
    ok = [r for r in rows if "error" not in r]
    walls = [r["wall_s"] for r in ok]
    return {"n": len(rows), "errors": len(rows) - len(ok), "timeouts": sum(1 for r in rows if r.get("timed_out")),
            "wall_p50": pct(walls, .5), "wall_p90": pct(walls, .9), "wall_p99": pct(walls, .99), "wall_max": max(walls) if walls else None,
            "ttft_p90": pct([r["ttft_s"] for r in ok if r.get("ttft_s") is not None], .9),
            "decode_tps_p50": pct([r["decode_tps"] for r in ok if r.get("decode_tps")], .5),
            "prefill_tps_p50": pct([r["prefill_tps"] for r in ok if r.get("prefill_tps")], .5),
            "over_client_limit_share": round((len(rows) - len(ok) + sum(1 for w in walls if w > limit)) / len(rows), 3) if rows else None}


def verdict(cand, inc, shapes, machine):
    """cand/inc: {shape(str): stats}. Returns (lines, all_pass, tie_class_or_None). Speed-only: quality is not judged here."""
    lines, ok_all, ratios = [], True, {}

    def rule(name, ok, why):
        nonlocal ok_all
        ok_all &= bool(ok); lines.append(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")

    for s in shapes:
        cs, is_ = cand.get(str(s)), inc.get(str(s))
        if not cs or not is_ or not cs.get("wall_p90") or not is_.get("wall_p90"):
            rule(f"speed@{s}", False, "missing stats on one side"); continue
        r = cs["wall_p90"] / is_["wall_p90"]; ratios[s] = r
        rule(f"speed@{s} p90 wall <= {SPEED_RATIO}x", r <= SPEED_RATIO, f"{cs['wall_p90']}s vs {is_['wall_p90']}s = {r:.2f}x")
        rule(f"over-client-limit@{s} < {OVER_LIMIT_MAX:.0%}", (cs["over_client_limit_share"] or 0) < OVER_LIMIT_MAX, f"{cs['over_client_limit_share']}")
        t_ok = cs.get("ttft_p90") is not None and is_.get("ttft_p90") is not None and cs["ttft_p90"] <= is_["ttft_p90"] + 1e-9
        rule(f"TTFT p90 gate@{s}", t_ok, f"{cs.get('ttft_p90')}s vs incumbent {is_.get('ttft_p90')}s (hard gate)")
    best = min(ratios.values()) if ratios else None
    tie = "background seat only (>=2x speed; quality must be equal: judge it on the Nascence box)" if (not ok_all and best and best <= TIE_SPEED) else None
    lines.append(f"RESULT machine={machine}: {'SPEED ALL PASS (screening; quality not judged here)' if ok_all else 'NOT PROMOTABLE ON SPEED'}" + (f" | tie class: {tie}" if tie else ""))
    return lines, ok_all, tie


def _run(cmd, timeout=15):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout.strip()
    except Exception as e:
        return f"unavailable: {e!r}"[:100]


def _ram_gb():
    try:
        if os.name == "nt":
            import ctypes
            class MS(ctypes.Structure):
                _fields_ = [("l", ctypes.c_ulong), ("m", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tpf", "apf", "tv", "av", "ae")]
            ms = MS(); ms.l = ctypes.sizeof(ms); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms)); return round(ms.tp / 2**30, 1)
        with open("/proc/meminfo") as f:
            return round(int(re.search(r"MemTotal:\s+(\d+)", f.read()).group(1)) / 2**20, 1)
    except Exception:
        return None


def port_scan():
    out = {}
    for p in HUB_PORTS:
        s = socket.socket(); s.settimeout(0.4)
        try:
            out[str(p)] = s.connect_ex(("127.0.0.1", p)) == 0
        finally:
            s.close()
    return out


def header(a):
    return {"when": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "host": socket.gethostname(), "os": platform.platform(), "cpu": platform.processor() or platform.machine(),
            "cores_log": os.cpu_count(), "ram_total_gb": _ram_gb(), "python": platform.python_version(),
            "gpu": _run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version,power.limit", "--format=csv,noheader"]),
            "bios_ram": a.bios or "NOT RECORDED (pass --bios 'speed/timings/voltage')", "pbo": a.pbo or "NOT RECORDED (pass --pbo '...')",
            "ports_answering_local_at_start": port_scan(), "label": "inferred (screening, speed only)"}


def measure(role, cfg, a, phase, rows_log):
    out = {}
    for tok in a.shapes:
        if tok + 128 + 64 > a.ctx:
            out[str(tok)] = {"skipped": "shape plus output exceeds ctx"}; continue
        rows = []
        for r in range(a.reps):
            row = one(cfg["backend"], cfg["base"], cfg["model"], a.ctx, a.timeout, tok, r)
            row.update(phase=phase, role=role, t=round(time.time(), 1)); rows.append(row); rows_log.append(row)
        s = stats(rows[1:] if a.reps > 3 else rows, a.client_limit)
        out[str(tok)] = {"stats": s, "cold": rows[0], "rows": rows}
        print(phase, role, tok, s, flush=True)
    return out


def contend_loop(cfg, a, stop, counter):
    i = 0
    while not stop.is_set():
        one(cfg["backend"], cfg["base"], cfg["model"], a.ctx, a.timeout, 1900, int(time.time()) % 997 + i); counter[0] += 1; i += 1


def write_outputs(res, rows_log, out):
    with open(out, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    keys = ["phase", "role", "base", "port", "shape", "rep", "answered", "http_status", "timed_out", "error", "wall_s", "ttft_s", "prompt_tokens", "gen_tokens", "decode_tps", "prefill_tps", "t"]
    with open(re.sub(r"\.json$", "", out) + "_requests.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, keys, extrasaction="ignore"); w.writeheader(); w.writerows(rows_log)


def selftest():
    rows = [{"wall_s": float(i), "ttft_s": 1.0, "decode_tps": 10.0, "prefill_tps": 100.0} for i in range(1, 11)]
    s = stats(rows + [{"error": "x", "wall_s": 3.0}], 8.0)
    assert s["n"] == 11 and s["errors"] == 1 and s["wall_p50"] == 5.0 and s["wall_max"] == 10.0, s
    assert s["over_client_limit_share"] == round((1 + 2) / 11, 3), s            # error + walls 9,10 over 8
    cand = {"1900": {"wall_p90": 10.0, "ttft_p90": 1.0, "over_client_limit_share": 0.0}}
    inc = {"1900": {"wall_p90": 30.0, "ttft_p90": 2.0, "over_client_limit_share": 0.5}}
    lines, ok, tie = verdict(cand, inc, [1900], "selftest"); assert ok and tie is None, lines
    cand["1900"]["wall_p90"] = 20.0                                              # 0.67x boundary region: 20/30 = 0.667 passes
    assert verdict(cand, inc, [1900], "t")[1]
    cand["1900"]["wall_p90"] = 21.0                                              # 0.70x fails
    assert not verdict(cand, inc, [1900], "t")[1]
    cand["1900"]["wall_p90"] = 14.0; cand["1900"]["over_client_limit_share"] = 0.1   # 0.47x but over-limit fails -> tie class
    l2, ok2, tie2 = verdict(cand, inc, [1900], "t"); assert not ok2 and tie2, l2
    assert len(text_slice(1900, 3)) == int(1900 * 3.7) and text_slice(1900, 3) != text_slice(1900, 4)
    print("selftest OK")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--backend", choices=["ollama", "openai"]); ap.add_argument("--base"); ap.add_argument("--model"); ap.add_argument("--tag", default="run")
    ap.add_argument("--incumbent-backend", choices=["ollama", "openai"]); ap.add_argument("--incumbent-base"); ap.add_argument("--incumbent-model")
    ap.add_argument("--reps", type=int, default=25); ap.add_argument("--shapes", default=",".join(map(str, SHAPES)))
    ap.add_argument("--ctx", type=int, default=8192); ap.add_argument("--timeout", type=int, default=600); ap.add_argument("--client-limit", type=float, default=90.0)
    ap.add_argument("--contend", type=int, default=0, help="N background generators (1900-token shape) during a second, contended phase")
    ap.add_argument("--contend-backend", choices=["ollama", "openai"]); ap.add_argument("--contend-base"); ap.add_argument("--contend-model")
    ap.add_argument("--bios", default=""); ap.add_argument("--pbo", default=""); ap.add_argument("--machine", default=socket.gethostname())
    ap.add_argument("--out", default="mixtral_replacement_result.json")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not (a.backend and a.base and a.model):
        ap.error("--backend, --base and --model are required (or --selftest)")
    a.shapes = [int(x) for x in a.shapes.split(",")]
    cand = {"backend": a.backend, "base": a.base, "model": a.model}
    inc = {"backend": a.incumbent_backend or a.backend, "base": a.incumbent_base, "model": a.incumbent_model or a.model} if a.incumbent_base else None
    cont = {"backend": a.contend_backend or a.backend, "base": a.contend_base or a.base, "model": a.contend_model or a.model}
    res = {"header": header(a), "tag": a.tag, "candidate": cand, "incumbent": inc, "client_limit_s": a.client_limit, "reps": a.reps, "ctx": a.ctx,
           "phases": {}, "verdicts": {}, "completed": False}
    rows_log = []
    phases = [("idle", 0)] + ([("contended", a.contend)] if a.contend else [])
    try:
        for phase, n in phases:
            stop, cnt, thr = threading.Event(), [0], []
            for _ in range(n):
                t = threading.Thread(target=contend_loop, args=(cont, a, stop, cnt), daemon=True); t.start(); thr.append(t)
            try:
                res["phases"][phase] = {"contend_generators": n, "candidate": measure("candidate", cand, a, phase, rows_log)}
                if inc:
                    res["phases"][phase]["incumbent"] = measure("incumbent", inc, a, phase, rows_log)
            finally:
                stop.set()
                res["phases"][phase]["contend_background_calls"] = cnt[0]
            if inc:
                cs = {k: v["stats"] for k, v in res["phases"][phase]["candidate"].items() if "stats" in v}
                is_ = {k: v["stats"] for k, v in res["phases"][phase]["incumbent"].items() if "stats" in v}
                lines, ok, tie = verdict(cs, is_, a.shapes, f"{a.machine}/{phase}")
                res["verdicts"][phase] = {"lines": lines, "speed_all_pass": ok, "tie_class": tie}
                print("\n".join(lines), flush=True)
        res["completed"] = True
    except KeyboardInterrupt:
        print("interrupted: writing the partial result", flush=True)
    finally:
        res["ports_answering_local_at_end"] = port_scan()
        write_outputs(res, rows_log, a.out)
        print("wrote", a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
