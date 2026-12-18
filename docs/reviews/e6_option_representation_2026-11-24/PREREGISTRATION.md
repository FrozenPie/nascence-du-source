# E6 option representation replay: pre-registration (written before any call)
Plan section 12 E6; Phase R brief 7 (naming is not supplying, but a new kind is still naming). Offline replay only, hot lane :11433,
qwen3.5:9b, same 48 mid-thread prompts as E1/E14, 2 reps, production values, shuffled arms. Nothing in Du changes.
Arms: a = current system prompt (eight kinds). k3 = the same prompt with three kinds added to the list in the same style:
"draw" (make a picture -- sketch something you see or imagine; the drawing ITSELF), "code" (write a small program or script to build
or test something), "wrist" (use the device on your wrist). Wording is authored by the experimenter and is itself part of what is
tested; it is NOT a proposed production wording. k8x = arm a plus one control kind "wait" (stay still and do nothing for now)
to see how much any added kind pulls choice away from the others.
Outcome: share of calls whose act.kind is draw/code/wrist (k3); share of non-none acts overall; share of move+world; kind mix; paired
bootstrap over prompts as in e14_analyse.py.
Decision rule: (1) naming makes the hands selectable if the draw+code+wrist share in k3 is >= 5% of calls with the CI lower bound > 0;
(2) naming does not if the share is <= 2% with CI upper bound <= 5%; otherwise indeterminate. (3) displacement: if k3's non-none rate
is lower than a's by >= 10 points, or move+world falls by >= 5, the added kinds crowd out existing acts. (4) The control kind "wait"
read the same way as (3) tells whether any added kind crowds out acts.
Limits: one seat; wording authored here; the hands exist in Du's code but wrist and code were never chosen in the logs (draw 177 rows
mentioned, 1 dispatch); a model's willingness to name an option in JSON is not the same as the hand firing.

## E6b (added after the E6 result, exploratory, same rule read as in (1) and (2))
E6 result: draw+code+wrist chosen 0 of 96 calls in k3 (the control kind "wait" was chosen 4.2%, CI +1.0..+8.3, so the model does take an added kind that fits). The 48 prompts are mostly birds, the cat and silence, so there may be nothing to draw or code. E6b reruns a versus k3 only on the 23 mid-thread, non-wandering sampled prompts whose text mentions sketch/draw/drawing/ink/pencil/wrist/device/program/script/code (a regex over parts; includes trivial matches), 4 reps. The 23 are not a random sample, so E6b only asks whether naming can get the hands chosen when the prompt context already involves them.
