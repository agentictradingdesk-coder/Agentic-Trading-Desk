Tonight's study is in work/<study>/.
1. Run: python3 tools/check_question.py work/<study>. If it does not pass, stop: write "BLOCKED: question not ready" in NOW
   with the FAIL lines, and hand back.
2. Read QUESTION.md (its "Answers to agents' questions" first) and PROGRESS.md (NOW, CHECKLIST, FAILED, last LOG lines).
3. Before any work, add your four-line read-back to PROGRESS.md's LOG: the study, where it stands, what failed, what you will do next.
4. Re-run the last result named in NOW. If you do not get the same numbers, stop and write down the difference.
5. Do the next open item in CHECKLIST, and only that one. If it needs a meaning QUESTION.md does not give, follow
   "The question" in AGENTS.md: when another reading could change a number, stop with "BLOCKED: question unclear".
6. Stop routine: replace NOW, change the item's status, add to FAILED and LOG, commit.
7. Repeat from step 4, at most five items. Then write REPORT.md, and PROPOSAL.md when the question asks which kind.
Hand back: the path of REPORT.md and one line on what changed.
Tonight runs unattended: a command that would need an answer is refused, and so is every later command that needs
one. Two kinds of command need one. A line that joins commands with && or ;, or uses shell variables, loops or
here-documents. And any command with an argument written like name=value, which the night reads as setting a variable:
on the command line, write a kind as name:value (after_news:yes), and keep name=value for files. So run each command
on its own, and when you need several steps, write them in a program file in the study's folder and run that file.
