# lab3: the lab's one writer, one reader, and the lab v3 tools

**Owner:** LAB2 (builder). **Reviewers:** LAB4 (tests), BED.
**Home:** `team/LAB3/code/lab3`, run as `python3 -m lab3` from `team/LAB3/code`.
**Architecture:** `team/LAB3/LAB3_ARCH_V1.md`, section 14 (THE ONE FORMAT).
**Rule book:** `team/LAB/notes/WORKING_SESSION/` (newest V<n>).

## The question it answers
What did value X read, for coins C and days D, as it was known at each step end, with its age, reason and band? Every value and price is written once, and read back exactly.

## Status (kanban 6.12a, 6.12b, 6.12c, 6.25)
- **Landed (the one format, lab_days):**
  - `write.py` and `days.py`: CLOCK kind (6.12a, 08:09:21Z), ROWS kind (6.12b). The API is FROZEN: `write_part`, `Days(root, purpose).read`, `rows`, `at`, `step`, `reasons`, `words`, `has`, `coins_with_rows`.
  - `tb.py`: TABLE and BAND parts (6.12c, EDGE2's, 08:28:16Z).
  - `bins.py`: PRICE part, BIN kind (6.12d, BED's, landed by LAB1 08:54:02Z).
- **No previous day (6.12f):** a code handed with `no_prev: True` (the source holds no D-1: the FIRST_DAYS list) is written with 00:00 to 00:59 unknown, reason `NO_PREV_DAY` (`days.NO_PREV`), every coin; 01:00 on by C1 from D's rows; the index keeps `no_prev` and `at()` answers that hour `NO_PREV_DAY` without reading D-1. D-1 rows handed with the flag are refused. The first-hour window is `asof.HOUR_US`, one place.
- **Writer speed (6.12e3):** the cells are numpy (same bytes as v5c); the rows handed in must have no null `day` or `value_kind` (lab3.rows fills both), else the write raises.
- **The lab v3 modules below** are live today. They are retired after the proofs P0 to P6 (ARCH 14.8).

## Modules
| File | Does | Kind |
|---|---|---|
| `write.py` | THE ONE WRITER: `write_part(root, day, part, codes, coins, inputs, catalog, sources, seal)`: one part of one day, committed whole; CLOCK and ROWS kinds | one format |
| `days.py` | THE ONE READER: `Days(root, purpose).read(code, field, days, coins)` (CLOCK), `rows(code, day, coins)` and `at(code, days, coins, step)` (ROWS), `step(code, day)`, `reasons`, `words`, `has`, `coins_with_rows` | one format |
| `tb.py` | TABLE and BAND parts: `write_table_part`, `write_band_part`, `read_table`, `read_band` (EDGE2) | one format |
| `bins.py` | PRICE part, BIN kind: the 3 s price bins (BED) | one format |
| `parts.py` | the part rules, one place: `part_of(code, day=None, root=None)` (BASE, X1.<P>, LAB, LABTOP, PCT, TAIL.<G>; with a day: BASE.<G> on a split day, ARCH 14.16 rev 22 ONE ROUTE, v3 2026-10-20T14:16:16Z), `part_coins(roster, scopes)` (a part's coin row order, MARKET last), and the first-days list: `load_first_days(path)` (team/LAB3/FIRST_DAYS_V1.tsv; a day that is not a calendar YYYYMMDD, a name with a stray space, or a pair twice is refused by name), `is_first_day(fd, group, day)` ('*' = every group), `group_key(manifest)` | one format |
| `asof.py` | C1's as-of rule (the key, texts, half-even age, the D-1 hour): imported by every maker and reader, never re-made | core |
| `bands.py` | the percent band p (the official pct rule, imported from `team/LAB3/code/lab`) | core |
| `catalog.py` | names to codes (`METRICS_V1.tsv`, old names as aliases) | core |
| `reader.py`, `__main__.py` | the lab v3 reader and `python3 -m lab3 find, card, rows, asof, at` | lab v3 |
| `rows.py`, `binfmt.py`, `fastdecode.py` | the lab v3 .bin rows (name-free layer) | lab v3 |
| `build_day.py`, `verify_day.py`, `lab_readings.py`, `labgroups.py`, `tables.py` | the lab v3 day builds and checks | lab v3, retired after 14.8 |

## How to use the one format
```python
from lab3 import write as W, days as DY
W.write_part(root, 20251201, 'X1.FLOWX', codes, coins)   # catalog: METRICS_V1 by default (columns store, clock, exact_k, scope)
dy = DY.Days(root, 'research')          # the purpose is fixed in YOUR code: 'research', 'build', 'check' or 'live'
v = dy.read('X1.FLOWX.S10', 'v', [20251201], ['BTC', 'ETH'])   # array (days, coins, steps)
```
- **Inputs to the writer:** rows in memory, in lab3.rows' columns: `day`, `as_of_us`, `known_at_us`, `value_kind`, `value_bits`, `value_txt`, `empty_reason`, `stale`.
- **Fields a CLOCK code holds** (array coins x steps):
  - `v` (f8) or `w` (word id) for the value; a WORD code's empty row (kind 0 or an empty text) is `w` -1, as the served grids;
    a number answering a WORD cell is refused by name (`WordNumber`): give the code a number unit in METRICS;
  - `a`: age in whole seconds;
  - `e`: reason id;
  - `o`: t_k minus as_of, in us; has a point = `o == 0`;
  - `k`: known_at, only for exact_k codes.
- **Fields a ROWS code holds** (day D's own rows as they are, by coin):
  - `off` (coins + 1): coin i's rows are `[off[i], off[i+1])`;
  - `u`: as_of minus D 00:00, in us; `k`: known_at in us;
  - `v`: the float of the row's bits, for EVERY kind with bits (NaN when bits is None); `w`: word id of a text value;
  - `e`: reason id; `x`: value_kind (bits 0 to 2) | stale (bit 3) | bits null (bit 4).
  - `rows()` gives the rows back exactly (bits of every kind); `at()` answers by lab3.asof's rule and reads the value as TEXT, so a kind 0, 3 or 4 row answers by its text.
- **The index** names each code's kind, clock, fields and files, `coins_with_rows`, and `code_sha16` (the writer's files as LOADED by the process); `sources` ({raw file: 16-hex sha16}) and `seal` (its SEAL text) when the maker gives them.
- **The catalog:** `team/LAB3/METRICS_V1.tsv`, columns `store` (CLOCK, ROWS, TABLE), `clock`, `exact_k`, `scope`.
  - METRICS' own `kind` column (VALUE, TWIN, ...) is something else; the writer never reads it.
  - A METRICS without these columns is refused by name: the writer never guesses a clock.
  - Scope decides the rows a code may hold: `market` one MARKET row only; `coin+market` its coins plus one MARKET row (METRICS rev s); every other scope no MARKET row.
- **Refusals, by name:** `NotBuilt`, `Duplicate`, `StaleInput`, `BlockChanged`, `Refused` (a research read of a held day), `WrongKind` (read on a ROWS code, at on a CLOCK code), `WordNumber` (writer: a number in a WORD code).

## Tests (unit tests first, seconds)
- LAB4's contract: `python3 -B team/LAB3/LAB4/code/test_lab3_write_days_v5.py <code dir> <scratch>` and `test_lab3_rows_v2.py <code dir> <scratch>`.
- Mine: `python3 -B -m unittest discover -s tests -p "test_*lab2_v1.py"` (CLOCK and ROWS).
- TABLE and BAND: `python3 -B -m unittest discover -s tests -p test_table_band_v1.py` (EDGE2's).
- Parts: `python3 -B -m unittest discover -s tests -p test_parts_v1.py`.
- The lab v3 suite: `python3 -B -m unittest discover -s tests` (177 tests).
- Results of the landing: see Last receipt.

## Last receipt
`team/LAB3/LAB2/receipts/q_27123/run.log` (J27123, the 6.12b v5b landing 08:55:53Z: LAB4 v5 25/25, rows v2 12/12, mine 23/23, TABLE and BAND 15/15, the lab v3 suite).

## Baseline
`BASELINE.tsv` here: one row a live file a landing (rule 0.15). A rollback goes to the last row's twin.

- N12 (LAB3, landed 14:24:57Z, TREE PASS): days.RESEARCH_REFUSED gains (20260310, 20260405, 'NOT_YET_OPEN'): research reads to 9 Mar 2026 only for now (the owner 15:40 Berlin); build, check, live read every day. Test: ../tests/test_research_days_v1.py.
