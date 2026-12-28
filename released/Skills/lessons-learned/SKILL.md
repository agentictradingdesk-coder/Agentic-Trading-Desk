---
name: lessons-learned
description: The volat-agent team's one register of engineering lessons (coding, building, testing, releasing, running jobs, speed). Read it before you build, change, test or run any tool, and first whenever something is slow; add a row, with evidence, whenever something cost time.
---

# Lessons learned: coding, building, testing, speed (volat-agent, V1, 30 Oct 2026, STRATEGY)

The owner asked for this register on 30 Oct 2026: one place for what the agents learn about coding, building and what makes tests slow.

The register is `LESSONS_BUILD_V1.tsv` beside this file: one row a lesson, tab-separated, the same header as the seats' own LESSONS
files (skill research-learning-loop), so the same greps work:

```
id	date_utc	seat	tags	what_happened	root_cause	cost_hours	rule_now	check_id	status	evidence
```

Research lessons (look-ahead, windows, bucketing) stay in each seat's own LESSONS file. This register holds what every builder needs:
how code, tests, releases, runner jobs and machines behave, and what makes things slow.

## Read it

- Before you build, change, test, release or run a tool: grep the tags of the task (speed, profile, cache, memory, output, parallel,
  stored-values, compare, isolation, install, read-only, runner, allocator, vm, shell, test, slice).
- When anything is slow: read every `speed` row first, then profile (BL1). Never guess the cause, and never state a guess as a fact.

## Add a row

- When something cost time, failed a test or a release, ran slow, or surprised you. The same day.
- Evidence is required: a job number, a file with its sha16, a log line, a measured number. Without evidence it is an opinion: leave it out.
- `rule_now`: what every seat does from now on, one sentence. `check_id`: the test or guard that makes the mistake impossible; empty
  when there is none yet (status OPEN); CLOSED once the check exists and was seen to fail on the real or a planted case.
- `cost_hours`: hours lost, measured or plainly estimated; empty when unknown.
- Write in the source: dev tree `team/SKILLS/lessons-learned/LESSONS_BUILD_V1.tsv`. Twin first (`.pre_<SEAT>_<UTC stamp>`), append
  only, the next id (BL17, BL18 ...). Never rewrite another seat's row: add a row that says what changed.
- Then, in one runner job, copy the folder to the repo's `Trading/Skills/lessons-learned/` and install `~/volat_release/Skills/` again (research-tool-design H22: SOURCES.tsv rows with the new sha16 and bytes), and post one board line.

## The rules so far (each row has the evidence)

1. Profile before speeding anything up: cProfile in a runner job on a small slice; fix the top line; report measured numbers (BL1).
2. Read what a producer already stores; compute only what no producer stores, and name the producer that is missing (BL2).
3. Before swapping a computation for a stored value, compare the two cell by cell and report every difference; the owner decides (BL3).
4. Independent batches run side by side, within the 3-process cap (BL4).
5. Do not write what nobody reads: what only the next step of the same program needs stays in memory; big audit files only behind a switch (BL5).
6. Cache the smallest form a step reads, and report memory together with the time (BL6).
7. A tool cds into its run folder before it deletes or cleans anything (BL7).
8. A test that copies a read-only install makes the copy writable first (BL8).
9. Job numbers come only from the MAIN allocator, never the repo copy (BL9).
10. The Cowork VM only reads and edits files; builds, tests and profiles run as runner jobs on the Mac (BL10).
11. Never rely on mv between connected folders: copy, then overwrite (BL11).
12. A heredoc delimiter must be a word that cannot occur in the text; better, write the file with a file tool and copy it (BL12).
13. Iterate on a slice (10 days, one level), prove equality there, then make one full run (BL13).
14. Run long test suites once per release; iterate with a slice and the fast tests (BL14).
15. Time old and new back to back in the same job and repeat; claim no gain smaller than the spread (BL15).
16. Release a speed change only with a byte-for-byte or cell-by-cell proof against the edition it replaces (BL16).
17. In the VM shell compute times with GNU date -u -d "<stamp>" +%s, and stop the filing command when the parse fails (BL17, UI).
18. A landing that adds a file in a new folder makes the folder first (mkdir -p in the job); a check-only manifest does not see it (BL18, UI).
19. Test a definition change against its rule, not against a list taken from a slice: every changed cell must be the new definition's value, and nothing else may change (BL19).
