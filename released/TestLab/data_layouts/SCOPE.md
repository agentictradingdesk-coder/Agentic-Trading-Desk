# Scope: data_layouts
Written by Builder 4, 12 Dec 2026, from ASK.md (request, design, lab owner rulings 1, 2 and 3).

Details of the job (ASK.md Job, Output and rulings 1 to 3):
- DATA_LAYOUTS.tsv, written next to DATA_INDEX.tsv (in --out): one row per (store, run of consecutive days with the same set of
  part names), columns store, first_day, last_day, days, parts, part_names (sorted, ";"), layout_id (first 16 hex of sha256 of
  the sorted names, each followed by ";"), reader (the onefmt_open function that reads it, or "NONE (not in the index)"), open
  (OPEN, CLOSED or MIXED, from the guard's own day rule read at run time), aside_dirs, coins, coin_list, note.
- A part is an entry of a day folder whose name has no ".aside_"; ".aside_" entries are only counted in aside_dirs.
- Stores: every store in DATA_STORES.tsv (lab_days, candidate_days, big_table, ...) and every store root found on disk that the
  index lacks (the narrator's per-minute words tables), the latter also listed in DATA_GAPS.tsv.
- DATA_COVERAGE.tsv: store, coin, first_day, last_day, days, for a coin present on only some days of a row.
- LAYOUT_CODES_PROOF.tsv: day, layout_id, row (coin or MARKET), code, present (1/0), for the proof days 20260719 and 20260721;
  codes in one layout and not the other are named. Codes and counts only.
- The command `data layout <store> [<day>]` prints a store's rows, or the one row holding the day.
- Example 1: lab_days has the 24-part row ending 20260719 (BAND.BASE, BAND.X1.BOOKX, BAND.X1.COST, ...) and the 139-part row
  20260720-20261024 holding 20260721 (BAND.BASE.A1, BAND.BASE.A2, BAND.BASE.A4, ...); big_table coins BTC, ETH, HYPE, SOL, ZEC,
  days 20250910-20260531.
- Example 2: day=20260720 has 229 entries, 90 of them ".aside_", and its 139 other names equal 21 Jul's, so it joins that row.
- Example 3: `--values` or a store not in DATA_STORES.tsv is REFUSED, exit 2, nothing printed.
- Exit 0 done, 2 refused. Generic: stores, roots and readers come from DATA_STORES.tsv; nothing about lab_days in src.

## Job
For every store the lab holds, write DATA_LAYOUTS.tsv (one row per store and run of days with the same set of part names, with its reader, open state and coins), its sibling tables DATA_COVERAGE.tsv, DATA_GAPS.tsv and LAYOUT_CODES_PROOF.tsv, and answer `data layout <store> [<day>]`, from folder names, the guard's day rule and the reader's code lists only.

## Not its job
- Opening closed days: the guard decides; this tool only reports the guard's rule.
- Reading or printing any value or price (names, codes and counts only); `--values` is refused.
- Changing any store, the raw data, the reader onefmt_open or the guard.
- Rewriting make_index.py's DATA_INDEX.tsv or DATA_STORES.tsv (it writes siblings beside them).
- Reading data from 1 Jun 2026 on as values (only folder names of those days are listed).

## Who calls it
- Every agent at step zero (Sleuth, the STRATEGY seat, asked for it): to know in which parts and with which reader a reading sits
  for a given day, and whether it may read it, through `data layout <store> [<day>]`.
- The data tool's page (data page), which gains a layouts section from DATA_LAYOUTS.tsv.
- Run after make_index.py, beside DATA_INDEX.tsv, with --index-dir (the DATA folder) and --out.
