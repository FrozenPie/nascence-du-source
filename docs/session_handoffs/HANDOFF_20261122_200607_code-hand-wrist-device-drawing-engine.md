# Code hand, wrist device and drawing engine: designed, ruled, built flag-off and merged

## Session timing
- **Session started:** 2026-11-22 05:43:56 UTC
- **Last message before wrap:** 2026-11-22 20:06:06 UTC
- **Wrapped:** 2026-11-22 20:06:07 UTC

## Summary
Travis wanted an out-of-the-box way to interact with Du. We went from a Minecraft idea (Voyager and Project Sid) to a "code hand" (Du writes real files in a workshop), then to a wrist device that is how Du finds and is taught the new hands. D-1001 to D-1011 were ruled, three plans were staged, and the first builds were done by this session and one child session, merged into master flag-off. Du was not restarted, so none of it is running.

## Decisions
All ruled by Travis in this session unless noted.
- **D-1001** (code_hand): Phase 2 execution of Du's code uses subprocess-only isolation (python -I, timeout, memory cap, outbound firewall rule, static import/path scan). Phase 1 executes nothing. Claude had recommended Windows Sandbox; Travis chose the subprocess option. Defeater: any program that leaves its folder, imports core/nodes, touches data/ outside the workshop or uses the network.
- **D-1002**: workshop programs may not read data/ outside the workshop (memory stores, logs).
- **D-1003**: Du discovers the workshop through an in-world device, a laptop or a special wrist computer that works everywhere including the shore, general-purpose for the future, the code hand being its first function.
- **D-1004** (open, deferred): which model seat writes his code. Waits on the seat benchmarks (`docs/staged/moe_seat_benchmark.md`, D-1000). **D-1005** (open, deferred): CPU budget for workshop runs, same wait.
- **D-1006**: narrow setup routine. No note from Travis, the device itself is the introduction; starts about 5 minutes after process boot; describes only its own functions and never what to do; one time.
- **D-1007**: the device may notify Du about things when the founder needs to. **D-1010**: notices may be sent by the founder, and by a Claude session on the founder's say, each labelled with its real sender; cap 3 per hour; every notice carries an expiry. Claude's guard, not separately confirmed: notices are never computed from his state and never system-generated advice.
- **D-1008**: persona like Claptrap from Borderlands in a Pip-Boy wrist form (temperament only, no game lines); startup = process boot; 3-re-ask cap, retrigger on next boot or wake if not done; worn and not removable yet.
- **D-1009**: a prompt counts as ignored only if 60 s passed and he completed at least one thought since; setup is done when he has answered the device's questions (an interview); a small separate LLM for the device is founder direction, not yet a decision.
- **D-1011**: build order wrist device Phase A, then code hand Phase 1; the device explains how to use each hand, drawing included; the drawing engine's timings come from the seat benchmarks, not separate jobs.
- D-1012 was ruled by another session (prompt-writer LLM) and is not part of this work.

## Builds
- **Wrist device Phase A** (J-4896, done): `core/wrist_device.py`, one `wrist` registry row in `core/actions.py`, two hooks in `core/sensorium.py` (scene_line clause, look target), tests `scripts/_test_wrist_device_J4896.py` and `scripts/_test_wrist_device_sensorium_J4896.py`. Branch `jobrun/wrist_device_a` commit 3491fd7b, merged as e7e1e7d7. Flag `NASCENCE_WRIST_DEVICE` off|shadow|live, default off. Pending state is written by hand into `data/wrist_device.json` as `{"status": "pending"}`.
- **Code hand Phase 1** (J-4898, done): `core/code_hand.py`, family `code`, write-only workshop at `data/Workshop/<project>/`, shadow log `data/code_hand_log.jsonl`, nothing executes, model seat a single swappable setting, prompt P-0137 registered, test `scripts/_test_code_hand_J4898.py`. Built by the child session [Prep code hand, then drawing hand](#local_578e3b71-3648-4076-b632-cada1114cf56), branch `jobrun/code_hand_p1` (reviewed and fixed, head 4e6793e6), merged as 90f69c04. Flag `NASCENCE_CODE_HAND`, default off.
- **Drawing engine and eye** (J-4730 and J-4725 built but still open for the real run): `core/image_engine.py`, `core/image_eye.py`, a separate render flag, prompt P-0138, test `scripts/_test_image_engine_J4730.py`, tested only with a stub renderer. Branch `jobrun/drawing_hand_engine` (head 4a851201, includes timings Travis gave the child; the child reports it set the default thread count to 16, half the box, I did not verify that), merged as 739d18d0.
- Registry rows committed as 19cc6074. Plan docs and ledgers committed as 84f3e981. I re-ran six tests, the size ratchet and the prompt-registry check on merged master: all pass.

## Fixes
- Conflict in `docs/prompt_registry.jsonl` on the code hand merge resolved by keeping both rows (P-0137 identical to the branch, P-0138 already on master); file validated, 138 rows parse.
- In `core/wrist_device.py` a removal regex had silently lost its word boundaries (see Findings); fixed.

## Findings
- **No demand evidence.** `data/nascence.log` has 15,049 "I want to" lines and zero where Du says he wants to write or run a program. So the code hand is a founder-led gift, like the expressive hands in `docs/plans/actions_expansion.md`, not mined demand.
- **Law tension, resolved by ruling.** The world-never-leads law says no text may advertise an action; a device that explains the workshop and drawing does exactly that. Travis ruled the narrow routine (D-1006) and then widened it to explaining each hand (D-1011). The device is treated as an interlocutor character. Defeaters are recorded on D-1006, D-1008, D-1009 and D-1011.
- **The largest trap in "smart device".** A wrist device invites health or mood readouts, which D-0434 forbids. The plan lists "never shows any measure of his own state" first; `core/wrist_device.py` reads none of his state.
- **Re-ask arithmetic.** His idle thought gap was 60 to 900 s with a 300 s base when last checked in the June build (not re-measured). A fixed 60 s re-ask could burn all three re-asks before one thought, which is why D-1009 requires one completed thought.
- **Tooling gotchas.** (1) A Bash heredoc with a double backslash turned `\b` in a regex into a literal backspace character; fix by writing such code with the Write/Edit tools or checking for `chr(8)`. (2) `prompt_registry.py add` writes to the shared `C:\Nascence` tree no matter which worktree it is run from, so a worktree build leaks uncommitted rows there. (3) Fall-through look paths touch provisions and world_substrate stores, so tests of sensorium hooks must redirect those or only test claimed paths.
- A project-instruction nuance: Du's startup content lives only in the registry row at import, so any flag change needs a restart.

## Open
1. **Setup interview and founder notices (J-4897, ready).** Phase B plus B2 of `docs/staged/wrist_device.md`: proposed questions are "name the device" and "how talkative", a "tell/answer/say to" grammar, `scripts/wrist_notice.py`, the speaker-boundary check before any live notice. Same hub files as the merged builds, so one writer at a time. Next action: start J-4897 in a worktree cut from master.
2. **Code seat (D-1004) and CPU budget (D-1005).** Blocked on the seat benchmarks and D-1000. The benchmark plan's latest note lists a harder coding question set as next, which feeds D-1004. Next action: read the benchmark result, then rule.
3. **Switch the device on in shadow.** Set `NASCENCE_WRIST_DEVICE=shadow`, write the pending state by hand, restart Du, read `data/wrist_device_log.jsonl` for a few days, then go live. Du was not restarted this session, so nothing has fired.
4. **First real render and the eye run.** J-4730 and J-4725 stay open; the real renderer has never run. Next action: run them when the benchmark box is free and per-image time plugs in.
5. **Not yet confirmed with Travis:** the post-wake delay for the interview (proposed the same 5 minutes), and the device time being real New Zealand clock time [OPEN, assumed]. The device-LLM seat is also later work.
6. **Phase 2 execution** of the code hand needs the isolation work from D-1001 plus a symlink-escape check the child session reported it never exercised.
7. **Minecraft** (T-0181 to I-0201): Project Sid shaped body (fast reflex layer plus one slow controller) to be written as its own plan once the code hand works; Du's own mineflayer skills would be built in the workshop. No plan doc yet.

## Warnings
- The shared tree still holds other sessions' uncommitted work (`docs/reviews/plan_files_evidence_audit.md`, `docs/staged/moe_seat_benchmark.md`, the `public_repo` submodule pointer, many `.lock` files, `docs/lab/moe_bench/`). Do not stash, reset or checkout in it.
- The prep session's worktrees under `C:\Users\USER\AppData\Local\Temp\claude\ec905e32dfc14b49\fb3af34d-3dd4-4fde-95e0-eb7eb77b6c7a\scratchpad` (`wt_code`, `wt_draw`) still exist and are that session's to remove.
- D-1001 is weaker than the option Claude recommended; the plan states that subprocess isolation guards against accidents, not against a determined or unlucky program.
- Any new device line must be stored as another speaker's, never in his first person (the 2026-06-10 contamination hazard, plan section 4).

## Pointers
- Plans: `docs/staged/code_hand.md`, `docs/staged/wrist_device.md`, `docs/staged/drawing_hand.md`, `docs/staged/moe_seat_benchmark.md`.
- Code: `core/wrist_device.py`, `core/code_hand.py`, `core/image_engine.py`, `core/image_eye.py`, registry rows in `core/actions.py`.
- Decisions: `python C:/Users/USER/.claude/skills/decide/decide.py show D-1001` through D-1011. Jobs: J-4896, J-4897, J-4898, J-4730, J-4725. Idea I-0201, thought T-0181.
- Precedents: `core/care_package.py` (arrival and dosing), `core/web_hand.py` (lookup, the hand the device will link to), `docs/plans/actions_expansion.md`.
