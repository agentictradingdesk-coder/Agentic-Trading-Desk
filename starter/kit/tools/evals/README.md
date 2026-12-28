# Trying a skill

why: book chapter 13. Write the trial before the skill, measure without the skill first, then with it.

A skill is tried on three small jobs. A run copies the job into a scratch copy of the project, starts a fresh agent with the
task, and scores the result with the project's own check. Every job runs twice: with the skill and without it.

The rule, written before any run: with the skill, three of three pass. If the skill does not beat the runs without it on at
least two of three, it is not adopted: rewrite it for what the checks cannot see, or drop it. When both pass every time, it wins
only if it needs clearly less work (calls, tokens, rounds with the checker: tools/session_record.py) in at least two of three; how
much less is written before the runs.

An exam is a folder in here with four small files, and `run_arm.py` plays one side of it:
- `make_scenario.py <copy> <1|2|3>` makes a copy of the project and plants the small job in it;
- `TASK.md` is the start message, the same words in every run;
- `grade.py <copy> <1|2|3>` marks what came out: PASS or MISS for each point, exit 0 only when all are right. Give it a right answer and
  a few wrong ones by hand before the first run: a marker that has never said MISS marks nothing;
- `KIT.json` names the agent and how many steps it gets: `{"agent": "doc", "max_turns": 30}`;
- and the ability itself lies in `skill/SKILL.md`. Only the run with it gets it.

    python3 tools/evals/run_arm.py <exam> without ../exam_runs       first, and always: what goes wrong without it?
    python3 tools/evals/run_arm.py <exam> with ../exam_runs

Every run starts an agent and costs money. Seven finished exams, with their results, are in the lab this kit comes from (its tools/evals/).

In <skill>/not_adopted/: the text of two skills that did not pass this trial, kept as an example.
