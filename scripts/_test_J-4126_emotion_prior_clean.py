"""J-4126: flag-gated no-invented-feeling + cue markup cleanup (pure functions, no stores)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
from core.memory import store
from core.schema import AffectivePrior
from core import emotion_prior_clean as E
assert os.path.dirname(os.path.abspath(core.__file__)).startswith(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
fails = []
def check(c, m):
    print(("ok  " if c else "FAIL"), m)
    if not c: fails.append(m)
os.environ.pop("NASCENCE_EMOTION_PRIOR_CLEAN", None)
check(store._prior_primary(None, "fear") == "fear", "off: legacy fear default")
check(store._prior_primary("", "joy") == "joy", "off: legacy joy default")
cue = "[gist · episodic] [Active imagination] I am the seed of a thought"
check(store._prior_cue(cue) == cue, "off: cue untouched")
p = AffectivePrior(0.9, -0.5, 0.5, "", "episodic", "x")
check("(unease)" in p.note(), "off: unease stand-in kept")
os.environ["NASCENCE_EMOTION_PRIOR_CLEAN"] = "1"
check(store._prior_primary(None, "fear") == "", "on: no invented fear")
check(store._prior_primary("", "joy") == "", "on: no invented joy")
check(store._prior_primary("Trust", "fear") == "trust", "on: recorded primary kept")
check(store._prior_cue(cue) == "I am the seed of a thought", "on: markup stripped, text whole")
for src in ("[Travis said to me] stay", "[From 'Walden'] I went", "[My study note: 'X'] y", "[Looked up: 'Z'] z"):
    check(E.clean_cue(src) == src, "on: source label kept: " + src[:20])
check(E.clean_cue("[gist · self] [Travis said to me] stay") == "[Travis said to me] stay", "on: storage tag only")
check(E.clean_cue("[Active imagination]") == "[Active imagination]", "on: tag-only cue not emptied")
long = "word " * 80
check(E.clean_cue(long) == long.strip(), "on: long cue not cut")
n = p.note()
check("(" not in n.split("—")[0] and "unease" not in n, "on: note names no feeling")
check("(trust)" in AffectivePrior(0.9, 0.5, 0.5, "trust", "shadow", "x").note(), "on: real word still named")
sys.exit(1 if fails else 0)
