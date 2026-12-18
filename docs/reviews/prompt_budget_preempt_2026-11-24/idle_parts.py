"""Part-type classifier for the idle-thought seed parts (labels = opening words; see core/prompt_budget.py _LABEL_CHARS=48)."""
import re
RULES = [
 ("mid_thread",        r"^You are MID-THREAD"),
 ("carry_absence",     r"^(No one has spoken to you|You have not been spoken to|Since you last spoke|Still no one has spoken|Since the last words you|Your mind has wandered since|Your mind has circled|No one has spoken)"),
 ("mood",              r"^Your current mood:"),
 ("place_scene",       r"^(Where you are:|You come up to the garden|The study takes you back|The path lets you out|You are in the|You step)"),
 ("asked_earlier",     r"^Something you asked"),
 ("question_line",     r"^(A question lingering in you|A question of yours|There is a question of yours|An open question that|One of your own questions|A question that has|This is still open|You have circled this|An old question)"),
 ("innate_knowledge",  r"^WHAT YOU ALREADY KNOW"),
 ("answered_before",   r"^YOU ANSWERED THIS BEFORE"),
 ("memory_called_up",  r"^A MEMORY THIS QUESTION"),
 ("dream",             r"^(A recent dream|The dream is still with you)"),
 ("prev_thought",      r"^What you were just thinking"),
 ("opener_diversity",  r"^(Your thoughts today keep|Today your thoughts have|Today's thoughts have|Already used to open|You have already begun)"),
 ("last_discussed",    r"^The last thing discussed"),
 ("night_residue",     r"^Something from the night"),
 ("world_wikipedia",   r"^Uninvited, from the world"),
 ("self_stand_record", r"^(Right now you are carrying|Something you held after|From your own record|On your record|Who you are becoming)"),
 ("companion",         r"^(Travis is here|Right now: Travis)"),
 ("world_sense_line",  r"^(The trees|The sea|The drowsy|The tide|There is a dark|A dark, mineral|You smell|Small birds|A gentle swell|The garden is loud|The wind|The warmth|Dimmer here|A gust|Warmth reaches|Somewhere in|First light|Before the sun|The air is|It is brighter|Something in you is hard)"),
 ("enough_line",       r"^\s*(Enough --|Enough —)"),
]
RX = [(n, re.compile(p)) for n, p in RULES]

def classify(text):
    t = text.lstrip()
    for n, rx in RX:
        if rx.search(t) or rx.search(text):
            return n
    return "other"
