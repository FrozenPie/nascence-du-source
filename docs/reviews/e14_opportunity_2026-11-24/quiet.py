import re
CARRY = "You are MID-THREAD"
_MOOD = ("Your current mood", "Right now you are carrying")
_FAMILIES = ("No one has spoken", "Since you last spoke", "Your thoughts today", "Today's", "A question", "One of your own",
             "You have already begun", "Today your", "Still no one", "This is still open", "There is a question",
             "You have not been", "Already used", "From your own record", "On your record", "An open question", "Since the last words",
             "Your mind has wandered", "No one has spoken", "WHAT YOU", "YOU ANSWERED", "A MEMORY", "A recent dream",
             "Something from the night", "The last thing discussed", "You had been outside", "A question lingering")
def kind(p):
    if p.startswith(CARRY): return "carry"
    if "Where you are:" in p[:200] or p.startswith("Where you are"): return "scene"
    if p.startswith(_MOOD): return "mood"
    if p.startswith(_FAMILIES): return "strip"
    if len(p) <= 170 and "Travis" not in p and "?" not in p and "'" not in p and "\n" not in p: return "percept"
    return "strip"
def quiet(parts, with_carry):
    keep = {"scene", "mood", "percept"} | ({"carry"} if with_carry else set())
    return [p for p in parts if kind(p) in keep]
