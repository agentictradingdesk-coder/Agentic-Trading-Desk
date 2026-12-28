Printed from lessons/LESSONS.tsv by tools/lessons.py print. Do not edit this page: change the table with tools/lessons.py.

# Coding lessons: what went wrong when agents built the test lab's tools, and what stops it now

The test lab's tools are built by Builder, one step at a time, held by the step keeper (testlab/k). Each time something
cost time or was a mistake, the lesson goes here, in plain words, with where it came from. Builder reads every lesson
before its first step of a tool; its notebook holds this lab's names and paths. Archie adds rows from Builder's evening
learnings.

Held by: PROGRAM = the keeper's check does it; LOCK = the keeper's hook or the sandbox refuses it; WORDS = Builder's role
asks for it, so watch it; OWNER = the owner's standing rule.

## Formats
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| CL01 | (7 Dec 2026, trial 1, tool receipt) a time written to parquet in seconds came back in milliseconds (pyarrow 25 reads timestamp[s] back as timestamp[ms]); the locked test asked for seconds | compare a time to the second, never its storage unit; a test that asks the impossible is a dispute, not a code change | WORDS + PROGRAM (the dispute) |
| CL02 | (7 Dec 2026, owner) tools wrote text documents as outputs, each in its own shape | parquet in, parquet out, the same receipt shape for every check | OWNER + PROGRAM (B5 contract) |

## Building on what exists
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| CL03 | (7 Dec 2026) six of eight tools on a build list already existed in the lab | look up every tool first (release index, where_v2, STRATEGY's tools index and flowcharts); the look-up rows say have, adapt or build | PROGRAM (B3) |
| CL04 | (7 Dec 2026, trial 1) the keeper's import check dropped dotted names (pyarrow.parquet), so a real import read as missing | the check reads every prefix of a dotted import; a keeper fault is reported with blocked, never worked around | PROGRAM (fixed) + WORDS |

## Speed
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| CL05 | (7 Dec 2026, owner) no one knew where the time of a build went | every step is timed by the keeper (testlab/k times); a run over 5 minutes is a redesign, not a wait | PROGRAM |

## Curated by Archie from the agents' notebooks (2026-12-09)
| id | what went wrong | the rule now | held by |
|---|---|---|---|
| CA001 | (2026-12-08, baker) A run used Write on an incident file that already existed, without reading it, and lost two earlier sections that git did not hold. | Before using Write on a file that may already exist, read it first and add a section; Write replaces the whole file, and an untracked file has no copy to bring back. | WORDS (evidence ops/incidents/2026-12-08_build_20261207.md) |
