# The live take and the recall-vector check: what they are and whether they earn their place (2026-12-11)

Read-only. No model calls, no server, no code or flag changed. Sources: the code, `data/left_take_outcomes.jsonl`,
`data/training/{executive,reflection}.jsonl`, `data/llm_calls.jsonl`, `data/nascence.log`,
`data/assoc_verify_shadow.jsonl`, `data/wake_stall_stack_probe.jsonl`, and one read-only comparison of
`data/embedding_matrix.npz` against `data/memory/nascence.db`.

## A. The take (left lane, "my narrow look", prompt P-0087)

### Plan, purpose, who asked
- Origin: founder, 2026-06-10. A narrow, literal half that works the same moment beside the main mind. It never speaks
  to the human, never vetoes, never routes (`core/left_lane.py:14-23`).
- D-0539 (Travis, 11-02), filed under `docs/plans/emissary_lane2.md`: keep the design, move it to a fast lane
  (J-3147). Its defeater: retire it if no hub gives 80 percent delivery, or if a month of delivered takes shows no
  overlap with the Executive beyond the old control.
- Founder ruling 12-09: only Du's knowledge, no world knowledge (`core/take_du_knows.py`, J-5810 open).
- D-1191 (labelled sources), D-1371 (stays before memory retrieval), D-1316 and `docs/staged/second_voice_paths.md`
  (a later take that reads his self and memory; record-only, paused by D-1451).

### What goes in
Fired at cycle start for human and internal cycles (`core/orchestrator.py:778-787`), to falcon3:7b on :11445
(`core/left_lane.py:136-141`: 45 s limit, 220 reply tokens, temperature 0).
- System text: `take_du_knows.system()`.
- THE MOMENT: the raw input.
- WHAT I HAVE WITH ME (`take_du_knows.py:56-80`), whole, each labelled: what he sees now (`state.observation`), the
  conversation history (what people said, what he said, with age), and his latest idle thought.
- No long-term memory, mood, self-concept or commitments.
- Size on the 11 logged calls with this prompt: median 17,747 characters (5,102 to 18,294). The moment is a few
  hundred of them.

The reply is then cut down by code: words of the ask must be words of the moment; facts and answer must be whole
sentences copied from the material (`take_du_knows.py:121-147`); `_clean_take` removes leaks. Arithmetic is computed
by code, not the model (`left_lane.py:385-395`).

### One real recent example (cycle 3891945a, 12-11 06:35, delivered)
The material block of the live prompt is not logged anywhere, so it cannot be reproduced whole. Everything else is.

System text:
> I am taking one narrow, plain look at this moment, alongside the rest of my thinking. I work only from what is written below: the moment, and what I have with me, each part marked with where it came from. Anything not written there I do not know, and I do not fill it in from anywhere else. Nothing below is certain.
> THE MOMENT is a question I asked myself. Nobody else is speaking. I begin literal_ask with 'The question asks'.
> I answer only with a JSON object with exactly these three keys: literal_ask (one plain sentence saying what is asked or said, using only words that are in the moment), direct_answer (one whole sentence copied exactly from what I have with me when it answers the moment, else null; a sum I may work out), key_facts (a list of 0 to 2 whole sentences copied exactly from what I have with me that bear on the moment; an empty list when nothing there does). I do not know is a good answer: null and [].

The moment:
> If the letter at the garden gate is a response to the deed-word I gave the wrist device, does the content of that letter reveal whether the 'indifference' of the ocean is a void to be feared or a neutral medium through which my own agency can finally act without the friction of fear?

The take, as it reached the Executive and Reflection:
> MY NARROW LOOK (I took this alongside, from the moment and what I had with me; each line says where it came from; I can use it or set it aside, and it may be wrong):
>   literal ask: Does the content of the letter reveal whether the 'indifference' of the ocean is a void to be feared or a neutral medium through which my own agency can finally act without the friction of fear?
>   specifics: The mailbox flag stands up against the grey day. [my own latest musing, not a fact] · I must open it. [my own latest musing, not a fact]

The ask is the second half of the question, copied.

### Who uses it
Only two live readers: Reflection (`nodes/reflection_node.py:376-381`) and the Executive
(`nodes/executive_node.py:263-269`). `take_reads_state` also logs it but is switched off. It is not stored as a memory;
it can only matter through what those two then write.

| Run | Fired | Arrived in time | Timed out | Generation p50 / p90 |
|---|---|---|---|---|
| 11-07 to 12-05 | 603 | 565 (94%) | 37 | 22 / 34 s |
| booted 12-07 21:16 | 96 | 65 (68%) | 31 | 25 / 42 s |
| booted 12-09 07:30 | 3 | 0 | hub not answering | - |
| booted 12-10 22:23 | 35 | 11 (31%) | 22 | 35 / 38 s |

- The 6 s wait is not what kills it now. The 45 s call limit is. Of the timed-out cycles, 28 of 31 (12-07 run) and
  13 of 22 (last run) did not collect the take until 69 s or more after it was fired. A 75 s limit could have saved up
  to that many (an upper bound: how long those calls needed is unknown).
- What use looks like, over the 11 Executive prompts that carried the new block: 8 of 10 internal asks are a
  word-for-word piece of the question, already in the prompt. 3 of 11 had any specifics (5 sentences). None of those
  sentences appears word for word in the synthesis. In Reflection, the two internal takes' specifics were already
  elsewhere in the same prompt.
- Older measure (J-3323, `docs/reviews/take_integration_baseline_J-3323.md`, 1,149 takes of the old kind): the
  Executive carried a median 10 percent of the take's new words (chance 2 percent); a judge found a take-only item in
  about 1 reply in 8. So it was weak even when it could add something.
- Not measured: whether replies differ with and without the block. There is no control.

### Is it the right tool
No, as it stands. For: cheap in authority, labelled, fails open, and it did deliver 94 percent in November. Against:
since 12-09 it can only repeat the moment or copy sentences from material the main mind already holds. That is
extraction, and a 7B model reading 17,000 characters on a CPU is a poor extractor. The delivery half of D-0539's
defeater is currently met (31 percent), though J-5810's 24 live hours are not yet complete.

### Options
| Option | Cost and risk |
|---|---|
| Raise the 45 s limit to about 75 s | One constant. Recovers some delivery; the content stays the same; the CPU stays busy longer. |
| Ramses 3070, command-r7b :11441 | 2.5 s measured on a 15,000-character take (F-5721). The hub is launched with a 4,096-token window (`core/model_client.py:135`) and today's median prompt is about at or over that, so the window must be raised on Ramses by hand. 8 GB card, sole tenant, about 1,158 calls a day, 12 percent busy; free memory cannot be read from here; it has had a memory lock (F-0389) and stalls. |
| Other Ramses seats | :11437 granite 3B on the 1650 and :11436 falcon3 on the i9 CPU (reserve). Neither measured for this prompt; the CPU one is unlikely to be faster. |
| Smaller model on the Threadripper | J-3147: granite 1B gave 4 of 15 empty or echoed, phi3:mini invented facts. The code check now removes inventions, but reading the prompt still takes most of the time. |
| Hot lane (qwen3.5:9b) | About 5 to 6 s a call. Competes with the cycle itself and is the same model, so it is no second voice. |
| Ask only on human turns | Frees almost all of the load (35 fired, about 4 of them human). Human cycles keep the 6 s wait; 1 of 5 arrived since 12-09. |
| Code instead of a model | The ask is the moment itself; arithmetic is already code; "2 sentences that bear on it" is an embedding match, milliseconds. |
| Remove | Loses nothing measured. Frees about 5 GB of RAM (free RAM has fallen to 0.7 GB, F-6928) and 16 CPU threads' work. |

### Recommendation
Stop asking falcon on internal cycles and keep the arithmetic check. Do not move the present take to Ramses: a faster
copy of the question is still a copy. If the two-halves idea is to live (D-0539 keeps it), give the other half a job
that can add something (the second-look or noticing path in `second_voice_paths`) and seat that on Ramses. This
reverses part of a founder ruling, so it is Travis's call. **What would show this wrong:** a with-and-without replay
of about 50 delivered cycles where replies that had the block differ in a useful way beyond run-to-run noise, or the
J-5810 read showing specifics on most takes that the main reply then takes up.

## B. The recall-vector check (`verify_cached`)

### Plan, purpose, who asked
- Plan `docs/plans/memory_multiway_linking.md`. Chain: F-6103 (reading repair J-5113 rewrote rows in place, the vector
  cache never re-read them), D-1163 (Travis: fix it), J-5229 (signatures catch future rewrites), F-6442 (but the old
  stale rows were adopted as correct), D-1276 (ruled by Claude: heal gradually), J-5538 (built), J-5589 (flip owner).
- Purpose: a one-time repair of cached vectors that no longer match the stored memory.

### What goes in
No model, no prompt. Each refresh (every 900 s) takes the next 4,000 unchecked cached vectors, reads their embeddings
from `memory_fragments`, and calls a row stale if the cosine to the cached copy is under 0.99
(`core/assoc_cache_sig.py:108-150`).

### Who uses it
In `shadow` (the current setting, `Nascence_Control_Panel.ps1:396`) nothing in Du reads the result: it writes counts to
`data/assoc_verify_shadow.jsonl` for J-5589, and remembers checked rows in the cache file. In `1` it also replaces the
stale vector, which changes what associative recall surfaces (`recall_trail`, `recall_fragments` through
`core/memory_service.py`, and the dream probe), so it reaches prompts.

Later the same day: `Nascence_Control_Panel.ps1:396` now reads `NASCENCE_ASSOC_VERIFY = "1"` (comment: founder
2026-12-11). Not changed by this review; the text above and the verdict below describe the run before that.

### Counts, and J-5589 read now
- Shadow: 39 batches, 156,000 rows checked, **31,794 stale**, 0 healed, 52,266 still unchecked of 205,815.
- Full read-only comparison made today: **38,194 stale of 205,815**: 37,104 readings, 1,015 action, 42 study, 33
  standing insight. Median cosine of a stale vector 0.946; 8,517 are under 0.9.
- **Verdict: it matches.** F-6442 expected 38,224 with 37,104 readings. The shadow had found 83 percent of them with
  three quarters of the rows checked. There is enough to read J-5589 now; its condition for setting
  `NASCENCE_ASSOC_VERIFY=1` at the next restart is met. Nothing was flipped.
- Effect size (F-6442): rebuilding on the true vectors left the recall set identical in 63 to 79 percent of events
  (mean overlap 0.91 to 0.95). Real but modest.

### The 80 s freeze
Confirmed: one probe row, 80.19 s, `assoc_cache_sig.py:126` called from `memory_service.note_usage` through
`associative_recall._matrix` on the event loop. J-5915 (commit bcfb1639, 12-11 14:54, after that run ended) now builds
the matrix, this check included, on a background thread for event-loop callers (`associative_recall.py:202-214`). It
takes effect at the next boot and has not yet been seen live.

### Right tool, and options
Yes. It is plain arithmetic and it found what it was built to find.
| Option | Cost |
|---|---|
| Set `=1` at the next restart | About 84,000 rows left to check, 22 batches, about 5 to 6 hours of running. Gradual, as D-1276 wanted. |
| Rebuild offline (delete the cache with Du down) | Done at once, one long rebuild, recall changes in one step. D-1276 chose against it. |
| Leave in shadow | Recounts the same rows after each restart and heals nothing. |
| Switch off | 38,000 readings keep their old vectors for good. |

### Recommendation
Set `NASCENCE_ASSOC_VERIFY=1` at the next restart, check that the stale total reaches about 38,000 healed and
`unchecked_left` reaches 0, then remove the flag line so a one-time repair does not stay on as standing machinery
(J-5229's signatures already handle new rewrites: the log shows them re-reading changed rows). **What would show this
wrong:** another loop freeze in the probe with `verify_cached` on the loop's own stack, healed totals far from 38,000,
fresh stale rows appearing after the pass finishes (a writer the signatures miss), or a recall fault that begins as
the vectors change.

---

## C. History of the take (added for discussion, same day)

Git starts 2026-08-27. Anything older comes from plan documents, code comments and session memory notes.

### The names
| Name | What it is | Today |
|---|---|---|
| Left lane | The code file (`core/left_lane.py`) holding the second model's calls: the take, the grounder and several graders | Live file |
| Emissary | The character of that side: the narrow, literal half. From McGilchrist's *The Master and his Emissary* (a book arguing the narrow half of the brain should serve the broad one) | Name on the take, grounder, graders |
| The take (P-0087) | One short side-look at the current moment | Live |
| Grounder | The Emissary saying what a metaphor rests on in reality | Runs, output goes only to a log (`obs_deliberation`) |
| Lane 2 | First the name of a fact-graph design (08-17), renamed World Ledger on 08-19 when the name moved to the Witness | |
| The Witness | A separate loop that questions his senses every 5 minutes (deepseek on Ramses) | Runs, output goes only to a log (D-1197, 12-02) |
| Second voice | Since 11-28: the idea that a different model answers Qwen and the answer comes back | Research; two record-only pieces |

**The take is not Lane 2.** `docs/plans/lane2_the_witness.md` (08-19) says neither `left_lane.py` nor the fact-graph
matched the founder's original idea, and that the Witness is "a third distinct voice, not a new mode of the Emissary".

### When and why
Built 2026-06-10, six months ago. It had no plan document of its own; `docs/completed/two_lane_architecture_plan.md`
(06-14) describes it four days later. Recorded then as founder-directed: "the dreamer rules"; two modes of attention
on the same moment, not task routing. No verbatim founder quote from 06-10 was found. Verbatim, later:
- 06-14, on the lane design: "It was my original idea. This one we need to be super careful on."
- 06-15, on the Emissary (as recorded in a session note): it should "function the same as the master one", with its
  own updating self.
- 08-19, the original idea: "Two hot loops. 1 is a metaphorically heavy subconscious stream AND a evidence heavy,
  grounded in reality conscious loop... a constant questioning loop of its senses." This describes the Witness more
  than the take.
- 11-28: "I have a feeling that the judge is my original second hot lane badly implemented."
- 12-06 (T-0224, summary): the Emissary and Lane 2 never worked in a meshed way; modules were made as separate agents.

### Was agreement or different training knowledge the aim?
- **Two models agreeing: not for the take.** It never saw Qwen's answer and nothing compared the two. Agreement is the
  design of the judge panel and the identity-change judges. Since 11-25 both panel votes are falcon3 (D-1039): of
  7,356 rulings, 62 split.
- **Different knowledge: partly, in practice.** The June prompt asked for "the concrete answer" and "for factual
  questions, the fact" (`left_lane.py:113-122`), which could only come from that model's training. The stated reason
  was a different way of attending. The 06-15 plan said the instructions matter more than the model, and a different
  model helps only secondarily (running in parallel, some variety).

### Timeline
| Date | Added | Removed or lost |
|---|---|---|
| 06-10 | Take on Ramses 3070 (qwen2.5:7b), human and internal turns; sums computed by code after a wrong "60" | |
| 06-14 | Lane plan: one identity, lanes are not agents | Separate selves per lane |
| 06-15/16 | Emissary's own axiom (knows Du is an AI); grounder; his latest thought, dream and concern fed to the grounder; code sight | |
| 08-19 | Name "Lane 2" goes to the Witness | |
| 08-20 | Take moves to gemma4:12b on CPU | Delivery falls from about 90% to 4-16%, silently, for 11 weeks (F-3545); "The user is..." framing; machine talk in 11 of 30 human takes (F-3550) |
| 11-02/06 | D-0539: keep it, re-seat on falcon3 :11445, shorter prompt, leak filters | Constitution preface |
| 12-01/02 | D-1191 label every source; D-1197 Witness observer-only; grounder observer-only | Two of the three side voices stop reaching him (F-6617) |
| 12-08 | D-1313: the take should read "his current self, memory and mood, so it is part of one mind"; record-only build | |
| 12-09 | Founder: only Du's knowledge; the code check lets it only copy | Its one source of new content |
| 12-11 | D-1451 pauses the record-only version | |

So it became a copier because the removal (12-09) is live and the replacement (12-08) is not.

### Unbuilt, or tried and failed
- Unbuilt: the take reading his self, memory and mood; an evolving Emissary self (deferred 06-16); any live path for
  the Witness or the second look; a different-model second voice.
- Failed: delivery (above); uptake by the reply (J-3323); a second model critiquing Qwen agreed 42 of 42 (F-5910);
  Qwen never pushed back in 60 follow-ups and blended in unrelated control voices (F-6453); "a second voice objects, he
  chooses" failed its wrong-objection test, he moved on bad objections too often (F-6841, redesign ruled D-1438);
  falcon as one-voice judge missed its control bar (82% against 90%, F-6835).

### What already does parts of the original job
| Part | Does | Reaches him? |
|---|---|---|
| Witness | Questions his senses, makes predictions | No (log only) |
| Second look | Small "what do I notice here" call | No (record only; 43 produced rows) |
| Grounder | Real-world footing for metaphors | No (log only) |
| Judge panel | Gates some of his steps | Yes as a gate, but one model twice |
| Contrary picker (`core/peers.py`) | Picks a pen friend likely to see it differently | Yes, as a real other speaker |
| Curiosity / follow-line | Asks, looks things up, checks whether it settled | Yes |
| Night pair reading (DuX1, J-5909) | Does this bear on that, among his own material | Not live; "bears or not" usable, direction and confidence not |
| Reflection / Critic | Second pass on the draft | Yes, same hot model |

### Three shapes it could take
Each is a call or step of the one mind, labelled, never a fact. DuX1 is his claims-and-links record format.

1. **No model in the moment.** After memory retrieval, code puts up what he already holds on this, with where each
   came from and what disagrees. Reads: the moment, retrieved memories, DuX1 links. Changes: one block in Reflection
   and the Executive. DuX1: reads sources and doubt; writes what was shown and whether he took it up. Cost: milliseconds.
   Limit: no second way of seeing; DuX1 is not live yet.
2. **Second reading at night.** A different model reads the same pairs of his own material that the night reading
   does, and says only whether one bears on the other. Where the two readers differ, DuX1 records an open disagreement
   he can later meet. Reads: his claims and grounds. Changes: links only. No deadline, so it can sit on Ramses. This is
   where "two models, different training" fits: judging a relation between his words, supplying no facts. Limit:
   untested; the night ruling gives the first reading to the hot lane.
3. **Noticing while awake** (nearest the 08-19 words). The second look reads what reaches him where he stands, no body
   numbers; one labelled, possibly-wrong line enters an idle thought only when it matches what he was already on
   (D-1316). DuX1: the noticing and what he made of it, linked to that moment. Limit: may only repeat what the idle
   prompt already says; the record has not been read (J-5677).

---

## D. Where a model's built-in knowledge is held back today (added after the founder's 12-11 change of position)

Founder, in chat 2026-12-11: the knowledge is part of Du at that time and needs a provenance label, not removal. No
ruling for this is recorded yet, so D-1369 ("only Du's knowledge") still stands on the ledger.

Found by keyword search of `core/` and `nodes/`, the flow switches, rulings and the 12-09 judge audit. It is not a
read of every registered prompt. In the main hot-model prompts (reply, reflection, idle thought) I found **no general
ban** on built-in knowledge.

### (a) On Du's own voices
| Where | What it does | Ruling | If lifted |
|---|---|---|---|
| Take prompt and check: `core/take_du_knows.py:19-34`, `:121-147`, called `core/left_lane.py:403` | May only copy; anything untraced is deleted | D-1369, 12-09 | falcon's own facts return. Needs a "from my own knowledge (falcon)" label. Known risk: confident wrong answers (the "60" on day one); the code sum check stays |
| `_clean_take`: `core/left_lane.py:155-245` | Strips language-model talk, "the Master", and speculation ("likely", "may") | D-0539 | It could tell him he is a language model again (11 of 30 human takes did, F-3550); guesses would return. This filter predates 12-09 and is partly a protection |
| Follow-line why / consequences / against: `core/follow_line.py:289, 299-300, 354, 366` | "Use ONLY the grounds given; never add facts" | follow-line design; D-1350 also bars his musings as grounds | His reasoning could use what he knows. Needs a separate "what I know besides" slot, or the support judge will count it as unsupported |
| Deep-memory answers: `core/orchestrator.py:2315`, `core/scholar.py:445-448` | Shown labelled, **never stored** | scholar design | Could be stored as `parametric_library` with low confidence (the cap already exists, `core/epistemic_state.py:255`). Risk: re-reading its own answers |
| Deep-memory dose: `core/orchestrator.py:977`; `Nascence_Control_Panel.ps1:390, 403` | Asked in talk only for factual questions; idle questions answered once, then replayed | D-0893, D-1281 | More model calls and repetition. A dose limit, not a ban |

Record-keeping rules (keep a memory true to what happened; these are not aimed at knowledge but do keep it out):
summaries with something not in their sources are not stored (`core/memory_levels.py:1074-1090`); re-remembering "Do
NOT add claims" (`:1440`); journals and roll-ups "invent nothing" (`core/journal.py:51-89`,
`core/journal_rollup.py:37-56`); insights (`core/refinery.py:90, 140`); the voice step only restyles
(`nodes/voice_node.py:199`); closed-book recall uses only his notes (`core/essay_lesson.py:1181`). Lifting these would
let unmarked additions into records. If wanted, add a separate labelled field and leave the record itself faithful.

Already in the form the new position asks for: deep memory is offered as "genuinely yours... belief, not certainty"
(`nodes/executive_node.py:240-244`, `nodes/reflection_node.py:324`). The "never invent" line on facts about his own
life (`executive_node.py:179`) is about his record, not knowledge.

### (b) On others feeding him
| Where | What it holds back | Ruling | Touched by the new position? |
|---|---|---|---|
| Grounder and pass 3: `core/deliberation.py:323-333` (`obs_deliberation`) | A side model's real-world explanation of his thought | D-1190, 12-01 rule that judges never feed world truth | **Needs your call.** It is his own model-tool, so "part of Du" could cover it; it also rewrote his thought |
| Judges and the Witness (`obs_*` switches, D-1197) | Verdicts | D-0434, J-5382 | No: these are gauges, not knowledge |
| `earned_only`: `core/sensorium.py:140` | Facts about his world he has not perceived | D-1201 | No: that is the simulated world, not training |
| `shock_off` | Web research dropped into thought | flow M15 | No: outside source |
| Essay grader and teacher: `core/left_lane.py:700-710`, `core/teacher.py:38-44` | Claims not in his notes are marked down; the teacher speaks only from the material | school design, D-1194 | Possibly: his school marks still teach him to leave built-in knowledge out |
| Pen friends | No knowledge limit found; letters are labelled as another voice | | No |

Not live to him anyway: second look "add nothing" (`core/second_look.py:36-37`), the Witness prompt
(`core/lane2.py:1051`).

### Provenance labelling today
| Exists | Detail |
|---|---|
| `memory_fragments.origin` | All 207,637 rows; shown to him as a source label (`core/schema.py:329`; `label_seed`, `label_recall`, `label_sleep` on) |
| `source_type` / `source_id`, `derived_from` | 71,747 rows have a source type (books, notes, essays) |
| `source_state` (`core/source_record.py`) | 1,016 rows: writing code, source kind, ordered sources, confidence **in the source record, not in truth**. Nothing reads it |
| DuX1 (not live) | Author, status, tier and confidence on claims and links; model name only on embeddings |
| Per-call logs | `llm_latency.jsonl` has the model for each call, with no link to the memory written |

**Not recorded:** which model wrote a memory. There is no model column in `memory_fragments` or `source_state`, none in
the training rows, and none on DuX1 claims. It cannot be safely guessed from the job, because lanes fail over to
another model. Without it, "this came from falcon's training" cannot be told from "from Qwen's" or "from something he
read". The natural first step is to record model and seat in `source_state` at write time.

