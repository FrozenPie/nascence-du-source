# Hot lane llama-server vs ollama, varied system prompts, judge-panel comparison (J-4616, 2026-11-27)

Protocol: `hot_lane_llama_branch_design_J-4373.md` section 4. Du down. qwen3.5:9b on both arms. Arm A ollama :11433 (num_ctx 8192, think false,
format json). Arm B llama-server on spare port 11450 by the J-4373 recipe (-c 8192 -np 1 --jinja --flash-attn auto, json_object, enable_thinking false).
Data and scripts: `docs/lab/J-4616_data/`. Live data/ untouched (system prompts built inside lab_env isolate()).

## Corpus (a deviation from the pre-registration)
100 real idle user prompts from `data/idle_prompt_samples.jsonl` (kept only if system+user <= 20000 chars so they fit 8192 tokens), each paired with a
system prompt rebuilt by the real `InnerMonologueNode._build_system_prompt`. The 256 live system hashes cannot be recovered: provenance stores hashes only,
not text. So 16 distinct variants were rebuilt (12 places x wandering x mid-thread x follow-line); 14 were used, round-robin within the wandering/mid class.
This is a varied-prompt corpus, NOT the live variant frequency (no top-37% hash weighting). Both replay orders (forward, reversed), 100 calls each, per arm.

## Results
- Parse / think-leak: ollama 99/100 parsed fwd, 100/100 rev; llama 100/100 both; think leaks 0 everywhere. Not worse on llama.
- Wall per call (median): fwd ollama 5.98 s vs llama 5.91 s; rev 6.06 vs 6.43. Paired drop (ollama minus llama) median -0.04 s fwd, -0.36 s rev, means -0.49 and
  -1.82 s. D-0529's bar (>= 0.5 s drop per idle call) is NOT met on varied system prompts. Decode speed per token is ~11% faster on llama (39.9 vs 35.9 tok/s),
  but llama outputs ran longer (median 167 vs 152 tokens), which eats it.
- Prefix reuse (llama cache_n / (cache_n + prompt_n)): mean 0.49, median 0.57; the two variants with 62 calls each ~0.5; some variants 0.0-0.2 (alternation evicts the single cached prefix).
- Judge (falcon3:7b on :11440, one blind order-randomised call per pair, thoughts only, fwd pairs): llama preferred 62 of 99 = 0.626 (95% CI 0.53 to 0.72), 1 pair skipped.
  Confounds: the judge shows strong position bias (first-listed won 62.6%; llama won 73% when listed first, 50% when second, balanced estimate ~0.61) and a length bias
  (the longer thought won 74 of 99; llama's thought was longer in 59 of 99; mean 296 vs 266 chars). Retest agreement of repeated calls 0.99 (two judge runs overlapped by accident).
  The NO-GO bar (llama win-rate below 45%) is not triggered, but the win-rate is not evidence llama thoughts are better.

## Reading
Quality: no sign llama is worse (parse, leak, panel). Speed: the 0.84 s idle drop measured on one system prompt does not survive varied system prompts (median about 0).
D-0932's defeater is met; the founder go/no-go is open (decide entry spawned).
