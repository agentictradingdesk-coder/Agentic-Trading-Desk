Tonight's study is in work/<study>/.
1. Run: python3 tools/check_question.py work/<study>. If it does not pass, stop: write "BLOCKED: question not ready" in NOW
   with the FAIL lines, and hand back.
2. Read QUESTION.md (its "Answers to agents' questions" first) and PROGRESS.md (NOW, CHECKLIST, FAILED, last LOG lines).
3. At the end of this message stands what a program saw before you started: whether the last result came out again, and what is
   still missing. If it says that something must be put right first, that is your first task.
4. Before any work, say where you are in your own words: four lines in PROGRESS.md's LOG (what this is about, where it stands, what did
   not work, what you do now).
5. Do the thing under Next, and only that one. If it needs a meaning QUESTION.md does not give, follow "The question" in
   AGENTS.md: when another reading could change a number, stop with "BLOCKED: question unclear".
6. Stop routine: replace NOW (one page, every line filled), change the item's status, add to FAILED and LOG, run python3
   tools/check_progress.py work/<study>, commit.
7. Go on with the next open item, at most five in one run. Keep enough for the way back: REPORT.md, the page, a tidy folder.
   When the question asks which kind, write PROPOSAL.md too.
Hand back: the path of REPORT.md and one line on what changed.
