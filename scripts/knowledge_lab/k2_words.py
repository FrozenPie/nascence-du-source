"""The ladders K2 and K3 use (plan docs/staged/knowledge.md section 2; confidence words D-1481, conviction words D-1478).

Rungs are numbers inside the lab; the words are what a reader (the founder, the label in K5) sees. A claim whose source
class is unknown reads UNWEIGHED. A claim a store marks as superseded or faded reads RELEASED. Neither is a rung.
"""

CONFIDENCE = ("I doubt this", "This may be so", "I think this is so", "I believe this is so",
              "I hold this to be so, though I could be wrong")
CONVICTION = ("I only note this", "I lean on this", "I stand by this", "I would not give this up lightly")
UNWEIGHED = "I have not weighed this yet"
RELEASED = "I no longer hold this"


def conf_words(rung, state=None):
    if state == "unweighed":
        return UNWEIGHED
    if state == "released":
        return RELEASED
    return CONFIDENCE[int(rung)]


def conv_words(rung, state=None):
    if state == "unweighed":
        return UNWEIGHED
    if state == "released":
        return RELEASED
    return CONVICTION[int(rung)]
