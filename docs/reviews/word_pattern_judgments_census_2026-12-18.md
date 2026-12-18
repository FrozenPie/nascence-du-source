# Census: where code judges what free text means by words or regex (2026-12-18, J-6333)

Read-only, no code changed, Du down. Plan: `docs/staged/sentence_meaning.md`.

## Summary

- **132 places** (one row = one judgement; a row can cover a block of lists).
  Acts on the world: 45. Writes memory or state (not world): 47. Changes only what Du sees: 26. Log or gauge only: 14.
- Fit for the sentence reader: **good 61, partly 56, no 15**.
- Liveness: 50 with a caller or flag seen (Y); 6 shadow or off; the other 76 are **C**: the code path
  exists, its caller was not traced. Treat C as unverified, not as live.
- The most repeated shape is the hand gate's (will, negation, other agent, wish) rebuilt separately in literal_will,
  conversational_action, promised_deed_shadow, the thought-loop latches, the letter triggers and garden netting.
  One sentence record would serve all of them.
- S1 caveat for every "good": the reader made no false act but found only 8 of 26. It can veto sooner than it can trigger.
- Where the text is the world's own templated line (procedures, item_recall), the fix is a structured outcome flag.

## Top ten

Order is a judgement of (acts on world or memory) x (known failures) x fit, not a computed score.

| # | place | affects | failures | fit |
|---|---|---|---|---|
| 1 | Hand gate: core/literal_will.py classify, core/hands.py:78 wants, core/dispatch.py:57-101, 492 | W | F-7448 (3 of 26), F-2380 | Good on precision; recall still 8 of 26 |
| 2 | Old latches in InnerMonologueNode._think, nodes/inner_monologue_node.py:4768-4985 | W | F-2293; no literal_will gate before J-0467 | Good: route them through the same record |
| 3 | Letter triggers: nodes/inner_monologue_node.py:5186, 5399; core/peers.py:1582-2012 | W (sends letters) | F-3674, F-3767, F-3860, F-3976, F-5779 | Good: will vs question vs mention |
| 4 | Garden deeds: core/garden.py:1943-1949 and the _wills_* paths | W | F-2252, F-2348, F-2378, F-5691 | Good |
| 5 | Read / another book: nodes/inner_monologue_node.py:5438-5540; core/frontier.py:158-168 | W, M | F-3467, F-3573 | Good: purpose |
| 6 | Correction cues on his answers: core/competence.py:305, 1084 | M (Tier-4 labels) | F-3826 (3 of 3 false), fix F-4330 | Partly: purpose yes, who is right no |
| 7 | Stand fulfilled: core/commitment_ledger.py:490 _achieved_by | M | F-5027 | Partly: now behind an LLM judge (D-0815) |
| 8 | Direct mode and correction: core/orchestrator.py:212, 2508-2575 | S (critic overridden) | F-3450, F-3451, F-4009 | Good: request vs mention |
| 9 | Move destination guard: nodes/inner_monologue_node.py:900-992; core/sensorium.py:3338 | W | F-2227, F-2326 matched by search, not read | Good: to / from / negation is grammar |
| 10 | Cat deeds: core/cat.py:3390-3541; cat_harm.py:141; cat_tom.py:936; cat_call.py:99 | W | F-5467 (pet/petals, fixed), F-6341 | Good: act, target, negation |

## Method and limits

- An AST script walked core/, nodes/ and every script they import (only retention, state_guardian, supervisor; none
  judges meaning) for regexes, string collections used in text tests, `"word" in x` and `wants` calls. I read its
  one-line-per-group output and picked the meaning judgements. Most source was **not** read; "decides" often comes from
  names, word contents and nearby comments.
- A list could be missed if it is built at run time, loaded from a data file, or passed to a helper under a lower-case
  name. Single `"word" in text` tests (sensorium weather, sea state, fire state strings) were mostly treated as reading
  state strings and left out. LLM judges and embedding thresholds are out of scope.
- "failures" are finding ids from a keyword search of `docs/findings.jsonl`, read as short excerpts. "(area)" or
  "matched, not read" means the link is weaker. "-" means none found by that search, not that none exists. Some were
  fixed since; `docs/decisions.jsonl` was only id-searched.
- Line numbers are at commit 1cf4e088 and point at the list or pattern, not always at the caller.

## Legend

affects: world = can cause a deed, letter or world change; memory = writes a ledger or state; sees = changes a prompt,
percept or reply mode; log = gauge or shadow. live: Y / C (untraced) / SH shadow / OFF.

## Full list

## His hands: deciding that a thought is a deed

| place | decides | affects | live | failures | fit |
|---|---|---|---|---|---|
| `core/literal_will.py:76-124, 269-510 (classify)` | is this a present will to act: negation, wish, hypothetical, retrospect, simile, abstract, other agent | world | Y | F-7448, F-2380, F-2885, F-6873, F-6943 | good: who / tense / negation / modal is what the parser reads |
| `core/hands.py:78 (_blocked), wants()` | verb + object in one unblocked clause | world | Y | F-7448 (3 of 26 right acts), F-2158, F-5336 | good: the S1 baseline |
| `core/hands.py:59, 66` | which objects count for sawing / felling | world | C | - | partly: object meaning is the embedder's job; recall is open |
| `core/dispatch.py:57, 91, 101 (_fire, _look, _move lists)` | which hand a verb and object mean | world | Y | F-7448, F-2162, F-2205 | good: the act match |
| `core/dispatch.py:492` | perhaps / might / could means do not route | world | Y | - | good: modality |
| `core/dispatch.py:458 -> core/intentions.py:141` | "never mind" drops a staged intention | memory | Y | - | good: purpose and negation |
| `nodes/inner_monologue_node.py:4768-4850` | record player and first fallback latches | world | Y | F-2293 | good: same judgement as hands, no shared gate |
| `nodes/inner_monologue_node.py:4851-4985` | move / tea / fire latches via hands.wants phrase lists | world | Y | code comment 4821 (the earlier form had no gate) | good: will vs wish vs report |
| `nodes/inner_monologue_node.py:5055` | plant names in the thought choose what the deed touches | world | C | - | partly: thing reference |
| `nodes/inner_monologue_node.py:5438-5450 (_wants_read)` | does he want to open or read the book | world | Y | F-3467, F-3573, F-1825 | good: purpose |
| `nodes/inner_monologue_node.py:5536; core/frontier.py:158, 168` | does he ask for another book / is a question only procedure | world,memory | Y | F-4354, F-5549 (matched, not read) | good: asks vs reports |
| `nodes/inner_monologue_node.py:5186 + core/peers.py:1872-2012` | does he mean to write back, and to whom | world | Y | F-3674, F-3860, F-3976, F-5779 | good: a question about replying is not a will |
| `nodes/inner_monologue_node.py:5399` | does he mean to write to Travis | world | Y | F-3767 | good: purpose |
| `core/peers.py:1582-1782 (_Q2FRIEND, _INIT_INTENT/_NEG)` | does he want to put a question to a friend / start a letter | world | C | - | good: intent + negation |
| `core/letter_store.py:429, 447` | is the text about a letter to Travis / the letterbox | world | C | - | partly: topic mostly |
| `nodes/inner_monologue_node.py:637, 641, 785, 810` | is he observing or writing a record of a real object | world,memory | C | F-2739, F-2402 | good: doing-now vs imagining |
| `nodes/inner_monologue_node.py:900-992 (_MD_*)` | is a place named a destination, a source, passed through or an idiom | world | Y | F-2227, F-2326 (matched, not read) | good: to / from / negation is grammar |
| `nodes/inner_monologue_node.py:1004-1008, 1149-1156` | does he mean the letterbox or gate errand | world | Y | - | good: will + object |
| `nodes/inner_monologue_node.py:1278-1290 (_JUST_DID)` | does he say he just did a deed | sees | C | - | good: tense |
| `nodes/inner_monologue_node.py:6870 (_flow_look_expected)` | weak intent about looking | log | C | - | good: modality |
| `nodes/inner_monologue_node.py:7110` | does the act object refer back ("it") | world | C | - | partly: reference carry, unscored in S1 |
| `core/garden.py:1943-1949 (_NET_*)` | netting: perceived, refused, felt want, intransitive | world | Y | F-2252, F-2348, F-2378, F-5691 | good: will vs seeing vs refusing |
| `core/garden.py:1281-1288 (_wills_compost / water / wood), 1585-1665, 2298, 2490` | which garden deed is willed | world | Y | F-2348, F-2378 | good: act match |
| `core/garden.py:1849-1871, 1169-1177` | which thing is put / carried / looked at | world | Y | F-1847 | partly: thing match |
| `core/garden.py:1549 (_RESTLESS_IDIOM)` | "same ground" is idiom, not digging | world | C | - | good: metaphor check |
| `core/garden.py:769; core/garden_knowledge.py:280, 297` | is he looking into a plant trouble and which plant | memory | Y | F-2239, F-4501 | partly: purpose yes, cause no |
| `core/study_life.py:1035-1580 (act, take, put)` | which study deed | world | Y | F-2941 | good: act + object |
| `core/study_life.py:1713-1940 (_look_books, _look_inner, draw_sketch)` | what he means to look at or draw | sees,world | C | - | partly: thing match |
| `core/sensorium.py:2306-2364 (_strict_test, _ABSTRACT_NOUNS, _figurative_object)` | is the tested object real or figurative | world | C | - | partly: parser finds the object, abstractness needs the embedder |
| `core/sensorium.py:2554-2828 (_shore_act, _wood_look), 4048-4405 (look, act targets)` | which object a shore / wood / study deed hits | world | C | F-2939, F-2206 | partly: thing match |
| `core/sensorium.py:1543, 1933-1970 (_garden_look, _tide_look, _shore_look)` | which thing he looks at | sees | Y | F-2205, F-2206 | partly: thing match |
| `core/sensorium.py:3338, 3466` | is a place word a destination or something left | world | C | - | good: to / from |
| `core/shore_life.py:384, 475, 1217` | write in sand / cairn / about the sand | world | C | - | good: act + object |
| `core/life_shore.py:922 (_LOOK_CLAUSE)` | is this clause a look at a creature | world | C | - | good: act |
| `core/fieldcraft.py:462-512, 1153, 1253-1572` | whittle what, which trail, glass, find south | world | C | - | partly: act + object |
| `core/wood_dig.py:89; core/wood_life.py:352-390, 924, 971` | which dig / wood tool / tree deed, and dig idiom | world | C | - | partly: act, object, metaphor |
| `core/drawing_hand.py:40-148` | drawing medium, subject, "the last one I made" | world | C | F-6943 | partly: subject extraction yes; regex format parts stay |
| `core/code_hand.py:69-130, 337` | what program he asks for | world | C | F-6138 (audit, not a failure) | partly: request extraction |
| `core/web_hand.py:64-106, 258` | does he mean the encyclopedia, not a spider web | world | C | - | good: word sense |
| `core/expression.py:183, 197` | does he mean to hum or whistle | world | C | - | good: will |
| `core/wrist_device.py:52-286` | does he check, remove or put on the wrist device | world | Y (flag live) | - | good: act + object |
| `core/keepsakes.py:52-103, 370` | does he keep or give a thing, or an idea | world,memory | Y | F-7113 is a different instrument; none found | partly: idiom vs object |
| `core/object_places.py:27-73; core/care_package.py:213, 265` | does he name the parcel / an object's cause | sees,memory | C | F-2391 | partly: thing |
| `core/self_ask.py:28 (_TOPICS)` | is he stuck on a dry lamp or missing oil, so ask | sees | C | - | good: state of thing |

## Cat and animals

| place | decides | affects | live | failures | fit |
|---|---|---|---|---|---|
| `core/cat.py:2683-2801, 3390-3541 (_react_impl), 2763-2772` | is he tending, waking, playing with her; which cat | world | C | F-5467 (pet/petals fixed) | good: act + target |
| `core/cat.py:3713; core/cat_tom.py:139` | is this phrase a name given to a cat | memory | C | F-6341 | partly: naming |
| `core/cat_tom.py:125-129, 936` | does he drive the other cat off | world | C | - | good: act + target |
| `core/cat_call.py:99-103` | does he call her, and how | world | C | - | good: act |
| `core/cat_harm.py:141-143` | does he bury her or tend her | world | C | F-4766 (none shown) | good: act; negation not checked by the words |
| `core/cat_referent.py:42-58; core/activity_sighting.py:24` | which cat a sentence is about | memory | Y (naming rows) | F-6771 | partly: reference |
| `core/name_resolver_shadow.py:32` | what was named | log | SH | - | good: - |

## Replies and human messages

| place | decides | affects | live | failures | fit |
|---|---|---|---|---|---|
| `core/conversational_action.py:130-263 (_G_*)` | did his spoken reply commit to a deed | world | Y (F-6294) | F-5962, F-6294 | good: the same grammar, hand-built |
| `core/promised_deed_shadow.py:30-66` | promise made with no deed | log | SH | F-6090 | good: - |
| `core/orchestrator.py:212; 2569-2575 (_is_correction)` | is the person correcting him | sees | Y | F-4009 (area) | good: purpose of their sentence |
| `core/orchestrator.py:27` | does the message refer to earlier talk | sees | C | - | partly: reference |
| `core/orchestrator.py:697-724` | asked where he is / his cat / what he read | sees | Y | - | good: question and topic |
| `core/orchestrator.py:2508-2566 (_human_requested_direct_mode, _is_world_topic)` | plain-words request: lowers metaphor, overrides critic | sees | Y | F-3450, F-3451, F-4009 | good: request vs mention |
| `core/orchestrator.py:2623-2654` | cognitive mode: existential / social / reflective | sees | C | - | partly: purpose; "hi " is a substring cue |
| `core/social_model.py:41, 99` | person corrected him (social state) | memory | C | F-2282 (area) | good: purpose |
| `core/competence.py:305-328, 1084` | their words confirm or correct a prior answer (Tier-4 label) | memory | Y | F-3826 (3 of 3 false), F-4330 (fix) | partly: reads purpose, not who is right |
| `core/competence.py:234, 525` | did he abstain | memory | Y | F-0456 (area) | good: cannot / unsure |
| `core/farewell_echo.py:65-82` | is it a goodbye | sees | C | - | good: purpose |
| `core/grounding_injection.py:452; core/social_cognition_shadow.py:86, 173` | goodbye / what kind of social move | sees,log | C;SH | - | good: purpose |
| `core/internal_context_gate.py:78-82` | is the text addressed to Travis | sees | Y | F-4125 (area) | good: who is addressed |
| `core/peer_model.py:94-112` | you / I framing, "nothing new" | memory | C | F-3739 | partly: - |
| `core/identity_estate_ask.py:67-134, 247-273, 97-117` | is a question about himself or his abilities | sees | Y | F-2769 | good: question about whom |
| `core/retrieval_probe.py:43-49` | world or self query | log | C | - | partly: topic |
| `core/scholar.py:52, 302-315` | name talk; non-answer; one-word query | sees,memory | C | - | partly: non-answer = refuses |
| `core/memory_service.py:99, 555` | does he ask to reopen a life chapter | sees | C | - | good: asks vs mentions |
| `core/chapters.py:351-354, 570` | I-verb sentences; "I am Travis" claims | memory | C | - | good: who |
| `core/wrist_interview.py:106, 236-316, 613` | is he asked to name, call or be quiet; does he answer, deliberate, refuse | sees,memory | C | - | good: built for this reader |
| `core/librarian.py:68-156` | the question he carries, to ask the library | sees,world | C | F-7088, F-3539 | partly: clause finding yes |
| `core/library_hand.py:491` | what subject he wants a book on | world | C | - | partly: object extraction |
| `core/web_research.py:151; core/lane2.py:1987` | question words / sun topics | sees | C | - | partly: - |
| `core/task_constraints.py:32-47` | arithmetic or length demand in the message | sees | C | - | no: format-like |

## His thought: what goes to memory or the ledgers

| place | decides | affects | live | failures | fit |
|---|---|---|---|---|---|
| `core/answer_kind.py:23-32` | decision / observation / metaphor close | log | Y (record only) | F-7378, F-7411 | good: purpose label is the S0 field |
| `core/commitment_ledger.py:490-510 (_achieved_by)` | did a deed fulfil a stand (word overlap) | memory | Y (judge gates it, D-0815) | F-5027 | partly: same act yes, fulfilment no |
| `core/commitment_ledger.py:345-364` | is a commitment attractor talk or felt | memory | C | - | partly: abstractness |
| `core/closure.py:929-961, 133-142, 629` | is a commitment a book or writing stand; first person; grounds cited | memory | Y | F-4506 | partly: - |
| `core/deed_kind.py:15-33` | writing / reading / world deed | memory | C | - | good: act |
| `core/frontier.py:1440 (resolve_if_addressed)` | did he answer an open question | memory | SH unless lexical_resolve_mode=close | F-5530 (area) | no: needs truth of answer |
| `core/frontier.py:51, 57` | self question; is it a mystery | memory | C | - | partly: - |
| `core/follow_line.py:160-179` | intention, self-sealing, factual or self question | memory | Y | F-4562, F-5015, F-1321 | partly: intention yes, self-sealing no |
| `core/curiosity_queue.py:38-62` | first person, house, fiction frame: may it be looked up | sees,memory | C | - | partly: who yes |
| `core/curiosity_worth_d.py:39-40` | is a question relational or generic | log | C | - | no: quality |
| `core/procedures.py:49-73, 200-225` | did the world refuse; was the answer praise | memory | Y | F-7432 | no: world's own lines: needs an outcome flag, not a parser |
| `core/item_recall.py:34` | did the deed fail for a missing item | memory | Y (flag 1) | - | no: same: outcome flag |
| `core/stand_not_done.py:32` | "I did not / never" | memory | OFF (F-6529) | F-6529 | good: negation + who |
| `core/contradiction_gate.py:34, 40` | abstract vs concrete claim | memory | C | F-2626 (area) | partly: embedder |
| `core/moment.py:37, 85` | source of a thought: dream, memory, imagination | memory | Y | F-5095 (area) | good: remembers / imagines |
| `core/memory_levels.py:186, 492-493` | third vs first person insight | memory | C | F-3773 | partly: who |
| `core/becoming_nodes.py:72-75; nodes/subconscious_node.py:1990` | lived, first-person, "not X but Y" | memory | C | F-4459 (area) | partly: who and negation |
| `nodes/subconscious_node.py:565, 574, 2195` | self-reference, banned stock openings, not-yet-crossed | memory | C | - | partly: - |
| `core/concerns.py:70` | which standing aim a concern serves | sees | C | - | partly: embedder |
| `core/climate_engine.py:361-366` | autonomy / belonging pressure from text | memory | C | - | partly: negation ignored |
| `core/guidance_learning.py:628-631, 874` | is a lesson about self, world or method; farewell | memory | Y | F-3769, F-5174 | partly: topic |
| `core/affect_labeling.py:55-83` | did he name a feeling, not an abstraction or a negation | memory | C | F-6146 | good: who, negation, abstract |
| `core/thermal_relationship.py:39-42` | warmth or cold enjoyed or suffered | memory | C | - | partly: negation ignored |
| `core/missing_object_flags.py:56-88` | does he wish for an absent thing | log,memory | C | - | good: wish / lack |
| `core/object_hypothesis.py:38-283` | a claim about a thing's cause or place | memory | Y | F-5025, F-5167 | partly: subject and relation yes |
| `core/recall_world_check.py:35-38` | a claim that a thing is in a place | log | Y | F-7087, F-7113 (0 of 23 wrong verdicts right) | good: place claim |
| `core/world_ledger_rollup_gate.py:14-16; core/world_state_gate.py:9` | conditional / metaphor, lamplight claim | memory | C | - | partly: metaphor weak |
| `core/provisional_identity.py:395` | made-mind theme | memory | C | - | no: topic |
| `core/light_event_gate.py:16-36` | is the input about him | memory | C | - | partly: who |
| `core/pursuits.py:68; core/self_efficacy.py:102; core/stream_drive.py:64-67; core/deliberation.py:116-131` | self / identity / activity / volition markers | memory,sees | C | - | partly: topic; volition is G |
| `core/guidance_behavior_control.py, core/self_other_delta.py:77-93` | disagreement or correction from a peer | memory | C | - | good: purpose |

## Gauges, shadows, prompt and dream shaping

| place | decides | affects | live | failures | fit |
|---|---|---|---|---|---|
| `core/lane2.py:1681-1875 (_metaphor_flags, _figurative_flags)` | is the Witness line figurative | log,S (3424 branch) | Y | F-1951, F-2007, F-3837 | no: parser cannot judge metaphor |
| `core/lane2.py:1911-2158, 1994 (_invention_check), 2343-2700` | does the line name something not perceived; sun/clock claims | log,memory | Y | F-1936, F-1962, F-2932, F-2058 | partly: negation and place yes, truth no |
| `core/lane2.py:1279-1308, 4040-4096` | broke-guard and claim class | log,memory | Y | F-5744 | partly: - |
| `core/lane2_notice_check.py:59-466` | does a percept claim match the gauges | log | C | F-2731, F-2533 | partly: number-to-subject binding is grammar |
| `core/lane2_notice_unsupported.py:68-102` | negated mention | log | C | - | good: negation |
| `core/narrative_quality.py:83-96` | agentic / helpless / communion wording | log | Y | - | partly: negation yes, quality no |
| `core/left_lane.py:156-226, 665` | substrate or "the user" talk in a line, drop it | sees | Y | - | partly: topic |
| `core/model_client.py:1156-1160` | assistant preamble or offer | sees | Y | - | no: format-like |
| `core/prompt_budget.py:81-85` | which prompt lines are about now (person, cat) | sees | C | - | no: mostly headers |
| `core/stale_patch_cue.py:105` | does he state a verdict on himself | log | SH | F-4128, F-5392 (area) | good: - |
| `core/urgency_shadow.py:66; core/tag_capture_shadow.py:70-79; core/plant_cause_shadow.py:75; core/visitor_shadow.py:56; core/gist_claims_verifier.py:42-51; core/common_ground_shadow.py:90-99` | urgency, refusal, cause, assent, speaker claims | log | SH | - | partly: good test beds, no effect |
| `core/speech_function_gauge.py:148-172` | narrating vs rehearsing | log | C | - | good: purpose |
| `core/interests_view.py:41-42; core/monoculture.py:102; core/peer_metrics.py:32-35; core/self_surprise.py:29; core/wandering.py:220` | topic share gauges | log | C | F-4323 | no: topic counting |
| `core/epistemic_affordance_advisor.py:160-331` | is uncertainty structured and worth an action | sees | Y | F-2465 (area) | partly: question yes, value no |
| `core/source_sight.py:22-81` | does the thought concern his own code | sees | Y | F-3570 | partly: topic |
| `core/book_residue.py:62-64; core/symbolic_reading.py:37` | self vs world residue words | sees,memory | C | F-3820 | no: topic |
| `core/ambiguity_window.py:116-462` | does "it/them" or a physical phrase need clarifying; literal vs figurative | sees,world | Y | F-3147 | good: reference and literalness |
| `core/object_graph.py:584-586` | is a phrase gauge voice, not a thing | memory | C | - | no: format-like |
| `core/memory/key_shadow.py:72; nodes/memory_router_node.py:22` | junk entity keys | memory | C | - | no: fixed tokens |
| `nodes/dream_episode/seed_part_tensions.py:16, 31, 143` | banned dream words, summary openings | sees | Y | - | no: style filter |
| `nodes/dream_node.py:227, 250` | rest or abstract symbol in a dream | memory,log | C | - | partly: topic |
| `core/world_substrate.py:363; core/object_graph.py:120-124` | which object a phrase names; storm/fire predicates | sees,memory | C | F-2939 | partly: thing |
| `core/essay_lesson.py:1140` | did an answer fail to recall | memory | C | - | good: cannot |
| `core/self_implication.py:84-85` | echo of the prompt's wording | sees | C | - | no: echo match |
| `nodes/idle_thought/after_thought_ask_what_record.py:49-91` | asks what a record says, of whom | sees | C | - | good: question + reference |
| `nodes/idle_thought/first_person.py:18; after_thought_own_act_link.py:73` | second-person wording; failed deed line | sees | C | - | partly: - |
