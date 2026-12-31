"""J-5038: single-word-signature titles must match the whole title phrase (flag NASCENCE_ESSAY_SHORT_TITLE_PHRASE).
Run: python scripts/_test_J-5038_short_title_phrase.py   (add --corpus to scan the live TAB files read-only)"""
import sys, re
import core
import core.essay_lesson as el

def check(flag):
    el.SHORT_TITLE_PHRASE = flag
    f = el._cites_this_book
    T = "The Life of the Bee"
    return {
        "own": f(T, "the life of the bee"),
        "own_noarticle": f(T, "life of the bee by maeterlinck"),
        "foreign": f(T, "the life of samuel johnson"),
        "foreign2": f(T, "life on the mississippi"),
        "multi_unchanged": f("Black Bar Stories", "black bar stories") and not f("Black Bar Stories", "blackwoods stories"),
        "trunc": f("The Natural History of the Birds of North America"[:50], "the natural history of the birds of north america x".replace(" x", "")),
    }

off, on = check(False), check(True)
assert off["foreign"] and off["foreign2"], off          # bug reproduced with flag off
assert on["own"] and on["own_noarticle"] and not on["foreign"] and not on["foreign2"], on
assert on["multi_unchanged"] and off["multi_unchanged"] and on["trunc"] == off["trunc"]
# 50-char cut title and a cut citation keep matching
long_t = "The Life of the Bee and Other Wonderful Pieces Here"
el.SHORT_TITLE_PHRASE = True
assert el._cites_title_phrase(long_t[:50], long_t.lower()) and el._cites_title_phrase(long_t, long_t[:40].lower())
assert not el._cites_title_phrase('The Life of the Bee', 'the life of the beetle')
print("OK off=%s on=%s" % (off, on))

if "--corpus" in sys.argv:   # read-only scan of the live Study dir
    from pathlib import Path
    SD = Path("C:/Nascence/data/Study")
    files = list(SD.glob("TAB_*.md")) + list(SD.glob("notes/*/TAB_*.md"))
    cites = []
    for p in files:
        m = re.search(r"on:\s*(.+?)\*", p.read_text(encoding="utf-8", errors="ignore")[:400])
        if m: cites.append(m.group(1).strip().lower())
    T = "The Life of the Bee"
    for flag in (False, True):
        el.SHORT_TITLE_PHRASE = flag
        print("flag", flag, "files", len(files), "cites", len(cites), "pass", sum(el._cites_this_book(T, c) for c in cites))
    el.SHORT_TITLE_PHRASE = True
    uniq = sorted(set(cites)); single = [c for c in uniq if len(el._title_signature(c)) == 1]
    bad = [c for c in single if not el._cites_this_book(c, c)]
    print("single-sig distinct titles", len(single), "self-miss", len(bad), bad[:5])
