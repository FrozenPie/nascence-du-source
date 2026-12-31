"""J-5579 tests: the frozen files match the builder, keys re-derive, the scorer behaves."""
import hashlib
import json
from collections import Counter

import build_bank as b
import score as s


def read(name):
    return (b.HERE / name).read_text(encoding="utf-8")


def test_frozen_files_match_builder_and_manifest():
    items, keys, used = b.build()
    assert read("items.jsonl") == b.dump(items)
    assert read("keys.jsonl") == b.dump(keys)
    for name, digest in json.loads(read("MANIFEST.json"))["sha256"].items():
        assert hashlib.sha256(read(name).encode()).hexdigest() == digest


def test_shape_and_balance():
    keys = list(s.load_keys().values())
    assert Counter(k["category"] for k in keys) == {"multi_step": 20, "belief_revision": 20, "source_evaluation": 20}
    for cat in {k["category"] for k in keys}:
        letters = Counter(k["key"] for k in keys if k["category"] == cat)
        assert set(letters) == {"A", "B", "C"} and max(letters.values()) <= 7
    prompts = [json.loads(line)["prompt"] for line in read("items.jsonl").splitlines()]
    assert len(set(prompts)) == 60


def test_keys_rederive_from_stored_spec():
    lit = lambda x: (x[0], x[1])
    rule = lambda r: (lit(r[0]), lit(r[1]))
    for k in s.load_keys().values():
        spec = k["spec"]
        if k["category"] == "multi_step":
            got = b.verdict([rule(r) for r in spec["rules"]], [lit(f) for f in spec["facts"]], spec["query"])
        elif k["category"] == "belief_revision":
            ranked = [(kind, rule(v) if kind == "rule" else lit(v)) for kind, v in spec["ranked"]]
            kept, _ = b.revise(ranked, lit(spec["new"]))
            got = b.verdict([v for t, v in kept if t == "rule"],
                            [v for t, v in kept if t == "fact"] + [lit(spec["new"])], spec["query"])
        else:
            got = b.source_verdict(spec["reports"])
        assert got == k["verdict"], k["item_id"]
        assert k["order"]["ABC".index(k["key"])] == got


def test_parse():
    assert s.parse("thinking\nANSWER: B") == "B"
    assert s.parse("**ANSWER: c**\n") == "C"
    assert s.parse("ANSWER: A\nno wait\nANSWER: B.") == "B"
    assert s.parse("ANSWER: A, B or C.") is None
    assert s.parse("I think B") is None


def test_mcnemar_threshold():
    assert s.mcnemar(7, 0) < 0.05 / 3 < s.mcnemar(6, 0)
    assert s.mcnemar(0, 0) == 1.0


def test_end_to_end():
    keys = s.load_keys()
    rows = [{"item_id": i, "arm": arm, "sample": n,
             "text": f"ANSWER: {k['key'] if arm == 'arm3' else 'A'}"}
            for i, k in keys.items() for arm in ("arm2", "arm3") for n in range(5)]
    correct, unparsed = s.score(rows, keys)
    out = s.compare(correct, keys, "arm3", "arm2")
    assert unparsed == {"arm2": 0, "arm3": 0}
    assert all(v["arm3"] == 20 and v["result"] == "arm3 beats arm2" for v in out.values())
    try:
        s.score(rows[:-1], keys)
    except ValueError:
        pass
    else:
        raise AssertionError("short cell accepted")
