# Minidump read, 2026-12-25

Read-only look at the five kernel minidumps in `C:/Nascence/scratch/*.dmp`, done with plain Python (no debugger, no
symbols) plus the Windows System event log. Scripts: `dump_parse.py`, `dump_extra.py` in the session scratchpad.
Nothing was changed on the machine.

## How the dumps were read

All five files start with the signature `PAGEDU64` and have dump type 4 (triage dump), build 26100, 64 processors.
Header offsets used: bugcheck code 0x38, parameters 0x40/0x48/0x50/0x58, build 0x0C, system time 0xFA8, uptime 0x1030,
context record 0x348 (Rip at +0xF8), triage block at 0x2000 (call stack offset, driver list offset and count). The
triage block's own validity marker checked out in all five. The header code and all four parameters match the
event-log record (WER-SystemErrorReporting id 1001) for every dump, so the codes are verified, not guessed.

The "driver" column is a heuristic: the loaded-driver list (216 to 225 modules with base and size) was read from each
dump, and every 8-byte value on the saved kernel stack was tested against those ranges. That is a poor man's stack
walk. It can show which modules have return addresses on the stack; it cannot name functions.

## The five dumps

Times are local (NZ). "Stack modules" = modules owning any address found on the saved stack.

| Dump file | Crash time | Bugcheck | Parameters | Meaning | Candidate driver | Confidence |
|---|---|---|---|---|---|---|
| 112426-15343-01.dmp | 11-24 18:16 | 0xA IRQL_NOT_LESS_OR_EQUAL | 0x68, 0x2, 0x0, ntoskrnl+0x2A56B7 | Kernel read address 0x68 (a near-null pointer) at IRQL 2; the faulting instruction is inside ntoskrnl | None named. 13 stack addresses, all ntoskrnl.exe. Process: python.exe | Code verified. Driver: low; no third-party module on the stack |
| 112426-15031-01.dmp | 11-24 21:34 | 0xF7 DRIVER_OVERRAN_STACK_BUFFER | 0x3D3D20, 0xD7A03916A961, 0xFFFF285FC6E9569E, 0 | Stack cookie check failed. Parameter 3 is the exact complement of parameter 2, so the expected cookie was intact and the value on the stack (0x3D3D20) was wrong | None named. 8 stack addresses, all ntoskrnl.exe. Process: python.exe | Code verified. Driver: low |
| 112526-14812-01.dmp | 11-25 22:54 | 0x1A MEMORY_MANAGEMENT | 0x61941, 0x1F431AE14C0, 0xF, 0xFFFFF183B227DAE0 | Subcode 0x61941: the page tables were found inconsistent during a user-address page fault (address 0x1F431AE14C0). Microsoft's own text for this subcode points at hardware | None named. 2 stack addresses, both ntoskrnl.exe. Process: python.exe | Code verified. Driver: low; hardware more likely than a driver |
| 112626-15937-01.dmp | 11-26 07:11 | 0xF7 DRIVER_OVERRAN_STACK_BUFFER | 0xFFFFCC80E01C6180 (twice), 0xFFFF20F02F7DE58F, 0 | Stack cookie check failed, 260 seconds after boot. Here parameter 3 is not the complement of parameter 2, so the cookie values themselves look damaged. The stack is 24 KB of one repeating 7-frame ntoskrnl pattern | None named. 111 stack addresses, all ntoskrnl.exe. Process: python.exe. Windows also logged "dump file creation failed" for this one (volmgr 161), which is why it is only 244 KB | Code verified. Driver: low |
| 120926-15703-01.dmp | 12-09 07:21 | 0x1C6 (FAST_ERESOURCE_PRECONDITION_VIOLATION, name from memory) | 0x15, 0xFFFFAB895C684080, 0x3E705970C0789BDD, 0 | A kernel lock was used in a way its rules forbid (violation type 0x15). Uptime 2.6 days | None named. 13 stack addresses, all ntoskrnl.exe. The unloaded-driver list shows a Samsung phone USB driver (ssudbus2 / ssudmdm / modem.sys) loaded and unloaded 9 times before the crash, which is a lead, not a finding | Code verified; name of the code medium. Driver: low |

The process name is read from an `.exe` string in the saved process block; treat it as likely, not certain.

## What the pattern says

- No third-party driver appears on any of the five stacks. Every address found belongs to ntoskrnl.exe.
- The event log shows ten bugchecks from 11-20 to 11-26 with five different codes: 0xF7 (four), 0xA (two), 0x1A
  (two), 0x20001 HYPERVISOR_ERROR (one), then 0x1C6 on 12-09. One more 0x1A sits in October (the 10-31 dump, not in
  scratch). Nine of them fall inside 38 hours (11-24 18:12 to 11-26 07:07).
- Many different codes, all inside the kernel, with corrupted stack values and corrupted page tables, is the usual
  signature of bad memory contents: faulty or marginal RAM, a memory or CPU setting that is not stable (memory
  profile, voltage, overclock), or less often one driver scribbling on memory it does not own. A single buggy driver
  normally repeats the same code and shows on the stack. This is inferred from the pattern, not proven.
- Windows Memory Diagnostic ran on 11-26 09:10 and reported no errors. That one pass is a weak test on 64 GB and
  does not clear the memory.
- No WHEA hardware-error events exist in the log at all.
- Third-party drivers loaded (present, none implicated): nvlddmkm, nvhda64v, nvvad64v (NVIDIA); aqnic650 (Aquantia
  network); e1r68x64, netwtw10, ibtusb (Intel network and Bluetooth); asio3, iomap64, uiomap, rogkb, rogms (ASUS);
  msio64; cpuz159_x64 (CPU-Z); ctiaio64; avolutess3vad; globmerger; logi_lamparray; mbamelam (Malwarebytes);
  rtusba64 (Realtek USB audio); ssudbus2, ssudmdm (Samsung phone); the AMD chipset set (amdgpio2, amdi2c, amdpcidev,
  amdpsp, amdwps). The low-level hardware-access drivers (asio3, iomap64, uiomap, msio64, cpuz159_x64, ctiaio64) are
  the class that can corrupt kernel memory, so they are the first driver suspects if memory hardware is cleared.

## The C: drive resets and low memory

stornvme event 129 (reset to `\Device\RaidPort4`): 38 in the 240-day window. By day: 05-01 (1), 08-24 (1), 11-06 (1),
11-22 (10, 23:42 to 23:43), 12-23 (23, 22:07 to 22:18), 12-24 (3), 12-25 (1, at 13:40 today).

- **The crashes do not line up with the resets.** No reset falls on any crash day (11-20, 11-24, 11-25, 11-26,
  12-09). The nearest is the 11-22 burst, about 42 hours before the 11-24 cluster began. The 12-23 to 12-25 resets
  produced no bugcheck.
- None of the codes is a storage code (0x7A, 0xF4, 0x154 and the 0x1A in-page subcodes would be). No `disk` or
  `Ntfs` error events exist.
- So the drive resets look like a second, separate problem. It is still active (a reset today) and getting more
  frequent, and it is the system drive, so it deserves its own check whatever the crash cause is.
- Low memory: five "low virtual memory" events (id 2004), one on 05-01 and four on 11-06, each naming a python.exe
  holding 100 to 170 GB of virtual memory. None is within two weeks of a crash, so low memory does not explain them.
  The 11-06 date does match the single drive reset that day.

One unexplained observation: for most crashes the "previous shutdown was unexpected at" time in event 6008 is 17 to
39 minutes before the actual crash time. It may only reflect how seldom Windows writes that timestamp.

## What could not be determined

- The function and module that actually corrupted memory in each crash. Without symbols the ntoskrnl addresses cannot
  be turned into function names, and a triage dump holds only one stack.
- Whether the cause is RAM, a CPU or memory setting, or a driver.
- The exact meaning of 0x1C6 violation type 0x15.
- Anything about the 10-31 and 11-20 crashes beyond their codes (0x1A and 0xF7); those dump files are not in scratch.

## The one step that would settle it

Install WinDbg (Microsoft Store, "WinDbg") and run `!analyze -v` on each of the five dumps. With Microsoft's symbols
it names the function chain and, where one exists, the driver. If it still shows only kernel functions across
different codes, the answer is hardware, and the follow-up is an overnight memory test (MemTest86, several passes)
with the memory profile set back to default.
