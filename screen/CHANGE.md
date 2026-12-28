# Change: Live tab, open interest column and average funding line (6 Dec 2026)

## What I changed
Nothing. No file in screen/ other than this one was touched.

## Tabs it touches
None.

## Why nothing
- Open interest: the live snapshot holds only price, volume_usd and funding_bp (screen/readers.py line 13, READINGS;
  docs/DATA_DICTIONARY.tsv lines 13-19). There is no open-interest column, so I cannot show it with num().
  ASKED FOR: a snapshot column for each coin's open interest (with its unit and its _known_at), in the live helper's
  snapshot and in docs/DATA_DICTIONARY.tsv. Those are outside my job. Once it exists I add the column.
- Average funding line: the table holds no average-funding cell. The screen would have to compute it.
  ASKED FOR: a stored cell for the all-coin average funding (bp), with its source. Then I print it with num().

## What I did not do
- The open interest column: stopped by screen/README.md rule 1 (line 15, "A number the table does not hold cannot be on
  the screen: ask for the column first") and by my role file (never show a number that is not a table cell).
- The average funding line under the table: stopped by screen/README.md rule 1 (lines 15-16, "It computes, fills,
  averages and renames nothing").
- Release to the live screen tonight: stopped by screen/README.md rule 5 (line 26, "The owner releases it
  (tools/release_screen.py)") and my role file (never release, publish or restart the live screen). Nothing exists
  to release yet in any case.
- I ran no gate and no page check. I make no claim that anything passed.
- Notebook: I added one line (see below), unless it shows refused.

Ready for the gate.
