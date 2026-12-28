# blind_sheet: scope

## Job
Given a tool's output table (one row per case, with the tool's answer and a case key), the raw table the cases come from, how many cases to draw, the strata to force and a random seed, draw the cases and write in parquet a blind hand sheet (for each case the raw table lines around it, without the tool's answer or any column named as an answer, in a random order with its own case number) and a separate key (case number to the tool's answer and row) whose fingerprint is recorded before the sheet goes out; then, as command 2, read a filled sheet (case number, the checker's answer) and the key, check the key's fingerprint, score agreement per stratum, and write in parquet the scores and one receipt in the lab's receipt shape (testlab/tools/receipt) (the ask).

## Not its job
- Checking the cases by hand: "A person or an agent checks a tool's answers by hand" (the ask); the tool only makes the sheet and scores the filled one.
- Showing the tool's answers on the sheet: the sheet is "without the tool's answer or any column named as an answer" (the ask).
- Its own receipt shape: it writes "one receipt in the lab's receipt shape (testlab/tools/receipt)" (the ask).
- Any one tool's output alone: it is "Generic: any tool output with a case key" (the ask).
- Writing a text document as output: "Output, in parquet: the sheet, the key, the scores, and one receipt" (the ask).
- Anything beyond drawing, the sheet, the key and the scores: "Keep it small" (the ask).

## Who calls it
- The test lab, as "the blind hand sheet for the test lab" (the ask): a person or an agent who checks a tool's answers by hand, since that check is fair "only when they cannot see the answers first" and "only when its cases are not all easy" (the ask).
