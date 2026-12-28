# Sources of the protocol (read 1 Dec 2026; plan ONE_PLACE/plans/PLAN_AUTOPSY_SKILL_REBUILD_PRO_PRACTICE_20261201.md)
- the owner, book chapter 4 "Skills": required steps first and apart from the example; a check is one command; say where a step does not apply; the test before the
  skill with the adoption rule written first; where a program enforces the work the program is the skill; the owner adopts, agents propose with evidence.
- Anthropic, Skill authoring best practices, https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices : concise body under 500 lines;
  name and description rules; references one level deep; scripts for fragile work; validator loops; evaluations first with a baseline; one agent drafts, a fresh one tests.
- Li et al. 2026, SkillsBench, https://doi.org/10.48550/arXiv.2602.12670 : curated skills 33.9 -> 50.5%; by length compact +19.0, standard +21.5, detailed +14.5,
  comprehensive +0.7 points; four or more skills on a task +10.1; skills hurt on 13 of 87 tasks when one heavy pipeline is prescribed without limits or a fast
  path; the ten best ship a script with tested defaults; skills agents wrote alone fell 8 to 12 points below no skill.
- Dong et al. 2026, Agent Skills Can Be Harmful, https://doi.org/10.48550/arXiv.2608.11888 : 307 failures; 68.8% of the broken tasks from on-topic skills that
  made the agent get a required element wrong or leave it out; excessive verification 67 cases; 43 of 46 context cases from the always-loaded body.
- The lab, 1 Dec 2026: 31 skills checked with skill_check_v0_1.py: none had a test, 29 had no "If" section, 25 no "Required" section, 13 were over 15,000 characters.
- The lab, 1 Dec 2026, the autopsy skill's own test (ONE_PLACE/checks/autopsy_skill_tests/RESULTS.md): round 1 could not fail (nine of nine runs passed, with
  the old skill, with the commands alone and with the new page), its folder names gave the answer away, and its made-up outcomes were independent case by case, so
  it did not see that the command counted luck by watch instead of by day. The fault was found by rerunning the command on the real model. The agents' notes on
  what they had to write themselves were the most useful output: they became the list of changes to the command.
- the owner, 1 Dec 2026 15:46Z: test agents run on Opus, not on Fable ("they are consuming too much usage").
