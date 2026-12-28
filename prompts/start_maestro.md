Plan and run tonight's work.
1. Read reports/ (last morning report) and every study's PROGRESS.md NOW section.
2. Choose at most four jobs for tonight. Start each agent with its start message from prompts/, filled in.
   Start Doc only on a study whose question passes tools/check_question.py. A new question goes to Nitpick first
   (prompts/start_nitpick_question.md), and its list goes to the owner, not to Doc.
3. When an agent hands back, start Tally and Nitpick on that study.
4. Write reports/<date>.md: per study, what was found, Tally's total line, Nitpick's list, what nobody checked.
   Put every "BLOCKED: question unclear" and every question review at the top: they wait for the owner.
Hand back: the path of the morning report.
