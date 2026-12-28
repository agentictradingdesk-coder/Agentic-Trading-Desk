# Skills

Procedures that tell an agent how this lab does a kind of work. One folder per skill: .claude/skills/<name>/SKILL.md,
with any longer material in files next to it (one level deep). Agents see each skill's name and description at the start
of a session and read the rest only when the task needs it.

Rules (checked by tools/check_setup.py): name in lowercase letters, digits and hyphens, at most 64 characters, the same
as the folder; a description in the third person that says what the skill does and when to use it; a body under 500
lines; the Required steps first, examples after. Only the owner writes or changes skills. Agents propose changes in
their reports; a skill is adopted only after its evaluation in tools/evals/ beats the run without it, and a change only
after it beats the version before it.

No skill is adopted yet. The first two (write-report, results-table) were tried on 1 Dec 2026 in this lab's paired
test: 3 scenarios each, a fresh agent with and without the skill. All 12 runs passed, with the skill and without it,
because the checks (tools/check_report.py, tools/check_results.py) and the report template already carry what the skills
taught. By the rule written before the test, neither was adopted; both are kept in tools/evals/<skill>/not_adopted/.
A skill earns its place by teaching what the checks cannot see.
