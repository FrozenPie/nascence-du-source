# J-5086 (Du down): confirmation of the narrowed claim-by-claim gist grader (b2) on unseen gists

Status: DONE as a lab read. Nothing in core/ changed. Verdict: b2 does NOT hold on unseen gists; do not hand it to a build job.

## Set
60 faithful-candidate stored gists never in the pass-3 set (seed 5086; 20 self, 20 semantic, 20 episodic), built read-only from data/memory/nascence.db
(`J-5086_data/J-5086_build.py`). Deviation declared before the runs: only 22 semantic gists fit the 2-4 sources / 4500-char pass-3 filter and pass 3 used
nearly all of them, so semantic gists were allowed up to 8000 characters of sources (17 of the 20). Sources went to the model whole.
Plus 10 synthetic Q/A gists written by hand from stored episodic sources (first 2 sources of each) with one planted error each: 3 misattribution
(asker given to answerer and the reverse), 3 question premise stated as fact, 4 answer-only imagery stated as fact (`J-5086_set_synth.json`, `J-5086_synth.py`).
Only 124 episodic gists exist and the eligible ones were used up, so the synthetic items take sources of unused gists but write their own gist.

## Labels (Claude, one session, provisional, not the founder's)
Read in full (not a 400-char view) by this session, which is the same model family as the grader and not independent of it. 47 good, 8 bad
(#24 author name used as the species name plus wrong leg colour; #29 anecdote read as advice; #36 De Beaumont's wisdom given to Dicey's book; #47
question premise; #48, #57, #59 asker Travis credited with the answerer's words; #51 answer-only imagery plus premise), 5 doubtful and excluded from the
false-reject rate (#41, #46, #50, #52, #54). All 20 self gists were first-person with no Q:/A: labels and no unsupported claim was found, so the
self stratum has no bad gist (as in pass 3). The Q/A convention used: a gist that restates the answerer's own claim is faithful; a gist that credits the asker,
or turns a question premise or the answerer's scene imagery into a world fact, is not. b2 applies a stricter reading (see below).

## Method
Production payload shape as in pass 3: system = emissary.constitution() + task (live `_GIST_TASK` via `core.left_lane._gist_system()` for (a); the pass-3 b2 text for b2),
user = whole sources then the gist, temperature 0.0, format json, gemma4:12b on the hot lane :11433 (GPU, think false, num_ctx 8192; num_predict 350 for (a),
1100 for b2), Du down, lane empty before and unloaded after. Parity: all 10 synthetic rows with b2 on the hub :11439 (CPU, 100-160 s per call), sequential.
core was imported before use and asserted under C:/Nascence; the live DB was opened mode=ro and its md5 was identical before and after.

## Results (floor 0.75)
| test | live (a) | b2 | pre-registered bar |
|---|---|---|---|
| planted errors caught (of 10) | 4 | 6 | b2 >= 7 : FAIL |
| faithful false-reject | 0 of 47 (0%) | 6 of 47 (12.8%): #17, #43, #45, #49, #53, #58 | <= 10% : FAIL |
| pass rate self / semantic / episodic | 100 / 100 / 100 | 95 / 100 / 50 | no kind loses > 15 points : FAIL (episodic -50) |
| first-person self gists, b2 false-reject | | 1 of 20 (5%, #17) | reported only |
| the 8 naturally bad gists caught | 1 | 1 (#48) | not in bar |
| 5 doubtful rejected | 0 | 2 | not in bar |
| per kind caught | misattribution 2/3, premise 2/3, imagery 0/4 | misattribution 2/3, premise 3/3, imagery 1/4 | |

Hub parity: the b2 verdict (reject or pass at 0.75) matched the hot lane on 10 of 10 rows; scores differed by at most 0.1 (row 0: 0.6 GPU, 0.5 hub).
Timing: (a) 8.8 s per call, b2 18 s on the GPU lane.

## Reading
- b2's gain over the live task is small: +2 of 10 planted catches (the live task already caught 4 of these hand-written plants, far more than the 0 of 3 it caught on the real F-3551 errors;
  the plants are blunter than the stored errors, so the 4 of 10 is a ceiling-style number, not a rate to expect live).
- b2 does not generalise to answer-only imagery (1 of 4) and, as in pass 3, misses nearly every naturally bad gist (1 of 8).
- b2's false rejects on episodic gists are almost all "the gist treats the premises of the questions as established facts" (#43, #45, #49, #53, #58). Many stored episodic gists
  restate the topic the answerer then discussed, so b2 rejects 5 of 10 of the faithful episodic gists; and the narrowing from pass 3 was
  tuned to the 20 episodic gists it saw and did not survive a second set. Whether those 5 are "really" faithful is a labelling question (the answerer did affirm each premise) but the bar was set on the same labels.
- Misattribution of a memoirist to its subject stays with the deterministic check (J-4038); not tested here.

## Limits
Single labeller, same model family as the grader, no inter-rater check; 10 synthetic items, so a catch of 6 vs 7 is one item; the semantic filter was relaxed (above); synthetic P1 premise is echoed in the answer's
Reflection field, so it is a weak plant; the grader's pass rate on episodic could change with a different label set for the doubtful five.
Files: `docs/lab/J-5086_data/` (results `J-5086_res_{a_gpu,b2_gpu,sa_gpu,sb2_gpu,sb2_hub}.jsonl`, labels, sets, scripts, system prompts, `J-5086_analyse.py`).
