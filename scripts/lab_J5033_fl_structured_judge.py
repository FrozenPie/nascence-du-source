"""J-5033 lab: structured per-item version of the Follow Line judges a/b/c, run offline on STORED judge inputs.
Reads data/judge_inputs_log.jsonl (the whole judge prompt text; a sample), calls ONE local llama-server given by --base (OpenAI chat),
writes rows {key, context, recorded verdict/how, claim, structured answer, secs} to --out (jsonl). Touches no live store, no live hub.
Each answer lists per-item verdicts with a strength and a short reason, i.e. the typed relation + confidence a DuX1 link would carry."""
import argparse, json, re, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SYS = {
 "supported": ("You read a thinker's own support for his own claim. You see the CLAIM, numbered GROUNDS from his memory, and his WHY. "
  "For each ground say whether it bears on the claim: yes, partly or no, and its kind (instance, fact, counterexample, read_about, thematic). "
  "Then say whether the WHY follows from the grounds or only restates the claim, which part of the claim the grounds cover, and what they do not cover. "
  "Answer ONLY JSON: {\"grounds\":[{\"n\":1,\"bears\":\"yes|partly|no\",\"kind\":\"...\",\"note\":\"under 20 words\"}],"
  "\"why\":{\"follows\":\"yes|partly|no\",\"restates\":true,\"covers\":\"...\",\"missing\":\"...\"}}"),
 "follows": ("You read CONSEQUENCES stated for a CLAIM. A real consequence would have to be true if the claim is true and likely false if the claim is false. "
  "For each numbered consequence say real, restatement, vague or true_regardless, a strength yes, partly or no, and a short reason. "
  "Answer ONLY JSON: {\"consequences\":[{\"n\":1,\"real\":\"yes|partly|no\",\"kind\":\"real|restatement|vague|true_regardless\",\"note\":\"under 20 words\"}]}"),
 "cuts": ("You read an OBJECTION against a CLAIM, given the GROUNDS it cites. Say whether it cuts: yes, partly or no. If partly, say the scope in which it cuts. "
  "Say what kind of problem it is: cuts, ground_off_topic, vague, restatement or unsupported_by_grounds, and give a short reason. "
  "Answer ONLY JSON: {\"cuts\":\"yes|partly|no\",\"scope\":\"...\",\"issue\":\"cuts|ground_off_topic|vague|restatement|unsupported_by_grounds\",\"note\":\"under 25 words\"}"),
}
KW = {"enable_thinking": False}
MAXTOK = 500

def ask(base, system, user, timeout=1800):
    body = {"messages": [{"role": "system", "content": system}, {"role": "user", "content": user}], "max_tokens": MAXTOK, "temperature": 0,
            "chat_template_kwargs": KW}
    t0 = time.time()
    d = json.load(urllib.request.urlopen(urllib.request.Request(base + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=timeout))
    return d["choices"][0]["message"]["content"] or "", time.time() - t0
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--base", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--per", type=int, default=6, help="refused and accepted rows per key"); ap.add_argument("--days", type=int, default=14); ap.add_argument("--kwargs", default=None); ap.add_argument("--max-tokens", type=int, default=500)
    a = ap.parse_args(); t0 = time.time() - a.days * 86400
    global KW, MAXTOK
    KW = json.loads(a.kwargs) if a.kwargs else KW; MAXTOK = a.max_tokens
    pools = {k: {True: [], False: []} for k in SYS}
    for l in open(ROOT / "data" / "judge_inputs_log.jsonl", encoding="utf-8", errors="ignore"):
        try: r = json.loads(l)
        except Exception: continue
        k = r.get("key")
        if k in SYS and "follow_line" in str(r.get("context")) and float(r.get("ts") or 0) > t0 and r.get("verdict") in (True, False) \
           and not (r.get("user_len") and r["user_len"] > len(r.get("user") or "")):
            pools[k][r["verdict"]].append(r)
    out = open(a.out, "w", encoding="utf-8")
    for k in SYS:
        for v in (False, True):
            for r in pools[k][v][-a.per:]:
                try: txt, s = ask(a.base, SYS[k], r["user"])
                except Exception as e: txt, s = "ERR " + repr(e)[:120], 0
                m = re.search(r"\{.*\}", txt, re.S)
                try: ans = json.loads(m.group(0)) if m else None
                except Exception: ans = None
                row = {"key": k, "context": r["context"], "recorded_verdict": r["verdict"], "how": r.get("how"), "claim": r["user"][:200].split("\n")[0],
                       "user_len": len(r["user"]), "answer": ans, "raw": None if ans else txt[:300], "secs": round(s, 1)}
                out.write(json.dumps(row, ensure_ascii=False) + "\n"); out.flush()
                print(k, v, "parsed" if ans else "UNPARSED", round(s, 1), flush=True)
if __name__ == "__main__":
    main()
