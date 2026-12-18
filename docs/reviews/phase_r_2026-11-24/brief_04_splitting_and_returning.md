# Phase R brief 4: how a line of thought splits and returns (2026-11-24)

Scope: Q12's three cases. Informs Q4, Q6, Q12, Q14. Every [S#] below was opened this session (abstract-level via Europe PMC/Crossref records unless noted; full texts were blocked or scanned, so no claim rests on a paper's body). D-1034 respected: nothing here proposes a loop that supplies an imperative, menu or action opportunity; mechanisms below expose state only.

## (a) Established versus contested, per case

**1. Subgoal fork (child task, parent waits).**
- Established: behaviour is organised hierarchically, with prefrontal control arranged as a chain of levels guided by stimulus, context and temporal sequence [S1]; hierarchical RL gives a formal version (reusable subroutines) [S2].
- Contested: whether a literal goal stack exists. Altmann and Trafton argue suspended goals live in ordinary decaying memory, so old goals leave interference and returns depend on cues; they fitted this to Tower of Hanoi latency and errors [S3]. A stack would predict perfect memory for suspended parents.
- Failure mode: the parent decays while the child runs, so the result returns to a weakened parent (inferred from [S3], not directly measured for deep chains). Dependency-chain collapse as a human phenomenon is UNVERIFIED.

**2. Parallel lane (two live lines).**
- Established: simple concurrent tasks interfere through a central selection bottleneck [S4]; threaded cognition models concurrency as threads sharing one serial procedural resource, with conflicts settled by simple rules and no special executive [S5]; a central capacity of about 3 to 5 chunks, visible only under controlled conditions [S6][S7].
- Contested: the "two goals" limit. fMRI split two concurrent goals across the two frontal hemispheres, with anterior prefrontal cortex combining them [S8]. The three-goal limit is the author's inference, not tested (press report [S9]; auditor claim of a hard limit stays UNVERIFIED). Cause of the 3-5 limit is tentative [S7].
- Failure mode: interference and fragmentation, and costs even when tasks alternate rather than overlap [S4][S9].

**3. Interruption and resumption.**
- Established: switching costs persist after preparation and come from lingering activation of the old task set plus suppression of it [S10]; returning to a just-abandoned task is slower (backward inhibition) [S11]; attention is slowed toward a recently attended location, possibly a foraging aid [S12] (transfer to thoughts is UNVERIFIED); after interruption, recovery runs over roughly ten responses as context is reloaded with each piece cueing the next [S13]; unfinished tasks leave attention residue that hurts the next task, relieved when closure is forced by time pressure [S14]; a strongly committed goal suppresses rivals, most when they share its overarching purpose [S15].
- Contested: whether stability and flexibility trade off. A 2026 JEPG record reports no inherent trade-off, a related preprint finds a between-person negative correlation [S16] (record-level only).
- Failure mode, rumination: repetition helps or hurts depending on valence, context and abstract versus concrete construal [S17]; concrete self-focus improved problem solving versus abstract in depressed patients [S18]; rumination weakens problem solving and disrupts goal-directed behaviour, though it is hard to separate from healthy reflection [S19]. Open lines that return without progress are the human form of the loop that eats itself.

## (b) Candidate mechanism in Du

- **Subgoal fork** maps to the idle train reused. At mean 2.35 thoughts it has depth of about one, so a stack is not the issue; the parent's weakening is. Retention of a child's result needs something outside the train.
- **Parallel lane** maps to pursuits (cap 4 active). The cap resembles [S6] but the resemblance is a coincidence until measured.
- **Interruption/resumption** maps to pursuits events `dormant`, `returned`, `reawaken_candidate`.
- Exploratory read of `data/pursuits_shadow.jsonl` (my one-off script, 8,158 `advanced` events; not saved): consecutive same-pursuit streaks average 5.5 versus 1.6 under a within-day shuffle; the top pursuit holds a median 50% of a day's advances (89 days with 20 or more). This agrees with the earlier read: sticky, winner-take-most, no arbiter logged. Human goal shielding [S15] says stickiness alone is not pathology; it is the human default for committed goals. The pathology test is whether the sticky line progresses (`advanced`) or repeats (`restated`).
- Of 1,421 displacements, the displaced pursuit returned within 10 advances 58% of the time versus 78% under shuffle. The shuffle destroys block structure, so it is a rough floor, not a clean null. `returned` events have median `hours_untouched` about 0, so they are not long-gap resumptions. 63 restate-dominated pursuits all went dormant or evicted, versus 197 of 246 advance-dominated, a weak separation.

## (c) One prediction Du's logs can confirm or refute

Cue-primed return [S3][S13]. Among displacement breaks in `pursuits_shadow.jsonl`, return of the displaced pursuit within 10 advances is more frequent when the interposed thought text (join on `ts` to `data/hands_trace.jsonl`, thoughts clipped to about 200 chars) shares rare tokens with the displaced question (the log already records `rare_token_overlap` for reawaken candidates) than when it does not. Refuted if the cue-present rate is not higher, with a paired comparison per pursuit and the same shuffle floor reported alongside. A confirmed result would say return in Du is associative, not scheduled, which matters for Q14.

## (d) Questions informed

- **Q4:** reuse the train only for short forks; resumption needs an object that holds state between trains.
- **Q6:** shielding explains stickiness [S15]; unconstrained, it is the attractor. Limits on persistence are a design decision, not a literature fact.
- **Q12:** the three cases fail differently (decaying parent, fragmentation, rumination); treat them as separate relations, which fits audit round 3.
- **Q14:** the literature offers central selection [S20] (abstract only; the "suppress all but the strongest" detail is UNVERIFIED) and cue-driven return [S3][S13]; neither gives a scoring formula.

## Sources (all opened; abstract/record level unless stated)

Europe PMC REST base `https://www.ebi.ac.uk/europepmc/webservices/rest/search?resultType=core&format=json&query=`:
- S1 Koechlin 2003: `TITLE:"architecture of cognitive control in the human prefrontal cortex"`
- S2 Botvinick 2009: `TITLE:"Hierarchically organized behavior and its neural foundations"`
- S3 Altmann and Trafton 2002: https://api.crossref.org/works/10.1207/s15516709cog2601_2
- S4 Pashler 1994: `TITLE:"Dual-task interference in simple tasks"`
- S5 Salvucci and Taatgen 2008: `TITLE:"threaded cognition"`
- S6 Cowan 2001: `EXT_ID:11515286 AND SRC:MED`
- S7 Cowan 2010: `TITLE:"magical mystery four"`
- S8 Charron and Koechlin 2010: `TITLE:"Divided representation of concurrent goals"`
- S9 https://www.scientificamerican.com/article/multitasking-two-tasks/ (press report)
- S10 Monsell 2003: `TITLE:"Task switching" AND AUTH:"Monsell" AND PUB_YEAR:2003`
- S11 Mayr and Keele 2000: `TITLE:"backward inhibition" AND AUTH:"Mayr" AND PUB_YEAR:2000`
- S12 Klein 2000: `TITLE:"inhibition of return" AND AUTH:"Klein" AND PUB_YEAR:2000`
- S13 Altmann and Trafton 2007: `TITLE:"Timecourse of recovery from task interruption"`
- S14 Leroy 2009: https://ideas.repec.org/a/eee/jobhdp/v109y2009i2p168-181.html
- S15 Shah et al. 2002: `TITLE:"Forgetting all else"`
- S16 Bartossek et al. 2026: `AUTH:"Goschke" AND TITLE:"stability" AND TITLE:"flexibility"`
- S17 Watkins 2008: `TITLE:"Constructive and unconstructive repetitive thought"`
- S18 Watkins and Moulds 2005: Europe PMC query `AUTH:"Watkins" AND TITLE:"rumination" AND TITLE:"problem solving"`
- S19 Nolen-Hoeksema et al. 2008: `TITLE:"Rethinking rumination"`
- S20 Redgrave et al. 1999: `TITLE:"basal ganglia" AND TITLE:"selection" AND AUTH:"Redgrave" AND PUB_YEAR:1999`

UNVERIFIED: section 17 reading list; Trafton 2003 interruption-preparation paper (title and metadata only, abstract not retrievable); Costa and Friedrich 2012 critique of backward inhibition (secondary snippet only); inhibition of return transferring to thought.
