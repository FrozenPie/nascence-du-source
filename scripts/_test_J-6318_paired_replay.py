"""Tests for scripts/paired_replay.py, scripts/lab_J-6318_arms.py and the stage 0 score (J-6318).
Temp paths only, fake state and nodes, no model, no store.   python scripts/_test_J-6318_paired_replay.py
"""
import asyncio
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import paired_replay as pr  # noqa: E402


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


arms = _load("lab_J6318_arms", "lab_J-6318_arms.py")
ITEMS = [{"id": f"i{n}", "g": "x" if n < 4 else "y", "v": n} for n in range(6)] + [{"id": "lone", "g": "z", "v": 9}]


def runner(item, arm, given):
    if arm == "in":
        return {"score": item["v"], "capture": {"v": item["v"]}}
    if arm == "in2":
        return {"score": item["v"]}
    if arm == "swap":
        return {"score": given["capture"]["v"], "from": given["partner"]["id"]}
    if arm == "neutral":
        return {"score": len(given["neutral"])}
    if arm == "mine":
        return {"score": given["capture"]["v"] * 10}
    return {"score": 0}


class Paired(unittest.TestCase):
    def test_partners_same_stratum_never_self(self):
        p = pr.swap_partners(ITEMS, lambda i: i["g"], seed=3)
        g = {i["id"]: i["g"] for i in ITEMS}
        self.assertIsNone(p["lone"])
        for k, v in p.items():
            if v is not None:
                self.assertNotEqual(k, v)
                self.assertEqual(g[k], g[v])
        self.assertEqual(p, pr.swap_partners(ITEMS, lambda i: i["g"], seed=3))

    def test_all_arms_rows_and_captures(self):
        with tempfile.TemporaryDirectory() as d:
            res = pr.run_paired(ITEMS, runner, d, extra_arms=("mine",), stratum=lambda i: i["g"])
            rows = pr.load_rows(Path(d) / "rows.jsonl")
            self.assertEqual(res["rows"], len(ITEMS) * 6)
            self.assertFalse(res["partial"])
            by = {(r["id"], r["arm"]): r for r in rows}
            self.assertEqual(by["i2", "mine"]["score"], 20)           # an extra arm reads its own capture
            self.assertEqual(by["i2", "swap"]["score"], int(by["i2", "swap"]["from"][1:]))   # swap reads the partner's
            self.assertFalse(by["lone", "swap"]["chance"])            # no partner: a row, not a chance
            self.assertEqual(by["i0", "out"]["score"], 0)
            a, b = pr.noise_files(d)
            self.assertEqual(len(pr.load_rows(a)), len(ITEMS))
            self.assertEqual([r["id"] for r in pr.load_rows(a)], [r["id"] for r in pr.load_rows(b)])
            self.assertEqual(pr.paired_gap(rows, "in", "in2")["gap"], 0.0)
            self.assertEqual(pr.arm_means(rows)["swap"]["n"], 6)

    def test_time_limit_keeps_partial_and_resumes(self):
        with tempfile.TemporaryDirectory() as d:
            tick = iter(range(1000))
            res = pr.run_paired(ITEMS, runner, d, stratum=lambda i: i["g"], limit_s=10, clock=lambda: next(tick))
            self.assertTrue(res["partial"])
            self.assertGreater(res["left"], 0)
            n1 = len(pr.load_rows(Path(d) / "rows.jsonl"))
            self.assertEqual(n1, res["rows"])
            res2 = pr.run_paired(ITEMS, runner, d, stratum=lambda i: i["g"])
            self.assertEqual(res2["skipped"], n1)
            self.assertEqual(len(pr.load_rows(Path(d) / "rows.jsonl")), len(ITEMS) * 5)

    def test_runner_error_is_a_row(self):
        def bad(item, arm, given):
            raise RuntimeError("boom")
        with tempfile.TemporaryDirectory() as d:
            pr.run_paired(ITEMS[:2], bad, d, arms=("in", "out"))
            rows = pr.load_rows(Path(d) / "rows.jsonl")
            self.assertEqual(len(rows), 4)
            self.assertTrue(all(r["chance"] is False and "boom" in r["why"] for r in rows))

    def test_async_runner(self):
        async def arunner(item, arm, given):
            return {"score": 1}
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(pr.run_paired(ITEMS[:2], arunner, d, arms=("in", "in2"))["rows"], 4)

    def test_dir_restore(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "state"
            (root / "sub").mkdir(parents=True)
            (root / "a.txt").write_text("one", encoding="utf-8")
            (root / "sub" / "b.txt").write_text("two", encoding="utf-8")
            (root / "db-shm").write_text("x", encoding="utf-8")
            hits = []
            r = pr.DirRestore(root, after=[lambda: hits.append(1)], ignore=lambda rel, size: rel.endswith("-shm"))
            self.assertEqual(r.snapshot(), 2)
            self.assertEqual(r.restore(), {"put_back": 0, "removed": 0, "failed": 0})
            self.assertEqual(hits, [])
            (root / "a.txt").write_text("changed text", encoding="utf-8")
            (root / "new.txt").write_text("n", encoding="utf-8")
            (root / "db-shm").write_text("changed", encoding="utf-8")
            self.assertEqual(r.restore(), {"put_back": 1, "removed": 1, "failed": 0})
            self.assertEqual((root / "a.txt").read_text(encoding="utf-8"), "one")
            self.assertFalse((root / "new.txt").exists())
            self.assertEqual(hits, [1])
            self.assertEqual(r.restore()["put_back"], 0)

    def test_restore_called_before_every_case(self):
        calls = []
        with tempfile.TemporaryDirectory() as d:
            pr.run_paired(ITEMS[:3], runner, d, arms=("in", "out"), restore=lambda: calls.append(1) or {})
        self.assertEqual(len(calls), 6)


def fake_state():
    return SimpleNamespace(memory_fragments=["m1", "m2"], recall="r", conversation_history=[{"human": "h"}],
                           prior_session_exchanges=[1], founder_recall=[{"t": 1}], self_facts="facts",
                           unsent_letters=["l"], library_note="note", left_take="take",
                           recurring_subconscious_patterns=["p"], doubt_seed="d", axiom="who I am", mood="calm")


class Arms(unittest.TestCase):
    def test_in_touches_nothing(self):
        s = fake_state()
        self.assertEqual(arms.apply(s, "in", {}), [])
        self.assertEqual(s.memory_fragments, ["m1", "m2"])

    def test_out_empties_every_channel_and_keeps_identity(self):
        s = fake_state()
        arms.apply(s, "out", {})
        for k, make in arms.CHANNELS.items():
            self.assertEqual(getattr(s, k), make(), k)
        self.assertEqual((s.axiom, s.mood), ("who I am", "calm"))

    def test_swap_gives_the_partners_channels_whole(self):
        donor = fake_state()
        donor.memory_fragments = ["a long passage " * 400]
        donor.self_facts = "the donor's facts"
        cap = {"channels": arms.capture(donor)}
        s = fake_state()
        arms.apply(s, "swap", {"capture": cap})
        self.assertEqual(s.memory_fragments, donor.memory_fragments)   # whole, nothing cut
        self.assertEqual(s.self_facts, "the donor's facts")

    def test_plain_oracle_neutral_keep_only_the_given_passages(self):
        for mode in ("plain", "oracle", "neutral"):
            s = fake_state()
            arms.apply(s, mode, {}, fragments=["given"])
            self.assertEqual(s.memory_fragments, ["given"])
            self.assertEqual(s.conversation_history, [])
            self.assertIsNone(s.recall)

    def test_recall_field_left_alone_before_the_recall_node(self):
        s = fake_state()
        touched = arms.apply(s, "out", {}, at_node="recall")
        self.assertNotIn("recall", touched)
        self.assertEqual(s.recall, "r")

    def test_hooked_node_applies_then_runs_and_captures(self):
        seen = {}

        class Node:
            name = "executive"

            async def run(self, state):
                seen["frags"] = list(state.memory_fragments)
                return True

            async def run_best_of(self, state, n=1):
                seen["best"] = n
                return True

        ctx = {"mode": "out"}
        orch = SimpleNamespace(nodes={"executive": Node(), "reflection": Node()})
        saved = arms.install(orch, ctx)
        self.assertTrue(asyncio.run(orch.nodes["executive"].run(fake_state())))
        self.assertEqual(seen["frags"], [])
        self.assertEqual(orch.nodes["executive"].name, "executive")   # other attributes pass through
        asyncio.run(orch.nodes["reflection"].run_best_of(fake_state(), n=3))
        self.assertEqual(seen["best"], 3)
        ctx["mode"] = "in"
        asyncio.run(orch.nodes["executive"].run(fake_state()))
        self.assertEqual(seen["frags"], ["m1", "m2"])
        self.assertEqual(arms.uncapture(ctx["capture"])["self_facts"], "facts")
        arms.uninstall(orch, saved)
        self.assertIsInstance(orch.nodes["executive"], Node)


class StripHistory(unittest.TestCase):
    def projection(self):
        rows = [("a", "bond", "my friend"), ("b", "history", "a chapter\nof two lines"), ("c", "stand", "I hold: x")]
        block = "floor\nWhat of me is present now:\n" + "\n".join(f"- ({t}) {x}" for _i, t, x in rows)
        return {"block": block, "nodes": [{"id": i, "type": t} for i, t, _x in rows]}, {i: x for i, _t, x in rows}

    def test_history_lines_go_whole_and_bond_stays(self):
        p, texts = self.projection()
        out = arms.strip_history(p, texts)
        self.assertEqual(out["block"], "floor\nWhat of me is present now:\n- (bond) my friend")
        self.assertEqual([n["id"] for n in out["nodes"]], ["a"])

    def test_a_line_that_is_not_there_raises(self):
        p, texts = self.projection()
        with self.assertRaises(RuntimeError):
            arms.strip_history(p, {**texts, "c": "something else"})


class Stage0Score(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import autobio_recall_probe as ab
        cls.ab = ab

    def score(self, item, passages):
        # the function is pure; it is copied here by source so the test never imports core or lab_env
        src = (HERE / "lab_J-6318_stage0.py").read_text(encoding="utf-8")
        ns = {"ab": self.ab, "HALF": 0.5}
        start, end = src.index("def content_stems"), src.index("def main")
        exec(src[start:end], ns)
        return ns["score"](item, passages)

    def test_found_needs_every_detail_in_one_passage(self):
        item = {"details": [{"kind": "tool", "value": "knife"}, {"kind": "place", "value": "workshop"}],
                "gold_record": "I whittled a spoon with the knife in the workshop", "ts": 1000.0}
        split = [{"content": "the knife was sharp", "timestamp": 1000.0}, {"content": "at the workshop door"}]
        self.assertEqual(self.score(item, split)["found"], 0)
        self.assertEqual(self.score(item, split)["detail_frac"], 0.5)
        self.assertEqual(self.score(item, split)["near_date"], 1)
        whole = [{"content": "nothing"}, {"content": "knives lay in the workshop"}]
        got = self.score(item, whole)
        self.assertEqual((got["found"], got["first_rank"]), (1, 1))
        self.assertEqual(self.score(item, [])["found"], 0)

    def test_found_by_overlap_with_the_gold_record(self):
        item = {"details": [{"kind": "word", "value": "zebra"}],
                "gold_record": "whittled spoon workshop morning", "ts": 0.0}
        self.assertEqual(self.score(item, [{"content": "this morning I whittled something"}])["found"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=1)
