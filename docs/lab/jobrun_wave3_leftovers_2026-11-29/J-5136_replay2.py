import sys, json, re, datetime, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "C:/Nascence")
import core
assert os.path.abspath(core.__file__).lower().startswith("c:\\nascence\\core"), core.__file__
sys.path.insert(1, "C:/Users/USER/.claude/skills/job-queue")
import lab_env
A = [json.loads(l) for l in open("C:/Nascence/data/conversational_action_log.jsonl", encoding="utf-8") if l.strip()]
F = [json.loads(l) for l in open("C:/Nascence/data/founder_conversation_log.jsonl", encoding="utf-8") if l.strip()]
Fd = {r.get("cycle_id"): r for r in F}
with lab_env.isolate(db="empty"):
    from core import conversational_action as ca, ambiguity_window as aw, literal_will as lw
    # 1. mismatches vs the log
    for i in (19, 31, 37, 39, 41):
        r = A[i]
        if "guard" not in r: continue
        text = Fd[r["cycle_id"]]["entity"].strip(); loc = r.get("location") or "study"
        leg = aw.resolve_pronoun_objects_legacy(text)
        c = [x for x in lw.classify(leg, "", location=loc) if x.get("verdict") == "DEED"]
        v, p = ca.guard(leg, c, loc)
        print("line", i + 1, "log:", [(x["family"], x["verdict"]) for x in r["guard"]], "| now:", [(x["family"], x["verdict"]) for x in v])
    # 2. row 40 anaphora
    r = A[39]; text = Fd[r["cycle_id"]]["entity"].strip()
    print("ROW40 anaphora:", aw.resolve_anaphora(text, aw.Window())[1])
    m = list(aw._PRON_OBJ.finditer(text))[0]
    before = text[:m.start()].lower()
    print("ROW40 seeds at", before.rfind("seeds"), "pron at", m.start(), "sentences between:", len(lw._sentences(text[before.rfind('seeds'):m.start()])))
    print("ROW40 human:", (Fd[r["cycle_id"]].get("human") or "")[:300])
    r = A[55]; print("ROW56 human:", (Fd[r["cycle_id"]].get("human") or "")[:400])
    # 3. every legacy substitution in ALL founder replies, with an agreement test
    n = dict(replies=len(F), with_sub=0, subs=0, agree=0, disagree=0, abstract_of=0)
    for r in F:
        text = (r.get("entity") or "").strip()
        subs = []
        for m in aw._PRON_OBJ.finditer(text):
            verb = m.group(2).lower()
            fam = next((s for s in lw._FAMILIES.values() if verb in s.get("verbs", ())), None)
            if not fam: continue
            objs = [o for o in fam.get("objects", ()) if " " not in o and o not in aw._PLACE_WORDS]
            before = text[:m.start()].lower()
            best = max(((before.rfind(o), o) for o in objs if re.search(r"\b" + re.escape(o) + r"\b", before)), default=None)
            if not best: continue
            pron = m.group(3).lower()
            agree = aw._is_plural(best[1]) == (pron == "them")
            tail = before[best[0]:best[0] + len(best[1]) + 25]
            ab = bool(re.match(re.escape(best[1]) + r"\s+of\s+\w+", tail))
            subs.append((m.group(0), best[1], agree, ab, tail))
        if subs:
            n["with_sub"] += 1
            for s in subs:
                n["subs"] += 1; n["agree" if s[2] else "disagree"] += 1; n["abstract_of"] += s[3]
                print(datetime.datetime.fromtimestamp(r["ts"]).strftime("%m-%d %H:%M"), s)
    print(json.dumps(n))
