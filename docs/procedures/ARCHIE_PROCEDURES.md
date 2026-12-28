# Archie's procedures (V1.0, 9 Dec 2026, by the lab owner, TESTLAB seat; live: sweep, tests, duty 02:00Z, keeper C5)

 (thread): "it should collect the learnings
from all notebooks of all agents and then curate them and then add them to learnings if they pass the tests and they make
sense and they are properly curated and it should do that by topic".

**Archie turns what every agent learned into the team's learnings, by topic.** Every night it reads every agent's
notebook, curates each new entry into one rule under one topic, and adds to that topic's page only what passes the tests.

## What was wrong (9 Dec 2026, measured)
- Archie read only the "learnings: <member> <tool>" messages a member sends when one of its tools ends (5 tools on the night
  of 8-9 Dec). It never opened the 28 notebooks in `.claude/agent-memory/<member>/` (about 870 KB on 9 Dec).
- Of 204 lessons in `lessons/LESSONS.md`, 202 were "provisional": a lesson reached a topic page only after a paired trial
  and the owner's adopt, and one trial was ever written (L-007). So almost nothing reached the six topic pages.

## The topics (one page each; these are "the learnings")
| topic | page | what belongs |
|---|---|---|
| coding | `docs/CODING_LESSONS.md` | building tools: formats, reading data, code shape, speed of code |
| testing | `docs/TESTING_LESSONS.md` | tests, checks, proofs, planted faults, trials |
| disk | `docs/DISK_LESSONS.md` | drives, space, moves, holds, memory and heavy jobs on the Mac |
| live | `docs/LIVE_LESSONS.md` | the recorder, the live layer, the UI, live services |
| nightly | `docs/NIGHTLY_LESSONS.md` | the daily build, feeds, downloads, the night's chain |
| research | `docs/RESEARCH_LESSONS.md` | market meaning, readings, cases, models, look-ahead |
Not a lesson: a seat's own names and paths (stays in its notebook); a fault of the team's set-up (sandbox, keeper,
permissions: written SET-UP in the journal for the lab owner, who fixes it).

## Who does what
- The sweep program `tools/archie/sweep.py` (no AI) lists every notebook, finds the entries that are new or changed
  since the last sweep, and writes them as candidates. It can miss nothing: the receipt counts notebooks read of all.
- Archie (an AI seat) curates each candidate: its topic, the lesson as one rule, the evidence line it rests on.
- The test program `tools/archie/curate_check.py` (no AI) and one fresh agent judge each curated lesson. Archie never
  judges its own lessons.
- A lesson that passes every test goes on its topic page. No owner's adopt is needed ( above). The
  owner may still retire any row (`tools/lessons.py retire`).

## P1 Nightly sweep and curation (inbox duty `nightly_lessons`, daily 02:00Z; outside the 23:20-00:15Z quiet window)
1. The duty runs `python3 tools/archie/sweep.py run`: every file under `.claude/agent-memory/*/` is read; an entry is one
   dated line (`- YYYY-MM-DD: ...`) or, in a file without dated lines, one paragraph. Each entry's sha16 is kept in
   `work/archie/sweep_state.json`; new or changed entries go to `work/archie/<YYYYMMDD>/CANDIDATES.tsv` (id, member, file,
   line, text, the paths it names). The members' "learnings:" messages stay with the evening duty (evening_lessons);
   `--messages` can add them here too. The state moves only at `sweep.py commit`, once the journal names every candidate.
   Receipt `work/archie/<YYYYMMDD>/SWEEP.json`: notebooks found, notebooks read, entries, new, changed.
2. Archie writes `work/archie/<YYYYMMDD>/CURATED.tsv`, one row per candidate: candidate id, decision (LESSON / NOTEBOOK
   ONLY / SET-UP / DUPLICATE of a page row), topic, what went wrong, the rule now (one sentence, at most 40 words), the
   evidence file and the exact line of it that shows it.
3. `python3 tools/archie/curate_check.py check work/archie/<YYYYMMDD>` runs the tests below on every LESSON row and writes
   `RESULTS.tsv` (one line per row and test) and the fresh agent's questions.
4. `curate_check.py file`: every row that passes all tests is appended to its topic page (twin first, append only, ids CA/TA/DA/LA/NA/RA
   + number). The register `lessons/LESSONS.md` is not written by the sweep (its provisional rows go through P2). Every candidate gets a journal line in `lessons/JOURNAL/<YYYY-MM-DD>.md`:
   KEPT (page and id) or DROPPED (which test, why), SET-UP, NOTEBOOK ONLY.

## The tests (each LESSON row; a row failing any one is dropped, with the test named)
| test | what | how |
|---|---|---|
| C1 evidence | the evidence file exists, is not a notebook, and holds the quoted line, word for word | program |
| C2 new | no row on any topic page or in the register says the same (word overlap of the rules under 0.6); a repeat confirms the old row instead | program |
| C3 form | a topic of the six, a rule of one sentence of at most 40 words, a date, the member, no held-back months (June 2026 on) | program |
| C4 sense | a fresh agent that has not seen the night reads only the rule and the evidence line and answers AGREE or DISAGREE with one reason; AGREE needed | fresh agent, one call per row |
| C5 topic | the rule's words fit the topic (the topic's word list, or the fresh agent of C4 names the same topic) | program + C4 |

## P2 The back catalogue (once, the first night)
The first sweep reads every notebook whole (all entries are new), and the 202 provisional rows of `lessons/LESSONS.md` go
through the same tests as candidates. Expected size: about 870 KB of notebooks; time and cost measured on 2 notebooks first
(speed budget), the full run only after.

## P3 The keeper's check (procedure keeper, archie P1, daily 04:00Z)
- A2 (A1 is the old closed-study check): today's SWEEP.json exists and says notebooks read = notebooks found (28 on 9 Dec).
  and every candidate has one journal line (curated, tested, filed, committed). From 10 Dec 2026.
- A3 (not a keeper check): `curate_check.py file` refuses to write a page that would lose text; twins kept.
A failure is a case to Archie with its evidence; a second failure the same day goes to the lab owner.

## What changes
- team.toml (the owner's file; words above are the go): duty `nightly_lessons` daily 02:00Z for archie
  `evening_lessons` folds into it.
- `.claude/agents/archie.md`: the job above; "the owner adopts" becomes "the tests adopt".
- `tools/archie/sweep.py`, `tools/archie/curate_check.py` (drill `tools/archie/drill_archie.py`), the keeper's check A2
  (procedure C5, drill `tools/proc/proc_drill_crew.py` case C16, 16 of 16 planted faults caught).

## V1.1 changes (9 Dec 2026, after the first run on Baker's and Tidy's notebooks)
- **Each agent is told what held and why**. `curate_check.py inform D` writes `D/FEEDBACK_<member>.md` and sends it to the notebook's
  owner: each entry with its file and line, then HELD (page and id, the evidence line, what the fresh agent said), DID NOT HOLD
  (each failed test and its reason) or NOT A LESSON (Archie's reason). The agent writes one dated line in its notebook about it;
  a rule that did not hold comes back when the agent writes the entry again with the file that shows it.
- **Who runs the tests.** Archie's sandbox refuses to start the fresh agent (first run: `PermissionError ... claude`), and Archie
  must not judge its own rows. So Archie only curates, 25 candidates a run (its 40 turns). The keeper (archie C5, every hour at
  :15 from 03:00Z until it passes) sends the duty again, 4 runs an hour, while candidates are left (NOT_CURATED, fix
  resend_nightly, at most 8 a day), and once every candidate has a row starts `tools/archie/finish.py D` on its own (NOT_TESTED,
  fix finish_sweep): check, file, commit, inform, stopping at the first that fails (log `D/FINISH.log`).
- **No answer is not a fail.** When the fresh agent gives no answer, `check` stops (exit 4): nothing filed, nobody told, tried again.
- **A notebook is never its own evidence** (C1).
- First run (9 Dec, 17 entries of Baker and Tidy): 3 lessons, 1 held (CODING CA001), 2 did not (one rule of 41 words, one the
  fresh agent found its evidence line did not show); 14 were the seat's own notes or set-up; about 2 minutes and $0.30.

## V1.2 changes (9 Dec 2026)
- **Every hour, not at night** ("every time there is a new learning"). The keeper (archie C5-C8, at :15, :30, :45, :00, 00-22Z)
  sweeps every notebook when no batch is open (`work/archie/<YYYYMMDDTHHMM>/`), sends Archie the next 25 candidates whenever
  Archie is idle (the inbox folds waiting messages into one run, so one message at a time), and starts `finish.py` once all
  are curated. The nightly duty is gone from team.toml. Cap: 32 Archie runs a day (the owner's yes for the spend, 07:12:27Z).
- **More sources.** The sweep also reads the incident files (ops/incidents, by their writer), the keeper cases (ops/<member>/cases,
  reports/cases) and each distinct guard refusal (ops/GUARD_LOG.tsv, with its count). An incident or case file can be its own evidence.
- **Repeats, at each check.** A lesson whose rule a live page row already says, from an entry dated after that row and not
  from that row's own evidence, is a REPEAT of that row (Archie can also write REPEAT with repeat_of). Tests: C1 evidence,
  R2 the row is live and this is a later, other time, R3 form, C4 the fresh agent agrees it is the same mistake. A held repeat
  goes to `lessons/REPEATS.tsv` (never onto a page); the agent's note says "made again", which rule, and how many times.
- **The second repeat changes the step, not a new program**. `inform` sends one change request to the owner of the step where the rule
  applies (Maestro for crew members, the lab owner for builder/tester steps), with every time's evidence.
- **Shown at the right time.** Each held lesson names where it applies (applies_to: all, a member, member:duty, builder:STEP,
  tester:STEP); its row in `lessons/LESSONS.tsv` keeps it. `tools/archie/where.py` puts the matching rules into the keeper's step text
  (testlab/k status, keeper.py where_block) and into every crew run's TASK.md (tools/inbox.py task_lessons). At most 12 rules,
  the step's own first.
- **Weekly clean-up**. On Sundays (archie C9, hourly at :40 until closed) `tools/archie/pages.py audit`
  lists rows that say the same thing (SAME), rows whose evidence file is gone (GONE) and rules broken twice or more (BROKEN);
  Archie decides MERGE, RETIRE or KEEP with a reason; `pages.py apply` asks a fresh agent about each merge and retirement and
  does only what it agrees with: a merged row is appended under "## Clean-up by Archie (date)", the old and retired rows
  are marked retired in the table, with the reason (no longer shown, no longer matched). The first clean-up was started on 9 Dec (6 SAME items).
- Drills: tools/archie/drill_archie.py (S1-S10, C1-C5, F0-F5, I1-I3, RP1-RP9), drill_where.py (W1-W6), drill_pages.py (P1-P9),
  tools/proc/proc_drill_crew.py C16-C17 (17 of 17, 21 planted faults caught), testlab/keeper/run_where_block_test.py.
