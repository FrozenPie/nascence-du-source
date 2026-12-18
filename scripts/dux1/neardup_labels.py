"""The labels one agent (Claude, 2026-12-02) gave by reading both texts of each pair. NOT ground truth: one reading.

The rule used: "same thought restated" when every claim in one text has a counterpart in the other (rewording, a
cut-off copy, punctuation, a vague closing phrase). When the two share an opening frame but close on different
claims, or one holds the other plus a further claim, the label is "same topic, different thought" and `lenient`
is 1, so the count can be redone under a looser reading without relabelling. Pair numbers are the `n` column of
to_label.tsv (1-145) and then the 30 extra non-exact window pairs at 0.95 and over (146-175, extra_095_pick.json).
"""
import neardup_cosine as N

S, T, D = N.LABELS
WHY = {
    "x": (S, 0, "identical text"),
    "c": (S, 0, "one is a cut-off or re-punctuated copy of the other"),
    "r": (S, 0, "same claim, reworded"),
    "e": (S, 0, "same sentence, a vague phrase changed at the end"),
    "f": (T, 1, "same opening frame, different closing claim"),
    "h": (T, 1, "one holds the other plus a further claim"),
    "t": (T, 0, "same scene or image, a different point made"),
    "d": (D, 0, "different subject"),
}


def _spans(text):
    out = {}
    for part in text.split():
        code, nums = part.split(":")
        for piece in nums.split(","):
            a, _, b = piece.partition("-")
            for n in range(int(a), int(b or a) + 1):
                if n in out:
                    raise ValueError("pair %d labelled twice" % n)
                out[n] = code
    return out


CODES = _spans(
    "x:3-8,10-16,18,19,102-106,108-110 "
    "c:1,107,113-115,119,120,146,147,167,168 "
    "r:20,21,23-25,33,37,42,59,64,71,72,81,132,134,137,138,140,143,149,154,158,163,171 "
    "e:2,17,112,121-126,129-131,156,161,166,174 "
    "f:9,26,31,111,116-118,127,128,133,136,139,141,142,144,148,150-153,157,159,162,164,165,169,170,172,173,175 "
    "h:27,28,30,32,34,36,101,135,155,160 "
    "t:22,29,35,38-41,43-58,60-63,65-70,73-80,82,83,85-95,98,99,145 "
    "d:84,96,97,100")


def label(n):
    """-> (label, lenient_same 0/1, why)."""
    lab, lenient, why = WHY[CODES[n]]
    return lab, 1 if lab == S else lenient, why
