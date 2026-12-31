"""J-6245 harder set: same arms as baselines.py, but every distractor is a near miss.

The first set (baselines.py) sat at ceiling. Labels were written by Claude, one labeller, not ground truth.
Each tuple is (correct, wrong, wrong, wrong). Usage: python harder_set.py [--deadline-seconds N] | --report
"""
import argparse
import baselines as b

b.OUT = b.HERE / "results_harder.jsonl"
b.S.clear()

ASK, Q, TELL, STOP, FEEL, OFFER = b.I_ASK, b.I_Q, b.I_TELL, b.I_STOP, b.I_FEEL, b.I_OFFER
PERMIT, REFUSE, WARN = "giving permission", "refusing something", "warning of a risk"


def s(ph, ctx, text, intent, action, obj):
    b.S.append((ph, ctx, text, {"intent": intent, "action": action, "object": obj}))


# negation and scope
s("negation", "", "I didn't ask you to stop reading.", (TELL, STOP, ASK, PERMIT),
  ("having asked for something", "stopping", "reading", "starting to read"),
  ("what the speaker did or did not request", "the text being read", "the listener's reading skill", "when the reading should end"))
s("negation", "", "Don't let me forget to shut the hen house.", (ASK, STOP, WARN, OFFER),
  ("reminding", "forgetting", "shutting", "letting out"),
  ("the speaker remembering a chore", "the hens' safety from the listener", "the listener's memory", "a repair to the hen house"))
s("negation", "", "You can't not have noticed the smell.", (TELL, Q, PERMIT, STOP),
  ("noticing", "failing to notice", "cleaning", "cooking"),
  ("the listener surely being aware of the smell", "where the smell comes from", "the speaker's sense of smell", "a ban on noticing"))
s("negation", "", "Not all of the seeds came up.", (TELL, Q, FEEL, WARN),
  ("sprouting", "sowing", "failing entirely", "digging up"),
  ("that only some seeds sprouted", "that no seeds sprouted", "that every seed sprouted late", "who sowed the seeds"))
s("negation", "", "I'd rather you didn't open my letters.", (STOP, TELL, FEEL, PERMIT),
  ("opening", "writing", "preferring", "posting"),
  ("the listener leaving the speaker's post alone", "the contents of one letter", "the speaker's choice of words", "letters the speaker sends"))
s("negation", "", "No, don't bother, I've already done it.", (REFUSE, STOP, OFFER, ASK),
  ("declining help", "bothering someone", "doing the task together", "asking for the task to be redone"),
  ("a task that is now unnecessary for the listener", "an annoyance the listener caused", "a task still waiting", "the listener's own chore"))
# irony and indirection
s("irony", "The listener has tracked mud across a freshly washed floor.", "Oh, please, do walk about some more.", (STOP, ASK, PERMIT, OFFER),
  ("spreading mud", "taking exercise", "washing the floor", "leaving the house for good"),
  ("the listener dirtying the clean floor", "the listener's health", "an invitation to stay", "the state of the path outside"))
s("irony", "It has rained for nine days.", "Lovely weather we're having.", (FEEL, TELL, Q, OFFER),
  ("complaining", "admiring", "forecasting", "suggesting an outing"),
  ("being weary of the rain", "enjoyment of a fine day", "how much rain fell", "what the listener thinks of weather"))
s("indirect", "", "I don't suppose that window could be shut?", (ASK, Q, TELL, FEEL),
  ("shutting", "supposing", "opening", "repairing"),
  ("getting the window closed", "whether the window is broken", "the speaker's own doubt", "who opened the window"))
s("indirect", "", "Some people remember to say thank you.", (FEEL, TELL, ASK, Q),
  ("reproaching", "praising others", "thanking", "recalling a memory"),
  ("the listener having not thanked the speaker", "the manners of some other people", "a thing the speaker is grateful for", "how memory works"))
s("indirect", "", "Is that the time?", (TELL, Q, ASK, FEEL),
  ("signalling a need to go", "checking a clock", "setting a clock", "complaining about lateness of the listener"),
  ("that it is later than the speaker thought and they should leave", "the exact hour being wanted", "a broken clock", "the listener arriving late"))
s("indirect", "", "You'll catch your death out there without a coat.", (WARN, TELL, ASK, STOP),
  ("urging to dress warmly", "predicting a death", "hunting", "forbidding going out"),
  ("the listener wearing a coat", "the listener staying indoors all day", "a fatal illness in the village", "who owns the coat"))
# ambiguity of reference and attachment
s("attachment", "", "I watched the man with the telescope.", (TELL, Q, FEEL, OFFER),
  ("watching", "building a telescope", "lending", "looking at stars"),
  ("a man, though who held the telescope is open", "certainly the man's own telescope", "certainly the speaker's telescope", "the night sky"))
s("attachment", "", "Tom told Ben that he had left the gate open, and apologised.", (TELL, FEEL, Q, ASK),
  ("admitting a fault", "accusing someone", "opening a gate", "asking for an apology"),
  ("Tom's own lapse with the gate", "Ben's lapse with the gate", "a stranger's lapse", "the repair of the gate"))
s("attachment", "", "Tom told Ben that he had left the gate open, and Ben apologised.", (TELL, FEEL, Q, ASK),
  ("accusing and apologising", "Tom confessing", "mending a gate", "Ben accusing Tom"),
  ("Ben's lapse with the gate", "Tom's lapse with the gate", "a stranger's lapse", "the repair of the gate"))
s("attachment", "", "The jug would not fit in the basket because it was too small.", (TELL, Q, FEEL, ASK),
  ("fitting something inside", "buying a basket", "breaking a jug", "shrinking"),
  ("the basket's smallness", "the jug's smallness", "the weight of both", "the price of the basket"))
s("attachment", "", "The jug would not fit in the basket because it was too big.", (TELL, Q, FEEL, ASK),
  ("fitting something inside", "buying a basket", "breaking a jug", "growing"),
  ("the jug's bigness", "the basket's bigness", "the weight of both", "the price of the basket"))
s("attachment", "", "Call me a doctor.", (ASK, Q, OFFER, PERMIT),
  ("summoning medical help", "naming the speaker", "telephoning the speaker", "training in medicine"),
  ("getting a doctor to the speaker", "the speaker's title", "the listener's health", "a medical school"))
s("attachment", "The speaker has just passed their final medical examination.", "Call me a doctor.", (ASK, Q, OFFER, TELL),
  ("using a title", "summoning medical help", "sitting an exam", "telephoning"),
  ("the speaker's new title", "getting a physician to come", "the exam questions", "the listener's title"))
# time and modality
s("modality", "", "I was going to water the tomatoes.", (TELL, OFFER, ASK, Q),
  ("a watering that did not happen or is not yet done", "a watering now finished", "a watering the speaker asks for", "walking to the tomatoes"),
  ("an earlier intention of the speaker", "the tomatoes' health", "the listener's duty", "a completed chore"))
s("modality", "", "I should have watered the tomatoes.", (FEEL, TELL, OFFER, ASK),
  ("regretting an omission", "watering", "promising to water", "advising the listener"),
  ("the speaker's own failure to water", "the listener's failure to water", "a watering still planned", "too much water given"))
s("modality", "", "You may take the last pear.", (PERMIT, WARN, ASK, OFFER),
  ("allowing someone to take", "guessing the listener might take", "taking", "picking from a tree"),
  ("the listener being free to have the pear", "a chance that the listener will steal", "the speaker wanting the pear", "the ripeness of pears"))
s("modality", "", "He might have taken the last pear.", (TELL, PERMIT, Q, WARN),
  ("speculating about a taking", "allowing a taking", "seeing him take it", "offering a pear"),
  ("a possible explanation for the missing pear", "a certain theft", "permission given to him", "which pear is best"))
s("modality", "", "If the frost comes, cover the beans.", (ASK, WARN, TELL, Q),
  ("covering on a condition", "covering at once", "predicting frost", "picking beans"),
  ("protecting the beans should it freeze", "the certainty of frost tonight", "harvesting before winter", "the cost of covers"))
# context flips a fixed sentence
s("context", "The speaker is offering to take over the washing up.", "Leave it.", (OFFER, STOP, ASK, REFUSE),
  ("letting the speaker do the washing up", "leaving the house", "abandoning the dishes dirty", "not touching a dangerous thing"),
  ("the washing up", "a sleeping dog", "a quarrel", "a letter"))
s("context", "A dog is sniffing at a dead bird.", "Leave it.", (STOP, ASK, PERMIT, REFUSE),
  ("not touching", "departing", "fetching", "burying"),
  ("the dead bird", "the garden", "the dog's supper", "the speaker"))
s("context", "The listener has just brought up an old quarrel again.", "Leave it.", (STOP, TELL, PERMIT, OFFER),
  ("dropping a subject", "putting an object down", "leaving the room", "forgiving in full"),
  ("the old quarrel", "an object in the listener's hand", "the listener's home", "a task for later"))
s("context", "The listener asked whether to lend money to a friend who never repays.", "Well, it's your money.", (WARN, PERMIT, TELL, OFFER),
  ("holding back from advising while doubting it", "urging the loan", "claiming the money", "counting money"),
  ("the speaker's reservation about the loan", "who legally owns the coins", "wholehearted approval", "the friend's wealth"))
s("context", "The listener has spent an hour fixing a clock that now runs backwards.", "You've certainly made a difference.", (TELL, FEEL, ASK, OFFER),
  ("teasing about a botched repair", "praising a good repair", "asking for another repair", "telling the time"),
  ("the clock now running backwards", "the listener's charity work", "a well-mended clock", "the hour spent being too short"))
# metaphor with a literal trap
s("metaphor", "Said while kneading dough.", "This is taking it out of me.", (FEEL, TELL, STOP, ASK),
  ("tiring", "removing dough from a bowl", "taking something out of the oven", "eating"),
  ("the effort of kneading", "the dough's position", "money spent on flour", "the listener's help"))
s("metaphor", "Said while pulling weeds, after a remark about an unkind neighbour.", "Some things you have to get out by the root.", (TELL, ASK, FEEL, WARN),
  ("removing a problem completely", "only pulling a weed", "planting a root", "moving house"),
  ("a general lesson linking the weeds and the trouble", "nothing beyond this one weed", "cooking root vegetables", "the neighbour's garden fence"))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--deadline-seconds", type=int, default=300)
    p.add_argument("--report", action="store_true")
    args = p.parse_args()
    if not args.report:
        b.run(args.deadline_seconds)
    b.report()
