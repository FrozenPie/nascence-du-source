"""Prong C of docs/staged/moe_seat_benchmark.md: a small executable coding bank.

Each task gives the model a prompt, takes the first fenced code block from the reply, appends a hidden test
harness and runs it in a subprocess (python or node, 20 s limit). pass@1 per task, with wall seconds and
token counts, against any OpenAI-compatible endpoint (llama-server, or a Du hub's /v1/chat/completions).

Screening only: 15 tasks cannot support a seat ruling (see the plan's "small banks" risk). Label results `inferred`.
The tasks are our own (no benchmark contamination) and include the shapes the code hand will ask for: small
pure functions, fix-the-bug, a script that prints, and mineflayer-style pure-logic JS (no network, no bot).

    python scripts/code_bench.py --base-url http://127.0.0.1:8080 --model NAME --out docs/lab/moe_bench/code_X.json
    python scripts/code_bench.py --list
"""
import argparse, json, os, re, subprocess, sys, tempfile, time, urllib.request

OLLAMA = False
OLLAMA_CTX = 8192
T = []  # (id, lang, prompt, tests)


def task(tid, lang, prompt, tests):
    T.append((tid, lang, prompt.strip(), tests.strip()))


task("py_parse_duration", "python",
     "Write a Python function `parse_duration(s)` that converts strings like '1h30m', '45s', '2d4h', '90m' into total seconds "
     "(units d,h,m,s; any order is allowed but each unit at most once). Raise ValueError on empty input, unknown units, "
     "a repeated unit, or a number with no unit. Return an int.",
     """
assert parse_duration('1h30m')==5400 and parse_duration('45s')==45 and parse_duration('2d4h')==187200 and parse_duration('90m')==5400
for bad in ['', '5', 'h', '1x', '1h1h', '1h30']:
    try: parse_duration(bad)
    except ValueError: pass
    else: raise AssertionError(bad)
""")
task("py_lru", "python",
     "Write a Python class `LRU` with `__init__(self, capacity)`, `get(key)` (returns None if missing, marks as recently used) and "
     "`put(key, value)` (evicts the least recently used item when over capacity). Both operations must be O(1). Capacity 0 stores nothing.",
     """
c=LRU(2); c.put('a',1); c.put('b',2); assert c.get('a')==1; c.put('c',3)
assert c.get('b') is None and c.get('a')==1 and c.get('c')==3
c.put('a',9); c.put('d',4); assert c.get('c') is None and c.get('a')==9
z=LRU(0); z.put('x',1); assert z.get('x') is None
""")
task("py_merge_intervals", "python",
     "Write `merge_intervals(iv)` taking a list of [start, end] pairs (unsorted, may touch or overlap, ends inclusive) and returning "
     "the merged list of [start, end] sorted by start. Touching intervals like [1,2] and [3,4] over integers do NOT merge; [1,3] and [3,4] do. Do not mutate the input.",
     """
a=[[8,10],[1,3],[2,6],[15,18],[17,20],[6,7]]; b=[list(x) for x in a]
assert merge_intervals(a)==[[1,7],[8,10],[15,20]] and a==b
assert merge_intervals([[1,2],[3,4]])==[[1,2],[3,4]] and merge_intervals([])==[] and merge_intervals([[1,3],[3,4]])==[[1,4]]
""")
task("py_fix_bug", "python",
     "This function should return the median of a list of numbers but is wrong. Return the corrected full function `median(xs)`; "
     "it must not mutate its input and must raise ValueError on an empty list.\n\n```python\ndef median(xs):\n    xs.sort()\n    n = len(xs)\n    return xs[n//2]\n```",
     """
a=[3,1,2,4]; assert median(a)==2.5 and a==[3,1,2,4] and median([5])==5 and median([2,1,3])==2
try: median([])
except ValueError: pass
else: raise AssertionError('empty')
""")
task("py_topo", "python",
     "Write `topo_order(deps)` where deps is a dict mapping a node to a list of nodes it depends on (those must come first). Return a list of all nodes "
     "(including ones that only appear as dependencies) in a valid order, ties broken alphabetically. Raise ValueError('cycle') if there is a cycle.",
     """
r=topo_order({'app':['lib','util'],'lib':['util'],'util':[]}); assert r==['util','lib','app']
assert topo_order({'b':['a']})==['a','b'] and topo_order({})==[]
try: topo_order({'a':['b'],'b':['a']})
except ValueError as e: assert 'cycle' in str(e)
else: raise AssertionError('cycle')
""")
task("py_wordfreq_script", "python",
     "Write a complete Python script that reads all of standard input, counts word frequencies case-insensitively where a word is a run of letters or apostrophes, "
     "and prints the top 3 as `word count` lines, most frequent first, ties alphabetical. Use only the standard library.",
     """
""")  # script task: tested by stdin below
task("py_json_path", "python",
     "Write `get_path(obj, path, default=None)` that fetches a value from nested dicts/lists using a dotted path like 'a.b.0.c' "
     "(digits index into lists, other parts are dict keys). Return `default` for any missing key, bad index or wrong type; never raise.",
     """
d={'a':{'b':[{'c':5},{'c':6}]},'k':None}
assert get_path(d,'a.b.1.c')==6 and get_path(d,'a.b.5.c','x')=='x' and get_path(d,'a.q',0)==0 and get_path(d,'k')is None
assert get_path(d,'a.b.c.d','z')=='z' and get_path([1,2],'1')==2 and get_path(5,'a','n')=='n'
""")
task("py_rate_limiter", "python",
     "Write a class `TokenBucket(rate, capacity, now=time.monotonic)` where `now` is an injectable clock function. `allow(n=1)` returns True and consumes n tokens "
     "if available, else False and consumes nothing. Tokens refill continuously at `rate` per second up to `capacity`, starting full.",
     """
t=[0.0]; b=TokenBucket(2,4,now=lambda:t[0])
assert b.allow(4) and not b.allow(1); t[0]=1.0; assert b.allow(2) and not b.allow(1)
t[0]=100.0; assert b.allow(4) and not b.allow(1) and not b.allow(5)
""")
task("py_regex_email", "python",
     "Write `extract_emails(text)` returning the list of distinct email addresses in `text` in order of first appearance, lowercased. "
     "An address is local@domain.tld where local may contain letters, digits, dots, plus, underscore, hyphen; trailing punctuation like '.' or ',' is not part of it.",
     """
s='Mail EMAIL, or EMAIL. Again bob.smith@example.com; bad@nodot and @no.com'
assert extract_emails(s)==['bob.smith@example.com','EMAIL'] and extract_emails('none')==[]
""")
task("js_inventory", "javascript",
     "Write a JavaScript function `craftable(inventory, recipes)` (CommonJS, `module.exports = { craftable }`). `inventory` is an object of item counts. "
     "`recipes` is an object mapping a product name to {needs: {item: count}, yields: number}. Return a sorted array of product names that can be crafted at least once "
     "from the inventory as it stands (no chaining of intermediate crafts).",
     """
const {craftable}=require('./sol.js'); const assert=require('assert');
const rec={stick:{needs:{plank:2},yields:4},pick:{needs:{stick:2,cobble:3},yields:1},torch:{needs:{stick:1,coal:1},yields:4}};
assert.deepStrictEqual(craftable({plank:2,stick:2,cobble:3,coal:0},rec),['pick','stick']);
assert.deepStrictEqual(craftable({},rec),[]); assert.deepStrictEqual(craftable({plank:1},rec),[]);
""")
task("js_pathfind", "javascript",
     "Write `shortestPath(grid, start, goal)` in JavaScript (CommonJS export). `grid` is an array of strings where '#' is a wall and '.' is open; start and goal are [row, col]. "
     "Move in 4 directions. Return the minimum number of steps, or -1 if unreachable (also -1 if start or goal is a wall).",
     """
const _m=require('./sol.js'); const shortestPath=_m.shortestPath||_m; const assert=require('assert');
assert.strictEqual(shortestPath(['...','.#.','...'],[0,0],[2,2]),4);
assert.strictEqual(shortestPath(['.#.','###','...'],[0,0],[2,2]),-1);
assert.strictEqual(shortestPath(['.#'],[0,0],[0,1]),-1); assert.strictEqual(shortestPath(['..'],[0,0],[0,0]),0);
""")
task("js_debounce", "javascript",
     "Write `debounce(fn, ms, timers)` in JavaScript (CommonJS export) where `timers` is an injectable object `{setTimeout, clearTimeout}` (use it instead of the globals). "
     "The returned function delays calling `fn` until `ms` have passed since the last call and passes the LAST call's arguments; it must also expose `.cancel()`.",
     """
const _m=require('./sol.js'); const debounce=_m.debounce||_m; const assert=require('assert');
let q=[],id=0; const timers={setTimeout:(f,ms)=>{q.push({id:++id,f,ms});return id},clearTimeout:(i)=>{q=q.filter(x=>x.id!==i)}};
let got=[]; const d=debounce((...a)=>got.push(a),50,timers);
d(1); d(2); d(3); assert.strictEqual(q.length,1); assert.strictEqual(q[0].ms,50); q.shift().f(); assert.deepStrictEqual(got,[[3]]);
d(9); assert.strictEqual(typeof d.cancel,'function'); d.cancel(); assert.strictEqual(q.length,0);
""")
task("js_fix_async", "javascript",
     "This function should run async `worker(item)` over all items with at most `limit` running at once and resolve to results in input order, but it is wrong. "
     "Return the corrected full function `mapLimit(items, limit, worker)` (CommonJS export).\n\n```javascript\nasync function mapLimit(items, limit, worker) {\n  const out = [];\n  for (const it of items) {\n    out.push(worker(it));\n  }\n  return Promise.all(out);\n}\nmodule.exports = { mapLimit };\n```",
     """
const {mapLimit}=require('./sol.js'); const assert=require('assert');
(async()=>{let cur=0,peak=0;
const r=await mapLimit([5,1,4,2,3],2,async x=>{cur++;peak=Math.max(peak,cur);await new Promise(r=>setTimeout(r,x*3));cur--;return x*10});
assert.deepStrictEqual(r,[50,10,40,20,30]); assert.ok(peak<=2&&peak>=1); assert.deepStrictEqual(await mapLimit([],3,async x=>x),[]);
})().catch(e=>{console.error(e);process.exit(1)});
""")
task("py_dataclass_state", "python",
     "Write a Python class `Inventory` with methods `add(item, n)`, `remove(item, n)` (raise ValueError if not enough; never go negative; remove the key when it reaches 0), "
     "`count(item)` (0 if absent) and `snapshot()` returning a plain dict copy. Reject n <= 0 with ValueError.",
     """
i=Inventory(); i.add('wood',3); i.add('wood',2); assert i.count('wood')==5 and i.count('x')==0
i.remove('wood',5); assert i.snapshot()=={}
for f in (lambda:i.remove('wood',1), lambda:i.add('x',0), lambda:i.add('x',-1)):
    try: f()
    except ValueError: pass
    else: raise AssertionError
s=i.snapshot(); s['k']=1; assert i.snapshot()=={}
""")
task("py_trace_output", "python",
     "What does the following Python print? Reply with a function `answer()` that returns the exact printed text as a string (including newlines), "
     "and nothing else of substance.\n\n```python\ndef f(xs, acc=[]):\n    for x in xs:\n        if x % 2: acc.append(x)\n    return acc\nprint(f([1,2,3]))\nprint(f([5]))\nprint(f([], [9]))\n```",
     """
assert answer().strip()=="[1, 3]\\n[1, 3, 5]\\n[9]"
""")

WORDFREQ_STDIN = "The cat and the hat. The CAT's hat; and a dog.\n"
WORDFREQ_OUT = "the 3\nand 2\nhat 2\n"


def extract_code(reply):
    m = re.findall(r"```(?:[a-zA-Z]*)\n(.*?)```", reply, re.S)
    return max(m, key=len) if m else reply


def run_task(tid, lang, code, tests):
    d = tempfile.mkdtemp(prefix="codebench_")
    if lang == "python":
        if tid == "py_wordfreq_script":
            open(os.path.join(d, "sol.py"), "w", encoding="utf-8").write(code)
            cmd, inp = [sys.executable, "-I", "sol.py"], WORDFREQ_STDIN
        else:
            open(os.path.join(d, "sol.py"), "w", encoding="utf-8").write("import time, re, collections, itertools, functools\n" + code + "\n" + tests + "\nprint('PASS')\n")
            cmd, inp = [sys.executable, "-I", "sol.py"], None
    else:
        open(os.path.join(d, "sol.js"), "w", encoding="utf-8").write(code)
        open(os.path.join(d, "test.js"), "w", encoding="utf-8").write(tests + "\nconsole.log('PASS');\n")
        cmd, inp = ["node", "test.js"], None
    try:
        p = subprocess.run(cmd, cwd=d, input=inp, capture_output=True, text=True, timeout=20)
    except subprocess.TimeoutExpired:
        return False, "timeout"
    out = p.stdout.strip()
    if tid == "py_wordfreq_script":
        return (p.returncode == 0 and out == WORDFREQ_OUT.strip()), (out or p.stderr)[-300:]
    return (p.returncode == 0 and out.endswith("PASS")), (p.stderr or out)[:400]


def call(base, model, prompt, max_tokens, timeout, think):
    sysmsg = "You are a careful programmer. Reply with one fenced code block containing the complete solution, then at most two sentences."
    body = {"model": model, "temperature": 0.0, "max_tokens": max_tokens,
            "messages": [{"role": "system", "content": sysmsg}, {"role": "user", "content": prompt}]}
    if OLLAMA:  # native /api/chat on an Ollama server; reply reshaped to the OpenAI layout the rest of the script reads
        ob = {"model": model, "messages": body["messages"], "stream": False, "keep_alive": "2m",
              "options": {"temperature": 0.0, "num_ctx": OLLAMA_CTX, "num_predict": max_tokens}}
        if think == "off":
            ob["think"] = False
        t0 = time.time()
        try:
            r = urllib.request.urlopen(urllib.request.Request(base.rstrip("/") + "/api/chat", json.dumps(ob).encode(), {"Content-Type": "application/json"}), timeout=timeout)
        except urllib.error.HTTPError as e:
            if "think" in ob and e.code == 400:  # model has no thinking switch
                ob.pop("think")
                r = urllib.request.urlopen(urllib.request.Request(base.rstrip("/") + "/api/chat", json.dumps(ob).encode(), {"Content-Type": "application/json"}), timeout=timeout)
            else:
                raise
        j = json.load(r); m = j.get("message", {})
        return {"choices": [{"message": {"content": m.get("content", ""), "reasoning_content": m.get("thinking", "")},
                             "finish_reason": "length" if j.get("done_reason") == "length" else "stop"}],
                "usage": {"prompt_tokens": j.get("prompt_eval_count"), "completion_tokens": j.get("eval_count")}}, time.time() - t0
    if think == "off":
        body["chat_template_kwargs"] = {"enable_thinking": False}
    req = urllib.request.Request(base.rstrip("/") + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        j = json.load(r)
    return j, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url"); ap.add_argument("--model", default="x"); ap.add_argument("--out")
    ap.add_argument("--max-tokens", type=int, default=2048); ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--think", choices=["default", "off"], default="default")
    ap.add_argument("--ollama", action="store_true", help="base-url is an Ollama server; use /api/chat")
    ap.add_argument("--ctx", type=int, default=8192)
    ap.add_argument("--only", default=""); ap.add_argument("--list", action="store_true"); ap.add_argument("--meta", default="{}")
    a = ap.parse_args()
    if a.list:
        for t in T: print(t[0], t[1])
        return
    global OLLAMA, OLLAMA_CTX
    OLLAMA, OLLAMA_CTX = a.ollama, a.ctx
    rows = []
    for tid, lang, prompt, tests in T:
        if a.only and a.only not in tid: continue
        try:
            j, wall = call(a.base_url, a.model, prompt, a.max_tokens, a.timeout, a.think)
            msg = j["choices"][0]["message"]; reply = msg.get("content") or ""
            usage = j.get("usage", {})
            code = extract_code(reply)
            ok, detail = run_task(tid, lang, code, tests)
            row = {"id": tid, "pass": ok, "wall_s": round(wall, 2), "prompt_tokens": usage.get("prompt_tokens"),
                   "completion_tokens": usage.get("completion_tokens"), "finish": j["choices"][0].get("finish_reason"),
                   "reasoning_chars": len(msg.get("reasoning_content") or ""), "detail": "" if ok else detail, "code": code[:3000]}
        except Exception as e:
            row = {"id": tid, "pass": False, "error": repr(e)[:200]}
        rows.append(row); print(tid, "PASS" if row["pass"] else "FAIL", row.get("wall_s"), flush=True)
    n = len(rows); p = sum(r["pass"] for r in rows)
    res = {"meta": json.loads(a.meta), "model": a.model, "think": a.think, "passed": p, "n": n,
           "label": "inferred (screening, 15-task bank)", "rows": rows}
    print(f"{p}/{n} passed")
    if a.out: json.dump(res, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
