"""Plan matrix: one row per plan doc, many columns. Read-only on every source.

Mechanical columns come from the plan text, git and the ledgers. The judgement columns (area,
psychology category, loop stage, side-loop step) come from docs/reviews/plan_matrix_tags.tsv,
which is meant to be corrected by hand. Run: python scripts/plan_matrix.py
"""
import collections, csv, glob, html, json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
TAGS = "docs/reviews/plan_matrix_tags.tsv"
AREA = {"AFF": "affect and needs", "GOL": "goals and commitment", "MOT": "deeds and motor",
        "MEM": "memory", "KNW": "knowledge and grounding", "THT": "thought stream and attention",
        "SLP": "sleep and dream", "ID": "identity and self", "SOC": "social and founder",
        "SEN": "senses and perception", "WLD": "world content", "SCH": "school and skill",
        "MDL": "models, prompts and judges", "INS": "instruments and measurement",
        "INF": "code and process", "PGM": "indexes and overviews"}
PSY = {"NV": "Negative valence", "PV": "Positive valence", "AR": "Arousal and regulation",
       "SM": "Sensorimotor", "ATT": "Cognitive: attention", "PER": "Cognitive: perception",
       "DM": "Cognitive: declarative memory", "WM": "Cognitive: working memory",
       "LANG": "Cognitive: language", "CC": "Cognitive: control", "SOC": "Social processes",
       "SELF": "Social: self", "OTH": "Social: others"}
STAGE = ["", "1 need", "2 felt state", "3 appraisal", "4 aim born", "5 choosing", "6 holding",
         "7 remembering", "8 acting", "9 outcome", "10 learning", "11 conflict"]
STEP = {"H": "hook", "F": "frame", "K": "knowledge", "J": "judge", "A": "act", "R": "report back"}
HUBS = 8  # a file named by more than this share (%) of plans says little about overlap


def jsonl(path):
    rows = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        rows[r.get("id") or r.get("ref")] = r
    return rows


def last_dates():
    out = subprocess.run(["git", "log", "--format=@%cs", "--name-only", "--", "docs/plans", "docs/staged",
                          "docs/completed"], capture_output=True, text=True, encoding="utf-8").stdout
    dates, day = {}, ""
    for line in out.splitlines():
        if line.startswith("@"):
            day = line[1:]
        elif line:
            dates.setdefault(line, day)
    return dates


def main():
    docs = []
    for folder in ("plans", "staged", "completed"):
        for f in sorted(glob.glob(f"docs/{folder}/*.md")):
            f = f.replace("\\", "/")
            docs.append((os.path.basename(f)[:-3], folder, f, open(f, encoding="utf-8", errors="replace").read()))
    slugs = [d[0] for d in docs]
    cards, jobs, ideas, decs = (jsonl(p) for p in ("docs/estate_cards.jsonl", "docs/job_queue.jsonl",
                                                  "docs/ideas.jsonl", "docs/decisions.jsonl"))
    tags = {}
    for line in open(TAGS, encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            p = line.rstrip("\n").split("\t")
            tags[p[0]] = (p[1:] + ["-"] * 4)[:4]
    dates = last_dates()
    existing = {p.replace("\\", "/") for d in ("core", "nodes", "scripts", "lab")
                for p in glob.glob(f"{d}/**/*.py", recursive=True)}
    base = collections.defaultdict(list)
    for p in existing:
        base[os.path.basename(p)].append(p)

    links = {}
    for slug, _, _, text in docs:  # one pass per doc: a link is "slug.md" or "slug]("
        named = set(re.findall(r"(?<![\w-])([\w-]+)(?=\.md|\]\()", text))
        links[slug] = (named & set(slugs)) - {slug}
    rows = []
    for slug, folder, path, text in docs:
        files = set()
        for m in re.findall(r"(?:(?:core|nodes|scripts|lab)/[\w/]*?)?\b\w+\.py\b", text):
            if m in existing:
                files.add(m)
            elif "/" not in m and len(base.get(m, ())) == 1:
                files.add(base[m][0])
        state = re.search(r"```plan-state\s*\n(.*?)```", text, re.S)
        stage = re.search(r"^stage:\s*(\S+)", state.group(1), re.M) if state else None
        area, psych, loop, step = tags.get(slug, ["?", "-", "-", "-"])
        card = cards.get(slug) or {}
        heading = next((x.strip("# ").strip() for x in text.splitlines() if x.startswith("#")), slug)
        idea_ids = set(re.findall(r"\bI-\d{4}\b", text))
        idea_ids |= {k for k, v in ideas.items() if slug in (str(v.get("promoted_to")), str(v.get("plan")))}
        open_jobs = sorted(k for k, v in jobs.items() if v.get("plan") == slug and v.get("status") in ("open", "in_progress"))
        open_decs = sorted(k for k, v in decs.items() if v.get("plan") == slug and str(v.get("status")) == "open")
        rows.append({
            "plan": slug, "folder": folder, "path": path,
            "what": card.get("line") or heading,
            "state": "completed" if folder == "completed" else (stage.group(1) if stage else "no state block"),
            "area": AREA.get(area, area),
            "psychology": [PSY[p] for p in psych.split(",") if p in PSY],
            "loop_stage": [STAGE[int(n)] for n in loop.split(",") if n.isdigit()],
            "side_loop": [STEP[s] for s in step.split(",") if s in STEP],
            "files": sorted(files),
            "data": sorted(set(re.findall(r"\bdata/[\w/]+\.(?:jsonl|json|db)\b", text))),
            "flags": sorted(set(re.findall(r"\bNASCENCE_[A-Z0-9_]*[A-Z0-9]\b", text))),
            "ideas": sorted(idea_ids),
            "open_jobs": open_jobs, "open_decisions": open_decs,
            "links_to": sorted(links[slug]),
            "linked_from": sorted(o for o in slugs if slug in links[o]),
            "changed": dates.get(path, "not committed"),
        })

    use = collections.Counter(f for r in rows for f in r["files"])
    hubs = {f for f, n in use.items() if n * 100 > HUBS * len(rows)}
    live = [r for r in rows if r["folder"] != "completed"]
    pairs = []
    for i, a in enumerate(live):
        fa = set(a["files"]) - hubs
        for b in live[i + 1:]:
            fb = set(b["files"]) - hubs
            both = fa & fb
            if len(both) >= 3:
                pairs.append((round(len(both) / len(fa | fb), 2), len(both), a["plan"], b["plan"],
                              b["plan"] in a["links_to"] or a["plan"] in b["links_to"]))
    pairs.sort(reverse=True)

    with open("docs/reviews/plan_matrix.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(rows[0].keys())
        for r in rows:
            w.writerow(["; ".join(v) if isinstance(v, list) else v for v in r.values()])
    data = json.dumps({"rows": rows, "pairs": pairs, "hubs": sorted(hubs)}, ensure_ascii=False).replace("</", "<\\/")
    with open("docs/reviews/plan_matrix.html", "w", encoding="utf-8") as fh:
        fh.write(PAGE.replace("__DATA__", data))

    fill_masters(live)
    untagged = [r["plan"] for r in rows if r["area"] == "?"]
    print("rows", len(rows), "not completed", len(live), "untagged", len(untagged), untagged[:10])
    print("with files", sum(bool(r["files"]) for r in rows), "hubs", len(hubs), "pairs", len(pairs))
    print("area (not completed):", collections.Counter(r["area"] for r in live).most_common())
    print("stage (not completed):", sorted(collections.Counter(s for r in live for s in r["loop_stage"]).items()))
    for p in [p for p in pairs if not p[4]][:12]:
        print("  unlinked overlap", p[:4])


MASTERS = {"master_by_idea": "area", "master_by_psychology": "psychology"}


def fill_masters(rows):
    """Rewrite only the member blocks of the two master plans; each line shows the other master's view."""
    for slug, key in MASTERS.items():
        path = f"docs/staged/{slug}.md"
        if not os.path.exists(path):
            continue

        def block(m):
            out = []
            for r in rows:
                mine = r[key] if isinstance(r[key], list) else [r[key]]
                if r["plan"] in MASTERS or m.group(1) not in mine:
                    continue
                other = ", ".join(r["psychology"]) if key == "area" else r["area"]
                link = ("" if r["folder"] == "staged" else f"../{r['folder']}/") + r["plan"] + ".md"
                note = {"superseded": ", history only", "deferred": ", parked"}.get(r["state"], "")
                out.append(f"- [{r['plan']}]({link}) ({r['state']}{note}; {other or 'no psychological group'})")
            return f"<!-- members:{m.group(1)} -->\n" + "".join(x + "\n" for x in out) + "<!-- /members -->"

        text = open(path, encoding="utf-8").read()
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(re.sub(r"<!-- members:(.+?) -->.*?<!-- /members -->", block, text, flags=re.S))


PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Plan matrix</title><style>
:root{color-scheme:light dark}body{font:13px/1.4 system-ui,sans-serif;margin:14px}
select,input,button{font:inherit;margin:0 6px 6px 0;padding:2px}table{border-collapse:collapse;margin-bottom:18px}
th,td{border:1px solid #8886;padding:3px 6px;text-align:left;vertical-align:top}th{cursor:default}
td.n{text-align:right;cursor:pointer}small{opacity:.75}.tabs button.on{font-weight:700;text-decoration:underline}
</style></head><body>
<h2>Plan matrix</h2>
<p><small>Files, ideas, jobs, links and state are read from the repo. Area, psychology (RDoC-style), loop stage and
side-loop step are Claude's first sort from each plan's card line; correct them in plan_matrix_tags.tsv.</small></p>
<div class="tabs" id="tabs"></div><div id="filters"></div><div id="view"></div>
<script>
const D=__DATA__,$=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const DIMS={area:'Area',psychology:'Psychology',loop_stage:'Loop stage',side_loop:'Side-loop step',state:'State',folder:'Folder',files:'Code file',data:'Data store',flags:'Flag',ideas:'Idea'};
let tab='Plans',f={folder:'not completed'},q='',rowDim='area',colDim='psychology';
const vals=(r,k)=>Array.isArray(r[k])?(r[k].length?r[k]:['(none)']):[r[k]];
const all=k=>[...new Set(D.rows.flatMap(r=>vals(r,k)))].sort((a,b)=>a.localeCompare(b,undefined,{numeric:true}));
const match=r=>Object.entries(f).every(([k,v])=>!v||(v==='not completed'?r.folder!=='completed':vals(r,k).includes(v)))&&(!q||JSON.stringify(r).toLowerCase().includes(q));
const opt=(v,s)=>`<option${v===s?' selected':''}>${esc(v)}</option>`;
function filters(){$('filters').innerHTML=Object.entries(DIMS).map(([k,n])=>`<select data-k="${k}"><option value="">${n}: all</option>${(k==='folder'?['not completed']:[]).concat(all(k)).map(v=>opt(v,f[k])).join('')}</select>`).join('')+`<input id="q" placeholder="search" value="${esc(q)}"><button id="clear">clear</button>`;
 document.querySelectorAll('#filters select').forEach(s=>s.onchange=()=>{f[s.dataset.k]=s.value;draw()});
 $('q').oninput=e=>{q=e.target.value.toLowerCase();draw()};$('clear').onclick=()=>{f={};q='';filters();draw()}}
function draw(){const rows=D.rows.filter(match),V=$('view');
 $('tabs').innerHTML=['Plans','Matrix','Files','Overlaps'].map(t=>`<button class="${t===tab?'on':''}">${t}</button>`).join('');
 document.querySelectorAll('#tabs button').forEach(b=>b.onclick=()=>{tab=b.textContent;draw()});
 if(tab==='Plans'){const list=a=>a.length>5?`<details><summary>${a.length}</summary>${a.map(esc).join('<br>')}</details>`:a.map(esc).join('<br>');
  V.innerHTML=`<p>${rows.length} of ${D.rows.length}</p><table><tr>${['Plan','Area','Psychology','Stage','Step','State','Files','Ideas','Open jobs','Links out','Linked from','Changed'].map(h=>`<th>${h}</th>`).join('')}</tr>${rows.map(r=>`<tr><td><a href="../../${r.path}">${esc(r.plan)}</a><br><small>${esc(r.what)}</small></td><td>${esc(r.area)}</td><td>${list(r.psychology)}</td><td>${list(r.loop_stage)}</td><td>${list(r.side_loop)}</td><td>${esc(r.state)}</td><td>${list(r.files)}</td><td>${list(r.ideas)}</td><td>${list(r.open_jobs)}</td><td>${list(r.links_to)}</td><td>${list(r.linked_from)}</td><td>${esc(r.changed)}</td></tr>`).join('')}</table>`}
 if(tab==='Matrix'){const R=all(rowDim),C=all(colDim),n=(a,b)=>rows.filter(r=>vals(r,rowDim).includes(a)&&vals(r,colDim).includes(b)).length;
  const sel=(id,s)=>`<select id="${id}">${Object.entries(DIMS).map(([k,v])=>`<option value="${k}"${k===s?' selected':''}>${v}</option>`).join('')}</select>`;
  const cols=C.filter(c=>R.some(a=>n(a,c)));
  V.innerHTML=`Rows ${sel('rd',rowDim)} Columns ${sel('cd',colDim)}<p><small>Click a number to list those plans.</small></p><table><tr><th></th>${cols.map(c=>`<th>${esc(c)}</th>`).join('')}</tr>${R.filter(a=>cols.some(c=>n(a,c))).map(a=>`<tr><th>${esc(a)}</th>${cols.map(c=>{const k=n(a,c);return `<td class="n" data-a="${esc(a)}" data-b="${esc(c)}" style="background:rgba(70,130,220,${Math.min(k/12,.8)})">${k||''}</td>`}).join('')}</tr>`).join('')}</table>`;
  $('rd').onchange=e=>{rowDim=e.target.value;draw()};$('cd').onchange=e=>{colDim=e.target.value;draw()};
  V.querySelectorAll('td.n').forEach(t=>t.onclick=()=>{f[rowDim]=t.dataset.a;f[colDim]=t.dataset.b;tab='Plans';filters();draw()})}
 if(tab==='Files'){const m={};rows.forEach(r=>r.files.forEach(x=>(m[x]=m[x]||[]).push(r.plan)));
  V.innerHTML=`<table><tr><th>Code file</th><th>Plans</th><th></th></tr>${Object.entries(m).sort((a,b)=>b[1].length-a[1].length).map(([k,v])=>`<tr><td>${esc(k)}</td><td>${v.length}</td><td>${v.map(esc).join(', ')}</td></tr>`).join('')}</table>`}
 if(tab==='Overlaps'){const s=new Set(rows.map(r=>r.plan));
  V.innerHTML=`<p><small>Unfinished plans naming at least 3 of the same code files. Hub files named by many plans are ignored: ${D.hubs.map(esc).join(', ')}. Sharing files is a lead, not proof of the same job.</small></p><table><tr><th>Share</th><th>Files</th><th>Plan</th><th>Plan</th><th>Linked</th></tr>${D.pairs.filter(p=>s.has(p[2])||s.has(p[3])).map(p=>`<tr><td>${p[0]}</td><td>${p[1]}</td><td>${esc(p[2])}</td><td>${esc(p[3])}</td><td>${p[4]?'yes':'no'}</td></tr>`).join('')}</table>`}}
filters();draw();
</script></body></html>
"""

if __name__ == "__main__":
    main()
