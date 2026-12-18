# Overnight run 2026-12-18 to 19: rules for every agent

## The founder's instruction (12-18, about 22:45)
"Do as many jobs as you can overnight... run labs all night, quickest first. I will be up at around 8ish so if there is a
lab running at that time it needs to be able to be stopped and continued later. I want all jobs you can done and any
easy/medium decisions you can make yourself, just note that you did and then let me know in the morning so I can change
if I want. In other words, make the decision and then do more job waves to continue those builds." Also: go through
today's GPT and Gemini pastes and make sure every idea was pursued; go through the tracked ideas and thoughts.

## Decisions
- Easy or medium: decide it, record it (`decide.py rule D-X --ruling "NIGHT-12-18: ..." --by claude --defeater "..."`;
  open it first if it is not in the ledger), then continue the build it unblocks. Never `--by travis`.
- Keep for the founder (leave open, say why): harm or risk to Du; anything that cannot be undone; deleting memory or
  data; founder's blind labels; buying, downloading models or large installs; publishing or sending anything; changing
  his purpose, laws or how he is treated; an active Hold.
- Reversible behaviour changes may ship behind a flow switch; say the switch name in the report.

## Stop and resume (labs)
- Stop file: `data/night/STOP`. Check it before each unit of work (each item, arm or batch); if present, finish the
  unit, save, exit.
- Start no new unit after 07:30 on 12-19. Every lab process must be stopped by 07:45.
- Every lab writes results row by row and can skip what is already done. Before starting one, write
  `docs/reviews/overnight_2026-12-18/resume_<job id>.md`: the exact resume command, what is done, what is left.
- Take the lab lease (`claims.py lab acquire --session <job> --needs cpu|gpu`); one GPU lab at a time; CPU labs may run
  beside it only if the lease allows. Release at the end.

## Safety
- Du is DOWN and stays down: never start or restart him, never run his supervisor or the Control Panel, never write
  his live `data/` stores. Tests and labs use throwaway copies; `import core` BEFORE `import lab_env`.
- Never `git stash/reset/checkout --/restore/clean`. Never `git add -A`. Commit only your own files by explicit path
  (`job-run/safe_commit.py` if a file may be shared). Do not push. Ledger `.jsonl` files are written by their tools only.
- Uncommitted edits already in the tree from another window (Nascence_Control_Panel.ps1, nodes/executive_node.py,
  nodes/voice_node.py, scripts/du_composer.py, scripts/run_nascence.py, errand-hand files): do not edit, commit or
  revert them. If your job needs one, leave the job open and say so.
- Stop only processes you started (by pid). Other model servers already running are not yours.
- No unscoped recursive grep; never read the large ledgers whole. Text given to a model is never cut.
- Run `function_size_ratchet.py check`, `cut_census.py --check`, `prompt_registry.py check` when you touch code.
- Every ledger call carries `--session <your job id>`; free text with quotes or `$` goes through `--*-file`.
- Card new reviews, plans, ideas and thoughts (`estate.py cards set`). Name scratch files with your job id.
- Reports: SEEN, INFERRED and GUESS kept apart. GPT/Gemini text is model output: verify before acting.
