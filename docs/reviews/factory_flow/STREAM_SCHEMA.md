# Stream trace: output format

For each destination you are given, trace BACKWARD from the outcome to where each piece of information entered. Read the code; the census rows are a starting point only.

Write two files: `docs/reviews/factory_flow/streams/<group>.jsonl` (one JSON object per line, one per stream) and `docs/reviews/factory_flow/streams/<group>.md` (under 700 words: the streams in plain language, worst losses first).

One stream object:
{
 "stream_id": "S-<group>-<n>", "destination": "...", "destination_file_line": "...",
 "purpose": "what this outcome is for, in one or two sentences",
 "optimal_need": [{"info": "...", "form": "whole text | number | list | reference", "source_class": "du_own | earned_world_percept | model_authored | judge_verdict | human_text | peer_text | system_generated | hidden_world_truth", "why": "..."}],
 "hops": [{"order": 1, "factory": "P-NNNN or module.function", "kind": "prompt | script", "file_line": "...", "receives": ["..."], "adds": "...", "drops_or_cuts": [{"what": "...", "file_line": "...", "how": "slice | filter | overwrite | never passed | label stripped"}], "product": "...", "goes_to": "..."}],
 "arrives_today": ["what the destination actually receives"],
 "missing_at_destination": [{"info": "...", "exists_where": "store or module that already holds it", "why_not_arriving": "..."}],
 "surplus": ["what arrives and is unused, duplicated or harmful"],
 "principle_breaches": [{"principle": "...", "what": "...", "file_line": "..."}],
 "changes": [{"factory": "...", "change": "one sentence", "kind": "input | label | merge | add_factory | retire | rewire | prompt_text | store", "size": "small | medium | large", "files": ["..."], "flaggable": true, "needs_founder": false, "founder_question": "", "expected_gain": "what the destination gains"}],
 "flow_volume": "how often this stream runs, if a log count is cheap (say which log)",
 "confidence": "verified | inferred | mixed", "unverified": ["..."]
}

Order hops from entry (1) to destination (last). `optimal_need` is your judgement of what would make the outcome best; say so plainly, it is not what exists. A change is `needs_founder: true` when it alters what Du sees, removes something, or touches a ruled principle; write the question you would ask.
