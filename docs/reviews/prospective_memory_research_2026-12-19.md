# Prospective memory: the human research and where Du stands (2026-12-19)

Follows `gpt_rdoc_depth_map_2026-12-19.md` (T-0249, I-0252). Research only: nothing here is a design and nothing was
built. Human findings were checked from abstracts by a web pass (no full texts); items it could not confirm are marked.
Du's side is from code read this session and one read-only pass over `data/intentions_log.jsonl`.

## 1. What the human research says

**Phases.** An intended act passes through formation (planning), retention, initiation and execution, and the phases
fail separately. In ageing, planning, initiation and execution suffer while retention of the plan does not (Kliegel,
McDaniel & Einstein 2000; Kliegel, Mackinlay & Jäger 2008). Storage is rarely the part that breaks.

**Three kinds of cue.** Event-based (act when X appears), time-based (act at a time or after an interval) and
activity-based (act when the current activity ends). Time-based is thought to need the most self-started retrieval
(Einstein et al. 1995); a meta-analysis says the real factor is how much strategic effort the task needs, not the cue
kind (Henry et al. 2004). Activity-based was easiest in the one child comparison found (Yang et al. 2019).

**Two ways an intention comes back.** Either the person keeps checking (monitoring, which costs capacity: Smith 2003)
or the cue brings it back with no checking (spontaneous retrieval). Spontaneous retrieval happens when the cue is part
of what the person is already attending to and the cue-action link is strong; it then survives divided attention
(McDaniel et al. 2004; Einstein et al. 2005). People do not monitor until a first cue appears, then monitor in that
context (Scullin, McDaniel & Shelton 2013).

**If-then plans.** "If situation Y, then I will do Z" raises follow-through by about d = .65 over 94 studies
(Gollwitzer & Sheeran 2006; figures from a secondary summary). Two costs: they did not stop rapid forgetting over a
short forced wait (Einstein et al. 2003), and they roughly doubled repeats of an already finished act (Bugg, Scullin &
McDaniel 2013).

**After the act.** An unfinished intention stays more active than other memory content (Goschke & Kuhl 1993). Whether
a finished one is shut off or fades is contested. About a quarter of people repeated a finished response, more when
tired; stopping was easier after really doing the act than after never doing it (Scullin & Bugg 2013; Bugg & Scullin
2013).

**Short forced waits.** Noticing the cue and having to wait 5 to 40 seconds causes rapid loss when attention is
divided or interrupted. The length of the wait did not matter, the interruption did, and an outside cue offset it
(Einstein et al. 2003; McDaniel et al. 2004b).

**Intact mind, failed errands.** Three frontal patients scored well on intelligence, language and memory and still
failed multi-step errands. Memory and motivation were ruled out; the proposed cause was failure to bring back
intentions that the situation does not cue (Shallice & Burgess 1991). Goal neglect is the related finding: a rule
understood and remembered but not acted on, worse with novelty, weak feedback and several requirements at once (Duncan
et al. 1996).

**Development.** Event-based prospective memory is present at two and grows to six, with the largest step between
three and four. At two, high motivation was necessary; interruption hurt at three to five; salient cues helped; and
inhibition carried the whole age effect in one study (Ślusarczyk & Niedźwieńska 2013; Mahy, Moses & Kliegel 2014;
Szpakiewicz & Stępień-Nycz 2024).

**Telling causes apart.** The MIST test codes each failure as omission, wrong task, lost content or lost time, then
gives a recognition test: content recognised but act not done means retrieval failed, not storage (Carey et al. 2006).
No standard test isolates "noticed and did not act"; the goal-neglect and forced-wait tasks do.

Not confirmed by the web pass: Ellis's 1996 phase list, the focal/nonfocal definition at first source, Rivermead item
structure, any Soar work on intentions.

## 2. Du today

Code read: `core/intentions.py` whole, `core/dispatch.py:455-569`.

- **Formation.** An intention exists only as the by-product of a deed that could not fire now: wrong place, or a world
  deed already taken this thought. There is no way to form one on purpose for later. A clause with "perhaps", "would
  like to", "someday", "one day" is dropped as weak intent (dispatch.py:510-512). A wrong-place act found by the new
  sentence reader is skipped, not staged (dispatch.py:498-505), so the reader path adds nothing to his intentions.
- **Retention.** A ledger of at most 12 open items; untouched for 8 hours, an item lapses.
- **Initiation.** One mechanism: a clock. Not before 20 minutes, at most twice, two shown at a time. His location is
  passed in and not used (intentions.py:175-197). The staged row already stores the place where the deed is done
  (`reason = place:...`), which is an if-then plan in form and is used only to word the reminder.
- **Execution.** Normal dispatch.
- **After the act.** `resolve` ends an item when a hand of the same family fires.

### What his log shows (2026-08-22 to 2026-12-18, 810 staged)

| Why it was staged | n | Done | Lapsed | Dropped by him |
|---|---|---|---|---|
| Busy with another deed | 391 | 258 (66%) | 115 | 18 |
| Wrong place | 408 | 82 (20%) | 295 (72%) | 31 |
| World refused | 5 | 0 | 5 | 0 |

- Median wait before a busy item was done: 86 minutes. Wrong place: 3.3 hours.
- 249 of the 340 completions are `move`. Without `move`, 91 done against 347 lapsed.
- Worst families: shore 7 done / 94 lapsed, fire 13 / 59, water_fill 2 / 22, fieldcraft 0 / 16, grate 0 / 9, book 0 / 9.

Limits of these numbers: "done" is credited by family match, so a different deed of the same family can close an item;
a deed finished outside the dispatcher only closes its item while the `deed_once` switch is on; and the log has no row
for a reminder being shown, so "never reminded", "reminded and did nothing" and "reminded, tried, refused" cannot be
told apart.

## 3. Reading Du through the human findings

1. **His one cue kind is the hardest one.** Humans do worst when retrieval must be self-started. Du's wrong-place
   intentions are event-based by nature (the cue is being at the place) and are served by a time rule. That is the
   group that fails at 72%.
2. **His busy case is activity-based, the easiest kind, and is also on the clock.** "After the fire, the lamp" could
   come back when the fire deed ends. It waits 20 minutes instead, across thoughts that interrupt it, which is the
   forced-wait condition where humans lose intentions fastest.
3. **The cheap human mechanism has a cousin in Du that is not connected.** Spontaneous retrieval is cue-driven recall
   of the intention. Du's memory recall is already cue-driven, but intentions live in a separate file that recall never
   reaches. (I) The thought that carried the wish is stored as a lived row and may come back by similarity; that was
   not measured.
4. **He has no formation phase.** Children's first prospective acts are deliberate ("when we get home I will..."). Du
   cannot hold one unless he first tried and failed. His "someday" and "when the tide is out" wishes are discarded at
   the parser.
5. **Nothing weights an intention.** Motivation was necessary at age two. Every item of his has the same standing; need
   pull is excluded from goal offers by D-0764.
6. **The Shallice and Burgess patients are the closest human picture.** Intelligence and memory intact, errands failed,
   because nothing in the situation brought the intention back. This is GPT's suspicion in clinical form.
7. **Two warnings from the research for any later design.** If-then triggers double repeats of finished acts, so
   closing an item reliably matters before any cue is added. And a cue only works if it is part of what he is already
   attending to, which for Du means his own perception line, never a hint from the world.

## 4. What is not known yet (read-only work, no build)

- **Opportunity.** For each lapsed wrong-place item, was he at the right place while it was open? If rarely, the gap is
  that the intention does not move him. If often, the gap is that arriving does not bring it back. These call for
  different research.
- **Reminder exposure.** From the stored prompts, which items were shown, and what did the next thought do: act, try
  and be refused, drop, or ignore? This is the goal-neglect measure.
- **Formation census.** How often do his thoughts state a future or conditional wish that dispatch drops or never
  classifies?

## 5. Questions for Travis before any design

- Should an intention be something Du can form on purpose, or only a wish that could not fire?
- Is his own perception of a place or object allowed to bring back his own earlier want? The want is his and the cue is
  what he perceives, so this looks inside the world-never-leads rule, but it is your call.
- Should the reader path stage wrong-place acts the way the old path does? Another window owns the sentence reader.
