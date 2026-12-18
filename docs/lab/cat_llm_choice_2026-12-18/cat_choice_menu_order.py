"""Control for 'best first' 60/60: is it reading the score or taking the top item?"""
import json, random, re, sys, urllib.request
from pathlib import Path
exec(Path(__file__).with_name("cat_choice_menu.py").read_text(encoding="utf-8").split("rows = []")[0])

def run(label, menu_of):
    top = best_n = worst_n = 0
    for need, places, menu, overall, best, worst in trials:
        items = menu_of(places, overall)
        reply = ask(SYS_ONE, {"menu": items})
        m = re.search(r'"place"\s*:\s*"([^"]+)"', reply)
        pick = m.group(1) if m else None
        top += pick == items[0]["place"]; best_n += pick == best; worst_n += pick == worst
    print(f"{label:22s} first item {top}/60  best {best_n}/60  worst {worst_n}/60")

srt = lambda p, o, rev: sorted(p, key=lambda x: o[x], reverse=rev)
run("worst first", lambda p, o: [{"place": x, "score": o[x]} for x in srt(p, o, False)])
run("best first, no scores", lambda p, o: [{"place": x} for x in srt(p, o, True)])
run("scores on wrong rows", lambda p, o: [{"place": x, "score": s} for x, s in zip(srt(p, o, True), sorted(o.values()))])
