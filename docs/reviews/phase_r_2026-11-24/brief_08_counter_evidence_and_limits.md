# Phase R brief 08: counter-evidence and limits (2026-11-24)

Scope: `docs/staged/spark_and_loops.md` section 8, topic 8. Framing: competing mechanisms and transfer limits, not a case that Du needs human-style drives. Every source below was opened this pass unless marked. Du's own numbers (E1, E2, E3, E5) are taken from the plan, not re-measured.

## (a) Established versus contested

**1. Human initiation is separable from human ability, and is lost without losing intellect (established, small clinical literature).**
- Three patients with bilateral basal-ganglia lesions lost nearly all self-initiated activity, kept their intellect, and improved when stimulated. The authors read this as a loss of internal activation. Laplane et al., 1984: https://pmc.ncbi.nlm.nih.gov/articles/PMC1027779
- Levy and Dubois (2006) call the most severe apathy subtype an auto-activation deficit: patients cannot start thoughts or acts on their own but respond normally when prompted from outside. Their proposed circuit is that basal-ganglia output selects and amplifies the frontal signal, and damage drops it below noise. They admit the anatomical link is not shown. https://academic.oup.com/cercor/article/16/7/916/425683
- Transfer limit: these patients still have a continuous brain state and a body. The syndrome bears on the "passive unless cued" half of the null hypothesis, not on statelessness. It is an analogy for a missing initiation gate, not evidence that Du has the same fault.

**2. Drive and vigor in animals are tied to body state and to the price of time (established as models, not as proof for humans' everyday choices).**
- Keramati and Gutkin argue that reward-seeking is equivalent to keeping the body's internal state stable (bioRxiv v2 preprint; the eLife version was not readable): https://www.biorxiv.org/content/10.1101/005140v2.full.pdf+html
- Niv et al. (2007) model response vigor with the long-run average reward rate as the opportunity cost of time, reported by tonic dopamine "putatively" in nucleus accumbens: https://nivlab.princeton.edu/wp-content/uploads/sites/938/2025/10/s00213-006-0502-4.pdf
- Transfer limit: Du has no setpoint except sleep pressure (E5: the only un-starvable state-to-behaviour route) and no running reward rate, so idling costs him nothing. Any restlessness has to be built, and a built one is system-authored (Q3 second axis).

**3. "People cannot stand doing nothing" is contested even in humans.**
- Wilson et al. (Science, 2014) is the usual citation for people choosing mild shocks over idle thinking. I could not open the paper itself. The commentary by Fox et al. says 57% never shocked themselves, shockers still rated thinking as somewhat enjoyable, 14 of 18 shockers cited curiosity about the shock rather than boredom, and idle thoughts were mostly pleasant plans: https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2014.01427/full
- Reading: restlessness is not a firm base for a drive design. Two things in Fox are useful: curiosity about an available novelty can start an act, and people arrive at idle time carrying their own plans (my inference; Du's analogue would be the carry line).

**4. LLM-agent literature on the first half (stateless model needs scaffolding): suggestive, untested.**
- Szeider (arXiv 2509.21224): 18 runs, 6 frontier models, "no task, do what you want", 10 cycles each. The harness re-invokes the model automatically with its history, a private note to its future self, a key-value memory and an embedding-similarity advisory. Behaviour was model-specific (GPT-5 and o3 projects, Opus philosophical inquiry). The paper has no run without memory or feedback and names its limits (10 cycles, low rater agreement 0.23): https://arxiv.org/html/2509.21224v1
- Nachkov et al. (arXiv 2510.14548): Qwen3-4B in a ReAct loop that writes its own tasks from a memory file. It explores only when the system prompt tells it to, drifts to common training-data tasks, often forgets to record work, and loops on the same files. The authors call it qualitative: https://arxiv.org/html/2510.14548v1
- Park et al. (Generative Agents): reflection fires when summed importance passes a fixed threshold of 150, and days are planned top-down by a procedure. Ablating memory, planning and reflection cut believability scores from 29.89 to 21.21. Agents were also over-agreeable. Believability is not initiative, so this shows scaffolds matter, not that initiative is scaffold-made: https://ar5iv.labs.arxiv.org/html/2304.03442
- Passive default: in Claude self-interaction the system card reports a "spiritual bliss" attractor (read via Simon Willison's quoting; the card PDF was not opened; no frequency given): https://simonwillison.net/2025/May/25/claude-4-system-card/
- Net: every sustained no-task run I could verify used an external re-invocation loop and external memory, and none ablated it. The strong null (scaffold decides the direction) is not supported by Szeider, where the agents chose their own projects. The weak null (scaffold supplies invocation and persistence) is true by construction. Du is already in the weak case.

**Not opened, so UNVERIFIED here:** Clark and Chalmers on Otto's notebook (Analysis, 1998) and Einstein and McDaniel on cue-driven prospective memory were seen only in search results. Social scaffolding and lifetime reinforcement as limits on human self-direction: no source opened, so this brief makes no claim on them.

## (b) Candidate mechanism in Du

Three competing accounts for E2's quiet arm (about 5%, carry line restores the full level):
- **Gate account:** Du's initiation gate exists (boredom state) but is suppressed. E3: held train blocks both boredom lines on 61.0% of prompts; E1 b1 raises move+world from 1% to 32%. This matches "reversible by external stimulation" in the auto-activation literature, with the prompt standing in for the stimulus.
- **Content account:** the carry line supplies a thread (my reading of Fox's "carried plans"), not pressure. Acts follow the thread's open items.
- **Scaffold-assembler account:** the carry line is a system-rendered direction and Du has no endogenous source (the architectural null).
E2 cannot separate the second from the third, because both are carried text. That is Q13 in operational form.

## (c) One prediction Du's logs can confirm or refute

From logged idle threads (`data/hands_trace.jsonl` joined to prompt text), compute the hazard of a move/world act as a function of consecutive non-act thoughts, split by whether a boredom line was in the prompt. **Passive-default (null) prediction:** with no boredom line the hazard is flat or falling; any rise appears only with a boredom line. **Refutation:** a rising hazard with no boredom line, matched on held-train status, means state accumulates in his own carried content and the scaffold is not the only source. Caveat: the carry line is itself assembler-chosen, so a rising hazard would show accumulation, not who owns it.

## (d) Questions informed

- Q2 and Q3: any raising signal is built, not inherited, so its provenance must be stated.
- Q7: no metabolic clock exists, so spark cadence is an external design choice with real model-call cost.
- Q8 and Q10: persistence and re-invocation are scaffold properties in every verified agent case.
- Q13: the weak null is already true; the open question is whether serialised state steers or only informs.
- Q6: the passive-attractor evidence argues for testing whether loops collapse toward reflection rather than toward one subject.
