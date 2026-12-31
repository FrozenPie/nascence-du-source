"""J-4983: independent second read of the F-5685 settle_overlap hand grades. Reads Du's logs only.

  build  --root C:/Nascence --out DIR     freeze the 35 held-out rows and write a blind sheet (no gate verdict, no grade)
  score  --data DIR --grades FILE         compare a second reader's grades with F-5685 and with the gate
  judge  --data DIR --url U --model M --du-is-down --out FILE [--think]
                                          optional second-family model reader (never while Du is live),
                                          llama-server /v1; resumes: ids already in FILE are not asked again

A grades file has one "S07 y" per line (y = yes, p = partly, n = no). Do not open key.json before grading.
"""
import argparse
import json
import random
import sys
import urllib.request
from pathlib import Path

CUTOFF_TS = 1795669230.5  # F-5685 recorded 2026-11-26T05:00:30Z; later rows are not part of it
Q_LOG_CAP, T_LOG_CAP = 220, 300  # core/follow_line.py shortens these in its log rows
# F-5685 per-row grades in log order, recovered from the J-4933 transcript (11 yes, 10 partly, 14 no).
CLAUDE = "n n y y n y n y p n n y n n p p p y p n y n n p n p y y y p p y p n n".split()
RULE = ("Does the thought answer or directly engage the question? "
        "y = yes, p = partly, n = no.")
NAMES = {"y": "yes", "p": "partly", "n": "no"}


def _jsonl(path):
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                try:
                    yield json.loads(line)
                except ValueError:
                    continue


def build_rows(root: Path):
    log = list(_jsonl(root / "data/logs/follow_line_shadow.jsonl"))
    gate = [r for r in log if r.get("kind") == "settle_overlap" and r["ts"] <= CUTOFF_TS]
    settled = {(r.get("q_id"), r.get("cycle_id")): r for r in log if r.get("kind") == "settled"}
    if len(gate) != len(CLAUDE):
        sys.exit(f"expected {len(CLAUDE)} held-out rows, found {len(gate)}")
    mono_path = root / "data/monologue_log.jsonl"
    mono = [str(r.get("thought") or "") for r in _jsonl(mono_path)] if mono_path.exists() else []
    rows = []
    for i, g in enumerate(gate):
        s = settled[(g["q_id"], g["cycle_id"])]
        thought, cut = s["thought"], False
        if len(thought) >= T_LOG_CAP:
            full = {m for m in mono if m.startswith(thought)}
            if len(full) == 1:
                thought = full.pop()
            else:
                cut = True
        rows.append({"i": i, "q": g["q"], "thought": thought, "q_cut": len(g["q"]) >= Q_LOG_CAP,
                     "thought_cut": cut, "claude_saw_less": len(thought) > len(s["thought"]),
                     "gate": g["gate_verdict"], "score": g["overlap_score"]})
    return rows


def build(root: Path, out: Path):
    rows = build_rows(root)
    order = list(range(len(rows)))
    random.Random(4983).shuffle(order)
    items, key = [], {}
    for n, i in enumerate(order, 1):
        r, sid = rows[i], f"S{n:02d}"
        items.append({"id": sid, "q": r["q"], "thought": r["thought"],
                      "q_cut": r["q_cut"], "thought_cut": r["thought_cut"]})
        key[sid] = {"row": i, "claude": CLAUDE[i], "gate": r["gate"], "score": r["score"],
                    "claude_saw_less": r["claude_saw_less"]}
    out.mkdir(parents=True, exist_ok=True)
    (out / "rows.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    (out / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    sheet = ["# J-4983 blind second read: 35 question / thought pairs", "", RULE, "",
             "Answer as lines like `S01 y` in a file `grades.txt` beside this sheet. Do not open key.json first.", ""]
    for x in items:
        sheet += [f"## {x['id']}", "",
                  "Question" + (" (cut short in the log)" if x["q_cut"] else "") + f": {x['q']}", "",
                  "Thought" + (" (cut short in the log)" if x["thought_cut"] else "") + f": {x['thought']}", ""]
    (out / "blind_sheet.md").write_text("\n".join(sheet), encoding="utf-8")
    print(f"{len(items)} rows; questions cut {sum(x['q_cut'] for x in items)}, "
          f"thoughts still cut {sum(x['thought_cut'] for x in items)}, "
          f"longer than Claude saw {sum(k['claude_saw_less'] for k in key.values())}")


def parse_grades(text: str):
    grades = {}
    for line in text.splitlines():
        parts = line.replace(":", " ").split()
        if len(parts) >= 2 and parts[0].upper().startswith("S") and parts[1][:1].lower() in NAMES:
            grades[parts[0].upper()] = parts[1][:1].lower()
    return grades


def compare(key: dict, grades: dict):
    ids = [i for i in key if i in grades]
    if not ids:
        sys.exit("no grades matched")
    n = len(ids)
    agree = sum(grades[i] == key[i]["claude"] for i in ids) / n
    chance = sum((sum(grades[i] == c for i in ids) / n) * (sum(key[i]["claude"] == c for i in ids) / n)
                 for c in NAMES)
    no = [i for i in ids if grades[i] == "n"]
    yes = [i for i in ids if grades[i] == "y"]
    rejected = sum(key[i]["gate"] != "close" for i in no)
    kept = sum(key[i]["gate"] == "close" for i in yes)
    out = {"graded": n, "of": len(key), "agree_with_claude": round(agree, 3),
           "kappa": round((agree - chance) / (1 - chance), 3) if chance < 1 else None,
           "no_rejected": f"{rejected}/{len(no)}", "yes_kept": f"{kept}/{len(yes)}",
           "criteria_met": bool(n == len(key) and no and yes and rejected / len(no) >= 0.70
                                and kept / len(yes) >= 0.80)}
    return out


def ask_model(url: str, model: str, q: str, thought: str, think: bool = False) -> dict:
    body = {"model": model, "stream": False, "temperature": 0, "max_tokens": 6000,
            "chat_template_kwargs": {"enable_thinking": think},
            "messages": [{"role": "system", "content": RULE + " Reply with one letter only."},
                         {"role": "user", "content": f"Question: {q}\n\nThought: {thought}"}]}
    req = urllib.request.Request(url.rstrip("/") + "/v1/chat/completions", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as resp:
        data = json.load(resp)
    msg = data["choices"][0]["message"]
    reply = str(msg.get("content") or "").strip()
    word = reply.lower().split()[0].strip(".*\"'`") if reply else ""
    return {"grade": word[0] if word in ("y", "p", "n", "yes", "partly", "no") else "", "reply": reply,
            "reasoning": msg.get("reasoning_content") or "", "finish": data["choices"][0].get("finish_reason"),
            "model": data.get("model")}


def judge(data_dir: Path, url: str, model: str, out: Path, think: bool):
    detail = out.with_suffix(".jsonl")
    done = set(parse_grades(out.read_text(encoding="utf-8"))) if out.exists() else set()
    for x in _jsonl(data_dir / "rows.jsonl"):
        # A model is never handed a shortened text: those rows are left ungraded.
        if x["id"] in done or x["q_cut"] or x["thought_cut"]:
            continue
        r = ask_model(url, model, x["q"], x["thought"], think)
        with open(detail, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"id": x["id"], **r}, ensure_ascii=False) + "\n")
        if r["grade"]:
            with open(out, "a", encoding="utf-8") as fh:
                fh.write(f"{x['id']} {r['grade']}\n")
    print(f"graded {len(parse_grades(out.read_text(encoding='utf-8')))} rows")


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--root", default="C:/Nascence")
    b.add_argument("--out", required=True)
    s = sub.add_parser("score")
    s.add_argument("--data", required=True)
    s.add_argument("--grades", required=True)
    j = sub.add_parser("judge")
    for flag in ("--data", "--url", "--model", "--out"):
        j.add_argument(flag, required=True)
    j.add_argument("--du-is-down", action="store_true", required=True)
    j.add_argument("--think", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        build(Path(a.root), Path(a.out))
    elif a.cmd == "score":
        key = json.loads((Path(a.data) / "key.json").read_text(encoding="utf-8"))
        print(json.dumps(compare(key, parse_grades(Path(a.grades).read_text(encoding="utf-8-sig"))), indent=1))
    else:
        judge(Path(a.data), a.url, a.model, Path(a.out), a.think)


if __name__ == "__main__":
    main()
