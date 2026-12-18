# Phase R brief 05: self-questioning and self-explanation (informs Q1)

Date 2026-11-24. Every source below was opened (fetched) unless marked UNVERIFIED. "Secondary" means I read a summary of the paper, not the paper.

## (a) Established versus contested

**Established (as far as the opened sources go)**
- A feeling of knowing is an inference from cues, not a read of the stored answer. Koriat and Levy-Sadot (2001) combine two accounts: cue familiarity acts early; accessibility of partial answers acts later and mainly when the cue is already familiar. https://cris.haifa.ac.il/en/publications/the-combined-contributions-of-the-cue-familiarity-and-accessibili/ (abstract only; the full PDF was unreadable).
- The feeling of knowing is a weak judge. In a face-scene task it was less accurate than confidence given after retrieving, and it fed into that later confidence. https://pmc.ncbi.nlm.nih.gov/articles/PMC4539452 (abstract; its link to Nelson and Narens' monitoring/control model is in the introduction, which I did not read in full).
- A near-known state pulls. Undergraduates (n=46) wanted to see the answer about 44% of the time when in a tip-of-the-tongue state versus about 18% when not, including when their own answer was right or wrong. The authors argue the feeling motivates information seeking. Caveats they list: small sample, rushed 5 s judgments, rare states, no feedback. https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5514176/fullTextXML
- Trying to explain exposes the gap. People rated their understanding of devices lower after writing an explanation (illusion of explanatory depth). Wording matters; "why" and "how" prompts are read differently. https://pmc.ncbi.nlm.nih.gov/articles/PMC11276545 (secondary).
- Prompting self-explanation while reading beat re-reading on recall and transfer (Chi et al. 1994, 14 students; high explainers made about 87 inferences, low about 29; the benefit comes from constructing implicit inferences and repairing conflicts). https://notes.andymatuschak.org/Chi_et_al._-_1994_-_Eliciting_self-explanations_improves_understanding (secondary; the primary PDF failed a certificate check).
- Inner speech serves self-regulation and verbal working memory; Vygotsky-style dialogic (expanded) inner speech exists and varies widely between people. https://pmc.ncbi.nlm.nih.gov/articles/PMC4538954 (first third of a long review).
- Open items resume more than they are remembered. A 2025 meta-analysis found no memory advantage for unfinished tasks but a general tendency to resume them. https://ideas.repec.org/a/pal/palcom/v12y2025i1d10.1057_s41599-025-05000-w.html (abstract).

**Contested or weak**
- Whether the near-known feeling causes seeking or only accompanies it (the authors argue cause; one small lab study).
- Inner speech: how phonological it is, how often it occurs (experience sampling suggests about 20-25% of moments), and how well questionnaires capture it; adult planning shows mixed effects of blocking it (same PMC4538954).
- Planning tasks in adults often show little effect of blocking inner speech.

**Not verified.** (1) Who answers a question: Graesser and Person (1994) is reported to find that tutored students notice knowledge gaps and ask others to repair them. I opened only a teaching page that confirms about 240 times more questions in tutoring than lectures (https://serc.carleton.edu/resources/1311.html); the gap-repair claim is UNVERIFIED (search snippet). (2) Ronfard et al. (2018), a four-part model of question asking (initiate, formulate, express, evaluate the response): UNVERIFIED (PDF unreadable, abstract seen only in a search snippet). (3) Prior knowledge moderating self-explanation (McNamara and Kintsch): UNVERIFIED (snippet). (4) The Nelson and Narens 1990 chapter is a scan and could not be read.

**Transfer limits.** Every verified item above concerns a person answering from their own memory under a lab prompt. None tests a system that is stateless between calls. I found no verified source on what happens when the asker and answerer are the same model; do not cite any.

## (b) Candidate mechanism in Du

Today the Follow Line asks only himself (plan section 7, Q1). The human evidence says the pull of a question is a signal about the asker's own memory: familiar cue plus partial retrieval. Du's frontier entries carry no such signal. They carry tokens, source, offers, encounters and status (`data/frontier.json`: `toks`, `source`, `offers`, `encounters`, `status`, `resolved_how`).

Two historical facts fit this reading (my inference, not a tested cause):
- E7 (`docs/reviews/e7_e11_historical_2026-11-24/e7_output.txt`): a dropped question's topic returns above a far-question control (post regime, changed subject, 24 h: +16.1 points), but not clearly above words from the same thought's statements (+3.3, interval just reaching zero at 24 h). The question form adds little beyond the vocabulary of the moment.
- E10 (`e10_output.txt`, line 31): faded, never re-met questions are matched by a later thought less often than a random other question from the same window (12.7% vs 19.6% at 0.5 coverage). Faded questions return less than chance.
Recorded frontier status: 24,830 of 25,870 questions faded; 759 resolved (569 lexical, 190 by a line).

So a candidate for Q1: the answerer is his own memory, and the question's pull should come from how near the answer already is in his own record, a state derived from his own prior thoughts rather than from a system threshold or text. D-1034 limit: that state may rank or weight what is left open; it may not become a line telling him what to do.

## (c) One prediction his logs can confirm or refute

Build a familiarity-and-accessibility proxy for each frontier question at its `born` time: (i) share of its IDF-weighted `toks` present in his earlier thoughts (cue familiarity), and (ii) the number of distinct earlier thoughts covering at least half of them (accessibility). Join the frontier to `data/hands_trace.jsonl` by time (`ts`). Prediction: among questions with enough familiarity, those with an intermediate-to-high accessibility proxy are met again organically (encounter after the fade point, or a later thought covering at least 0.5 of tokens) more often than low-proxy ones, after controlling for recency and source. Refuted if return is flat or falls with the proxy. A second readout: `act_kind` read or observe within the next few thoughts versus `none`. Caveat: `thought` in `hands_trace.jsonl` is cut near 200 characters, so token coverage there is a lower bound; use the full thought store for tokens and hands_trace for acts. Offline only, no prompt change.

## (d) Questions informed

- **Q1** (who answers): own memory is the best supported answerer; the monitoring signal is derived from it. Another person or lane is supported only by unverified sources.
- **Q5** (how thought completion is judged): self-ratings of understanding are miscalibrated until explanation is attempted, so a judge outside the explanation is a better fit than self-report.
- **Q15** (local execution): an explanation attempt that rejoins with the gap it found matches the self-explanation evidence.
