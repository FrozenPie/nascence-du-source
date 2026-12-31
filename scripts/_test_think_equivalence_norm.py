"""J-6199: the think_equivalence normalisers, without running the harness. No core import, no data, no model."""
import sys, pathlib, uuid
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import think_equivalence as T

same = lambda a, b: T.scrub_text(a) == T.scrub_text(b)
# random short ids
assert same('{"episode_id": "ep_im_1790000000_a1b2c3"}', '{"episode_id": "ep_im_1790000000_ffee00"}')
assert same("ep_1790000000_123456", "ep_1790000000_abcdef")
assert same("library_0a1b2c3d t4_12345678 STORM_SURGE_1790000000_00ff00", "library_ffffffff t4_abcdef12 STORM_SURGE_1790000000_123abc")
# a different timestamp is still a difference
assert not same("ep_im_1790000000_a1b2c3", "ep_im_1790000400_a1b2c3")
# caller line numbers: a pure shift is not a difference, another caller is
assert same('"caller": "nodes.inner_monologue_node._think:4672"', '"caller": "nodes.inner_monologue_node._think:4718"')
assert same("by nodes.inner_monologue_node:12 and _think:9", "by nodes.inner_monologue_node:99 and _think:10")
assert not same("nodes.inner_monologue_node._think:4672", "nodes.inner_monologue_node._redirect_patch:4672")
assert T.scrub_text("meet at 12:30, ratio 3:1") == "meet at 12:30, ratio 3:1"
# counted uuid4: the same sequence in every process, distinct within one, a real version-4 uuid
a, b = T.counted_uuid4(), T.counted_uuid4()
x = [a(), a()]
assert x == [b(), b()] and x[0] != x[1] and x[0].version == 4 and isinstance(x[0], uuid.UUID)
print("think_equivalence normalisers: OK")
