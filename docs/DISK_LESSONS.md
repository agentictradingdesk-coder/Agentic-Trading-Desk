Printed from lessons/LESSONS.tsv by tools/lessons.py print. Do not edit this page: change the table with tools/lessons.py.

# Disk lessons: what went wrong on a real lab's drives, and what stops it now

A real trading lab ran a disk keeper (an agent seat) for six weeks, Oct to Nov 2026, on one desktop machine and three
outside drives: a work drive of builds and scratch, and two archive drives. It wrote a lesson each time something cost
time or data: 44 of them. These are the ones any team can use, in plain words, with the id it had there. Tidy reads
them before its first job; tools/tidy_drive.py holds the ones a program can hold (its card, tools/cards/tidy_drive.md,
names the requirement).

Held by: PROGRAM = tools/tidy_drive.py refuses or does it; LOCK = the sandbox or a hook; WORDS = Tidy's role file asks
for it, so watch it (docs/WATCH_LIST.md).

## Before anything goes
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| L01 | a folder was deleted while a scheduled chain still ran a script from it | refuse a path any scheduled job or queued job names | PROGRAM (R4) |
| L02 | a delete removed the inputs a build ran from | the same: search the jobs and the build scripts for the path and its parents | PROGRAM (R4) |
| L06 | 296 GB were said to be one seat's; most belonged to others | the owner comes from the folder ledger and the seats' own pages, never from the parent folder's name | PROGRAM (R9) + WORDS |
| L07 | a folder looked 5 days old by its own date; a producer wrote inside it that day | age is the newest file inside, never the folder's date | PROGRAM (R8: newest file) |
| L08 | a 117 GB folder on a delete list was read every day by another seat | refuse a folder a keep list or a seat's page names | PROGRAM (R4, named_in) |
| L15 | a deleted folder held a file a register row named; a release check then blocked every release | refuse a folder a register names, by full path or its last two names | PROGRAM (R4, named_in) |
| L31 | a plan moved tables the owner had ruled must never leave the machine | the never list is the owner's; nothing on it is asked about, held or moved | PROGRAM (R1, R8) + LOCK |
| L37 | a rule change written on a seat's board never reached the rules file; a folder the new rule kept was deleted | read every new line addressed to the disk keeper before any delete | WORDS |
| L05 | 7 folders were lost from an archive drive | archive drives are in no delete rule | PROGRAM (reach) |
| L09 | a copy "to be safe" started filling another drive | no copy unless a rule says the data is needed | WORDS |
| raw | (the owner, 2 Nov) raw data used to build anything is untouchable on every drive | raw names are never words; look inside a candidate, not only at its name | PROGRAM (R1 never words) + WORDS |

## The delete itself
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| L03 | 200 GB lost with no list to undo it | every hold writes its receipt before anything moves | PROGRAM (R5) |
| L26 | a delete typed in a chat left no receipt; 67 GB went and nobody could say who | the one way is the tool, with a receipt per path; never a command typed by hand | PROGRAM (R5, R7) + LOCK (the hook) |
| (27 Nov) | a date-only cleanup deleted a review and drafts that waited for the owner | a hold first, 24 h, then files under 5 MB and notes go back | PROGRAM (R5, R7) |
| L12, L34 | read-only folders and a backup's "deny delete" marks stopped deletes | a path that cannot move is FAILED in the receipt, the rest go on; the owner decides about the marks | PROGRAM (R5, R7) |
| L43 | one PermissionError stopped a whole delete after 2 rows | log and skip per item, never stop; a hard-linked file is not counted as freed | PROGRAM (R5, R7) |
| L33 | the owner ran a delete himself; the keeper filed it again and overwrote his receipt | a receipt is never overwritten (a new stamp each run); a path already gone is refused, not "done" | PROGRAM (R2, R5) |
| L11, L40 | the app's safety check refused an agent's delete, and the agent looked for another way | a refusal is final: write what was needed and why | LOCK + WORDS |

## Measuring
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| L04 | Time Machine local snapshots kept the deleted files; nothing was freed | purge ends with the drive's own free space and the count of local snapshots | PROGRAM (R7) |
| L13 | the freed space expected was not reached: writers kept writing | free space before and after, from the drive itself | PROGRAM (R7) |
| L29 | "used" came from a call that counts the whole disk container, 33 GB wrong | used and free come from the drive (df), checked against df | PROGRAM (R9: disk_usage free only) |
| L14 | an archive grew by 112 GB a day for three weeks, unseen | the report gives each drive's growth by folder, day on day | PROGRAM (R9) |
| L24 | packing copies filled a drive from 2,070 to 234 GB; the keeper only reported it | say plainly when a drive will fill and when; free space after a step stays above the line | WORDS |

## Running on time
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| L17, L35, L41 | hourly checks stopped for 21 h, 2 days and 21 h when the keeper's session ended or paused | every recurring duty is a scheduled service (launchd), never a session's reminder; a session only reads and reports | WORDS (the owner installs the services) |
| L39 | the machine froze, the queue died, free space fell from 155 to 60 GB, and no alert reached the owner | disk alerts reach the owner directly, not through an agent | (open: book chapter 29, rule 9) |
| L38 | a replaced service lost one of its steps; 500 GB of copies stayed | before retiring a service, list every command it ran and where each runs now | WORDS |
| L16, L19, L21 | a scheduled filer listed a drive itself and silently did nothing for 20 h; a guard let a second job start | after any change, check the next run did its work within the hour | WORDS |
| L25 | a script was edited while the scheduler ran it, and the run broke halfway | never edit a script a service may be running: write a new file and move it over | WORDS |
| L28, L32, L42 | two heavy jobs on one drive at once hung it for hours | one heavy writer per drive at a time; big copies at a quiet hour | WORDS |
| L22 | the keeper waited with sleep in the shell | measure twice in two checks, never sleep and wait | WORDS |

## Tidy's night runs (this team, 6 Dec 2026; evidence: python3 tools/session_record.py members --since 2026-12-06T00:00Z, tidy block)
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| L45 | python3 tools/tidy_drive.py openfiles was refused in 3 runs (lsof sees 3 programs of an unknown number), and hold and check refuse without it | it runs only outside the sandbox: write "needs openfiles snapshot, run by the owner" in the note at once, stop that item, never retry | LOCK + WORDS |
| L46 | check on a whole parent folder (ONE_PLACE/checks, work_LAYERS/test_roots) was refused because a running program has a file open inside (2 runs) | check named subfolders, never the parent | PROGRAM (open-file refusal) + WORDS |
| L47 | reading a receipt (ops/tidy/receipts/PURGE_*.tsv) with cut, awk or grep -c was refused (2 refusals, run t16) | read the receipt with the Read tool and copy its PURGED line; only tidy_drive.py touches receipts | LOCK |
| L48 | a shell call with cd, a for loop or joined commands was refused "an approval nobody can give"; it came back in 4 runs | one plain command per call, full paths, no variable | LOCK + WORDS |
| L49 | check refused hard names that a register or keep list names (price_words, playground, test_roots, _dev_V1_4) in runs t4, t13 and 141007Z | read approved/tidy/KEEP_*.tsv before building a list and drop those names first | PROGRAM (R4, named_in) + WORDS |

Not carried over (specific to that lab's machines): L18, L20, L23, L27, L30, L36.
