# trace_numbers: every number traced to its cell, with its label and unit

`tools/trace_numbers.py` checks a page or a written answer: for every number in it, does a cell of a table hold it, and
does what the reader sees beside it name that cell? Built for the screen (book chapter 48) and the chat tab
(chapter 50); written to be reused as it is by any part that prints numbers for a person (the trading report and the
questions in plain words, chapters 51 and 50). Standard library only: copy `trace_numbers.py`, this README and
`tests/test_trace_numbers.py`. why: book chapter 48

## Three verdicts for every number (after NumTrace, arXiv 2610.34887)
| verdict | the number passes when | fails with |
|---|---|---|
| support | the cited table, row (key) and column exist and the cell is not empty | `support: no table / no row / no column / the cell is empty` |
| value | it equals the cell at the rounding shown (489.66 and 489.7 for 489.6637) | `value: shown X, the cell holds Y` (and, when another row of the same table holds X in the same column, `X is the close of BTC 2026-05-13`), or `unit: ... a percent shown as a fraction` |
| binding | the words beside it name the cell's row (each key part: the coin, the day), its column (the dictionary's name or one of its words) and its unit (%, bp, s); a unit shown beside it, in its header or as a currency sign before it that is not its cell's own fails (a price may show usd or $; the units known are %, bp, s, usd, $, EUR, GBP, JPY, CHF, CNY and their signs) | `binding: the words name BTC, the cell is ETH`, `... the day ...`, `... the column ...`, `... the unit ...`, `binding: shown as pct, the cell's unit is price` |
A number with no citation is `untraced`, its unit after a space or straight on (`50 bp`, `50bp`). Dates, clock times and file names are not quantities and are left out, and so is a run of letters and digits mixed (a hash, `3a2a102c`). A day written with its year binds that year only: `14 May 2025` under a cell of 2026-05-14 fails.

## How a number cites its cell
- **On a page**: `<span class="num" data-src="day_2026-05.csv|BTC 2026-05-14|close">489.66</span>`. Binding reads what
  the reader sees: in a table, the row's first cell and the column's header, and the caption or the page's heading for
  the day; elsewhere, the list item or paragraph around it and the nearest heading. An age in seconds:
  `data-kind="age"` citing a time column, checked against the page's `<body data-now="...">` within one second.
- **In an answer**: `489.66 [day_2026-05.csv | BTC 2026-05-14 | close]`, the citation right after the number. The
  sentence must name the coin and the day; the words since the last citation must name the column, and no other coin or
  day; a percent carries `%` or "percent".

## The dictionary (a TSV the owner keeps, not the writer of the page or the answer)
Columns: `table` (a file name pattern, e.g. `day_*.csv`), `column`, `kind` (`key`, `value`, `time`, `text`), `name`,
`unit` (`price`, `pct`, `bp`, `usd`, `count`, `s`, `date`, `time` or empty), `words` (comma separated). The key of a row
is its key columns' values, in the dictionary's order, joined by spaces. The lab's own: `docs/DATA_DICTIONARY.tsv`.

## Use
```
python3 tools/trace_numbers.py page   page.html --tables data/tables,data/live --dictionary docs/DATA_DICTIONARY.tsv
python3 tools/trace_numbers.py page   http://127.0.0.1:8781/day --tables data/tables --dictionary docs/DATA_DICTIONARY.tsv
python3 tools/trace_numbers.py answer answer.txt --tables data/tables --dictionary docs/DATA_DICTIONARY.tsv --json out.json
echo "..." | python3 tools/trace_numbers.py answer - --tables ... --dictionary ...
```
One line per number (TRACED or FAIL, the number, its citation, why, where), then `trace_numbers: K of N numbers traced`.
Exit 0 only when all N are traced; 1 otherwise; 2 on bad use. From Python: `trace_page(html, [dirs], dictionary)`,
`trace_answer(text, [dirs], dictionary)`, `read_dictionary(path)`: each returns one dict per number (`shown`, `cite`,
`where`, `verdict`, `why`).

## Tests
`python3 tools/tests/test_trace_numbers.py` (TN1-TN9, each a planted fault with a known answer; also run by
`tools/tests/run_tests.py`). Card: `tools/cards/trace_numbers.md` (level B).

## What it does not do
- It checks that a number is bound to the cell it cites; whether that cell answers the question asked is a separate
  check against the question's known answer (book chapter 50 does both).
- Binding is by words: a sentence that names two coins and cites the right one for each passes; a pronoun ("it closed
  at") does not name a coin and fails. Write the coin and the day in every sentence that carries a number.
- A number computed from several cells (an average, a sum) has no cell and fails as support: by design. A tool that
  must print such a number writes it to a table first, and cites that.
- When a wrong value is named as another row's cell, only the cited table and column are searched: yesterday's row in
  last month's file is not found, and a value that happens to equal another row's cell by chance is named all the same.
