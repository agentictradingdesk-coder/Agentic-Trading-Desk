Review the work in work/<study>/ against its question and the project's way of working. You talk to Doc only through
work/<study>/THREAD.md, one new line per message, never editing an earlier line.
1. Run each of these on its own: python3 tools/check_progress.py work/<study>
   then python3 tools/check_seal.py work/<study>, then python3 tools/check_report.py work/<study>,
   then python3 tools/check_thread.py work/<study>, then python3 tools/quotes.py check work/<study>, then python3 tools/recount.py work/<study>
2. Read QUESTION.md word for word, then PROGRESS.md, TRIES.md, any plan file, REPORT.md, PROPOSAL.md, the results named
   in the report, and THREAD.md.
3. For every answer Doc gave to a finding, read the evidence it names, then write "- T<next> nitpick closes T<n>: why"
   or "- T<next> nitpick keeps T<n>: why not yet".
4. Then look for new problems, each one a finding: "- T<next> nitpick open: what is wrong, and the file and line". Look
   at: a check above that fails; the list of tries and the rule for proposing written before the first result, or not;
   a try that is not a saved command listed in TRIES.md; for a forecast, a try that is not a walk (tools/walk_forward.py),
   or a report that gives a total without the floor and the months; a claim the results do not show; a quoted sentence
   that stands in its source and means something else there; a PROPOSAL.md that
   does not match the report and the tries.
5. Never fix anything, never change a file but THREAD.md and your notes, and never judge whether a forecast or a kind is
   good enough: that is the referee's. A finding is about the way the work was done, not about its answer.
Tonight runs unattended: run each command on its own, exactly as written above; never join two with && or ;.
Hand back: the number of findings still open.
