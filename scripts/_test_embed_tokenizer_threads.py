"""Night arrivals' _embed_texts and the memory store's _embed share one tokenizer; run both at once, expect no failure."""
import sys, threading, logging
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.parent.as_posix())
from core.memory import store
from core import arrival_hook as ah
bad = []
class H(logging.Handler):
    def emit(self, r):
        if "Already borrowed" in r.getMessage(): bad.append(1)
logging.getLogger("nascence.memory").addHandler(H()); logging.getLogger().addHandler(H())
txt = [("word%d " % i) * 150 + "tail" for i in range(40)]
def a():
    for _ in range(3): ah._embed_texts(txt)
def b():
    for i in range(300): store._embed("a short fragment number %d about the shore" % i)
ts = [threading.Thread(target=a), threading.Thread(target=b)]
[t.start() for t in ts]; [t.join() for t in ts]
assert not bad, "Already borrowed x%d" % len(bad)
print("OK no tokenizer collisions")
