"""J-6540: the five meeting rules and the asked-link drops, as pure functions. No model, no network, nothing written."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from nodes.idle_thought import after_thought_own_act_link as L   # noqa: E402

assert str(ROOT) in str(Path(L.__file__).resolve())
fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


# rule 1: a deed
check("1 asked row has a deed", L._has_deed(True, False))
check("1 a deed's answer has a deed", L._has_deed(False, True))
check("1 a scene that arrived has none", not L._has_deed(False, False))
check("1 row: scene refused", L._row_refusal("scene.shore", "The sea heaves.", False, False) == "1 no deed")
check("1 row: look kept", L._row_refusal("hand:look", "You look at the thyme.", True, False) == "")

# rule 2: no failed-deed line
check("2 told family", L._is_failed_deed("told", "anything at all"))
check("2 I could not", L._is_failed_deed("hand:fire", "I could not light the lamp here."))
check("2 I meant to", L._is_failed_deed("", "I meant to tend the bed; my hands were busy with the tool."))
check("2 the world's own refusal is not mine", not L._is_failed_deed("hand:fire", "There is no hearth here."))
check("2 row: told refused before rule 1", L._row_refusal("told", "I could not name it here.", False, False)
      == "2 failed-deed line")

# rule 3: no own words
look = ("You look at the thyme, set down among the beds. Looking closer: it looks fresh. You have looked at this "
        "before \u2014 249 times since 3 months ago; what you have noted so far: stage: flowering. What that adds up to "
        "is still yours to work out.")
check("3 read-back is taken out", L._world_part(look) == "You look at the thyme, set down among the beds. Looking "
      "closer: it looks fresh. ")
check("3 quoted first-person line is taken out",
      "weigh" not in L._world_part('The page reads: "I weigh the heavy silence." The fire is low.'))
check("3 a quoted line with no I stays", "Okay then" in L._world_part('A voice says: "Okay then, go on." The fire.'))
check("3 trail family", L._is_own_words("trail", "The book is on your desk in the study."))
check("3 hearing family", L._is_own_words("hearing", "anything said aloud"))
check("3 wake family", L._is_own_words("wake", "You wake with daylight full in the room."))
check("3 read-back sentence", L._is_own_words("hand:look", "You have looked at this before \u2014 5 times"))
check("3 noted so far", L._is_own_words("hand:look", "what you have noted so far: colour: white."))
check("3 quoted first person", L._is_own_words("hand:look", 'The note says: "I will come back to the tide."'))
check("3 a plain world line is not mine", not L._is_own_words("hand:look", "The web is there; the spider has drawn back."))
check("3 row: wake refused", L._row_refusal("wake", "You wake to grey light.", True, False) == "3 own words")

# rule 4: the world sentence is new
mem = {}
L._remember([{"ts": 1000.0, "family": "scene.shore", "text": "A seal-pup is hauled up on the dry shingle, watching you."},
             {"ts": 1200.0, "family": "scene.shore", "text": "A seal-pup is hauled up on the dry shingle, watching you."},
             {"ts": 5000.0, "family": "fragment_stamp", "text": "The spider sits in the rosemary web."}], mem)
w = L._words("The seal-pup is hauled up on the shingle, watching.")
check("4 near-same line an hour before the claim", L._seen_before(w, 1000.0 + 3600, mem))
check("4 not when it was seven hours before", not L._seen_before(w, 1000.0 + 7 * 3600 + 300, mem))
check("4 not when it came after the claim", not L._seen_before(w, 900.0, mem))
check("4 a different line is new", not L._seen_before(L._words("The cat takes a moth out of the air."), 4600.0, mem))
check("4 half-overlap is new", not L._seen_before(L._words("A seal-pup dives under the dark green weed bank."), 4600.0, mem))
check("4 stamp rows are not remembered", not L._seen_before(L._words("The spider sits in the rosemary web."), 6000.0, mem))
check("4 times ten minutes apart are one entry", [len(t) for t in mem.values()] == [1])
check("4 no claim time: pair refused", L._pair_refusal("hand:look", "The seal watches the shingle.",
      "A seal lies on the shingle.", None, {}) == "4 world line not new")

# rule 5: two shared content words
check("5 one shared word refused", not L._shares_two("the wind sighs", "The wind leans on you as you go."))
check("5 two shared words", L._shares_two("The spider's web holds the rosemary.", "The web is there; the spider has drawn back."))
check("5 pair order: rule 5 named", L._pair_refusal("hand:look", "the wind sighs", "The wind leans on you as you go.",
      50.0, {}) == "5 under two shared words")
check("pair passes all", L._pair_refusal("hand:look", "The bees hum over the thyme bed.",
      "The hum is there and the flowers move, but the bees themselves are gone round the far side.", 50.0, mem) == "")

# asked-link drops
check("refusal: no shelf", L._is_refusal("You put your question to the library \u2014 whether x \u2014 but the librarian could "
      "not find a shelf for that wording."))
check("refusal: nothing shows", L._is_refusal("Nothing shows itself; whatever is there keeps still."))
check("refusal: cannot see from", L._is_refusal("You cannot see the book from the garden."))
check("refusal: nothing here", L._is_refusal("There is nothing here to saw."))
check("refusal: no hearth here", L._is_refusal("There is no hearth here; you are down on the shore."))
check("a dry barrel is an answer", not L._is_refusal("You go to the barrel and turn the tap: a trickle, then nothing. "
      "The barrel is dry."))
pile = ("You put your question to the library \u2014 whether the tide speaks \u2014 and the librarian goes into the stacks "
        "and comes back with a short pile: 'Hedda Gabler' by Ibsen, Henrik; 'John Silence' by Blackwood, Algernon.")
check("library pile", L._is_library_pile(pile))
check("a look is not a pile", not L._is_library_pile("You look at the book 'A Room with a View', kept here on the shelf."))
check("general scene", L._is_general_scene("You look around the shore: shingle and rock, the cliff behind."))
check("general scene: eye goes round", L._is_general_scene("Your eye goes round the garden: the hill dropping to the sea."))
check("a look at one thing is not the scene", not L._is_general_scene("You look at the tide: the tide is right out."))
m = L._answer_for_match("'Curiosities of the Sky' lies open on the desk; the silence of the room. You look at 'The "
                        "Tragedy of Pudd'nhead Wilson' by Twain, Mark; the clock's hands are still. You have looked at "
                        "this before \u2014 3 times.")
check("titles and authors taken out", "Curiosities" not in m and "Pudd" not in m and "Twain" not in m)
check("the rest of the answer stays", "silence of the room" in m and "clock's hands are still" in m)
check("read-back taken out of the answer", "looked at this before" not in m)

print("FAILED: " + "; ".join(fails) if fails else "all passed")
sys.exit(1 if fails else 0)
