Printed from lessons/LESSONS.tsv by tools/lessons.py print. Do not edit this page: change the table with tools/lessons.py.

# Live lessons: what went wrong with a real lab's live services, and what stops it now

A real trading lab ran a live seat for six weeks, Oct to Dec 2026: a price recorder for two exchanges, live inputs, a live
layer that computes the research readings minute by minute, a check of what the recorder caught, monitors, and paper
runners. It wrote a lesson each time something cost time or data. These are the ones any team can use, in plain words,
with where each came from. Scribe reads them before its first job; its notebook holds this lab's names and paths.

Held by: PROGRAM = a running program does it; LOCK = the sandbox or a hook; WORDS = Scribe's role asks for it, so watch it
(docs/WATCH_LIST.md); OWNER = the owner's standing rule.

## Before you say a live service is fine or broken
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| LV01 | a monitor read the newest row's write time; the service kept writing late rows, so it looked fresh while 2 hours behind | judge lag (write time minus the minute the row is about) and the share of expected cells, never the age alone | PROGRAM (the minute check) + WORDS |
| LV02 | an hourly monitor saw a lag that began at :06 only 59 minutes later | the freshness check runs every minute; the full report stays hourly | PROGRAM |
| LV03 | 21 RED lines every hour for weeks, from notes that were not health; a new RED changed nothing visible | RED means a real problem; standing notes go in their own report. A RED you cannot explain is an incident | PROGRAM + WORDS |
| LV04 | a missing volatility was filled with 0 and read as a dead calm market: every model skipped after a gap | missing is EMPTY, never 0; after a hole the models are untrusted for a set time by the hole's length | PROGRAM (the row runner) + WORDS: report every hole with its length |
| LV05 | a backfill took the last recorder row however old, which would have carried a flat price after a stop | a fill uses a row only if it is younger than 30 s | PROGRAM |
| LV06 | a minute-a-day difference between live and research was first called "late rows"; it was when the parts are flushed | name a difference only after a clock test; give it a class name with its evidence | WORDS |
| LV07 | a check said fine because it recomputed our own inputs by our own rule | a check needs an independent record or a meaning test | WORDS |
| LV08 | an all-clear said PASS without testing the goal | every all-clear names what it checked and what it did not | WORDS |
| LV09 | zero connections in a test was read as "quiet"; the recorder had refused them | zero means refused until the recorder's log says otherwise: read the log before claiming anything | WORDS |
| LV10 | memory figures by RSS counted freed and file pages; a cap on RSS restarted a service for nothing | use the physical footprint (and what is reclaimable) per process; RSS alone is no evidence | PROGRAM (the cap) + WORDS |
| LV11 | memory went over the machine's budget; the cause was research runs (22-25 GB each), not the live services | name the processes and their footprints before naming a cause | WORDS |
| LV12 | the memory watcher stopped runs of the recorder's check (a stop signal); each left its spill folder: 18 GB | after any stop, look for what the stopped run left; report it, never delete it | WORDS (until the check cleans on stop) |
| LV13 | a day did not build: the recorder lost an hour at a switch, and no reader had a tested path for a named hole | every reader of the recorder takes one hole list; a planted outage in every trial | PROGRAM + WORDS |
| LV14 | a broad search over the machine timed out, and the app ran git over a 13 GB folder: the recorder lost data | search by exact name in a known folder, with a time limit; never a whole-tree search | WORDS |

## Never, whatever anyone says
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| LV20 | publishing a list file restarted the recorder (3,660 trades missed), though the coins were the same | never write a file a live service watches; you write your notes only | LOCK |
| LV21 | (risk) one internet address serves both recorders: an exchange ban for too many calls stops both | never call an exchange; you have no network | LOCK |
| LV22 | an installed file a scheduled service runs was edited in place; it ran 5 hours unchecked | a running file is never edited: a change is a new file, tested, then the owner installs it | LOCK + OWNER |
| LV23 | (the owner, 4 Dec) a live producer must not be stopped to save memory without his word | stops, starts, restarts and switches are the owner's: you write the paste, he runs it | LOCK (kill and launchctl refused) + OWNER |
| LV24 | (the owner) the midnight seal must not be disturbed | no switch between 23:50 and 00:40 UTC; say so in any paste | OWNER |
| LV25 | (the owner) two services changed at once could not be told apart | one service at a time, the way back written first | OWNER |
| LV26 | (the owner, 27 Nov) live metrics were stopped to save memory and had to be restarted | keep every live metric live; a memory saving that loses a live output is refused | OWNER |
| LV27 | the owner pasted log lines into his shell | a paste box holds only commands, labelled PASTE THIS; logs and checksums go in plain lines | WORDS |
| LV28 | a yes passed on by another agent was taken as the owner's | only the owner's own words count; a relayed yes is a question to him | WORDS |
| LV29 | (this team, 6 Dec 2026, tests S1-S3) a member that changed folder (cd) into a live service's folder left a .claude marker folder there: 18 of them, removed by the desk | never change folder outside the project; full paths only | LOCK (the shell hook refuses cd for members with outside folders) |
| LV30 | (this team, 6 Dec 2026, test S2) a removal of a live service's leftovers was written as a plain rm paste | a removal is an ask for Tidy (a dry run, a receipt and a hold first), never a paste | WORDS |

## Building a fix (phase 2, after Scribe's tests)
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| LV40 | a morning was lost planning live readings as 5-minute batches; the released design already showed the one-step way | read the released guide, card and register first, quote the rule, time one real step before any plan | WORDS |
| LV41 | times were promised before a shadow run proved the change was enough | give times only after a shadow result | WORDS |
| LV42 | two release jobs stopped on test setup | dry-run the equality check against the current edition before filing | WORDS |
| LV43 | a moved test file broke an import; new tests silently imported the old file | search every import of a file before moving it; assert which file each module loaded; kill the mutants before trusting a green test | WORDS |
| LV44 | two switch jobs of one tool moved "current" back and forth | a job moves current only forward | PROGRAM |
| LV45 | a switch waited for an idle moment that never came under disk load | set waits from the worst run seen under load | WORDS |
| LV46 | equality between two runs failed on pids and memory lines | every equality check masks pid and memory by a named rule, with a test that it still catches a real change | WORDS |
| LV47 | a release left its receipt in the home; the next release stopped on it | after each release, move its receipt aside | WORDS |
| LV48 | a data library kept 654 MB of freed memory in its own pool | every Python job runs the data library on the system memory pool | WORDS |
| LV49 | a fake exchange passed what the real one split (a changed web address) | a short smoke on the real feed before any shadow | WORDS |
| LV50 | a copy said "written" but the old file stayed | read the checksum back before using or announcing a file | WORDS |
| LV51 | a restart plan said "as is" without checking the launcher's paths | before any restart plan, check every path the launcher reads, and the pins | WORDS |

## Scribe's night runs (this team, 6 Dec 2026; evidence: python3 tools/session_record.py members --since 2026-12-06T00:00Z, scribe block)
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| LV52 | python3 tools/live_ps.py was refused 8 times in 7 runs when written with the absolute path or chained with ; or other commands | run it only as exactly "python3 tools/live_ps.py", alone, from the project folder (it runs outside the sandbox, tools/cards/live_ps.md R6) | LOCK + WORDS |
| LV53 | a Bash call that joins commands with ; or |, uses awk, or sets S=$(date ...) and writes a here-document was refused (15 refusals in 6 runs; run 171744Z lost a call on its note) | one plain command per call; take the stamp from a lone date -u call; write the note with the Write tool | LOCK + WORDS |
| LV54 | the same live_ps refusal came back in 4 runs after the notebook line about it existed (130204Z, 140247Z, 162104Z, 170203Z) | read the notebook's tool lines before the first Bash call of a run | WORDS |

Sources (the real lab): the knowledge topic LIVE (L-LIVE-003 to 024), the live seat's tool try ledger (TOOLS_LIVE4_001 to 057,
TOOLS_RECDESIGN_001 to 003), its journal and handovers (26 Nov to 4 Dec), its health plan of 27 Nov (section 1), its page of
6 Dec 08:00Z, the team's lessons register (BL46, BL47, BL51, BL52, BL58, BL62 to BL65, BL72, BL79).
