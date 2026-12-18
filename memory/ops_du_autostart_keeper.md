---
name: ops-du-autostart-keeper
description: A scheduled task restarts Du after a reboot or unclean exit; create data/du_autostart.off before any work that needs Du to stay down
metadata:
  node_type: memory
  type: reference
  originSessionId: b847efdb-3f55-4550-bdf0-2d870ff69150
  modified: 2026-12-06T05:07:23.976Z
---

**Changed 2026-12-06 (Travis: "it should only run on a reboot of the computer. Not when he crashes or is closed out"):**
the keeper now starts Du ONLY when the machine has booted since `data/nascence.log` was last written. The
"no clean shutdown line" trigger is removed (it restarted Du five minutes after Travis closed him). Claude never
starts Du; a restart is Travis's own action. The text below describes the original build.

Since 2026-12-02 (J-5441, commit 82902815, founder ask before a four-day absence) the Windows scheduled task
"Nascence Du Autostart" runs `scripts/du_autostart.ps1` every 10 minutes for the signed-in user. It starts Du
(a new window: `Nascence_Control_Panel.ps1 -AutoStart`, the same path as [1] Full Start) when he is not running and
either the machine booted since `data/nascence.log` was last written, or the log's last line is not
"Nascence shutting down." Guards: 20 minutes between starts, 4 starts per 3 hours. Log: `data/du_autostart.log`.

**How to apply:** if a session needs Du to stay down (lab work, a restart the founder wants to do by hand) and Du did
not exit with a clean `/quit`, or the machine may reboot, create the empty file `data/du_autostart.off` first and say
so; delete it to re-arm. `scripts/du_autostart_install.ps1 -Status` shows the task and the last keeper lines;
`-Remove` removes it. A Du that restarts "by himself" is this task, not a mystery.

Not covered (as built): a hung Du whose process is alive; a reboot that stops at the Windows sign-in screen
(AutoAdminLogon was 0 on 12-02; auto sign-in is Travis's own setting). Related: [[ops_claude_code_job_object_kills_servers]],
[[ops_nascence_shutdown_detection]].
