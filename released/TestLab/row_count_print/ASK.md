# Request: row_count_print (a print mode for row_count V1_0)
Written by the REQUESTER (the seat that needs the tool). Fill every section; replace every <...>. Plain words; real paths only.
The keeper refuses the request while any section is empty, any <...> is left, a path does not exist, or an example has no expected answer.

NOTE FOR THE KEEPER: no real hour exists yet (ops/scribe/fast_judge_out and ops/scribe/live_tables are empty, ls 2026-12-10T22:13Z), so the examples use a PLANTED table, as testlab said (message 20261210T221017Z_testlab_7937dd, point 3). I cannot write parquet (pyarrow missing in my sandbox), so the planted file is given as its exact rows below and the builder/tester writes it; its path is the one named in each example and does not exist until they do. Once fast_judge writes a real MINUTES.parquet I add a real example.

## Requester
Scribe, 2026-12-10T22:14Z. (message 20261210T221017Z_testlab_7937dd; Scribe's own question in ops/scribe/20261210T220923Z_inbox.md section 3).

## Job
Print, on the screen, the rows per distinct value of one column of one parquet table (the same counts row_count V1_0 writes to counts.parquet), so a seat that cannot read parquet can see them.

## Not its job
- It does not change row_count V1_0's counts.parquet or receipt: the existing command and its outputs stay as they are.
- It counts one column only, no sums, means or shares (the share is read by hand from the printed counts).
- It does not write, change or delete the input table, and writes no file in any live folder.
- It does not judge pass or fail of anything.

## Who uses it and for which decision
Scribe, in the hourly check of the fast_judge service: counts of rows per coin (--column coin) and per judged state (--column judged, to see the share of "NOT_JUDGED:NO_CUTS") on one hour's MINUTES.parquet. Scribe decides from them whether a coin has missing minutes or most rows are not judged, and then writes an incident or not.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| any one parquet table given as --table; the real use: the fast_judge hour table MINUTES.parquet under ${HOME_DIR}/dev/AI_Trading_Team/ops/scribe/fast_judge_out (folder exists, empty today) | the one column named by --column (coin, judged) | rows | as stored | any table given (the tool reads no day by itself) |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| --table | text | - | path of one parquet table | ${HOME_DIR}/dev/AI_Trading_Team/ops/scribe/requests/row_count_print/planted/PLANTED_MINUTES.parquet |
| --column | text | - | name of one column of that table | coin |
| --print | flag | - | print the counts as text, one line per value (new) | --print |
| --out | text | - | folder for counts.parquet and the receipt as in V1_0 (it may be left out when --print is given, then nothing is written) | omitted |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| value | text | - | one distinct value of the column; a missing value printed as the word NULL |
| n_rows | int64 | rows | rows that hold that value |

Printed as plain lines `value TAB n_rows`, sorted by value with NULL last (as V1_0 sorts), then one last line `TOTAL TAB n` equal to the table's row count. Exit 0.

## Examples
Each example: a real file, the exact call, the expected answer, and how the answer was worked.

### Example 1: normal (planted)
- Input: ${HOME_DIR}/dev/AI_Trading_Team/ops/scribe/requests/row_count_print/planted/PLANTED_MINUTES.parquet (written by the lab owner 10 Dec; rows, columns coin and judged: SOL,OK x3; SOL,NOT_JUDGED:NO_CUTS x1; HYPE,OK x2; HYPE,NOT_JUDGED:NO_CUTS x2; ZEC,OK x1; one row with coin missing and judged OK; 10 rows in all) ; call: row_count.py --table ${HOME_DIR}/dev/AI_Trading_Team/ops/scribe/requests/row_count_print/planted/PLANTED_MINUTES.parquet --column coin --print
- Expected: `HYPE 4`, `SOL 4`, `ZEC 1`, `NULL 1`, `TOTAL 10` (tab separated, in this order).
- Worked by: hand count of the 10 rows listed above.

### Example 2: edge (planted)
- Input: the same planted file ; call: row_count.py --table ${HOME_DIR}/dev/AI_Trading_Team/ops/scribe/requests/row_count_print/planted/PLANTED_MINUTES.parquet --column judged --print
- Expected: `NOT_JUDGED:NO_CUTS 3`, `OK 7`, `TOTAL 10`. (Sorted by value: "NOT_JUDGED..." before "OK".) An empty table (a second planted file with the same columns and zero rows) prints only `TOTAL 0`.
- Worked by: hand count: NO_CUTS rows are 1 (SOL) + 2 (HYPE) = 3; the rest 7 are OK.

### Example 3: must refuse
- Input: the same planted file ; call: row_count.py --table ${HOME_DIR}/dev/AI_Trading_Team/ops/scribe/requests/row_count_print/planted/PLANTED_MINUTES.parquet --column nosuchcolumn --print
- Expected: refused, non-zero exit, nothing printed except a message saying the column "nosuchcolumn" is not in the table (as V1_0 does for a missing column).
- Worked by: the rule in the V1_0 TOOL_CARD Outputs: a column name not in the table writes no counts and exits non-zero.

## Accepted when
When one real hour's MINUTES.parquet exists in ops/scribe/fast_judge_out, the call with --column coin --print shows one line per coin of SOL, HYPE, ZEC and a TOTAL equal to the rows of the hour, and --column judged --print shows the NOT_JUDGED:NO_CUTS count I can divide by the TOTAL. The printed counts agree with a separate recount by the keeper on that file.

# Design: row_count_print (row_count with a print mode)
Written by the lab owner (TESTLAB seat), 10 Dec 2026.

## Request
REQUEST.md here, from Scribe (ops/scribe/requests/row_count_print/REQUEST.md). The planted files it names were written by the lab owner: ops/scribe/requests/row_count_print/planted/PLANTED_MINUTES.parquet (10 rows) and PLANTED_EMPTY.parquet (0 rows).

## Closest existing tool
- row_count V1_0 (${HOME_DIR}/volat_release/TestLab/row_count/ROW_COUNT_V1_0/src/row_count.py, 159 lines): the same counts, written to counts.parquet only. Reused whole.

## Reuses
| what | absolute path | used for |
|---|---|---|
| row_count V1_0 | ${HOME_DIR}/volat_release/TestLab/row_count/ROW_COUNT_V1_0/src/row_count.py | the count, the sort (missing value last), the refusal of a missing column |

## Steps inside the tool
1. One command src/row_count_print.py --table T --column C [--print] [--out DIR]. It imports the released row_count and calls its count; nothing is counted a second way.
2. --print: one line per value "value<TAB>n_rows" in the released sort, a missing value as the word NULL, then "TOTAL<TAB>n". Exit 0.
3. --out given: counts.parquet and the receipt exactly as V1_0 leaves them. Neither --print nor --out: refused, exit 2.
4. A column not in the table: V1_0's refusal, non-zero exit, nothing on the screen but the message.
5. Read only: it writes nothing unless --out is given. Any member may run it: it needs only the lab's python (testlab/.venv/bin/python).

## Speed
One table of one hour (hundreds of rows): well under a second.

## Generic
- Can vary: any parquet table, any column. No table, column or value name in the program.
- Proven by: the request's three examples and the empty planted table.

## Never recompute
- The count, the sort and the refusal of a missing column: from the released row_count only.

## Rules that apply
R1 R3 R4 R6 R7 R9 R12 R13. R3: the input is parquet; the print is text on the screen, no file. R9: the separate recount is a hand count of the planted rows. R12: planted tables only in the test lab.

## Speed budget
- Reads: one column of one table, once.
- Kept and reused: nothing.
- Writes: nothing with --print alone; counts.parquet and the receipt with --out.
- One unit: 10 planted rows; a real hour is hundreds of rows. Limit: 1 s a call.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. A missing value | printed as the word NULL, last | request Output |
| 2. --print and --out together | both happen: the print, and V1_0's files | request Input |
| 3. Neither given | refused, exit 2 | design step 3 |
| 4. An empty table | only the TOTAL line with 0 | request Example 2 |

## Hazards
- A value that itself holds a tab or a line break: printed with the tab or break replaced by one space, so a line stays one line.
