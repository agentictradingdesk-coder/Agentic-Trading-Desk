# chance_stability: scope

## Job
Given "a table of events with their time, coin and result", "the measure (mean or share of a result column) and its observed value", how to draw chance events ("the same clock times on other days, or shuffles of the event times within each coin and day"), "the number of draws", and "N, the number of tries, read from the pass-line ledger (testlab/tools/passline_ledger)", it gives "the share of chance draws at or beyond the observed value, the same corrected for N tries, and the measure split by month, by coin and by two halves of the span (first against second), with the share of months and coins on the same side and the largest share carried by one coin", written "in parquet: one row per split and one summary row, and one receipt in the lab's receipt shape (testlab/tools/receipt)" (the ask).

## Not its job
- Typing N by hand: N is "read from the pass-line ledger (testlab/tools/passline_ledger), never typed by hand" (the ask).
- Its own receipt shape: it writes "one receipt in the lab's receipt shape (testlab/tools/receipt)" (the ask).
- Writing a text document as output: "Output, in parquet" (the ask).
- A table tied to one study: "Generic: any events table with time and coin" (the ask).
- Draws that change from run to run: "The same seed gives the same draws" (the ask).
- Anything beyond the chance and stability check: "Keep it small" (the ask).

## Who calls it
- The test lab, as "the chance and stability check for the test lab" (the ask): a check that a result is "rare against chance, with every try counted", and that it "holds across time and coins" (the ask).
