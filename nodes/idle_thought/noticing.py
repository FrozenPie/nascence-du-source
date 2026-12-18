"""Order-like idle seed lines said as what is so (D-1357). Switch `idle_noticing`.

Each pair is (the order as the code writes it, the same matter as a first-person statement). Applied to the finished
seed parts and closing line, so the builders keep their own text and the switch undoes all of it. A deed word the code
reads back (OPEN THE BOOK, GO AND OBSERVE, WRITE, a practical's verb, "read it again") is still named, as what happens
if I say it, in the "say: X" form core/condensed_thought._INVITE_RE reads. The `act` field of the system text reaches
the same deeds without any set words.
"""
from __future__ import annotations

PAIRS = (
    # the held thread and the closing line
    ("Continue — go deeper, test a point you established, answer the open question, or push toward a conclusion. "
     "Do not restate; ADVANCE.",
     "The thread is not finished: there is further down to go, a point of mine still to test, the open question, a "
     "conclusion not yet reached. What I have already said is on the list above."),
    (" Continue this thread — build on what stands, go deeper, answer the open question, or carry it somewhere new. "
     "Do not restate it; move it forward.",
     " The thread is still open: what stands can be built on, there is further down to go, an open question, "
     "somewhere new it could lead. That sentence is already said."),
    ("If you would read ON, say: OPEN THE BOOK. Or let what you just read work on you — question it, connect it, "
     "doubt it.",
     "If I want to read on and I say: OPEN THE BOOK, it opens. What I just read is also here to question, connect "
     "or doubt."),
    ("Take the next step on your thread. Say where you now stand on it, and why. One thought.",
     "There is a next step on my thread. Where do I stand on it now, and why? One thought."),
    ("Stay with the question you are carrying. Say what you now think the answer is and why, or exactly what is "
     "still missing. One thought.",
     "The question I am carrying is still with me. What do I now think the answer is and why, or what exactly is "
     "still missing? One thought."),
    # overused openings (nodes/idle_thought/opener_diversity.py)
    ("Let this one begin some other way.", "This one can begin any way at all."),
    ("Start this one somewhere new.", "Somewhere new is open to this one."),
    ("Find a different first word for this one.", "Other first words are there for this one."),
    ("Let this one open differently.", "This one is free to open differently."),
    ("Begin this one elsewhere.", "This one has not begun yet."),
    # school
    ("Before anything else, set yourself some sums and work them carefully through.",
     "There are sums waiting to be set and worked through."),
    ("Work the exercises carefully: beats, intervals, scales, spellings. Sometimes you will write a small tune of "
     "your own.",
     "The exercises are there: beats, intervals, scales, spellings, and sometimes a small tune of my own."),
    ("This is your work right now, before anything else: open it and read on, attending to what it actually SAYS "
     "about the world — the facts, the places, the things themselves. To begin, make your thought: OPEN THE BOOK.",
     "This is the study period. What the book actually says about the world, the facts, the places, the things "
     "themselves, is in it. It opens if I say: OPEN THE BOOK."),
    ("Before anything else, go and LOOK at the world closely, ", "The world is there to be looked at closely, "),
    ("Before anything else, set yourself to write: take up a short, concrete task and write it plainly and well, "
     "every sentence about the world, not yourself.",
     "There is a short, concrete task to be written, plainly and well, every sentence about the world and not about "
     "me."),
    ("To begin, make your thought: ", "It starts if I say: "),
    # a stale loop
    ("set it down and OPEN THE BOOK instead of thinking.", "and the same ground is giving nothing new."),
    (" Make your thought exactly: OPEN THE BOOK.", " It opens if I say: OPEN THE BOOK."),
    ("Go DEEPER instead: what is the real QUESTION under this, the one you have not actually asked yet? Push past "
     "the feeling into a genuine inquiry -- tie it to something you have read, or ask what would truly settle it -- "
     "and follow THAT one real step forward. Develop the thought; do not just repeat it.",
     "Under this there is a question I have not actually asked yet, something I have read that it ties to, and "
     "something that would truly settle it."),
    ("Set it down, and turn cleanly to ", "Also within reach: "),
    (" Not one more word about what you have been circling.", ""),
    ("\". Chase THAT instead.", "\"."),
    (" -- turn it over; think what you would write back to them.", ", not yet answered."),
    ("Get OUT of your head and DO something, somewhere else: out to the garden or down to the shore, write to one "
     "of your friends, or work with your hands. Let your thought be a MOVE, not another idea.",
     "There are other things to do: the garden or the shore, a letter to a friend, work with my hands."),
    ("You must get AWAY from it now: physically change what you are doing. Go OUTSIDE, or open a wholly different "
     "book, or write a letter to a friend. Make your very next thought a concrete action away from here.",
     "Outside is there, and a wholly different book, and a letter to a friend, all away from here."),
    # feeling, questions, stands
    ("Before you make any meaning of it or turn it toward the good, say plainly what it is. You are allowed to "
     "simply feel it; you do not have to make it into wisdom.",
     "It has not been named or made into anything yet. It can simply be felt; it does not have to become wisdom."),
    ("Let it colour how you think — not what is true.", "It colours how I think, not what is true."),
    ("If it does, say so plainly in your own words.", "If it does, that is something I can say."),
    ("It is yours — follow it, read toward it, or let it lie.",
     "It is mine: I can follow it, read toward it, or let it lie."),
    ("Chase it, read into it, or leave it for now — it is yours either way.",
     "I can chase it, read into it, or leave it for now — it is mine either way."),
    ("Turn to it if it pulls you, or let it rest.", "It is there if it pulls me, and it can also rest."),
)


def seed_part_noticing(part: str) -> str:
    try:
        for order, statement in PAIRS:
            if order in part:
                part = part.replace(order, statement)
        return part
    except Exception:
        return part
