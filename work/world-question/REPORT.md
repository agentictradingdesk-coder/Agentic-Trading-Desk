# world-question: report

## Answer
Proposed, not found: after 4 tries, one forecast, run_004, clears the sealed bar on the working months. Walked forward,
its skill_pct for ALL is 1.7476 pct over 1338 counted sharp drops from 2025-12 to 2026-05. The sealed bar is "above
one", and the skill is above 0 in five of the six counted months: all but 2026-03 (results/run_004.csv). It is a logistic model with one
step: the drops that come in the hour of news (after_news=yes) while the book is not thin (book_thin=no). The two models
planned first did worse than the floor: run_002 (six readings and the coin) gave -0.1310 pct and run_003 (pairs added)
gave -0.0580 pct. The plan was amended once, after three results: the one-cell idea came from the autopsy of run_001
(results/run_001_autopsy.md), which took that cell from all eight working months. So 1.7476 pct is not a clean
out-of-sample number, and the margin over the bar is small. PROPOSAL.md puts run_004 to the referee, and only the
referee's walk through the held-back months answers the question.

## Numbers and where each came from
| name | value | unit | file | how |
|---|---|---|---|---|
| drop_pct | 2 | pct | QUESTION.md | set by the owner |
| effect_worth_finding | 20 | pct | QUESTION.md | set by the owner |
| run_001 skill_pct ALL (base rate) | -0.0000 | pct | results/run_001.csv | python3 tools/walk_forward.py work/world-question run_001 -- python3 work/world-question/model.py --kind plain |
| run_002 skill_pct ALL (readings + coin) | -0.1310 | pct | results/run_002.csv | python3 tools/walk_forward.py work/world-question run_002 -- python3 work/world-question/model.py --kind main --penalty 1.0 |
| run_003 skill_pct ALL (readings + pairs + coin) | -0.0580 | pct | results/run_003.csv | python3 tools/walk_forward.py work/world-question run_003 -- python3 work/world-question/model.py --kind pairs --penalty 5.0 |
| run_004 skill_pct ALL (one cell) | 1.7476 | pct | results/run_004.csv | python3 tools/walk_forward.py work/world-question run_004 -- python3 work/world-question/model.py --kind cell --cell after_news:yes --cell book_thin:no --penalty 1.0 |
| run_004 counted sharp drops (n_events of the ALL row) | 1338 | count | results/run_004.csv | python3 tools/walk_forward.py work/world-question run_004 -- python3 work/world-question/model.py --kind cell --cell after_news:yes --cell book_thin:no --penalty 1.0 |
| run_004 skill_pct 2025-12 | 2.3431 | pct | results/run_004.csv | python3 tools/walk_forward.py work/world-question run_004 -- python3 work/world-question/model.py --kind cell --cell after_news:yes --cell book_thin:no --penalty 1.0 |
| run_004 skill_pct 2026-01 | 0.9536 | pct | results/run_004.csv | python3 tools/walk_forward.py work/world-question run_004 -- python3 work/world-question/model.py --kind cell --cell after_news:yes --cell book_thin:no --penalty 1.0 |
| run_004 skill_pct 2026-02 | 5.0829 | pct | results/run_004.csv | python3 tools/walk_forward.py work/world-question run_004 -- python3 work/world-question/model.py --kind cell --cell after_news:yes --cell book_thin:no --penalty 1.0 |
| run_004 skill_pct 2026-03 | -2.1280 | pct | results/run_004.csv | python3 tools/walk_forward.py work/world-question run_004 -- python3 work/world-question/model.py --kind cell --cell after_news:yes --cell book_thin:no --penalty 1.0 |
| run_004 skill_pct 2026-04 | 0.5572 | pct | results/run_004.csv | python3 tools/walk_forward.py work/world-question run_004 -- python3 work/world-question/model.py --kind cell --cell after_news:yes --cell book_thin:no --penalty 1.0 |
| run_004 skill_pct 2026-05 | 3.9990 | pct | results/run_004.csv | python3 tools/walk_forward.py work/world-question run_004 -- python3 work/world-question/model.py --kind cell --cell after_news:yes --cell book_thin:no --penalty 1.0 |

## What was not checked
- The held-back months. They were never opened, and the referee alone opens them.
- The autopsy's own numbers are in results/run_001_autopsy.md, a text file the recount cannot read, so they are not in the table. Its first rule puts after_news=yes & book_thin=no at 16.7 points above the base rate, over 282 drops.
- results/months_above.csv and work/world-question/months_above.py were made tonight to count months above 0. They are not a try (no .cmd) and nothing names them now; results/months_above.csv is for Tidy's plan.
- How much picking the cell on the same months inflates 1.7476 pct. The autopsy's corrected chance (0.002 over 77 groups) says the cell's error is beyond luck. It does not say what the walked-forward skill would be on months that played no part in choosing it. A version that picks the cell inside each walk step, from train months only, was not tried: the sealed plan did not hold it, and it allowed only one amendment.
- Why run_002 does worse than the floor even though it holds after_news. The guess is that five readings and five coins that carry no signal add enough noise to cancel a small gain. Not tested.
- Penalties other than 1.0 and 5.0. Nothing was tuned after a result, as the plan said.
- tools/check_score.py says the bar can tell a forecast that knows from one that does not, at effect 20 pct: in its planted worlds the true model's skill runs 1.12 to 4.17 pct (5th to 95th). That is the owner's check, printed to the screen and not saved to a file.
- Process note: one command tonight joined two commands with ";" (a look at check_report.py's usage). It ran; it read files and wrote nothing.
