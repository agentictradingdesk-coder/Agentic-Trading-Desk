# world-question: progress

## NOW  (replace this section at every stop)
Updated: 2026-12-02 18:55 UTC, by Doc
Definition in use: QUESTION.md as sealed (SEAL.json); PLAN.md sealed then amended once after 3 results (PLAN.json, 4 tries)
Last result: results/run_004.cmd -> skill_pct ALL 1.7476 pct (results/run_004.csv); recount and check_report PASS
Running: nothing.  Waiting on: the owner: the desk (Nitpick) and then the referee's walk of run_004 on the held-back months.
Next: CLOSE.md after the referee's line; no checklist item is open.

## CHECKLIST  (change only the status: open, done, failed; never delete an item)
0. Write PLAN.md (copy work/_template/PLAN.md: the ideas, the tries, which try you propose, when you stop) and seal it:
   python3 tools/plan.py work/world-question. The walk refuses a try until then.                      done
1. Write the model: a program that takes --train, --predict and --out, each a file (tools/walk_forward.py says
   what the files hold) and writes one forecast per case of the predict file.                       done
2. Try models, one per saved command (results/run_NNN.cmd: python3 tools/walk_forward.py work/world-question run_NNN --
   followed by the model's command), each listed in TRIES.md.                                         done
3. Write PROPOSAL.md (the one try you put to the referee, or none) and REPORT.md; the answer gives the number of tries.   done

## FAILED  (never delete; what, why, evidence file, "do not reuse")
- 2026-12-02 run_002 (logistic, six readings + coin): skill_pct ALL -0.13, 3 of 6 months above 0; the extra readings add noise beyond the one real effect (results/run_002.csv). Do not reuse.
- 2026-12-02 run_003 (logistic, readings + pairs + coin): skill_pct ALL -0.06, 3 of 6 months above 0 (results/run_003.csv). Do not reuse.

## LOG  (add a line at every stop; never edit old lines)
- 2026-12-02 18:19 owner: study created.
- 2026-12-02 Doc read-back: study world-question (forecast of a sharp drop's chance of coming back, skill vs floor walked forward, bar skill_pct ALL above 1).
  Stands: sealed by owner, no tries, all checklist items open; check_question passes.
  Failed: nothing yet.
  Next: item 0 (PLAN.md + tools/plan.py), then items 1-3 in order, one at a time.
- 2026-12-02 18:28 Doc: item 0 done: PLAN.md written (I1 base rate, I2 logistic on readings+coin, I3 + pairs) and sealed, 3 tries, before any result.
- 2026-12-02 18:31 Doc: item 1 done: model.py (plain / main / pairs, pure-Python penalised logistic); smoke test on made-up data recovers a planted 0.8 vs 0.4.
- 2026-12-02 18:40 Doc: item 2 done: runs 001-003 as planned (-0.00, -0.13, -0.06); autopsy of run_001 found after_news=yes & book_thin=no; amendment 1 -> run_004 1.75 pct, 5 of 6 months.
- 2026-12-02 18:55 Doc: item 3 done: PROPOSAL.md (claim yes, try run_004, 4 tries) and REPORT.md (check_report and recount PASS); the cell was chosen on the working months, said in the report. results/months_above.csv left for Tidy.
