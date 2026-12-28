# Card: walk_forward.py

- level: C

## Purpose
Walks a forecast try forward month by month (book chapters 35 and 37): each month forecast by the model trained only
on what was known before it, scored against the floor; and the held-back walk of a proposed try. A fault lets a forecast
use the future and pass as skill, and the owner acts on it.

## Requirements
- R1: The tool shall run the model where it cannot read the project's data store, the tables it was given, or the network, so that it sees only the training file and the rows it is sent.
- R2: The tool shall send the model a month's cases one hour at a time and wait for each hour's answer before the next hour, so that a forecast can use its own hour and earlier ones only; a model that does not answer in time is refused; and it shall decide which readings a month is sent (those tools/check_readings.py does not flag) only from the hours whose next hour came before the month began, so that no later price changes what an earlier month is sent.
- R3: The tool shall train a month's model only on cases whose outcome was known before the month began.
- R4: The tool shall refuse a reading named like a column the walk writes itself (subject, when, month, outcome, usual, forecast, known).
- R5: The tool shall open the held-back months only for the try the study's proposal, read as the referee reads it, puts forward with claim yes and the study's own count of tries, saved as this study's walk for that try, only when the referee starts it for that study and try (after the referee's readings, recount and luck checks; run directly, it is refused before the opening), and take the study's one opening before reading them.
- R6: The tool shall never give the model the outcome of a case it forecasts.
- R7: The tool shall show the warm-up months and not count them, and write the results in the team's one shape.
- R8: The tool shall stop on a forecast that is not a number, a chance outside 0 to 1, or an answer of the wrong length, and count no forecast from a model that does not end cleanly after its last answer; the model's error stream goes to a file, so it never blocks the model.
- R9: The tool shall judge the held-back months only when every case in them has a forecast; a month or case left without one, or a model that fails after the opening is taken, is recorded as a FAIL, and the verdict is written before anything is printed.
- R10: The tool shall never overwrite a try's result: a working walk under a run_NNN that already has its results/run_NNN.csv is refused, whatever its command, and the result and the command file are each created whole and only while their name is free, in one step, so that of two walks of one name at once the second is refused.
- R11: The tool shall write beside each working result the model's command and the sha256 of every file the model may read (results/run_NNN_model.sha256), so that the money count and the paper step can refuse a model changed after its walk (a file edited, added beside it or gone).
- R12: The tool shall, on the held-back walk, and for luck.forecast_check's walk on the working months, train, send, floor and score only the cases of the question's own subjects and months (the held-back walk: its working months and the held-back months), never another coin's or month's (Skeptic's round 2 of 4 Dec 2026, #7).

## Design
- inputs: the study folder (QUESTION.md settings, results/run_NNN.cmd, PROPOSAL.md for the held-back walk); data/tables; data/hidden/tables (held-back only)
- outputs: results/run_NNN.csv and results/run_NNN_model.sha256; the learning curve printed; for the held-back walk one line in docs/FINAL_TESTS.md and docs/openings/
- reads: the tables, the study; the model reads only its train.csv in a scratch folder, and is sent each hour's rows as JSON lines through tools/model_io.py
- writes: results/run_NNN.cmd, results/run_NNN.csv and results/run_NNN_model.sha256; docs/FINAL_TESTS.md and docs/openings/ (held-back walk)
- clock: month m is forecast by a model trained on cases with month before m and outcome known before m began; the readings it is sent are checked for leaks on the hours whose next hour came before m began
- reuses: measures.forecast_cases, score, final_test, seal, model_io (the model's side), referee.read_proposal

## Hazards
- H1: give the model data | done when it should not be | a model reads later rows, the tables or the held-back months | guard: R1, R2, R6
- H2: train the model | too early or too late | a label that arrives after the forecast time is used | guard: R3
- H3: write the model's files | done when it should not be | a reading named outcome passes the answer through | guard: R4
- H4: open the held-back months | done when it should not be | a try nobody proposed spends the one opening | guard: R5
- H5: count the months | done when it should not be | warm-up months flatter the result | guard: R7
- H6: score a forecast | done when it should not be | an impossible chance scored as if it were one | guard: R8
- H7: write a try's result | done when it should not be | a walk under a name that has a result rewrites it, the earlier result gone unseen | guard: R10
- H8: record what a result is of | not done when it should | a model edited after its walk is counted as the walked try | guard: R11
- H9: score the referee's walk | done when it should not be | cases of a coin or month the question did not name turn the luck line or the held-back verdict | guard: R12

## Review
- 2026-12-03 | Skeptic, rounds 1-23; pass called by the owner | a7652704e748c031 | PASS | reviews/skeptic/2026-12-03_pilot-tool-cards-PASS.md
