"""J-5178 shared loader (lab, read-only). Reads a COPY of the DuX1 volumes folder; never touches data/."""
import base64, json, os, re, sqlite3
import numpy as np

STOP = set("""about above after again against also because been before being below between both cannot could does doing down
during each from further have having here herself himself into itself just more most myself once only other ought over
same should some such than that their theirs them themselves then there these they this those through under until very
were what when where which while whom will with would your yours yourself yourselves like feels feel something still
might maybe perhaps seems seem toward towards within without whose upon around across along every""".split())


def toks(s):
    return re.findall(r"[a-z][a-z']+", s.lower())


def content_toks(s):
    return [w for w in toks(s) if len(w) >= 5 and w not in STOP]


def render_obs(body):
    f = body.get("features") or {}
    parts = [str(body.get("action", ""))] + [str(v) for v in f.values()]
    return " ".join(p.replace("_", " ") for p in parts if p)


class Corpus:
    def __init__(self, folder):
        self.folder = folder
        self.text, self.ts, self.typ, self.emb = {}, {}, {}, {}
        self.hyp_obj = {}
        for vol in ("memory", "world"):
            with open(os.path.join(folder, vol + ".dux1"), encoding="utf-8") as fh:
                for line in fh:
                    if not line.startswith("{"):
                        continue
                    r = json.loads(line)
                    t = r.get("t")
                    b = r.get("body") or {}
                    rid = r.get("id")
                    if t == "EXPERIENCE/1":
                        self.text[rid] = b.get("content", ""); self.ts[rid] = b.get("timestamp"); self.typ[rid] = "frag"
                        e = b.get("embedding")
                        if isinstance(e, dict) and "$b64" in e:
                            v = np.frombuffer(base64.b64decode(e["$b64"]), dtype=np.float32).astype(np.float64)
                            n = np.linalg.norm(v)
                            if n > 0:
                                self.emb[rid] = v / n
                    elif t == "OBSERVATION/1":
                        self.text[rid] = render_obs(b); self.ts[rid] = b.get("timestamp"); self.typ[rid] = "obs"
                    elif t == "HYPOTHESIS/1":
                        self.text[rid] = b.get("hypothesis", ""); self.ts[rid] = b.get("timestamp"); self.typ[rid] = "hyp"
        db = sqlite3.connect("file:%s?mode=ro" % os.path.join(folder, "projection.sqlite").replace("\\", "/"), uri=True)
        self.edges = db.execute("SELECT src,dst,t,by FROM edge").fetchall()
        db.close()
        self.ids = sorted(self.text)
        self.ix = {r: i for i, r in enumerate(self.ids)}
