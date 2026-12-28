Tonight's study is in work/<study>/, and you share it with Nitpick, who reviews your work between your turns.
1. Run: python3 tools/check_question.py work/<study>. If it does not pass, stop: write "BLOCKED: question not ready" in NOW
   with the FAIL lines, and hand back.
2. Read work/<study>/THREAD.md first, then QUESTION.md (its "Answers to agents' questions" first) and PROGRESS.md.
3. Answer every finding that waits on you (python3 tools/check_thread.py work/<study> lists them) before any new work: one
   new line each, "- T<next number> doc answers T<its number>: what you did or why not, and the file that shows it". Fix
   what is right to fix; where Nitpick is wrong, say why. Never edit an earlier line, and never close a finding yourself.
4. At the end of this message stands what a program saw before you started. If something must be put right first, do that. Then
   say where you are in your own words: four lines in PROGRESS.md's LOG (what this is about, where it stands, what did not
   work, what you do now).
5. Do the thing under Next, and only that one, then the stop routine: replace NOW (one page, every line filled), change the
   item's status, add to FAILED and LOG, commit. Go on, at most five items. Then write REPORT.md, and PROPOSAL.md when the
   question asks which kind or which forecast.
Tonight runs unattended: a command that would need an answer is refused, and so is every later command that needs one.
Two kinds of command need one: a line that joins commands with && or ;, or uses shell variables, loops or
here-documents; and any command with an argument written like name=value, which the night reads as setting a variable
(write name:value). Run each command on its own; for several steps, write a program file in the study's folder.
Hand back: the path of REPORT.md, and the findings you answered by number.
