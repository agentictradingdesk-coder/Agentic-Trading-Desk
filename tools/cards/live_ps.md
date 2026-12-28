# Card: live_ps.py

- level: B
- level note: proposed by its builder on 6 Dec 2026; only the owner sets a level. A fault could make Scribe say a live program runs when it does not, or the reverse; the monitors' own lines (the fast monitor, the guard, memwatch) stand behind every such claim.

## Purpose
Scribe keeps the live services (the owner, 6 Dec 2026) and must say, each morning, which programs run and on which
edition. Its sandbox shows it no other program (ps prints nothing there), so in its first real check (test S1, 6 Dec)
it had to judge "running" from logs alone. This tool lists only the live programs team.toml [live_ps] names: for each,
its process number, its parent, when it started (UTC), how long it has run, its memory, and the edition folder in its
command line; or that it is not running. It reads the process table and nothing else, and changes nothing. The worst a
fault could do: a wrong line about a program, which the monitors' own files would contradict.

## Requirements
- R1: The tool shall print one line for each process whose command line matches a program's pattern in team.toml [live_ps] programs: the program's name, pid, parent pid, start time in UTC, run time in seconds, memory in MB and the edition (the first LIVE_<NAME>_VX folder in the command line, or "-").
- R2: The tool shall print "NAME NOT RUNNING" for a program no process matches.
- R2b (2026-12-08): for a program team.toml [live_ps] on_demand names (started by another program when someone asks, stopping by itself when nobody asks: the UI's ui_live_fast and ui_live_history; the availability lane, which launchd runs every 900 s), the tool shall print "NAME IDLE: started when needed ..." instead of NOT RUNNING.
- R3: The tool shall never print a command line whole (only the edition), so no setting or path in it reaches a report.
- R4: The tool shall refuse (exit 2) when team.toml has no [live_ps] programs, or a pattern is not a valid expression.
- R5: The tool shall only read the process table: it signals, starts and writes nothing.
- R6: tools/read_reach.py shall let a member named in [live_ps] members run this one exact command outside its sandbox (the sandbox hides other programs), and the shell hook shall refuse any other command that names the tool.

## Design
Input: `ps -axo pid=,ppid=,lstart=,rss=,command=` (or, for tests, `--from FILE` holding the same columns); team.toml
[live_ps] members = [...], programs = {name = "regex", ...}. Output: stdout, one line a process, sorted by program name
then pid. Clock: lstart is the machine's local time, turned into UTC; the run time is now minus the start. Run by a
member as `python3 tools/live_ps.py`, exactly.

## Hazards
- H1: print | done when it should not be | a process of another tool matched by a loose pattern is called the service | guard: R1 (the pattern is the owner's, in team.toml), the edition shown beside it
- H2: print | not done when it should | a running program shown NOT RUNNING (the sandbox hides it) | guard: R6
- H3: print | too long | a command line with settings or paths copied into a report | guard: R3
- H4: run outside the sandbox | done when it should not be | another command joined to it runs unsandboxed | guard: R6
- H5: read | done when it should not be | the tool signals or changes a program | guard: R5

## Review
