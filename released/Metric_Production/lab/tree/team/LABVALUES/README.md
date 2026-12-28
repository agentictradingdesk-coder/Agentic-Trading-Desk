# LABVALUES: the LAB values maker (kanban 6.18; maker LAB3; reviewers TREE, LAB4)

## What and the question it answers
Writes parts LAB (the 47 lab readings) and LABTOP (the 4 split codes of the two top-coin readings) of one lab_days day, so the engine,
the tabs and the checks read the lab readings in the ONE format (ARCH 14 rev 21c, 14.2 to 14.4, 14.7). It answers: "what were the 47
lab readings of every coin at every minute end of day D", computed by TREE's own code (tv2/derived_v2.py build_derived, as build_day_v5
c7d44170 made them for lab_v2 and lab_v3), never by a second computation (one definition, one computation).

## How it works (code/)
- labmaker_day_v3.py: the day driver. Reads day D only through lab3.days (purpose 'build', fixed in code): the coins (a coin with a kept
  row in any BASE code of D, onboard on or before D, never MARKET, sorted), the 95 stored readings at the 1,440 minute ends (column
  j x steps/1440 of their CLOCK code; role BTC or MARKET broadcast; words as text), prev_open (D-1 has BASE). Swaps derived_v2's two
  reads for the call (read_rows -> labmaker_read_v1.read_rows_cells; any_rows -> A1.S08 | A1.S09 coins_with_rows) and refuses a
  derived_v2 without any_rows. A stored code held with the other kind (WORD vs NUMBER) is refused, never read as empty. --pct <root> reads the old pct24 folder (the 181 days); --pct part reads part PCT of the in root (table PCT24, through lab3.tb).
- labmaker_pct_v1.py: the % rows from part PCT = tv2/grades_pct.load's dict; a day without the table is refused.
- labmaker_read_v1.py: derived_v2.read_rows' rows from cells (every first-seen point: as_of = t_k - o; known_at from k: exact_k codes).
- labmaker_write_v1.py: build_derived's answers -> the writer's rows (as_of = known_at = the minute end, age 0), parts LAB then LABTOP.
- cmp_lab_parts_v1.py: two roots, one day, one part: every code, coin and field (e and w by text, v, a, o, k by bytes). Read only.

## Inputs
lab_days BASE of D and D-1; the % cuts of D (today: ${HOME_DIR}/volat_store/pct24_y52v3 via tv2/grades_pct and EDGE1's pct_read_v1,
as build_day_v5; or, with --pct part, part PCT of D (6.19; not yet run on a real PCT24 table: none exists before the 181 days)); READINGS_V2 and
REASONS (team/LAB3/code/lab); registers testbed/value_audit/registers (none values); the roster with onboard dates
(ROSTER_20260112 f959720f = COIN_SYMBOLS_V2).

## Outputs
<root>/day=<D>/LAB and LABTOP (index.json last, through lab3.write). A built part is never written again (the writer refuses).

## How to run (one day a runner job, light: about 15 s, peak about 1.3 GB)
python3 -B code/labmaker_day_v3.py --in-root <lab_days> --out-root <lab_days> --same-root --day D --tv2 <dir holding tv2/>
  --lab3 team/LAB3/code --lab team/LAB3/code/lab --reg testbed/value_audit/registers --roster <roster csv> --pct <% root>|part --epath <EDGE1 pct dirs>
Job form: team/LAB3/LAB3/scripts/m618/proof618_job_v1.tmpl (the proof form: another out root, then cmp_lab_parts_v1 per part).
Days in date order (ARCH 14.4: LAB of D after BASE and PCT of D).

## Tests (tests/; fixtures, seconds)
test_labmaker_day_unit_v3.py (18; mutants 8 of 8 on v1/v2), test_labmaker_pct_v1.py (8; 1 mutant), test_labmaker_read_v1.py (10; 4 mutants), test_labmaker_write_v1.py (11; 4 mutants; the empty-word form before the writer of 20 Oct 09:18Z: 8 of 11 on today's writer), test_labmaker_write_v2.py (11, the writer's rule now: an empty or null WORD cell has no word; J27423),
test_labmaker_day_v1.py (T4: build_derived on TREE's planted world, Parquet vs cells, every cell equal), test_cmp_lab_parts_v1.py (4).

## Last receipt (the proof, ARCH 14.6)
3 days of the 181 (20251201, 20251015, 20260106) made from lab_days_trial BASE into a scratch root and compared with LAB2's LAB and
LABTOP written from lab_v3: 0 codes differ, every field (J27137 to J27139 on v1; J27176 to J27178 on v2). On v3 and writer 945f783c (J27347 to J27349): equal except w of empty cells (reason NO_INPUT both): -1 (no word, the writer since 09:18Z) vs '' in the trial written on the older writer (J27368).

## Limits
- Needs TREE's derived_v2 with the module function any_rows (seam 2, 3024f513, landed by TREE 20 Oct 09:4xZ in tables_v2/tv2).
- The index does not name derived_v2's sha16; the job log prints every code sha16 at its start.
- NAMED: a row known late and overtaken inside its step never shows in a cell (F1 cannot fire from cells); P0 counted 0 such rows for
  the 6 input codes on 181 days; new days need the writer's rows_unshown count (asked of LAB2 08:26:26Z).
- The 4.22 hold-out of LAB3 (23 Jan to 9 Mar 2026): equality counts only.

## v4 (LANDED by LAB3; TREE PASS 14:01:50Z; ARCH 14 rev 22 signed 14:42 Berlin)
- code/labmaker_day_v4.py: a day holds BASE (to 19 Jul 2026) or BASE.<G> parts (from 20 Jul), never both: base_parts(dy, D) is the one rule; the coins, prev_open and the inputs read every base part of D; both kinds on one day refused, none refused. Use v4 for every day from 20 Jul 2026 (v3 refuses a BASE.<G> day); for days to 19 Jul v3 and v4 give the same bytes (one BASE). tests/test_labmaker_day_unit_v4.py (23; U7 the BASE.<G> day).

## v5 (LANDED by LAB3; TREE PASS 16:25:06Z) — USE v5 FOR EVERY DAY FROM 10 MAR 2026
- Lean % tables (PCTMAKER 39950057 on) drop f1..f4; TREE's grades_pct.cuts_f reads them (v4 REFUSED 'f1' on 0310..0313, J31805).
- code/labmaker_pct_v2.py: f1..f4 made from the lean row's own c_* by EDGE1's levels_bin_v4 rule (_spans, _cols over the full edge list, imported): fifth k = the last non-empty cut in (EDGE_F[k-1], EDGE_F[k]]; UNSIGNED side rows and word codes NaN; a row holding f1 is left as it is.
- code/labmaker_day_v5.py = v4 + --pct part reads labmaker_pct_v2. tests/test_labmaker_pct_v2.py (7).
- Proofs: fifths = stored on every row of 20250915, 20251025, 20260309 (406,242 rows, J31824); LAB v5 --pct part = lab_days LAB on 20251025 and 20260309 (27.9 M cells, LABTOP 2.4 M, 0 codes differ, J31828).

## v6 (LANDED by LAB3 2026-10-20T17:26:06Z; TREE PASS WITH 1 17:22:21Z, item done J32130) — USE v6 FROM NOW
- code/labmaker_day_v6.py = v5 + lab_inputs(): LAB and LABTOP of D record PCT of D as an input when the cuts come from part PCT (--pct part, same root): a PCT rewritten later makes LAB StaleInput at read, named (v5 recorded BASE only). LAB 0 differ vs v5 (J32124). tests/test_labmaker_inputs_v6.py (I1..I3).
