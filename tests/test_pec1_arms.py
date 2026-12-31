"""PEC-1 Phase 1: three store arms and the scorer agree with the generator's truth. Temp folders, no model calls."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "pec1"))
import arms as A      # noqa: E402
import scorer as S    # noqa: E402

import pytest         # noqa: E402


@pytest.mark.parametrize("cls", A.ARMS)
@pytest.mark.parametrize("seed", [0, 1, 7])
def test_arm_matches_truth(cls, seed):
    r = S.score_arm(cls, seed)
    assert r["wrong_final_calls"] == [] and r["identity_continuity"] == 1.0
    assert r["correction_readable"] and r["unresolved_kept"] and r["restart_equal"]
    assert r["belief_as_of_step"] == 1.0
    assert r["cost_special_rules"] >= 1


def test_door_arm_pages_past_the_answer_bound():
    r = S.scale_cost(A.Dux1DoorStore, 15)     # 15 copies = 210 beliefs, more than one Door answer holds
    assert r["beliefs"] == 210


def test_scale_copies_do_not_collide():
    r = S.scale_cost(A.EventLogStore, 3)
    assert r["beliefs"] == 42
