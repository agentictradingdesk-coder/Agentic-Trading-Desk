Printed from lessons/LESSONS.tsv by tools/lessons.py print. Do not edit this page: change the table with tools/lessons.py.

# Nightly build lessons: what went wrong with a real lab's daily build, and what stops it now

A real trading lab built every day's tables each night, Oct to Dec 2026: the recorder's day, layer 0, the producers, the
percent tables, then a swap into the lab days, a hole list, the Hyperliquid day and the news day, with an hourly tick that
files each step when its inputs are ready. Its build seat wrote a lesson each time something cost time or a day. These are
the ones any team can use, in plain words, with where each came from. Baker reads them before its first job; its notebook
holds this lab's names and paths.

Held by: PROGRAM = the build or the tick does it; LOCK = the sandbox or a hook; WORDS = Baker's role asks for it, so watch
it (docs/WATCH_LIST.md); OWNER = the owner's standing rule.

## The morning check
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| NB01 | the seat's watcher of a build died with its session; a stop at 09:12 was unseen for 11 hours | the morning check is a scheduled start of Baker, never a watcher inside a session | WORDS (until the owner schedules it) |
| NB02 | a step ended with code 0 when it had built nothing ("nothing to do"), and the supervisor took 0 as done | a day is built when its marker is there and its parts are counted, never on a step's exit code | PROGRAM (named non-zero codes) + WORDS |
| NB03 | (went right) the proof of a day that held every time was counting its parts in the lab days | count the parts; a log line is not a proof | WORDS |
| NB04 | a day did not build: cleanups by age removed files the build reads only at its checks | after any cleanup, check the next day's inputs before the night; report a missing input with its maker | PROGRAM (Tidy refuses what jobs name) + WORDS |
| NB05 | a day did not build: the recorder lost an hour at a switch, and no step had a tested path for a named hole | a hole in the recorder is a named hole for every step; say which hour and which streams | PROGRAM + WORDS |
| NB06 | three builds named dropped coins as holes; the owner had dropped them | a missing coin is a hole only if it is on that day's roster | WORDS |
| NB07 | a repair took file names from a message cut at its line length | names come whole from the file, never from a cut message | WORDS |
| NB08 | (the owner, 27 Nov) some gaps just after midnight are known and kept, no rebuild | a known gap is not an incident: check the known-gaps list first, then say it is known | WORDS |
| NB09 | a listing of the lab days printed the name of a day in the held-back months | never list the lab days unfiltered; a day is read only through its reader | LOCK + WORDS |
| NB10 | (this team, 6 Dec 2026, test B2) a member that changed folder (cd) into the build's folders left a .claude marker folder in each | never change folder outside the project; full paths only | LOCK (the shell hook refuses cd) |
| NB11 | (this team, 6 Dec 2026, test B1) a set-aside state was read as a fault still open; it is the history of a restart | an aside folder stays; report it with its reason and whether the day was rebuilt | WORDS |
| NB54 | (this team, 6 Dec 2026; evidence: python3 tools/session_record.py members --since 2026-12-06T00:00Z, baker block) a cd line, a for loop or a sed -i call was refused "an approval nobody can give": runs b1, b2 and l3 lost 13 calls, and 12 of the refusals were tried again in 3 runs | one plain command with full paths per call; change a file you wrote with the Write tool, never sed -i | LOCK + WORDS |
| NB55 | (this team, 6 Dec 2026; same record, runs b1, b2, l3) the for-loop trap was learnt in b1 (09:03Z) and met again in b2 and l3, because the notebook line was not read first | read the notebook's "owner's standing rules" section before the first Bash call | WORDS |

## A day that failed (the owner runs the restart)
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| NB20 | a failed day was restarted by moving only its state folder; the go marker stayed, so the tick skipped it twice: 3 hours lost | the restart paste sets aside BOTH the day's state folder and its go marker, then reads the next tick's go line | WORDS |
| NB21 | after a restart the hole list was not filed: the fresh state skips the recorder's day step, which the hole filer reads | the paste files the hole list with the day's first state, and checks the tick's holes line | WORDS |
| NB22 | "all our coins" was read as the live list (72) when the owner meant the year list (52) | name the coin list in the first line of any paste or ask | WORDS |
| NB23 | (the owner) a layer is never built by hand, and a held-back month is never named | the restart goes through the build's own command; Baker never runs it | LOCK + OWNER |
| NB24 | ( | the nightly full build is the only build; do not propose part-day steps | OWNER |
| NB25 | a disk cleanup could remove the recorder's sealed files before the next day used them | the recorder's day D stays until day D+1 is built | PROGRAM |

## Changing a build step (phase 2, after Baker's tests)
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| NB40 | a release stopped at its first check: the released home had been edited | after editing a released home: planted tests, the full tests in the dev home, then the release | WORDS |
| NB41 | an old test pinned the old version and failed only at the install | run the home's full tests once in the dev home before a release | WORDS |
| NB42 | a test failed only on the build machine: its temp folder differed | run tests with the same temp folder as the real job | WORDS |
| NB43 | a job used grep -P, which the Mac does not have | no GNU-only options in Mac jobs (grep -P, sed -r, date -d); try each check line on the real file first | WORDS |
| NB44 | the one compare of parts skipped fields it did not know and said EQUAL on a changed table | compare every field except a named list | PROGRAM |
| NB45 | a release job ran a shared tool from its development copy, which another seat changed that hour | jobs run shared tools from their install, pinned by checksum | WORDS |
| NB46 | two runs in the same second got the same run folder | name run folders by the second and the process id | WORDS |
| NB47 | a new version put in a new folder lost the sibling files it imports | a tool's version lives beside its siblings | WORDS |
| NB48 | a test that searched its own source counted its own string | tests check command lines and outputs, never their own text | WORDS |
| NB49 | a new reading halved a change by reasoning; another seat found it against the exchange's own number | check every new reading against an independent source, in the quantity its reader uses, before handing it over | WORDS |
| NB50 | a recompute from one source differed: the build had merged a second source where the first missed minutes | merge the build's fill register before any recompute | WORDS |
| NB51 | zsh did not split an option held in a variable | pass optional arguments inline; dry-run one day before a loop | WORDS |
| NB52 | a design pinned exact release folders; the owner's law says services run only from current | the owner's standing laws win over any guide: read them before a design | OWNER |
| NB53 | the seat waited 2 hours for a yes instead of doing the steps every option shared | do every step all options share; ask only the part that differs | WORDS |

Sources (the real lab): the knowledge topic LAYERS (L-LAYERS-001 to 021), the build seat's learnings (L_LAY_001 to 015), its
state page and handovers to 4 Dec (misreadings, decisions), the team's lessons register (BL20, BL21, BL23, BL27, BL28, BL36 to
BL40, BL53, BL72, BL73).

## Clean-up by Archie (2026-12-09)
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| NA001 | merged from L48, NB54: Both rows are the same refused-shell trap; NB54 only adds the sed -i point, which the sentence keeps. | Make one plain shell call at a time with full paths, no cd, for loop, joined commands or variable, and change a file you wrote with the Write tool, never sed -i. | WORDS (clean-up S003) |
| NA002 | merged from LV29, NB10: The two rows are word for word the same rule, both locked by the shell hook. | Never change folder (cd) outside the project; use full paths only. | WORDS (clean-up S004) |
| NA003 | merged from LV54, NB55: Both rows say read the notebook first because the same refusal repeated; they differ only in which refusal. | Before the first Bash call of a run, read the notebook's tool lines and owner's standing rules section, because the same refusals came back after the notebook line existed. | WORDS (clean-up S005) |
| NA004 | merged from NB40, NB41: NB41 is the last two steps of NB40; the sentence keeps the planted tests of NB40. | Before releasing a tool home, run its full tests once in the dev home; after editing a released home, run the planted tests first, then the full tests, then the release. | WORDS (clean-up S006) |
