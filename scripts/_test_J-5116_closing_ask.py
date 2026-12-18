"""J-5116 (D-1093): the idle thought's conditional closing ask. Pure functions, no stores, no model calls.
Run: python scripts/_test_J-5116_closing_ask.py
"""
import sys, re
sys.path.insert(0, "C:/Nascence"); sys.path.insert(0, "C:/Nascence/docs/lab/J-5112_data"); sys.path.insert(0, "C:/Nascence/docs/lab/J-2887_data")
sys.stdout.reconfigure(encoding="utf-8")
from nodes.idle_thought import closing_ask as ca
import option_b as lab     # the exact strings replayed in F-5927
from core import condensed_thought as ct
fails = 0
def check(name, ok):
    global fails
    print(("PASS " if ok else "FAIL ") + name); fails += (not ok)

THREAD = ["You are MID-THREAD, and you are HOLDING it. The thread began: 'x'.", "Your current mood: even."]
QUEST = ["A question lingering in you: why do terns arc?", "Where you are: the shore."]
NEITHER = ["Where you are: the shore.", "Your current mood: even."]
SYS = ("One genuine, unforced thought, in the first person and present tense. I don't perform and I don't explain -- "
       "I just think. X thought: one first-person present-tense reflection (30-70 words). Y")
LEAD = "Your mind has wandered since you last spoke, and these passed through it on their own — none of them matters more than another:"

# flag OFF: nothing changes
ca.IDLE_ASK_CONDITIONAL = False
check("off: closing line is today's for thread/question/neither",
      all(ca.seed_part_closing_ask(p) == "What moves in you now? One quiet thought." for p in (THREAD, QUEST, NEITHER)))
check("off: system text unchanged", ca.ask_system_text(SYS) == SYS)
check("off: lead-in unchanged", ca.ask_lead_in(LEAD) == LEAD)

# flag ON: the tested strings
ca.IDLE_ASK_CONDITIONAL = True
check("on: thread ask equals the replayed string", "\n\n" + ca.seed_part_closing_ask(THREAD) == lab.TAIL_THREAD)
check("on: question ask equals the replayed string", "\n\n" + ca.seed_part_closing_ask(QUEST) == lab.TAIL_QUESTION)
check("on: neither stays quiet", ca.seed_part_closing_ask(NEITHER) == ca.QUIET_ASK)
check("on: a thread wins over a question", ca.seed_part_closing_ask(QUEST + THREAD) == ca.THREAD_ASK)
check("on: system swaps equal the replayed ones",
      [n for _, n in ca._SYSTEM_SWAPS] == [lab.NEW1, lab.NEW2, lab.NEW3] and [o for o, _ in ca._SYSTEM_SWAPS] == [lab.OLD1, lab.OLD2, lab.OLD3])
out = ca.ask_system_text(SYS)
check("on: system text swapped, nothing else touched",
      "don't explain" not in out and "present tense" not in out and "present-tense" not in out and out.endswith(" Y") and " X " in out)
check("on: lead-in clause removed, colon kept", ca.ask_lead_in(LEAD).endswith("on their own:"))
check("on: lab stand-in system text converts to the lab's option B text", ca.ask_system_text(lab.SYSTEM) == lab.SYSTEM_B)
check("bad input never raises", ca.seed_part_closing_ask(None) == ca.QUIET_ASK and ca.seed_part_closing_ask([None, 3]) == ca.QUIET_ASK
      and ca.ask_system_text(None) is None and ca.ask_lead_in(5) == 5 and ca.carrying(object()) == "neither")

# the LIVE source still holds the three sentences the swaps look for (adjacent literals joined)
src = open("C:/Nascence/nodes/inner_monologue_node.py", encoding="utf-8").read()
joined = re.sub(r'"\s*\n\s*(\+\s*)?"', "", src)
check("live system text holds all three sentences to swap", all(o in joined for o, _ in ca._SYSTEM_SWAPS))
from core import wandering as w
pool = w._LEAD_EXCHANGED + w._LEAD_UNSPOKEN
check("every lead-in variant is clean after the strip", all("matters more than another" not in ca.ask_lead_in(v) for v in pool)
      and sum("matters more than another" in v for v in pool) >= 2)

check("condensed_thought's copied closing lines equal the helper's", (ct._LIVE_TAIL,) + ct._LIVE_TAILS_D1093 == ca.ALL_ASKS)
# the twin prompt still finds the closing line, whichever it is
for name, ask in (("quiet", ca.QUIET_ASK), ("thread", ca.THREAD_ASK), ("question", ca.QUESTION_ASK)):
    _, usr = ct.build_prompts("sys", "head\n\nparts\n\n" + ask)
    check(f"twin prompt swaps the {name} closing line", ask not in usr and usr.endswith(ct.TWIN_ASK) and usr.count(ct.TWIN_ASK) == 1)
ca.IDLE_ASK_CONDITIONAL = False
print("ALL PASS" if not fails else f"{fails} FAILED"); sys.exit(1 if fails else 0)
