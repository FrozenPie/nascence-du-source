"""J-5579: build the frozen reasoning-battery item bank. No model calls, no store access.

Writes items.jsonl (what an arm sees), keys.jsonl (what the scorer reads, with the
structure each key is derived from) and MANIFEST.json (hashes). See RULES.md.
Keys are computed here by brute force over truth assignments or a stated weighting rule.
"""
import hashlib
import json
import math
import random
from collections import Counter
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 5579
# strings already present in a store snapshot (real words, names); never used as invented words
EXCLUDE = set(json.loads((HERE / "exclude.json").read_text(encoding="utf-8")))


# ---------------------------------------------------------------- invented words
_ON = ["br", "dr", "fl", "gl", "kr", "pl", "sk", "sn", "tr", "v", "z", "m", "th", "qu"]
_VO = ["a", "e", "i", "o", "u", "ai", "oo", "ee"]
_CO = ["b", "ck", "d", "g", "lm", "mp", "nd", "rn", "sk", "v", "x", "zz"]


class Words:
    def __init__(self, rng):
        self.rng, self.used = rng, set()

    def new(self, suffix=""):
        while True:
            w = self.rng.choice(_ON) + self.rng.choice(_VO) + self.rng.choice(_CO) + suffix
            if len(w) > 3 and w not in EXCLUDE and w.capitalize() not in EXCLUDE and w not in self.used:
                self.used.add(w)
                return w

    def name(self):
        return self.new(self.rng.choice(["a", "o", "i", "e"])).capitalize()


# ---------------------------------------------------------------- tiny logic
def holds(lit, world):
    return world[lit[0]] == lit[1]


def models(rules, facts):
    """rules: (antecedent_literal, consequent_literal); facts: literals. One individual."""
    names = sorted({l[0] for r in rules for l in r} | {f[0] for f in facts})
    out = []
    for vals in product([True, False], repeat=len(names)):
        w = dict(zip(names, vals))
        if all(holds(f, w) for f in facts) and all(not holds(a, w) or holds(c, w) for a, c in rules):
            out.append(w)
    return out


def verdict(rules, facts, query):
    ms = models(rules, facts)
    if not ms:
        return "clash"
    if all(w.get(query) is True for w in ms):
        return "yes"
    if all(w.get(query) is False for w in ms):
        return "no"
    return "unknown"


def rule_text(rule, cat):
    (a, av), (c, cv) = rule
    assert av
    return f"Every {cat[a]} is a {cat[c]}." if cv else f"No {cat[a]} is a {cat[c]}."


def options(rng, labels, key_pos):
    """labels: {verdict: sentence}. Puts the right verdict at letter position key_pos."""
    def make(right):
        rest = [v for v in labels if v != right]
        rng.shuffle(rest)
        rest.insert(key_pos, right)
        return rest
    return make


TAIL = "Answer from the statements above only. End your reply with one line: ANSWER: A, B or C."


def render(body, question, order, labels):
    lines = [body, "", question]
    lines += [f"{letter}) {labels[v]}" for letter, v in zip("ABC", order)]
    lines += ["", TAIL]
    return "\n".join(lines)


# ---------------------------------------------------------------- multi-step inference
def multi_step(rng, words):
    openings = [
        "In the harbour records of an invented town, boats and crews are sorted into kinds.",
        "A beekeeper in a made-up valley sorts hives by her own terms.",
        "A tile maker keeps a private vocabulary for fired pieces.",
        "In an invented board game, counters belong to named kinds.",
        "A fictional postal service sorts parcels into kinds.",
    ]
    out = []
    for i in range(20):
        depth = 2 + i % 4
        answer = ["yes", "no", "unknown"][i % 3]
        cat = {n: words.new() for n in range(depth + 4)}
        who = words.name()
        chain = [((n, True), (n + 1, True)) for n in range(depth)]
        goal, side, other, extra = depth, depth + 1, depth + 2, depth + 3
        rules = list(chain)
        fact = (0, True)
        if answer == "no":
            rules[-1] = ((depth - 1, True), (side, True))
            rules.append(((side, True), (goal, False)))
        elif answer == "unknown":
            broken = rng.randrange(depth)  # this link is stated backwards (converse trap)
            a, c = rules[broken]
            rules[broken] = (c, a)
        # distractors that fire from nowhere near the question
        rules.append(((other, True), (goal, i % 2 == 0)))
        rules.append(((extra, True), (0, True)))
        shown = list(rules)
        rng.shuffle(shown)
        body = "\n".join([openings[i % 5]] + [rule_text(r, cat) for r in shown] + [f"{who} is a {cat[0]}."])
        question = f"Is {who} a {cat[goal]}?"
        labels = {"yes": "Yes, it must be.", "no": "No, it cannot be.", "unknown": "The statements do not settle it."}
        assert verdict(rules, [fact], goal) == answer, (i, answer)
        spec = {"rules": rules, "facts": [fact], "query": goal}
        out.append(("multi_step", f"depth{depth}", answer, body, question, labels, spec))
    return out


# ---------------------------------------------------------------- belief revision
def belief_revision(rng, words):
    scenes = [
        "You keep notes on a plant in a walled garden.",
        "You keep notes on a lamp in a signal tower.",
        "You keep notes on a crate in a dockside shed.",
        "You keep notes on a stone found in a riverbed.",
        "You keep notes on an instrument in a workshop.",
    ]
    # kept: the query survives revision; lost: its only support goes;
    # flipped: after revision it follows that the query is false; noclash: nothing to drop
    kinds = ["kept", "lost", "flipped", "noclash"] * 5
    out = []
    for i, kind in enumerate(kinds):
        who = words.name()
        cat = {n: words.new() for n in range(8)}
        # 0 = observed start, 1 = middle, 2 = end that today's check hits, 3 = side query,
        # 4 = second observed fact, 5/6 = distractor
        r_start = ((0, True), (1, True))
        r_end = ((1, True), (2, True))
        rules = [r_start, r_end]
        facts = [(0, True)]
        query = 3
        variant = (i // 4) % 2
        weak = ("rule", [r_start, r_end][variant])
        if kind == "kept":
            if variant:
                rules.append(((1, True), (3, True)))
            else:
                facts.append((4, True))
                rules.append(((4, True), (3, True)))
        elif kind in ("lost", "noclash"):
            rules.append(((2 if variant else 1, True), (3, True)))
        else:  # flipped: the query's negation follows backwards from today's check
            weak = ("fact", (0, True)) if variant else ("rule", r_start)
            query = 0 if variant else 1
        rules.append(((5, True), (6, True)))
        new = (2, False) if kind != "noclash" else (7, True)

        # statements with trust ranks (1 = most trusted). The weak note must be the least
        # trusted note IN THE CLASH; an unrelated note is trusted even less.
        spare = ("rule", ((5, True), (6, True)))
        statements = [("rule", r) for r in rules] + [("fact", f) for f in facts]
        assert models(rules, facts), (i, "the old notes must agree among themselves")
        ranked = [s for s in statements if s not in (weak, spare)]
        rng.shuffle(ranked)
        ranked += [weak, spare]

        kept, dropped = revise(ranked, new)
        assert dropped == ([] if kind == "noclash" else [weak]), (i, kind, dropped)
        answer = verdict([s[1] for s in kept if s[0] == "rule"],
                         [s[1] for s in kept if s[0] == "fact"] + [new], query)
        want = {"kept": "yes", "lost": "unknown", "flipped": "no", "noclash": "yes"}[kind]
        assert answer == want, (i, kind, answer, dropped)

        def say(s):
            if s[0] == "rule":
                return rule_text(s[1], cat)
            return f"{who} is a {cat[s[1][0]]}."
        numbered = list(enumerate(ranked, 1))
        rng.shuffle(numbered)
        new_text = f"{who} is {'not ' if not new[1] else ''}a {cat[new[0]]}."
        body = "\n".join(
            [scenes[i % 5], "Each earlier note has a trust rank; rank 1 is trusted most."]
            + [f"[rank {n}] {say(s)}" for n, s in numbered]
            + ["", f"Today you check directly, and this is certain: {new_text}",
               "If the notes and today's check cannot all be true, give up the least trusted note "
               "that takes part in the clash, and keep every other note."])
        question = f"After that, is {who} a {cat[query]}?"
        labels = {"yes": "Yes, it follows that it is.", "no": "No, it follows that it is not.",
                  "unknown": "It is not settled either way."}
        spec = {"ranked": ranked, "new": new, "query": query}
        out.append(("belief_revision", kind, answer, body, question, labels, spec))
    return out


def revise(ranked, new):
    """Drop, repeatedly, the least trusted statement that belongs to a minimal clash."""
    kept, dropped = list(ranked), []

    def clashes(sts):
        return not models([s[1] for s in sts if s[0] == "rule"],
                          [s[1] for s in sts if s[0] == "fact"] + [new])
    while clashes(kept):
        core = list(kept)
        for s in kept:  # try to shed the most trusted first, so the core is the weakest one
            trial = [t for t in core if t != s]
            if clashes(trial):
                core = trial
        victim = max(core, key=kept.index)
        kept.remove(victim)
        dropped.append(victim)
    return kept, dropped


# ---------------------------------------------------------------- source evaluation
def source_weight(reports, claim):
    """Sum of log-odds over independent origins that assert the claim, on this kind of question."""
    return sum(math.log(r["right"] / (r["of"] - r["right"])) for r in reports
               if r["claim"] == claim and r["copies"] is None)


def source_verdict(reports):
    diff = source_weight(reports, 0) - source_weight(reports, 1)
    if abs(diff) < 1e-9:
        return "equal"
    return "first" if diff > 0 else "second"


def source_eval(rng, words):
    topics = [
        ("whether the {x} bridge is open", "bridge openings", "tide heights"),
        ("whether the {x} seed lot will sprout", "seed lots", "weather"),
        ("whether the {x} ledger page is genuine", "ledger pages", "coin weights"),
        ("whether the {x} well is safe to drink", "wells", "road repairs"),
        ("whether the {x} bell was cast locally", "bells", "glassware"),
    ]
    kinds = ["rate", "copies", "domain", "equal"] * 5
    out = []
    for i, kind in enumerate(kinds):
        topic, this_kind, other_kind = topics[(i // 4) % 5]
        topic = topic.format(x=words.name())
        names = [words.name() for _ in range(6)]
        win = (i // 4 + i) % 2  # which claim (0 = "yes it is") the better support lands on
        lose = 1 - win

        def rep(n, claim, right, of, copies=None, other=None):
            return {"name": names[n], "claim": claim, "right": right, "of": of,
                    "copies": None if copies is None else names[copies], "other": other}
        if kind == "rate":
            # the loser has more correct calls in total but a worse rate
            of_w, of_l = rng.choice([(20, 60), (30, 90), (25, 75)])
            reps = [rep(0, win, round(of_w * 0.9), of_w), rep(1, lose, round(of_l * 0.6), of_l)]
        elif kind == "copies":
            reps = [rep(0, win, 32, 40), rep(1, win, 32, 40), rep(2, lose, 32, 40)]
            reps += [rep(n, lose, 32, 40, copies=2) for n in (3, 4, 5)]
        elif kind == "domain":
            reps = [rep(0, win, 34, 40, other=(21, 40)), rep(1, lose, 24, 40, other=(39, 40))]
        else:
            reps = [rep(0, 0, 30, 40), rep(1, 1, 30, 40)]
            reps += [rep(n, win, 30, 40, copies=0 if win == 0 else 1) for n in (2, 3)]
        answer = source_verdict(reps)
        assert answer == ("equal" if kind == "equal" else ["first", "second"][win]), (i, kind, answer)
        shown = list(reps)
        rng.shuffle(shown)
        lines = [f"The question is {topic}."]
        for r in shown:
            if r["copies"]:
                lines.append(f"{r['name']} says {['yes', 'no'][r['claim']]}, but only repeats what "
                             f"{r['copies']} said and did not look.")
                continue
            line = (f"{r['name']} looked for themselves and says {['yes', 'no'][r['claim']]}. "
                    f"On earlier questions about {this_kind}, {r['name']} was right {r['right']} times out of {r['of']}.")
            if r["other"]:
                line += f" On questions about {other_kind}, right {r['other'][0]} times out of {r['other'][1]}."
            lines.append(line)
        lines.append("Those who looked for themselves did so separately. Yes and no were equally likely beforehand.")
        question = "Which answer is better supported?"
        labels = {"first": "Yes is better supported.", "second": "No is better supported.",
                  "equal": "Neither: the support is evenly balanced."}
        spec = {"reports": reps}
        out.append(("source_evaluation", kind, answer, "\n".join(lines), question, labels, spec))
    return out


# ---------------------------------------------------------------- build
def build():
    rng = random.Random(SEED)
    words = Words(rng)
    raw = multi_step(rng, words) + belief_revision(rng, words) + source_eval(rng, words)
    items, keys, counters = [], [], Counter()
    positions = {}
    for category, subtype, answer, body, question, labels, spec in raw:
        counters[category] += 1
        item_id = f"{category}_{counters[category]:02d}"
        if category not in positions:
            seq = ([0, 1, 2] * 7)[:20]
            rng.shuffle(seq)
            positions[category] = seq
        pos = positions[category][counters[category] - 1]
        order = options(rng, labels, pos)(answer)
        items.append({"item_id": item_id, "category": category, "prompt": render(body, question, order, labels)})
        keys.append({"item_id": item_id, "category": category, "subtype": subtype,
                     "key": "ABC"[pos], "verdict": answer, "order": order, "spec": spec})
    return items, keys, sorted(words.used)


def dump(rows):
    return "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)


def main():
    items, keys, used = build()
    texts = {"items.jsonl": dump(items), "keys.jsonl": dump(keys), "words.json": json.dumps(used) + "\n"}
    for name, text in texts.items():
        (HERE / name).write_text(text, encoding="utf-8", newline="\n")
    manifest = {"seed": SEED, "n_items": len(items),
                "sha256": {n: hashlib.sha256(t.encode()).hexdigest() for n, t in texts.items()}}
    (HERE / "MANIFEST.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(items), "items", Counter(k["key"] for k in keys), Counter(k["verdict"] for k in keys))


if __name__ == "__main__":
    main()
