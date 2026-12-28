# The keeper and its cases

why: book chapters 9, 53 and 54. A lab that runs by itself needs three things for every step that must happen: a check on a
clock, a known repair, and someone who takes the rest. The check and the repair are a program's work and cost nothing. Only
the rest wakes an agent.

## 1. How a step is kept
- tools/proc/proc_keeper.py runs every minute from the project's clock. It looks which procedures are due.
- Each procedure is a block in tools/proc/procedures/<member>.toml: its clock and its checks.
- A failed check with a known repair gets that repair, at most max_per_day times. The step's next check says if it held.
- A failure with no repair, or whose repair ran out, becomes one case: one message to the member who looks into it, with the
  evidence. The same failure on the same day is not sent again for 6 hours.
- Every check, repair and case is one line in ops/proc/log.tsv. python3 -B tools/proc/proc_keeper.py status shows the last
  result of each.

## 2. Add a step (the owner)
1. Write the check first, in words: what must be there, by when, and how a program can see it.
2. Add its [[procedure]] and [[check]] blocks. Four kinds of check are ready (file_ready, rows, command_ok, disk_free):
   their settings are at the top of tools/proc/seats/caretaker.py.
3. If a program can repair it, add the [[fix]] and [[action]] blocks, and its planted case: one line in PROJECT_CASES of
   tools/proc/proc_drill_caretaker.py. Give a repair at most two tries a day: a repair that keeps failing is a case, not a
   reason to try harder.
4. python3 -B tools/proc/seats/caretaker.py must print PASS; then run the checks once by hand (proc_keeper.py check).
5. Break it on purpose once, in a copy: take the file away and see the repair, or the case, come.

## 3. A case (the caretaker)
1. Read the evidence in the message, ops/proc/log.tsv for the last days, and the step's own logs.
2. Find when it last worked and what changed since. Name the cause with its file and line, or write "not found" and what you
   ruled out.
3. Write ops/incidents/<date>_<what>.md: what failed, since when, what is affected, the cause, what you did not check.
4. If a program could have repaired it, write ops/caretaker/proposals/<FAILURE>.toml:

       failure = "SALES_MISSING"          # the name the check says
       action = "fetch_sales"             # an [[action]] that is there already; a new one is a request to the owner
       max_per_day = 2
       evidence = "ops/incidents/2026-12-24_sales.md: the archive was late; the second try worked"
       drill = "take the file away: the check says SALES_MISSING"

5. Send the owner one line with the path. The owner adds the case to PROJECT_CASES in tools/proc/proc_drill_caretaker.py and
   runs python3 -B tools/proc/proc_keeper.py adopt caretaker <the file>: it is taken only when every planted fault passes.

## 4. Never
- A check that is made softer because it keeps failing.
- A repair that deletes data, pays, publishes or sends something outside the project: that is always a case for the owner.
- A failure that is seen and not written down.
