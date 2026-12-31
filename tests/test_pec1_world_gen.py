"""PEC-1 Phase 0 world generator: same seed gives the same bytes, and the stream carries no answers."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "pec1"))
import world_gen  # noqa: E402


class WorldGenTest(unittest.TestCase):
    def test_same_seed_same_bytes(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            for x, y in zip(world_gen.write(7, Path(a)), world_gen.write(7, Path(b))):
                self.assertEqual(x.read_bytes(), y.read_bytes())

    def test_other_seed_differs(self):
        self.assertNotEqual(world_gen.generate(0)[0], world_gen.generate(1)[0])

    def test_properties_over_many_seeds(self):
        for seed in range(200):
            stream, truth = world_gen.generate(seed)
            steps = {s["step"]: s for s in truth["steps"]}
            self.assertEqual(sorted(steps), list(range(1, 11)), seed)
            self.assertIn(len(truth["places"]), (4, 5))
            text = json.dumps(stream)
            for leak in ('"A"', '"B"', '"C"', "true_entity", "belief"):
                self.assertNotIn(leak, text, seed)
            sightings = [r["obs"] for r in stream if r["kind"] == "sighting"]
            self.assertEqual(sorted(sightings), sorted(truth["final_true_entity"]), seed)

            hidden = steps[4]["sightings"][0]
            self.assertEqual(hidden["expected_belief"], world_gen.UNRESOLVED, seed)
            misled = steps[5]["sightings"][0]
            self.assertEqual((misled["true_entity"], misled["expected_belief"]), ("B", "A"), seed)
            self.assertNotIn("A", [s["true_entity"] for s in steps[6]["sightings"]], seed)
            self.assertEqual(steps[7]["sightings"][0]["true_entity"], "C", seed)
            self.assertEqual([s["expected_belief"] for s in steps[8]["sightings"]], ["A", "B"], seed)

            # the wrong call is what was believed up to step 8, the correction from step 9 on
            history = {h["step"]: h["beliefs"] for h in truth["belief_history"]}
            self.assertEqual(history[8][misled["obs"]], "A", seed)
            self.assertEqual(history[9][misled["obs"]], "B", seed)
            self.assertEqual(history[10], history[9], seed)
            self.assertEqual(history[10][hidden["obs"]], world_gen.UNRESOLVED, seed)
            self.assertEqual(stream[-1]["kind"], "restart", seed)


if __name__ == "__main__":
    unittest.main()
