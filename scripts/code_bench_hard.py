"""Harder coding bank for the MoE seat benchmark (J-5034). Sibling of scripts/code_bench.py, same result JSON shape.

Why: Qwen3.6-35B scored 15/15 and Gemma 14/15 on the easy bank (docs/lab/moe_bench/NOTES_2026-11-22.md), so it no longer separates models.
These tasks are our own (no benchmark contamination), pass@1, and each one needs more than a single function:
  - multi-file   : the model must return several files that import each other;
  - edit         : existing files are shown in the prompt; the model returns the FULL edited file(s), and hidden tests check old
                   behaviour is kept as well as the new behaviour;
  - fix          : more than one bug in existing code.
The model replies with each file as a line `FILE: name.ext` followed by a fenced block. Existing files the model does not return are
kept as given (so an edit task may return only the file it changes). Hidden tests run as test.py in a temp dir, python or node, 30 s.

    python scripts/code_bench_hard.py --base-url http://127.0.0.1:8080 --model NAME --out docs/lab/moe_bench/codehard_X.json
    python scripts/code_bench_hard.py --list
    python scripts/code_bench_hard.py --selftest     # no model: harness check. Starting code must FAIL each test, reference solution must PASS.

Screening only (8 tasks cannot support a seat ruling); results are labelled `inferred`.
"""
import argparse, json, os, re, subprocess, sys, tempfile, time, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

H = []  # dict(id, lang, prompt, start{name:text}, tests, ref{name:text}, returns[names expected])


def htask(tid, lang, prompt, start, tests, ref, returns):
    H.append(dict(id=tid, lang=lang, prompt=prompt.strip(), start=start, tests=tests.strip(), ref=ref, returns=returns))


PRE_PY = "import sys, os\nsys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n"

# 1. edit one file: add retries, keep old behaviour -------------------------------------------------------------
htask("h_edit_retry", "python",
      "Edit `client.py`: `fetch` must now retry. Add keyword parameters `retries=0` (extra attempts after the first), `backoff=0.5` and `sleep=time.sleep`. "
      "Only `TransportError` is retried; any other exception propagates at once. Wait `backoff * 2**attempt_index` seconds (via the injected `sleep`) "
      "between attempts, never after the last one. If every attempt fails, raise the LAST TransportError. With the defaults, behaviour must be exactly as before. "
      "Return the full edited `client.py`.",
      {"client.py": """import time


class TransportError(Exception):
    pass


def fetch(url, transport):
    \"\"\"transport(url) -> str, may raise TransportError.\"\"\"
    return transport(url)
"""},
      """
from client import fetch, TransportError
calls=[]; slept=[]
def flaky(n):
    state={'i':0}
    def t(u):
        state['i']+=1; calls.append(u)
        if state['i']<=n: raise TransportError('e%d'%state['i'])
        return 'ok:'+u
    return t
assert fetch('a', flaky(0))=='ok:a'
try: fetch('a', flaky(1))
except TransportError: pass
else: raise AssertionError('no retry by default')
calls.clear()
assert fetch('b', flaky(2), retries=3, backoff=0.5, sleep=slept.append)=='ok:b' and len(calls)==3 and slept==[0.5,1.0]
slept.clear()
try: fetch('c', flaky(9), retries=2, backoff=1, sleep=slept.append)
except TransportError as e: assert str(e)=='e3' and slept==[1,2], (str(e), slept)
else: raise AssertionError('should raise')
def bad(u): raise KeyError(u)
slept.clear()
try: fetch('d', bad, retries=5, sleep=slept.append)
except KeyError: assert slept==[]
else: raise AssertionError('KeyError must propagate')
""",
      {"client.py": """import time


class TransportError(Exception):
    pass


def fetch(url, transport, retries=0, backoff=0.5, sleep=time.sleep):
    last = None
    for i in range(retries + 1):
        try:
            return transport(url)
        except TransportError as e:
            last = e
            if i < retries:
                sleep(backoff * 2 ** i)
    raise last
"""}, ["client.py"])

# 2. multi-file from scratch: tokenizer + evaluator ---------------------------------------------------------------
htask("h_multi_expr", "python",
      "Write two files. `tokens.py` defines `tokenize(s)` returning a list of tokens: numbers (int or float, as Python floats) and the one-character strings "
      "'+', '-', '*', '/', '(', ')'; whitespace is skipped; any other character raises ValueError. `calc.py` defines `evaluate(s)` that uses `tokens.tokenize` "
      "and returns the float value of the arithmetic expression with the usual precedence, left associativity, parentheses and unary minus (so '-2*-3' is 6.0, "
      "'2*-(1+1)' is -4.0). Division by zero raises ZeroDivisionError, an unbalanced or malformed expression raises ValueError. Do not use eval or ast.",
      {},
      """
from tokens import tokenize
from calc import evaluate
assert tokenize('1.5+ 2*(3)')==[1.5,'+',2.0,'*','(',3.0,')']
try: tokenize('2 $ 3')
except ValueError: pass
else: raise AssertionError
assert evaluate('1+2*3')==7.0 and evaluate('(1+2)*3')==9.0 and evaluate('-2*-3')==6.0 and evaluate('2*-(1+1)')==-4.0
assert evaluate('10/4-1')==1.5 and evaluate('8-3-2')==3.0 and evaluate('2*3/4')==1.5 and evaluate('  7 ')==7.0
for bad in ['', '1+', '(1+2', '1+2)', '*3', '1 2']:
    try: evaluate(bad)
    except ValueError: pass
    else: raise AssertionError(bad)
try: evaluate('1/(2-2)')
except ZeroDivisionError: pass
else: raise AssertionError('zdiv')
""",
      {"tokens.py": """def tokenize(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c.isspace():
            i += 1
        elif c in '+-*/()':
            out.append(c); i += 1
        elif c.isdigit() or c == '.':
            j = i
            while j < len(s) and (s[j].isdigit() or s[j] == '.'):
                j += 1
            out.append(float(s[i:j])); i = j
        else:
            raise ValueError(c)
    return out
""", "calc.py": """from tokens import tokenize


def evaluate(s):
    t = tokenize(s); pos = [0]

    def peek():
        return t[pos[0]] if pos[0] < len(t) else None

    def eat():
        pos[0] += 1; return t[pos[0] - 1]

    def expr():
        v = term()
        while peek() in ('+', '-'):
            op = eat(); r = term(); v = v + r if op == '+' else v - r
        return v

    def term():
        v = unary()
        while peek() in ('*', '/'):
            op = eat(); r = unary(); v = v * r if op == '*' else v / r
        return v

    def unary():
        if peek() == '-':
            eat(); return -unary()
        return atom()

    def atom():
        x = peek()
        if isinstance(x, float):
            return eat()
        if x == '(':
            eat(); v = expr()
            if peek() != ')':
                raise ValueError('paren')
            eat(); return v
        raise ValueError('unexpected')

    v = expr()
    if pos[0] != len(t):
        raise ValueError('trailing')
    return v
"""}, ["tokens.py", "calc.py"])

# 3. edit across two files: rename + deprecated alias ----------------------------------------------------------------
htask("h_edit_rename", "python",
      "Rename the function `area_of` to `area` in `geometry.py` and update every caller in `shapes.py`. Keep a deprecated alias `area_of` in `geometry.py` that still "
      "works but emits a `DeprecationWarning` (stacklevel 2) every time it is called. `shapes.py` itself must no longer call the deprecated name (so it emits no warning). "
      "Return both full files.",
      {"geometry.py": """def area_of(kind, *dims):
    if kind == 'rect':
        w, h = dims
        return w * h
    if kind == 'circle':
        (r,) = dims
        return 3.14159 * r * r
    raise ValueError(kind)
""", "shapes.py": """from geometry import area_of


class Shape:
    def __init__(self, kind, *dims):
        self.kind, self.dims = kind, dims

    def size(self):
        return area_of(self.kind, *self.dims)


def total(shapes):
    return sum(area_of(s.kind, *s.dims) for s in shapes)
"""},
      """
import warnings
import geometry, shapes
assert geometry.area('rect',2,3)==6 and abs(geometry.area('circle',1)-3.14159)<1e-9
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    assert shapes.Shape('rect',2,5).size()==10 and shapes.total([shapes.Shape('rect',1,1),shapes.Shape('circle',1)])>4
    assert not [x for x in w if issubclass(x.category, DeprecationWarning)], 'shapes still uses the old name'
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    assert geometry.area_of('rect',2,2)==4 and geometry.area_of('rect',3,3)==9
    d=[x for x in w if issubclass(x.category, DeprecationWarning)]
    assert len(d)==2, len(d)
try: geometry.area('tri',1)
except ValueError: pass
else: raise AssertionError
""",
      {"geometry.py": """import warnings


def area(kind, *dims):
    if kind == 'rect':
        w, h = dims
        return w * h
    if kind == 'circle':
        (r,) = dims
        return 3.14159 * r * r
    raise ValueError(kind)


def area_of(kind, *dims):
    warnings.warn('area_of is deprecated, use area', DeprecationWarning, stacklevel=2)
    return area(kind, *dims)
""", "shapes.py": """from geometry import area


class Shape:
    def __init__(self, kind, *dims):
        self.kind, self.dims = kind, dims

    def size(self):
        return area(self.kind, *self.dims)


def total(shapes):
    return sum(area(s.kind, *s.dims) for s in shapes)
"""}, ["geometry.py", "shapes.py"])

# 4. fix two bugs in existing code ---------------------------------------------------------------------------------
htask("h_fix_two_bugs", "python",
      "`window.py` has two separate bugs. `moving_avg(xs, k)` should return the list of averages over every full window of k consecutive items "
      "(so len(xs)-k+1 values; [] when k > len(xs); ValueError when k < 1), and `peak_gap(xs)` should return the largest absolute difference between two adjacent items "
      "(0 for fewer than two items). Do not change the signatures. Return the full corrected `window.py`.",
      {"window.py": """def moving_avg(xs, k):
    if k < 1:
        raise ValueError('k')
    out = []
    for i in range(len(xs) - k):
        out.append(sum(xs[i:i + k]) / k)
    return out


def peak_gap(xs):
    best = 0
    for i in range(1, len(xs)):
        best = max(best, xs[i] - xs[i - 1])
    return best
"""},
      """
from window import moving_avg, peak_gap
assert moving_avg([1,2,3,4],2)==[1.5,2.5,3.5] and moving_avg([4],1)==[4.0] and moving_avg([1,2],3)==[] and moving_avg([1,2,3],3)==[2.0]
try: moving_avg([1],0)
except ValueError: pass
else: raise AssertionError
assert peak_gap([1,5,2])==4 and peak_gap([5,1])==4 and peak_gap([3])==0 and peak_gap([])==0 and peak_gap([1,2,9,2])==7
""",
      {"window.py": """def moving_avg(xs, k):
    if k < 1:
        raise ValueError('k')
    return [sum(xs[i:i + k]) / k for i in range(len(xs) - k + 1)]


def peak_gap(xs):
    return max((abs(xs[i] - xs[i - 1]) for i in range(1, len(xs))), default=0)
"""}, ["window.py"])

# 5. edit: add TTL with injected clock to a store ----------------------------------------------------------------------
htask("h_edit_ttl", "python",
      "Edit `store.py`: `Store.__init__` gains an optional `clock=time.monotonic`. `set(key, value, ttl=None)` takes an optional ttl in seconds; an entry with a ttl "
      "expires when `clock() >= set_time + ttl`. `get`, `__contains__` and `keys()` must treat expired entries as absent (and may drop them). `keys()` returns a sorted list. "
      "A plain `set(key, value)` never expires and overwriting a key replaces its ttl (including with None). `Store()` and `get(key, default=None)` keep working as before. "
      "Return the full edited `store.py`.",
      {"store.py": """import time


class Store:
    def __init__(self):
        self._d = {}

    def set(self, key, value):
        self._d[key] = value

    def get(self, key, default=None):
        return self._d.get(key, default)

    def __contains__(self, key):
        return key in self._d

    def keys(self):
        return sorted(self._d)
"""},
      """
from store import Store
s=Store(); s.set('a',1); assert s.get('a')==1 and s.get('z','d')=='d' and 'a' in s and s.keys()==['a']
t=[0.0]; s=Store(clock=lambda:t[0])
s.set('x',1,ttl=10); s.set('y',2); s.set('z',3,ttl=5)
assert s.keys()==['x','y','z']; t[0]=5.0
assert s.get('z') is None and 'z' not in s and s.keys()==['x','y'] and s.get('x')==1
t[0]=9.99; assert 'x' in s; t[0]=10.0; assert 'x' not in s and s.get('x','gone')=='gone' and s.keys()==['y']
s.set('y',5,ttl=1); t[0]=11.0; assert s.get('y') is None
t[0]=20.0; s.set('w',1,ttl=1); s.set('w',2); t[0]=1000.0; assert s.get('w')==2
""",
      {"store.py": """import time


class Store:
    def __init__(self, clock=time.monotonic):
        self._d = {}
        self._clock = clock

    def set(self, key, value, ttl=None):
        self._d[key] = (value, None if ttl is None else self._clock() + ttl)

    def _live(self, key):
        e = self._d.get(key)
        if e is None:
            return None
        if e[1] is not None and self._clock() >= e[1]:
            del self._d[key]
            return None
        return e

    def get(self, key, default=None):
        e = self._live(key)
        return default if e is None else e[0]

    def __contains__(self, key):
        return self._live(key) is not None

    def keys(self):
        return sorted(k for k in list(self._d) if self._live(k) is not None)
"""}, ["store.py"])

# 6. multi-file: plugin registry with priorities, edit + new file ----------------------------------------------------------
htask("h_multi_registry", "python",
      "`registry.py` has a simple hook registry. Edit it so `register(name, priority=0)` as a decorator orders hooks of the same name by DESCENDING priority "
      "(equal priority keeps registration order), add `unregister(name, fn)` (returns True if removed, False if absent) and `run(name, value)` that passes `value` "
      "through each hook in order (each hook returns the new value) and returns the final value (unchanged if there are no hooks). Then write a new file `plugins.py` "
      "that imports `registry` and registers, for the name 'text': `strip_ws` (priority 10, strips the string), `shout` (priority 0, upper-cases it) and "
      "`exclaim` (priority -5, appends '!'). Return both files in full.",
      {"registry.py": """_hooks = {}


def register(name):
    def deco(fn):
        _hooks.setdefault(name, []).append(fn)
        return fn
    return deco


def hooks(name):
    return list(_hooks.get(name, []))
"""},
      """
import registry
from registry import register, unregister, run, hooks
import plugins
assert run('text','  hi ')=='HI!' and run('none',5)==5
order=[]
@register('o', priority=1)
def a(v): order.append('a'); return v
@register('o', priority=5)
def b(v): order.append('b'); return v
@register('o', priority=1)
def c(v): order.append('c'); return v
run('o',0); assert order==['b','a','c'], order
assert [f.__name__ for f in hooks('o')]==['b','a','c']
assert unregister('o', b) is True and unregister('o', b) is False and [f.__name__ for f in hooks('o')]==['a','c']
assert hasattr(plugins,'strip_ws') and hasattr(plugins,'shout') and hasattr(plugins,'exclaim')
@register('t')
def d(v): return v+1
assert run('t',1)==2
""",
      {"registry.py": """_hooks = {}


def register(name, priority=0):
    def deco(fn):
        lst = _hooks.setdefault(name, [])
        lst.append((priority, fn))
        lst.sort(key=lambda p: -p[0])
        return fn
    return deco


def hooks(name):
    return [f for _, f in _hooks.get(name, [])]


def unregister(name, fn):
    lst = _hooks.get(name, [])
    for i, (_, f) in enumerate(lst):
        if f is fn:
            del lst[i]
            return True
    return False


def run(name, value):
    for f in hooks(name):
        value = f(value)
    return value
""", "plugins.py": """from registry import register


@register('text', priority=10)
def strip_ws(s):
    return s.strip()


@register('text', priority=0)
def shout(s):
    return s.upper()


@register('text', priority=-5)
def exclaim(s):
    return s + '!'
"""}, ["registry.py", "plugins.py"])

# 7. edit a state-machine / migration chain -------------------------------------------------------------------------------
htask("h_edit_migrate", "python",
      "`migrate.py` upgrades saved documents. Add a version 3: a v2 document has `{'version': 2, 'name': str, 'tags': 'a,b,c'}` and v3 must have "
      "`{'version': 3, 'name': str, 'tags': ['a','b','c']}` (split on commas, strip each, drop empty parts; an empty or missing tags string gives []). "
      "`migrate(doc)` must still upgrade a v1 document all the way to v3 through the existing v1->v2 step, must not mutate its input, must return a v3 document unchanged "
      "(equal copy), and must raise ValueError for a version that is unknown or newer than 3. Return the full `migrate.py`.",
      {"migrate.py": """def _v1_to_v2(doc):
    d = dict(doc)
    d['version'] = 2
    d['name'] = d.pop('title', '')
    d.setdefault('tags', '')
    return d


STEPS = {1: _v1_to_v2}


def migrate(doc):
    d = dict(doc)
    while d.get('version') in STEPS:
        d = STEPS[d['version']](d)
    return d
"""},
      """
from migrate import migrate
v1={'version':1,'title':'T','tags':' x, ,y,'}; c=dict(v1)
assert migrate(v1)=={'version':3,'name':'T','tags':['x','y']} and v1==c
assert migrate({'version':2,'name':'N','tags':''})=={'version':3,'name':'N','tags':[]}
assert migrate({'version':2,'name':'N'})=={'version':3,'name':'N','tags':[]}
v3={'version':3,'name':'N','tags':['q']}; r=migrate(v3); assert r==v3
r['tags'].append('z'); assert v3['tags']==['q'], 'must not alias'
assert migrate({'version':1,'title':'A'})=={'version':3,'name':'A','tags':[]}
for bad in [{'version':4,'name':'x'},{'version':0},{'name':'x'}]:
    try: migrate(bad)
    except ValueError: pass
    else: raise AssertionError(bad)
""",
      {"migrate.py": """import copy


def _v1_to_v2(doc):
    d = dict(doc)
    d['version'] = 2
    d['name'] = d.pop('title', '')
    d.setdefault('tags', '')
    return d


def _v2_to_v3(doc):
    d = dict(doc)
    d['version'] = 3
    d['tags'] = [t.strip() for t in (d.get('tags') or '').split(',') if t.strip()]
    return d


STEPS = {1: _v1_to_v2, 2: _v2_to_v3}


def migrate(doc):
    d = copy.deepcopy(doc)
    if d.get('version') not in (1, 2, 3):
        raise ValueError('unknown version')
    while d['version'] in STEPS:
        d = STEPS[d['version']](d)
    return d
"""}, ["migrate.py"])

# 8. JavaScript multi-file: emitter edit + bus ------------------------------------------------------------------------------
htask("h_js_emitter_bus", "javascript",
      "`emitter.js` is a minimal event emitter (CommonJS). Edit it: add `once(name, fn)` (fires at most once) and `off(name, fn)` (removes one registration of fn; no error if absent), "
      "and make `emit` return the number of listeners called. Listeners added or removed while an emit is running must not change who is called in that emit. "
      "Then write `bus.js` exporting `createBus()`, which returns an object with `on(pattern, fn)`, `emit(name, payload)`: names are ':'-separated like 'user:login'; a pattern is "
      "either an exact name or ends with ':*' (matches any name that starts with that prefix and ':', at any depth, but not the bare prefix). `emit` calls matching listeners as "
      "`fn(payload, name)`, exact-name listeners first then wildcard ones in registration order, and returns how many were called. `bus.js` must be built on `emitter.js`. "
      "Return both full files.",
      {"emitter.js": """class Emitter {
  constructor() { this.map = {}; }
  on(name, fn) { (this.map[name] = this.map[name] || []).push(fn); return this; }
  emit(name, ...args) {
    for (const fn of this.map[name] || []) fn(...args);
  }
}
module.exports = { Emitter };
"""},
      """
const assert=require('assert'); const {Emitter}=require('./emitter.js'); const {createBus}=require('./bus.js');
const e=new Emitter(); let n=0; const f=()=>n++;
e.on('a',f); e.once('a',()=>n+=10);
assert.strictEqual(e.emit('a'),2); assert.strictEqual(n,11); assert.strictEqual(e.emit('a'),1); assert.strictEqual(n,12);
e.off('a',f); assert.strictEqual(e.emit('a'),0); e.off('a',f); assert.strictEqual(e.emit('zzz'),0);
const e2=new Emitter(); const log=[]; e2.on('x',()=>{log.push(1); e2.on('x',()=>log.push('late'));}); e2.on('x',()=>log.push(2));
assert.strictEqual(e2.emit('x'),2); assert.deepStrictEqual(log,[1,2]);
const b=createBus(); const got=[];
b.on('user:*',(p,nm)=>got.push(['w',nm,p])); b.on('user:login',(p,nm)=>got.push(['x',nm,p])); b.on('user',(p)=>got.push(['bare']));
assert.strictEqual(b.emit('user:login',7),2); assert.deepStrictEqual(got,[['x','user:login',7],['w','user:login',7]]);
got.length=0; assert.strictEqual(b.emit('user:a:b',1),1); assert.deepStrictEqual(got,[['w','user:a:b',1]]);
got.length=0; assert.strictEqual(b.emit('user',2),1); assert.deepStrictEqual(got,[['bare']]);
assert.strictEqual(b.emit('other:x'),0);
""",
      {"emitter.js": """class Emitter {
  constructor() { this.map = {}; }
  on(name, fn) { (this.map[name] = this.map[name] || []).push(fn); return this; }
  once(name, fn) {
    const w = (...a) => { this.off(name, w); fn(...a); };
    return this.on(name, w);
  }
  off(name, fn) {
    const l = this.map[name]; if (!l) return this;
    const i = l.indexOf(fn); if (i >= 0) this.map[name] = l.slice(0, i).concat(l.slice(i + 1));
    return this;
  }
  emit(name, ...args) {
    const l = (this.map[name] || []).slice();
    for (const fn of l) fn(...args);
    return l.length;
  }
}
module.exports = { Emitter };
""", "bus.js": """const { Emitter } = require('./emitter.js');
function createBus() {
  const exact = new Emitter(); const wild = [];
  return {
    on(pattern, fn) {
      if (pattern.endsWith(':*')) wild.push([pattern.slice(0, -1), fn]); else exact.on(pattern, fn);
    },
    emit(name, payload) {
      let n = exact.emit(name, payload, name);
      for (const [prefix, fn] of wild.slice()) if (name.startsWith(prefix)) { fn(payload, name); n++; }
      return n;
    },
  };
}
module.exports = { createBus };
"""}, ["emitter.js", "bus.js"])

SYS = ("You are a careful programmer. Existing files, if any, are shown in the task. Reply with every file you write or change in full, each as a line "
       "`FILE: name` immediately followed by one fenced code block. No other code blocks, then at most two sentences.")


def parse_files(reply):
    out = {}
    for m in re.finditer(r"(?:^|\n)[ \t]*(?:#+\s*)?\**(?:FILE|File|file)\**\s*:?\s*`?([\w./-]+)`?\**[ \t]*\n+```[^\n]*\n(.*?)```", reply, re.S):
        out[os.path.basename(m.group(1))] = m.group(2)
    if not out:  # info-string style: ```python path=foo.py  /  ```python foo.py
        for m in re.finditer(r"```[a-zA-Z]*[ \t]+(?:path=|file=|filename=)?([\w./-]+\.\w+)[ \t]*\n(.*?)```", reply, re.S):
            out[os.path.basename(m.group(1))] = m.group(2)
    return out


def full_prompt(t):
    p = t["prompt"]
    for name, text in t["start"].items():
        p += f"\n\nExisting `{name}`:\n```\n{text}```"
    return p


def run_task(t, files):
    """files: {name: text} returned by the model (or the reference). Missing starting files are kept as given."""
    d = tempfile.mkdtemp(prefix="codehard_")
    allf = dict(t["start"]); allf.update(files)
    for n, txt in allf.items():
        open(os.path.join(d, n), "w", encoding="utf-8").write(txt)
    if t["lang"] == "python":
        open(os.path.join(d, "test.py"), "w", encoding="utf-8").write(PRE_PY + t["tests"] + "\nprint('PASS')\n"); cmd = [sys.executable, "-E", "test.py"]
    else:
        open(os.path.join(d, "test.js"), "w", encoding="utf-8").write(t["tests"] + "\nconsole.log('PASS');\n"); cmd = ["node", "test.js"]
    try:
        p = subprocess.run(cmd, cwd=d, capture_output=True, text=True, timeout=30)
    except subprocess.TimeoutExpired:
        return False, "timeout"
    return (p.returncode == 0 and p.stdout.strip().endswith("PASS")), (p.stderr or p.stdout)[-500:]


def selftest():
    bad = 0
    for t in H:
        ok_ref, d1 = run_task(t, t["ref"])
        ok_start, _ = run_task(t, {})
        flag = ok_ref and not ok_start
        bad += not flag
        print(f"{t['id']:<20} ref={'PASS' if ok_ref else 'FAIL'} start={'PASS(!)' if ok_start else 'fail'} {'' if flag else d1}")
    print("selftest", "OK" if not bad else f"{bad} PROBLEM(S)")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url"); ap.add_argument("--model", default="x"); ap.add_argument("--out")
    ap.add_argument("--max-tokens", type=int, default=4096); ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--think", choices=["default", "off"], default="default")
    ap.add_argument("--ollama", action="store_true"); ap.add_argument("--ctx", type=int, default=8192)
    ap.add_argument("--only", default=""); ap.add_argument("--list", action="store_true"); ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--meta", default="{}")
    a = ap.parse_args()
    if a.list:
        for t in H: print(t["id"], t["lang"], "returns", ",".join(t["returns"]))
        return 0
    if a.selftest:
        return selftest()
    if not a.base_url:
        ap.error("--base-url is required")
    rows = []
    for t in H:
        if a.only and a.only not in t["id"]: continue
        try:
            j, wall = _call(a, SYS, full_prompt(t))
            msg = j["choices"][0]["message"]; reply = msg.get("content") or ""
            usage = j.get("usage", {})
            files = parse_files(reply)
            missing = [n for n in t["returns"] if n not in files]
            ok, detail = run_task(t, files)
            row = {"id": t["id"], "pass": ok, "wall_s": round(wall, 2), "prompt_tokens": usage.get("prompt_tokens"),
                   "completion_tokens": usage.get("completion_tokens"), "finish": j["choices"][0].get("finish_reason"),
                   "reasoning_chars": len(msg.get("reasoning_content") or ""), "files_returned": sorted(files), "files_missing": missing,
                   "detail": "" if ok else detail, "code": {k: v[:3000] for k, v in files.items()}}
        except Exception as e:
            row = {"id": t["id"], "pass": False, "error": repr(e)[:200]}
        rows.append(row); print(t["id"], "PASS" if row["pass"] else "FAIL", row.get("wall_s"), flush=True)
    n = len(rows); p = sum(r["pass"] for r in rows)
    res = {"meta": json.loads(a.meta), "model": a.model, "think": a.think, "passed": p, "n": n,
           "label": "inferred (screening, 8-task hard bank)", "rows": rows}
    print(f"{p}/{n} passed")
    if a.out: json.dump(res, open(a.out, "w"), indent=1)
    return 0


def _call(a, sysmsg, prompt):
    msgs = [{"role": "system", "content": sysmsg}, {"role": "user", "content": prompt}]
    t0 = time.time()
    if a.ollama:
        ob = {"model": a.model, "messages": msgs, "stream": False, "keep_alive": "2m",
              "options": {"temperature": 0.0, "num_ctx": a.ctx, "num_predict": a.max_tokens}}
        if a.think == "off": ob["think"] = False
        def post(o):
            return json.load(urllib.request.urlopen(urllib.request.Request(a.base_url.rstrip("/") + "/api/chat", json.dumps(o).encode(), {"Content-Type": "application/json"}), timeout=a.timeout))
        try:
            j = post(ob)
        except urllib.error.HTTPError as e:
            if "think" in ob and e.code == 400:
                ob.pop("think"); j = post(ob)
            else:
                raise
        m = j.get("message", {})
        return {"choices": [{"message": {"content": m.get("content", ""), "reasoning_content": m.get("thinking", "")},
                             "finish_reason": "length" if j.get("done_reason") == "length" else "stop"}],
                "usage": {"prompt_tokens": j.get("prompt_eval_count"), "completion_tokens": j.get("eval_count")}}, time.time() - t0
    body = {"model": a.model, "temperature": 0.0, "max_tokens": a.max_tokens, "messages": msgs}
    if a.think == "off": body["chat_template_kwargs"] = {"enable_thinking": False}
    req = urllib.request.Request(a.base_url.rstrip("/") + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=a.timeout) as r:
        j = json.load(r)
    return j, time.time() - t0


if __name__ == "__main__":
    sys.exit(main())
