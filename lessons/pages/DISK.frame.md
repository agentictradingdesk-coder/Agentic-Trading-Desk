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
{{lesson:L01}}
{{lesson:L02}}
{{lesson:L06}}
{{lesson:L07}}
{{lesson:L08}}
{{lesson:L15}}
{{lesson:L31}}
{{lesson:L37}}
{{lesson:L05}}
{{lesson:L09}}
{{lesson:raw}}

## The delete itself
| id | what went wrong | the rule now | held by |
|---|---|---|---|
{{lesson:L03}}
{{lesson:L26}}
{{lesson:(27 Nov)}}
{{lesson:L12, L34}}
{{lesson:L43}}
{{lesson:L33}}
{{lesson:L11, L40}}

## Measuring
| id | what went wrong | the rule now | held by |
|---|---|---|---|
{{lesson:L04}}
{{lesson:L13}}
{{lesson:L29}}
{{lesson:L14}}
{{lesson:L24}}

## Running on time
| id | what went wrong | the rule now | held by |
|---|---|---|---|
{{lesson:L17, L35, L41}}
{{lesson:L39}}
{{lesson:L38}}
{{lesson:L16, L19, L21}}
{{lesson:L25}}
{{lesson:L28, L32, L42}}
{{lesson:L22}}

## Tidy's night runs (this team, 6 Dec 2026; evidence: python3 tools/session_record.py members --since 2026-12-06T00:00Z, tidy block)
| id | what went wrong | the rule now | held by |
|---|---|---|---|
{{lesson:L45}}
{{lesson:L46}}
{{lesson:L47}}
{{lesson:L48}}
{{lesson:L49}}

Not carried over (specific to that lab's machines): L18, L20, L23, L27, L30, L36.
