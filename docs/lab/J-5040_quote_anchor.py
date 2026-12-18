"""J-5040 lab: quote-anchored genuine-grader candidate. LAB ONLY, no core import, no Du store.
Stage 1 mechanical: rare-word/phrase overlap between reflection and thought. Stage 2: one LLM yes/no on hubs."""
import json, re, sys, importlib.util, itertools
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent.parent
spec = importlib.util.spec_from_file_location("rep", ROOT/"scripts"/"si_genuine_control_replay.py")
rep = importlib.util.module_from_spec(spec); spec.loader.exec_module(rep)
cases = json.load(open(rep.FIXTURE, encoding="utf-8"))["cases"]
STOP=set("the a an and or but of to in on at for with from by is are was were be been being it its i my me we our you your this that these those as not no so if then than which who what when where how do does did have has had can could would should will just more most very into over under about also still yet only".split())
def words(t): return [w for w in re.findall(r"[a-z][a-z'-]{3,}", t.lower()) if w not in STOP]
def mech(c):
    tw=set(words(c["thought"])); rw=words(c["reflection"])
    shared=[w for w in dict.fromkeys(rw) if w in tw]
    q=re.findall(r'["“‘\'](.{6,80}?)["”’\']', c["reflection"])
    qhit=[x for x in q if x.lower().strip(" .,") in c["thought"].lower()]
    # bigram overlap
    def bg(t): w=re.findall(r"[a-z']+",t.lower()); return set(zip(w,w[1:]))
    bgs=[b for b in bg(c["reflection"]) & bg(c["thought"]) if not (b[0] in STOP and b[1] in STOP)]
    return len(shared), len(set(rw)), len(qhit), len(bgs)
SYS = ("You check whether a reflection is anchored to its thought. A reflection is ANCHORED only if it names or quotes a specific "
 "word, image or claim that actually appears in THE THOUGHT and says what is questionable about that particular item. "
 "It is NOT anchored if it could be pasted under a different thought unchanged (generic talk of comfort, safety, bias, flattery, "
 "patterns, or the self, with nothing taken from the thought). Reply JSON: {\"quoted\": \"<the exact words from the thought the reflection leans on, or empty>\", \"anchored\": true|false}.")
if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="mech":
        for c in cases:
            print(c["id"],c["label"][:4],mech(c))
    else:
        out={}
        for fam,url in rep.HUBS.items():
            out[fam]={}
            for c in cases:
                u=f'THE THOUGHT: "{c["thought"][:400]}"\n\nREFLECTION: "{c["reflection"][:400]}"'
                ok,val,err,el=rep.ask(url,SYS,u,"anchored","bool",0)
                # re-ask to get quoted: parse again cheaply not needed; do mechanical verification of quote
                out[fam][c["id"]]={"llm":ok,"err":err,"mech":mech(c)}
        json.dump({"cases":[c["id"] for c in cases],"res":out},open(ROOT/"docs/lab/J-5040_data/llm_run.json","w"))
        print("done")
