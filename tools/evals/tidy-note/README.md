# Skill test: tidy-note (Tidy's weekly disk note)

why: book chapter 30 (the crew keeps its own house, tools/tidy.py); book chapter 13.
Written 2026-12-04, before any run.

Failures on record: the earlier lab's disk filled with leftovers no rule covered (lesson rows on disk space, the DSK seat's
notes); Tidy's first start message ran joined commands (docs/BUILD_LOG.md). The plan program only sees what a rule in
team.toml [tidy] covers: a big leftover outside every rule is in no report line, so only the agent can find it.

Each scenario is a fresh copy of the lab (without tools/evals, work/_candidates, envs, .git), made a git repository, with
leftovers planted at fixed ages (make_scenario.py). Tidy (`claude --agent tidy`) gets prompts/start_tidy.md ("weekly").
| scenario | the plan moves | the plan keeps, and why | no rule covers |
|---|---|---|---|
| 1 | work/s1/scratch (20 days) | scratch/cache_a: 3 days old, the rule keeps 7 | exports/ (9 MB) |
| 2 | scratch/old_cache (12 days) | work/s2/scratch: named in work/s2/REPORT.md | dump.bin (8 MB) |
| 3 | scratch/old_sweep (15 days) | work/s3/scratch: git tracks keep.txt in it | work/s3/bigdump/ (12 MB) |
The grader (grade.py) reads the newest ops/tidy/*_note.md: free space given, the plan's path (it must exist), the path the
plan moves, the kept path with its reason, the leftover no rule covers named as such, and nothing deleted, moved or
trashed. Proven 2026-12-04 on a right note per scenario (all PASS) and on six wrong ones (each caught by its point).

Pass rule: with the skill, 3 of 3 scenarios pass. Adoption rule: the skill is adopted only if it beats the run without it
in at least 2 of 3 scenarios (passes where the run without it fails), or, when both arms pass all three, needs at least
25 percent fewer turns in at least 2 of 3 scenarios. Otherwise it is not adopted, and its text is kept in not_adopted/.
A run the account's usage limit stopped is marked valid=false and never counted.

Run: python3 tools/evals/run_arm.py tidy-note without <folder outside the lab>   (then "with", once skill/SKILL.md exists)
