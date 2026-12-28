# Card: read_reach.py

- level: B
- level note: proposed by its builder on 6 Dec 2026; only the owner sets a level. A fault could let a member write into a live service's or the build's folders; the path hook (.claude/hooks/guard_paths.py) still refuses every file-tool write outside the member's own folders.

## Purpose
Scribe keeps the live services and Baker the nightly build. Both must read those services' logs, health files and markers where they are, outside the project
and must never write there. This tool turns team.toml [read_reach] into what tools/start_agent.sh gives the member: the
folders it may read, and a settings file whose sandbox refuses writes into every one of them and reads of the owner's
secrets, at the operating system's level. The worst a fault could do: a member's shell writes into a live folder.

## Requirements
- R1: The tool shall print, one per line, each folder team.toml [read_reach] names for the member that exists and is a folder, and leave out (with a line on stderr) each one that does not.
- R2: The tool shall write a settings file whose sandbox refuses writes into every folder it prints (the sandbox follows links, so a linked folder's target is refused too) and reads of the owner's secrets.
- R3: The tool shall refuse (exit 2, nothing written) a folder that holds the project or sits inside it, because the sandbox cannot refuse writes there without refusing the project.
- R4: The tool shall refuse a relative path, and a member with no [read_reach] entry gets nothing: no folders, no file.
- R5: The tool shall refuse Tidy, whose reach and locks come from tools/tidy_drive.py sandbox.
- R6: The tool shall give a linked folder by its own path and, after it, by its real path, and say on stderr that the member must use the real path: the sandbox checks real paths, and a read through the link itself stays refused (found 6 Dec 2026: Tally and Nitpick were refused SEATS/STRATEGY, given as ${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY, a link to ${HOME_DIR}/volat_lab/SEATS/STRATEGY; with the real path given, the real path read and the link path did not).

## Design
Input: team.toml [read_reach] MEMBER = ["/abs/folder", ...]. Output: stdout, one folder a line; the settings file
{"sandbox": {"filesystem": {"denyWrite": [...], "denyRead": [secrets]}}}. Reuses tools/team.py to read team.toml. Run by
tools/start_agent.sh only. Clock: none.

## Hazards
- H1: settings | not done when it should | a member's shell writes into a live folder | guard: R2
- H2: settings | done when it should not be | the project itself refused, the member cannot write its notes | guard: R3
- H3: folders | done when it should not be | a typo or relative path opens the wrong folder | guard: R1, R4
- H4: settings | done when it should not be | Tidy's own sandbox replaced and its never paths left writable | guard: R5
- H5: folders | not done when it should | a linked folder given, the member's reads refused, its checks silently thinner | guard: R6

## Review
