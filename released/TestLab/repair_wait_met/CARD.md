# repair_wait_met: tool card (REPAIR_WAIT_MET_V1_0)

## What it does
For each item of a repair list (ops/baker/repairs.toml) that has the field waits_for_tool, it reads that tool's testlab/tools/<tool>/STATUS.md (line 1 time, line 3 "All steps passed") and prints one tab-separated line per item (id, tool, out, status_time, result) and a check line that says REPAIR_WAIT_MET when the tool is out and the item's updated is strictly before the status time.

## Command
`testlab/.venv/bin/python -B testlab/tools/repair_wait_met/src/repair_wait_met.py check --list LIST_TOML --now UTC_ISO --tools-root TOOLS_ROOT (all three required, no path or time in src: design Steps 1, R7/R13; P6 passes --tools-root ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools and its slot time). Exit 0: no wait met (check line "ok no item waits for a tool" or "ok N items wait, none met"); exit 1: at least one wait met (check line "REPAIR_WAIT_MET (N items)"); exit 2: REFUSED with the reason on stdout (unreadable or non-TOML list, a waits_for_tool that is not one folder name, an item with waits_for_tool but no id or a bad updated, a time after now)`

## Inputs
Not parquet: the ask reads two kinds of the keeper's and Baker's own text files (ask Data table; design R15/R15b note). (1) LIST_TOML: a TOML repair list as ops/baker/repairs.toml, read once with tomllib in binary mode; array of tables [[item]]; fields used: id (TOML integer, kept as int64), waits_for_tool (string, one folder name; items without it or with it empty are skipped), updated (string, UTC ISO 8601 "YYYY-MM-DDTHH:MM:SSZ", the time of the item's last step); step is read by nobody else's rule and not needed. (2) TOOLS_ROOT/<waits_for_tool>/STATUS.md: text, first 3 lines only, read with readline() on a file opened with newline="" (CA024): line 1 "# <name>: status (<UTC ISO>)" gives status_time (the UTC second the keeper wrote it), line 3 containing "All steps passed" means out. Clock: UTC ISO strings to the second, compared as aware UTC datetimes. --now is a UTC ISO string, the check's clock

## Outputs
No file: tab-separated lines on stdout (ask Output, design Meanings 7; the tool writes nothing). One line per item that has waits_for_tool, in list order: id (int), tool (text, waits_for_tool), out ("yes" when STATUS.md line 3 contains "All steps passed", "no" otherwise, "missing" when STATUS.md is not there), status_time (STATUS.md line 1 UTC ISO time, or "-"), result ("REPAIR_WAIT_MET <id> <tool> out since <status_time>" when out is yes, status_time is a time and updated is strictly before it; else "ok"). Then one check line: "ok no item waits for a tool", "ok N items wait, none met" or "REPAIR_WAIT_MET (N items)". An empty run (no item with waits_for_tool) prints only the check line  Key columns: id (one line per item of the list; two items may name the same tool, and each STATUS.md is read once per tool). Receipt: none written to disk (design Steps 6: writes nothing, deletes nothing); the run's record is stdout itself, logged by P6 (proc_keeper.py log): the item lines, the check line and the exit code 0, 1 or 2.

## Limits
Real days: no: it reads no market data day (design Meanings 9, ask Data table); its real inputs are the live list ${HOME_DIR}/dev/AI_Trading_Team/ops/baker/repairs.toml, the drill copy ${HOME_DIR}/dev/AI_Trading_Team/ops/baker/requests/repair_wait_met/repairs_before_20261212.toml and the real STATUS.md files under ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools (feed_fill_before_build, old_day_part_swap). Imports: tomllib,argparse,sys,pathlib,datetime. Mutation survivors: repair_wait_met.x_command_parser__mutmut_22 // repair_wait_met.x_parse_status__mutmut_23 // repair_wait_met.x_read_list__mutmut_12 // repair_wait_met.x_read_status_head__mutmut_21 repair_wait_met.x_command_parser__mutmut_22: drops only the help text of the check word which SCOPE and the contract never name and no check output changes // repair_wait_met.x_parse_status__mutmut_23: equivalent since XXXX and the empty text both have the wrong length so parse_iso gives None either way // repair_wait_met.x_read_status_head__mutmut_21: equivalent since parse_status rstrips line 1 again and line 2 is never read and line 3 is only searched for All steps passed // repair_wait_met.x_read_list__mutmut_12: equivalent since a list with no item key gives None in place of an empty list and the next line turns any value that is not a list into an empty list so the kept items are the same

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder4, tested by tester4,
kept by the TESTLAB seat.
