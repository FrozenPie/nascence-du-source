"""J-6146: the study-note RECORD v1 wording with ONLY the book name removed from both messages (arm v1nb; F-7146 next step).
Uses J-6067_replay.py for the passages, the v1 wording and the strict parser. 9 passages x 3 draws (reps 0-2), then
10 more draws on the Pukeko passage (reps 3-12). Control: 10 more Pukeko draws of v1 as it stands (book name in), side by
side, because J-6067 holds only 3 v1 draws there. Same call as J-6067 v1: hot lane :11433, temperature 0.5, 2500 tokens,
call_node (no parse retry). Passages whole. Nothing live. Writes docs/lab/J-6146_data/runs.jsonl; a restart resumes.
    python docs/lab/J-6146_replay.py [pilot]    run the draws (pilot = one v1nb draw on two passages)
    python docs/lab/J-6146_replay.py score      counts per arm, and every Pukeko draw's eaten-one sentences"""
import asyncio, importlib.util, json, re, sys, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path("C:/Nascence"); HERE = ROOT / "docs/lab/J-6146_data"; RUNS = HERE / "runs.jsonl"
_s = importlib.util.spec_from_file_location("j6067", ROOT / "docs/lab/J-6067_replay.py")
base = importlib.util.module_from_spec(_s); _s.loader.exec_module(base)

V1 = base.V1
V1NB = V1.replace(" from '{title}'", "")
assert V1NB != V1 and "{title}" not in V1NB
ARMS = {"v1": V1, "v1nb": V1NB}


def read_rows(path=RUNS):
    return [json.loads(l) for l in open(path, encoding="utf-8")] if path.exists() else []


def plan(pas):
    """Draw by draw, so a stopped run still holds whole rounds."""
    for rep in range(3):
        for name, title, p, x in pas:
            yield "v1nb", name, title, p, x, rep
    name, title, p, x = pas[0]
    assert name == "pukeko"
    for rep in range(3, 13):
        for arm in ("v1nb", "v1"):
            yield arm, name, title, p, x, rep


async def run(pilot):
    sys.path.insert(0, str(ROOT))
    import core
    assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
    from core import model_client, speech_timing_shadow, telemetry
    sys.path.insert(0, "C:/Users/USER/.claude/skills/job-queue")
    from lab_env import isolate
    HERE.mkdir(exist_ok=True)
    done = {(r["arm"], r["name"], r["rep"]) for r in read_rows()}
    work = [w for w in plan(list(base.passages())) if (w[0], w[1], w[5]) not in done]
    if pilot:
        work = work[:2]
    with isolate(db="empty", also=[(telemetry, ["_LAT"]), (speech_timing_shadow, ["_LOG"])]), open(RUNS, "a", encoding="utf-8") as f:
        for arm, name, title, p, x, rep in work:
            sysm = ARMS[arm].format(title=title)
            user = f"The passage(s):\n{p}" if arm == "v1nb" else f"The passage(s), from '{title}':\n{p}"
            t0 = time.time()
            row = {"arm": arm, "name": name, "rep": rep, "fid": x["fid"], "off": x["off"], "title": title}
            try:
                row["raw"] = await model_client.call_node(base.URL, sysm, user, max_tokens=2500, temperature=0.5,
                                                          timeout=300, tier=3)
            except Exception as e:
                row["error"] = repr(e)
            row["secs"] = round(time.time() - t0, 1)
            if "error" not in row:
                f.write(json.dumps(row, ensure_ascii=False) + "\n"); f.flush()
            print(arm, name, rep, row["secs"], row.get("error", len(row.get("raw", ""))), flush=True)


def score():
    pas = {name: (title, p) for name, title, p, _ in base.passages()}
    old = [r for r in read_rows(ROOT / "docs/lab/J-6067_data/runs.jsonl") if r["arm"] == "v1"]
    groups = [("v1 J-6067 (27)", old)]
    new = read_rows()
    groups.append(("v1nb 9x3", [r for r in new if r["arm"] == "v1nb" and r["rep"] < 3]))
    groups.append(("v1nb pukeko+10", [r for r in new if r["arm"] == "v1nb" and r["rep"] >= 3]))
    groups.append(("v1 pukeko+10 control", [r for r in new if r["arm"] == "v1"]))
    for label, rows in groups:
        n = {"draws": len(rows), "ok": 0, "not_json": 0, "wrong_shape": 0, "facts": 0, "first_person_facts": 0,
             "quote_exact": 0, "quote_ws": 0, "quote_missing": 0, "draws_with_unclear_list": 0,
             "draws_saying_unclear_who": 0, "draws_output_names_book": 0}
        for r in rows:
            d, state = base.parse(r["raw"])
            n[state] += 1
            title, p = pas[r["name"]]
            n["draws_output_names_book"] += title.lower() in r["raw"].lower()
            if state != "ok":
                print(f"  BAD {label} {r['name']} {r['rep']}: {state}: {r['raw'][-160:]!r}")
                continue
            n["draws_with_unclear_list"] += bool(d.get("unclear"))
            n["draws_saying_unclear_who"] += "unclear who" in r["raw"].lower()
            for x in d["facts"]:
                n["facts"] += 1
                if re.search(r"\b(I|me|my|we|our)\b", re.sub(r"\"[^\"]*\"|“[^”]*”", "", str(x["fact"]))):
                    n["first_person_facts"] += 1
                    print(f"  FIRST-PERSON {label} {r['name']} {r['rep']}: {x['fact']}")
                q = str(x.get("quote") or "")
                if q and q in p:
                    n["quote_exact"] += 1
                elif q and base.norm(q) in base.norm(p):
                    n["quote_ws"] += 1
                else:
                    n["quote_missing"] += 1
        print(label, json.dumps(n))


def pukeko():
    """Every Pukeko draw: its title, subject, unclear list and each fact that touches the eating, whole, for reading."""
    for r in read_rows():
        if r["name"] != "pukeko":
            continue
        d, state = base.parse(r["raw"])
        print(f"--- {r['arm']} rep {r['rep']} {state}")
        if state != "ok":
            print(r["raw"]); continue
        print("  title:", d.get("title"), "| subject:", d.get("subject"), "| unclear:", json.dumps(d.get("unclear"), ensure_ascii=False))
        for x in d["facts"]:
            blob = json.dumps(x, ensure_ascii=False)
            if re.search(r"\b(eat|ate|eaten|devour|cannibal)", blob, re.I):
                print("  *", x.get("fact"), "| about:", x.get("about"), "| quote:", x.get("quote"))


if __name__ == "__main__":
    if "score" in sys.argv[1:]:
        score()
    elif "pukeko" in sys.argv[1:]:
        pukeko()
    else:
        asyncio.run(run("pilot" in sys.argv[1:]))
