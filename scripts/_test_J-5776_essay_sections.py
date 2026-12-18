"""J-5776 / D-1340: capstone essay written in several calls, nothing cut. Temp paths only, fake model."""
import asyncio
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import essay_lesson as el, essay_sections as es, essay_sources, flow_switch  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="J-5776_"))
flow_switch._SWITCH_F = TMP / "flow_switches.json"
el.CAPSTONE_GATE = False
fails = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


def switch(on):
    flow_switch._SWITCH_F.write_text('{"essay_sections": %s}' % ("true" if on else "false"), encoding="utf-8")
    flow_switch._reset_cache()


class Fake:
    def __init__(self, fail_on=()):
        self.calls, self.fail_on = [], fail_on

    async def __call__(self, urls, system, user, **kw):
        self.calls.append((system, user))
        if any(m in user for m in self.fail_on):
            raise RuntimeError("boom")
        n = len(self.calls)
        return {"thesis": "THESIS-X", "heading": "Head %d" % n,
                "section": "Section number %d says something long enough to be kept as a section of the essay." % n}


NOTES = [("- own%03d " % i) + "the bird field marks are set out here. " * 5 for i in range(120)]
PRIOR = [("- (pass 0) early%03d " % i) + "an earlier view of the birds. " * 4 for i in range(40)]
OTHER = [("- [from 'Other'] oth%03d " % i) + "another book on nests. " * 4 for i in range(10)]
HUGE = "- huge " + "x" * 9000 + " HUGE-END"
TEXT = ("\n".join(NOTES + [HUGE]) + essay_sources._HEADER + "\n".join(OTHER)
        + "\n\n── FROM AN EARLIER READING OF THIS BOOK (lower weight) ──\n" + "\n".join(PRIOR))

switch(True)
check(es.on(), "switch reads on from the temp file")
f = Fake()
essay = asyncio.run(el.compose(f, ["u"], "Birds", TEXT))
seen = "\n".join(u for _, u in f.calls)
check(all(n.strip() in seen for n in NOTES + PRIOR + OTHER + [HUGE]), "every note of every kind sent whole")
check(len(f.calls) > 5 and essay.count("## ") == len(f.calls) - 1, "one section per call (%d calls)" % len(f.calls))
cmp_calls = [u for _, u in f.calls if u.startswith("My notes from an EARLIER")]
check(bool(cmp_calls) and "## What I understood before" in essay, "earlier reading has its own comparison section")
check(not any("early000" in u for _, u in f.calls if u not in cmp_calls), "earlier notes only in comparison calls")
written = "\n".join(cmp_calls)
check(all("Section number %d says" % k in written for k in range(1, len(f.calls) - len(cmp_calls) + 1)),
      "every written section reaches a comparison call")
check("THESIS-X" in f.calls[1][0] and "Section number 1 says" in f.calls[1][0], "thesis and previous section carried")
check(el._PATHS["Birds"]["path"] == "section_calls" and el.essay_title_from("Birds", essay) == "THESIS-X",
      "path recorded, thesis titles the essay")

f = Fake(fail_on=("own060",))
essay = asyncio.run(el.compose(f, ["u"], "Birds", TEXT))
check(essay == "" and el._LAST_PATH["Birds"]["path"] == "none", "a section that will not form gives no essay")

switch(False)
check(not es.on(), "switch off")
f = Fake()
asyncio.run(el.compose(f, ["u"], "Birds", TEXT))
check(any("condense my study notes" in s for s, _ in f.calls), "off: the old map step runs as before")
check(el._PATHS["Birds"]["path"] != "section_calls", "off: old path")
print("FAILED %d" % len(fails) if fails else "ALL OK")
sys.exit(1 if fails else 0)
