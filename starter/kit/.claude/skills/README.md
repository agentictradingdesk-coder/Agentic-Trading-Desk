# Skills

Pages that tell an agent how this project does a kind of work. One folder per skill: .claude/skills/<name>/SKILL.md, with any
longer material in files next to it (one level deep). An agent sees each skill's name and description at the start and reads
the rest only when the task needs it.

Rules (checked by tools/check_setup.py): the name in lowercase letters, digits and hyphens, at most 64 characters, the same as
the folder; a description in the third person that says what the skill does and when to use it; a body under 500 lines; the
Required steps first, examples after. Only the owner writes or changes skills; agents propose changes in their reports.

A skill has to earn its place: it is adopted only after a trial in which runs with it beat runs without it (tools/evals/). The
first two of the lab this kit comes from did not: every run passed with them and without them, because the checks and the forms
already said what the skills taught. A skill is for what a check cannot see.
