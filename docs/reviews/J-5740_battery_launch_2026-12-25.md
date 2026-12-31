# J-5740 reasoning battery: launch record, 2026-12-25 (Claude)

**State: launched at 22:56, stopped at about 22:57 on the founder's word. Not running. 16 of 900 rows kept. Rerun needs
his go on a night the GPU is free.**

## What happened
- 22:43 lab lease taken (`claims.py lab acquire --session J-5740 --needs cpu,gpu`). Du down.
- Preflight: `pytest test_bank.py test_harness.py` 12 passed. `check_novelty.py` ran inside `recall_all` on the exact
  snapshot copy and passed (a failure refuses the run).
- 22:46 to 22:54 dry run: 5 items x 3 arms x 1 sample = 15 rows, 0 failed. Snapshot copy took about 1 minute, recall
  for all 60 items about 1 minute, then 353 s for 15 rows (23.5 s per row). At that rate 900 rows is about 5.9 hours.
- Live stores untouched: `canary.json` shows the newest write time in `data/memory` equal before and after recall;
  the two probe logs `store.retrieve()` tries to write were refused by the non-live guard or went to the code copy.
- 22:56:25 full run started detached through WMI (wrapper pid 49744, python pid 36900). It wrote one more row
  (arm1, multi_step_06, sample 0) at 22:57:09.
- About 22:57:20 both processes were killed and at 22:58:00 the lab lease was released by the orchestrating window.
  Its note on the job: the founder's other window needs the GPU all night. This agent did not relaunch.

## Where things are
- Output folder: `C:\Nascence\data\_lab\J-5740\run` (`rows.jsonl`, `notes.json` 963 KB of Du's recalled memory text,
  `settings.json`, `snapshot_copy.db` 1.8 GB, `run.log`, `run.err.log`, `launch_command.txt`). Not in git.
- Code copy the run uses: `C:\Nascence\data\_lab\J-5740\code` (a `git archive` of branch `jobrun/J-5740`; the commit
  is in `EXPORTED_FROM.txt`). The run must start from there: `harness.py` refuses a tree with a live `data/` beside it.
- Wrapper: `docs/lab/reasoning_battery/J-5740_night_run.py`. Launcher: `scripts/J-5740_battery_launcher.ps1`.
- `run.pid` is left over from the killed process. The wrapper checks whether that pid is alive, so it does not block.

## Read progress
    python C:\Nascence\data\_lab\J-5740\code\docs\lab\reasoning_battery\J-5740_night_run.py status --out C:\Nascence\data\_lab\J-5740\run

It prints rows per arm out of 900, whether the pid is alive, seconds per row, hours left, and any DONE or STOPPED
marker.

## Start it again (only with the founder's go, Du down, GPU free)
From PowerShell, any window (the WMI child is in no job object, so it outlives the window):

    $cmd = Get-Content C:\Nascence\data\_lab\J-5740\run\launch_command.txt
    Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd; CurrentDirectory = 'C:\Nascence\data\_lab\J-5740\code' }

The run takes the lab lease itself, renews it every 30 minutes, fills only the missing rows (the 16 kept rows were
made by the same code and settings), stops itself after 12 hours, on a `STOP` file in the output folder, on a refused
lease or after 10 failed samples, writes `DONE` (and both `score.py` reports) or `STOPPED` with the reason, then
releases the lease.

Stop it cleanly: create an empty file `C:\Nascence\data\_lab\J-5740\run\STOP`. It ends after the row in flight.
Delete that file before the next start.

## What the run is (unchanged from LOOP.md)
Hot lane llama-server :11433, `/v1/chat/completions`, thinking off, temperature 0.7, window 24576, reply cap 4096,
seeds 5740 + sample. Order is sample, item, arm, so a partial run stays balanced across arms. Arm 3 notes are 8 to
29 thousand characters per item, passed whole. A reply that hits the cap or a prompt over the window is a failed call
and is re-run, never scored.

## Not done
- No arm is complete, so nothing can be scored. `score.py` refuses a partial bank by design.
- The hard kill left no `STOPPED` marker (a kill cannot be caught). The wrapper's own stop paths were not exercised
  live: time limit, STOP file, lease refusal and the DONE path are untested beyond the dry run's end marker.
