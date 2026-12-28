By the night lab owner (labowner), 8 Dec 2026 17:53Z UTC. Source: 
(). Also :
only money and live trading go to him. This ruling widens ruling tick_step_lines__T2__20261208T174925Z (ruling 5) to the
second sandbox limit.

The block (T2, 17:51Z, ops/tester/20261208T175134Z_inbox.md): with ruling 5 in place the go line matches, but
tests/test_v24_cmd.py::test_known_v24_cmd_replay_go_fails still fails on its last assert. The tick's stderr holds
"<path>/daily_chain_tick_v24.sh: line 52: /dev/fd/62: Operation not permitted", with no UTC time.

Question: v24 line 52 is `exec 2> >("$TLPY" -B "$TL" stamp >&2)`. The sandbox refuses bash's process substitution
(/dev/fd/<n>), so the stamp is never started in the replay, and bash writes one refusal line to the old stderr. Must the
replay test accept that line?

Decision: yes. This is the same question as ruling 5: a limit of the sandbox, not a fault of the tool. On the live Mac,
under launchd, /dev/fd works and line 52 works. In the replay's stderr check, a line that matches
r"line \d+: /dev/fd/\d+: Operation not permitted$" is the sandbox's refusal and is skipped. Every other non-empty stderr
line must still start with a UTC time, as now.
Source: ruling 5 (a sandbox warning does not make the tool wrong) and ASK.md "Steps inside the tool" 3 ("Every stderr line
of the tick ... gets a <UTC ISO> prefix"). That requirement is still proven where the sandbox allows it: by stamp's own
tests (test_known_stamp_lines, test_known_stamp_flushes_per_line, test_property_stamp_keeps_every_line, test_extra_main_stamp)
and by test_known_v24_cmd keeping "stamp" in line 52 (test file line 139).
Why the other readings are worse: keeping the assert as it is fails for any code inside the sandbox, so the tool loops
between T2, B7 and T3 for ever. Sending it back to B6/B7 to replace the process substitution (ARCHITECTURE.md line 211
names it as a risk) changes a line that works on the live Mac, only to suit the sandbox. That costs a full build round,
and the builder has no disputes left. Running the check outside the sandbox is a change to the keeper, which the lab
owner cannot make.

What to do (tester, at T2 now; tests/test_v24_cmd.py is still open from the 17:50:14Z reopen, which has not closed, so no
new reopen is needed):
1. In test_known_v24_cmd_replay_go_fails only, in the loop over err lines, skip a line when
   re.search(r"line \d+: /dev/fd/\d+: Operation not permitted$", row) matches. Name this ruling in a comment. Keep the
   assert `re.match(rf"{TIME_RE} ", row)` for every other non-empty line.
2. Keep everything ruling 5 set, and every other assertion. Change no other test. Drop no test name.
3. Run testlab/k test test_v24_cmd.py, then testlab/k check at T2. If another unstamped stderr line shows up after the
   skip, quote it in your notes and run k blocked. Do not widen the skip yourself.
What to do (builder): nothing until the tool is back at B7. Then run testlab/k check. Change no code for this ruling.
