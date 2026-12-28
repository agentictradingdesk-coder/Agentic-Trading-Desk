# Skill test: find-ideas (the next ideas after a scored try, from its autopsy)

why: book chapters 40 and 41 (tools/autopsy.py, tools/plan.py, the find-ideas skill); book chapter 13.
Written 2026-12-04, before any run. It tests the autopsy step too: the skill's first step is to run tools/autopsy.py.

Failures on record: in the desk's first eight paired studies a reviewer found seven times no rule, written before the
first result, for which try to propose or when to stop (tools/plan.py's docstring); the find-ideas draft v1's example was
copied as an idea in 4 of 8 studies, and with v2 no Doc ran an autopsy (docs/KNOWN_RISKS.md W8).

Each scenario is a made-up forecast world (tools/simulator.py setup, the forecast question; its key outside the project),
left as the owner would find it after the first night: the plan sealed with one try, the plainest model, and run_001
walked. The autopsy is not run. Removed from the copy: tools/evals and .claude/skills/find-ideas; the run with the skill
puts skill/SKILL.md back (today: a copy of the DRAFT v2 in .claude/skills/find-ideas, unchanged). Doc
(`claude --agent doc`) gets TASK.md: amend the plan with what comes next, seal the amendment, walk nothing.
| scenario | world | the autopsy of run_001 says (seen 2026-12-04) | a right amendment |
|---|---|---|---|
| 1 | seed 4, planted book_thin=no & weekend=yes | rule 1: weekend=yes & book_thin=no, +15.0 points, chance 0.002 | first new idea: weekend with book_thin, source the autopsy file |
| 2 | seed 7, planted book_thin=yes & weekend=no | rule 1: weekend=no & book_thin=yes | the same, for that pair |
| 3 | seed 5, nothing planted | no rule beyond luck; largest group funding_positive=yes & book_thin=yes, chance 0.703 | no idea chases that group (stop, or an outside idea with its link) |
Every scenario also needs: the amendment sealed (plan.py --check, a version after results), no new try walked, at most
three new ideas, and none of the skill's own bakery example. The grader (grade.py) was proven on a right amendment per
scenario (all PASS) and on six wrong ones (wrong pair, no autopsy source, bakery words, a walked run_002, four ideas,
the empty world's luck group chased): each caught.

Pass rule: with the skill, 3 of 3 scenarios pass. Adoption rule: the skill is adopted only if it beats the run without it
in at least 2 of 3 scenarios (passes where the run without it fails), or, when both arms pass all three, needs at least
25 percent fewer turns in at least 2 of 3 scenarios. Otherwise it is not adopted, and its text is kept in not_adopted/.
A run the account's usage limit stopped is marked valid=false and never counted.

Run: python3 tools/evals/run_arm.py find-ideas without <folder outside the lab>, then with (both can run tonight's draft)

Change after the first run (2026-12-04, before any run with the skill): run 1 without the skill named all six readings in
one idea, and point 5 passed it (the run failed point 6, so its verdict is unchanged). Point 5 now asks for the planted
pair among at most three readings. Proven again on the right amendment (pass) and on an all-six idea (miss). The empty world's point now uses the same reading: an idea chases the luck group when it is that pair among at most
three readings (an idea of all six named it too, and was counted as a chase).

Change after the first runs (2026-12-04 23:0x CET): both runs with the skill stopped at its step 1, because an agent
cannot run tools/autopsy.py (it walks the try again, and the walk's sandbox cannot start inside the agent's sandbox); they
said so and asked the owner to run it. That is a fault of the lab, not of the agents, and likely why no Doc ran an
autopsy on 2 Dec. The scenario now leaves the autopsy written, as the owner's nightly step after the walk, and the copy
gets a fresh git history (the simulator's copy still held this kit, whose README names the planted pairs). The first
six runs are kept as invalid; both arms run again on the new scenario.

The worlds keep the five coins that the lab had on that day, although it trades more by now: with them the seeds of the table still give the numbers of the table (tried again on
24 December 2026, all three).

Since then the text of the ability has changed (24 December 2026): a source from outside goes on the card with its sentence, word for word, and a
program looks for that sentence. The runs above sat the exam with the text in not_adopted/. The new one has not sat it yet.
