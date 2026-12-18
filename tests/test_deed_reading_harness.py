"""deed_reading harness: canned outputs only, no model call."""
import logging
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import deed_reading_harness as H  # noqa: E402


def test_pairs_oracle_passes_and_always_will_fails():
    truth = {t: w for _, t, w, _ in H.PAIRS}
    assert H.score_pairs(truth.get)["pass"]
    r = H.score_pairs(lambda t: "will")
    assert not r["pass"] and "p01b" in r["wrong"] and r["plain_correct"] == 8


def row(i, label, samples, ver=True, g=False, s4=False):
    return {"id": i, "label": label, "grammar_fired": g, "samples": samples, "verifier": ver, "stage4": s4}


def test_strata_curve_and_false_deeds():
    rows = [row(1, "WILL", [1] * 5, g=True), row(2, "WILL", [1, 1, 1, 0, 0]), row(3, "WILL", [0] * 5),
            row(4, "METAPHOR", [1, 1, 1, 1, 0], s4=True), row(5, "NEGATION", [0] * 5), row(6, "UNSURE", [1] * 5)]
    r = H.score_strata(rows)
    assert r["by_k"]["3/5"]["recall"] == round(2 / 3, 3) and r["by_k"]["5/5"]["recall"] == round(1 / 3, 3)
    assert r["by_k"]["4/5"]["false_deeds"] == 1 and r["by_k"]["5/5"]["false_deeds"] == 0
    assert r["false_deeds_by_stratum"] == {"METAPHOR": 1} and not r["T2_pass"]
    assert r["by_k"]["5/5"]["recall_vs_grammar"] == 1.0


def test_silent_safe_every_failure_falls_back(caplog):
    g = lambda t: {"deed": "grammar"}  # noqa: E731
    now = [0.0]

    def slow(t):
        now[0] += 10
        return {"deed": "new"}

    cases = [lambda t: 1 / 0, lambda t: {"deed": "x", "junk": 1} and "junk", lambda t: None, lambda t: {}, slow]
    with caplog.at_level(logging.WARNING, logger="deed_reading_harness"):
        for c in cases:
            assert H.silent_safe(c, g, clock=lambda: now[0])("x") == {"deed": "grammar"}
    assert len(caplog.records) == 5
    assert H.silent_safe(lambda t: {"deed": "new"}, g)("x") == {"deed": "new"}


def test_world_fact_scan():
    names = ["knife", "well", "carve", "lamp"]
    assert H.world_fact_hits("What do I mean to do with my hands?", names) == []
    assert H.world_fact_hits("Do I mean to Carve with the knife?", names) == ["carve", "knife"]
    assert H.world_fact_hits("a farewell", names) == []
