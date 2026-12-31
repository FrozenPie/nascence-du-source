"""J-5003: ingress filters for F-5713 items 1, 2, 5. Flags default off; on, they only admit/reject."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
from core import ingress_filters as f, frontier

F = ("NASCENCE_INGRESS_DEDUP_POINTS", "NASCENCE_INGRESS_INTENTION_NOT_Q", "NASCENCE_INGRESS_TOUCH_NO_TAILS")
for k in F: os.environ.pop(k, None)
pts = ["the tide pulls the sand back toward the sea each hour"]
assert f.admit_thread_point(pts, pts[0])                      # off: admitted
assert f.admit_as_question("I want to step out to the raised bed", "intention")
assert f.admit_touch("Q: hi\nA: yo\nPerception: dull")
os.environ[F[0]] = "1"
assert not f.admit_thread_point(pts, pts[0])                  # exact
assert not f.admit_thread_point(pts, "The tide pulls the sand back toward the sea each hour.")   # jaccard
assert f.admit_thread_point(pts, "granite coatings form slowly over centuries of weather")
assert f.admit_thread_point([], "anything")
os.environ[F[1]] = "1"
assert not f.admit_as_question("I want to step out to the raised bed", "intention")
assert not f.admit_as_question("I'll go and look at the shelf again", "intention")
assert f.admit_as_question("I want to step out to the raised bed", "asked")      # only source=intention
assert f.admit_as_question("why do granite coatings form on the shore?", "intention")
assert not frontier.is_world_question("I want to step out to the raised bed", "intention")
assert frontier.is_world_question("I want to step out to the raised bed")        # old call shape unchanged
os.environ[F[2]] = "1"
assert not f.admit_touch("Q: hi\nA: yo\nPerception: dull")
assert f.admit_touch("A plain stored sentence about granite.")
print("J-5003 OK")
