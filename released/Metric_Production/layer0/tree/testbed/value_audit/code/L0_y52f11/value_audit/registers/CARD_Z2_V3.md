# Z2 news_flow: the card (edition 3)

Producer Z2: 5 metrics in 5 settings. Stream: the GDELT rows of the pull (VA/volat_archive/pulled_20260807/gdelt_raw: gdelt_gkg_filtered_<day>.csv and SOURCE_MANIFEST.csv), read through prod_reader_news_v1.py (3686aeac1ae2a21f; spec SOURCE_SPEC_news_V2.md). Status: edition 3 built (prod_Z2_v2.py) and tested (part 5). Edition 3 (Z2S for the JUDGE, 5 Oct 2026, board item 1m; the JUDGE's ruling): the outside check of 20 and 21 Jul (EXTCHECK, FAULT Z2 (stamp); its rows <EXT>/20260720/G1_V1/STAMP_NOTES.tsv df578f9255eb3844) found S05's known_at at its minute end, not at the moment its batch became readable, at 1,344 of the 1,440 minute ends of each day (on every day: the 96 quarter-hour minute ends are the only ones where the two agree); the values were equal. Edition 3 changes the stamp only: rule 13 and the known_at and stale lines of part 2 say it for every row, the cases E36 to E42 test it, part 5 holds the new results; every other rule, setting, value and case is edition 2's. Files: code/prod_Z2_v2.py, code/oracle_Z2_v2.py, code/prove_Z2_v2.py, registers/EDGES_Z2_V2.tsv; the settings stay registers/SETTINGS_Z2_V1.tsv (no setting changed). Edition 2's status was: defined; build and test next. Rulings applied (the JUDGE, 4 Oct 2026; the owner rules in the morning): the raw GDELT rows, not the old store's GDELT_CLOCK (spec OPEN-N2 A); a 15-minute batch is readable at its batch time + 15 minutes, the old store's + 30 minutes beside, switched off (OPEN-N3 A). No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** The news flow of the last readable 15-minute GDELT batch: how many rows the pull kept from it, how many of them GDELT tags with the theme ECON_BITCOIN, their mean tone, how far the batch's row count stands from the 96 batches before it (a z), and the state of that z. A row is one GKG record of the batch whose line holds one of the pull's 14 keywords (bitcoin, crypto, binance, liquidation, "eth " ...): a keyword hit anywhere in the line, not an article about crypto (spec Q-P1). One value for the whole market per moment: news has no coin.

**What it is used for.** Is the news busier than its own last day (a burst: an event the market may be trading), and is its tone dark or bright.

**How to read it.**
- 0 = the batch was fetched (the manifest says OK) and the pull kept no row of it. Empty = the day file is missing (NO_FILE: the pull ends on 7 Sep 2026, so 16 and 17 Sep are NO_FILE, spec F1), the batch was never fetched (STAMP_MISSING), or the batch has no row to take a tone from (NO_ROWS). Never read empty as 0.
- The value at a moment u is the batch that became readable last: up to 15 minutes old at its read, so a batch describes the news of 15 to 30 minutes before u.
- A burst is a count far above the day before it: S04 in standard deviations; S05 says why S04 is empty when it is.
- The rows are a loose filter's hits (spec Q-P1): S02 (ECON_BITCOIN) is the crypto subset; the tone is GDELT's document tone, -100 to +100 (Q-G5), of documents that may not be about crypto.
- Thin: the pull holds 2 Jul to 7 Sep 2026 only; the replay year outside it is NO_FILE.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)





**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The scale and the limits.** Filled by the test run (T6).

**The settings.** Every setting is market wide, read at the minute end (the value at the moment u = the minute end): the batch s_u, the latest batch readable by u. Blanks: the window (one batch of 15 minutes; the z's baseline the 96 batches before it) and what is given.

| Setting | Given | Window | Metrics |
|---|---|---|---|
| S01 | the rows of s_u | the batch s_u | O.gdelt_rows_15m |
| S02 | the rows of s_u with the theme ECON_BITCOIN | the batch s_u | O.gdelt_crypto_rows_15m |
| S03 | the mean tone of s_u's rows, 6 decimals | the batch s_u | O.gdelt_tone_mean |
| S04 | the z of S01 against the 96 batches before s_u, 4 decimals | s_u and the 96 batches before it | O.gdelt_burst_z |
| S05 | OK when S04 has a value, else the reason it is empty | as S04 | O.gdelt_burst_status |

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| the GDELT rows | gdelt_gkg_filtered_<day>.csv (no header, 27 tab-separated fields a row), through NewsReader().gdelt(day) | D, D-1 (the batches before 00:15 of D), D-2 (the baselines of D-1's batches) |
| the pull's manifest | SOURCE_MANIFEST.csv (stamp, status, sha256, rows kept; the last line of a stamp stands) | the same days |
| the moment | the caller: a minute end of D (day()), or a fire second (at()) | |

**Outputs**, per setting: one value for the market at each of the 1,440 minute ends of D (00:00 to 23:59); at a fire, the value at the last full minute end. A value is a count (S01, S02), a tone (S03, exact, 6 decimals), a z (S04, 4 decimals), a word (S05), or empty with its reason.

With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | Z2, its reader and stamper, each with sha16 |
| source | every file read (the day files, the manifest), each with sha16 |
| as_of | u, the minute end |
| known_at | a value (S01 to S04 when not empty; S05 on every row, its word OK or the reason S04 is empty): the moment its batch s_u became readable, s_u + 15 minutes (a V-LAG30 row: its own batch + 30 minutes); both are the last quarter hour at or before as_of. An empty value (S01 to S04): its as_of. (edition 3, rule 13) |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 900 s: one batch |
| stale | true when the value is empty because the batch s_u was never fetched (STAMP_MISSING); S05, never empty, is never stale |
| empty_reason | none, or the reason |

Beside, switched off: V-LAG30 (named <setting>.lag30_off): every setting with a batch readable from its time + 30 minutes (the old store's declared lag, spec Q-S1). No fire-second variant: a batch becomes readable on a whole minute, so the fire second reads the batch of its last full minute end (rule 12).

Empty reasons: NO_FILE, STAMP_MISSING, NO_ROWS, BASELINE_HOLE, FLAT.
Flags: BAD_INPUT, DUPLICATE_ROW.
A changed file: REFUSED, nothing written (A1 rule 15).

## 3. Where the information comes from, and how it is processed

**Source.** The pull's GDELT files (spec SOURCE_SPEC_news_V2.md, quoted there word for word): one GKG 2.1 record a line, 27 tab-separated fields (Q-G1), only the lines that hold one of the pull's 14 keywords (Q-P1); field 1 GKGRECORDID = the batch time, a dash, a number (Q-G2): the reader's t is that 15-minute batch; field 8 V1THEMES, the themes found (Q-G4); field 16 V1.5TONE, its first value the document's tone, -100 to +100 (Q-G5), kept as written (tone_txt). The manifest: one line per fetched stamp, status OK, MISSING or BADZIP, the zip's sha256 and the rows kept (Q-P2). No arrival time is in any file (F7): the readable moment is declared (rule 3). GDELT updates every 15 minutes (Q-G7).

The files are read only through prod_reader_news_v1.py (NewsReader(for_root, pull, packs, expected).gdelt(day): the rows with t, why, bad, dup, tone_txt and the themes; the 96 stamps with s_t, s_status and s_kept).

**Processing.** Each line is a requirement; its ruling is in brackets. A batch (a stamp) is one of the 96 quarter hours of a day, 00:00 to 23:45 UTC.
1. A row counts when it is not bad (the reader's why: not 27 fields, a batch that is not a time of its file's day, an id whose date differs, a tone that is not a number); a repeated GKGRECORDID counts once. [the reader; A1 rule 10 for the flags, OPEN-6]
2. A stamp is known when its day file is there and its manifest line (the last one) says OK; a stamp whose line says MISSING or BADZIP, or that has no line, is missing. A known stamp's count is its rows of rule 1, 0 when it has none. [spec Q-P2, F3]
3. A stamp s is readable from s + 15 minutes. Beside, switched off, V-LAG30: from s + 30 minutes. [the JUDGE: OPEN-N3 A; Q-S1 for the 30]
4. At a moment u the value reads s_u, the latest stamp readable by u (the largest stamp with s + 15 min <= u). [A1 rule 1, received by u]
5. S01 = the count of s_u. S02 = the rows of s_u (rule 1) whose V1THEMES holds ECON_BITCOIN. [OPEN-1]
6. S03 = the mean of the tones of s_u's rows, each tone the first value of V1.5TONE exactly as written, rounded once to 6 decimals, half up; a known s_u with no row: empty NO_ROWS. [OPEN-3]
7. S04 = (S01 - the mean) / the population standard deviation of the counts of the 96 stamps before s_u (s_u - 96 x 15 min to s_u - 15 min: the day before it), computed exactly and rounded once to 4 decimals, half up. Empty BASELINE_HOLE when one of the 96 stamps is missing; FLAT when the deviation is 0. [OPEN-2, OPEN-4]
8. S05 = OK when S04 has a value, else the reason S04 is empty (NO_FILE, STAMP_MISSING, BASELINE_HOLE or FLAT). S05 is never empty. [OPEN-5]
9. No file: when the day file of s_u is missing, S01 to S04 are empty NO_FILE, not stale; for S04 also when the day file of a baseline stamp is missing. A file of 0 bytes is read: its stamps are known when the manifest says OK, with count 0.
10. s_u missing (rule 2): S01 to S04 empty STAMP_MISSING, stale.
11. Flags: a bad row whose t is s_u flags S01, S02 and S03 BAD_INPUT, a repeated row DUPLICATE_ROW; S04 carries the flags of s_u and of its 96 baseline stamps. A bad row with no time flags nothing. An empty value carries no flag; S05 carries none. [A1 rule 10, A1 O8]
12. At a fire e: every setting gives the value at the last full minute end (the minute end at or before e). The stamps become readable at whole minutes (s + 15 min, s + 30 min), so the read at e itself is the same: no fire-second variant. [A1 rule 12]
13. known_at, on every row (edition 3). A row with a value (S01 to S04 when not empty; S05 on every row, whatever its word: OK, NO_FILE, STAMP_MISSING, BASELINE_HOLE or FLAT) has known_at = the moment its batch s_u became readable: s_u + 15 min; a V-LAG30 row, its own batch + 30 min. Both lags are whole quarter hours, so it is the last quarter hour at or before u (u itself at 00:00, 00:15, ...; at 12:07, 12:00). An empty row (S01 to S04) has known_at = its as_of. stale only on an empty row with STAMP_MISSING; S05 is never stale. [the JUDGE: OPEN-N3 A; A1's stamps (no row counted: known_at = e); the outside check of 20 and 21 Jul, FAULT Z2: edition 1 of the producer gave S05 its minute end; the JUDGE, 14:25Z: the stamp only]
14. Every file is checked against its expected sha16 (the day files and the manifest): a changed file stops the run and nothing is written. [A1 rule 15]

**Choices no record decides** (OPEN, the recommended option first; the JUDGE applies A until the owner rules):
- OPEN-1 The crypto rows: A the rows GDELT tags with the theme ECON_BITCOIN (the spec names it the crypto subset; 10 to 28 percent of the rows, F5); B no subset (S01 alone).
- OPEN-2 The z's baseline: A the 96 stamps before s_u, s_u itself left out (a day of GDELT's own rhythm; a stamp is not its own baseline); B the 96 stamps up to and with s_u.
- OPEN-3 The tone's places: A 6 decimals (every digit a reader can use of a tone on -100 to +100); B 4.
- OPEN-4 A hole in the baseline: A empty BASELINE_HOLE (a z over a day with a hole is another measure); B the z over the known stamps, at least 2.
- OPEN-5 S05: A the state of the z (OK or why it is empty: a level for "a burst" is given by no record; the 14-day fifths of the LEVELS producer can class S04); B a word from S04 with thresholds the owner gives.
- OPEN-6 A repeated row: A counted once, flagged; B counted each time.

## 4. Edge cases

Each case is a small planted input and its exact answer. Day D = 2026-08-21 (a Friday), m = 12:00 unless said; times are seconds after (+) or before (-) m. Every plant holds the GDELT files of D-2, D-1 and D: each stamp holds 10 rows when its index in the day (0 to 95) is even and 11 when odd, every tone 1, no ECON_BITCOIN, OK in the manifest with kept = its rows, unless said. So at m: s_u = 11:45 (index 47, 11 rows, readable at 12:00 = m), its baseline (11:45 of D-1 to 11:30 of D) holds 48 stamps of 11 and 48 of 10: mean 10.5, deviation 0.5, and S04 = 1.0000.

**The stream cases (Z2 reads the GDELT files itself; A1's stream cases are of the liquidation stream and do not apply):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | the day file of D changed after its sha16 was taken | every setting refused, nothing written |
| E2 | no file | no day file for D | S01 to S04 empty NO_FILE, not stale; S05 NO_FILE |
| E3 | the default | the plant alone | S01 11; S02 0; S03 1.000000; S04 1.0000; S05 OK; known_at = m, not stale |
| E13 | a stamp never fetched | 11:45 MISSING in the manifest | S01, S03, S04 empty STAMP_MISSING, stale; S05 STAMP_MISSING |
| E14 | a bad zip | 11:45 BADZIP | S01 empty STAMP_MISSING |
| E15 | no manifest line | 11:45 has rows and no line | S01 empty STAMP_MISSING |
| E16 | a bad row | one more row at 11:45, its tone not a number | S01 11, S03 1.000000 and S04 1.0000, each flagged BAD_INPUT |
| E17 | a bad row of 26 fields | one more row at 11:45 of 26 fields | S01 11, flagged BAD_INPUT |
| E18 | a repeated row | 11:45's first row written twice | S01 11 and S04 1.0000, flagged DUPLICATE_ROW |
| E26 | the day's start | at 00:00 (s_u = 23:45 of D-1, index 95) | S01 11; S04 1.0000; known_at = m |
| E27 | midnight, D-1 missing | at 00:00; no day file for D-1 | S01 empty NO_FILE; S05 NO_FILE |
| E28 | the first stamp of D, D-1 missing | at 00:15; no day file for D-1 | S01 10; S04 empty NO_FILE; S05 NO_FILE |
| E29 | D-2 missing | at 00:00; no day file for D-2 | S01 11; S04 empty NO_FILE |
| E30 | a full day | the plant alone | S01 and S04: 1,440 rows |
| E31 | a file of 0 bytes | the day file of D empty (the manifest OK, kept 0) | S01 0; S02 0; S03 empty NO_ROWS |
| E32 | a fire | a fire 30 s after m | S01 11 (the stamp of the last full minute end) |

**Z2's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E4 | readable at exactly s + 15 min | 11:45 holds 30 rows | S01 30; S04 39.0000 |
| E5 | one minute before | m 11:59; 11:45 holds 30 rows | S01 10 (s_u = 11:30); known_at = m - 840 s |
| E6 | the old lag beside | the plant alone | S01 11, V-LAG30 10; S04 1.0000, V-LAG30 -1.0000 |
| E33 | the old lag's edge | 11:30 holds 30 rows | S01 11, V-LAG30 30 |
| E7 | crypto rows | 11:45 holds 20 rows, 5 of them ECON_BITCOIN | S01 20; S02 5; S04 19.0000 |
| E35 | crypto and tone | 11:45 holds 2 rows, tones 2 and 4, the first ECON_BITCOIN | S01 2; S02 1; S03 3.000000 |
| E8 | the tone mean | 11:45 holds 3 rows, tones 1.5, 2.25, -3 | S01 3; S03 0.250000; S04 -15.0000 |
| E9 | the tone rounded | tones 1, 1, 2 | S03 1.333333 |
| E10 | a tie rounded up | tones 0.000001, 0 | S03 0.000001 |
| E11 | a negative tie | tones -0.000001, 0 | S03 -0.000001 (a tie away from 0) |
| E12 | a stamp with no row | 11:45 holds 0 rows (OK) | S01 0; S02 0; S03 empty NO_ROWS; S04 -21.0000; S05 OK |
| E19 | a bad row in the baseline | one more row at 11:30, its tone not a number | S01 11, no flag; S04 1.0000, flagged BAD_INPUT |
| E20 | a hole in the baseline | 11:30 MISSING | S01 11; S04 empty BASELINE_HOLE; S05 BASELINE_HOLE |
| E21 | the baseline's day missing | no day file for D-1 | S01 11; S04 empty NO_FILE; S05 NO_FILE |
| E22 | a flat baseline | the 48 stamps of 11 in the baseline hold 10 | S01 11; S04 empty FLAT; S05 FLAT |
| E23 | the baseline's first stamp | 11:45 of D-1 (s_u less 96 stamps) holds 58 | S04 0.0021 |
| E24 | just before the baseline | 11:30 of D-1 (s_u less 97 stamps) holds 58 | S04 1.0000 |
| E25 | the z rounded | 11:30 of D holds 13 | S04 0.8398 |

**The stamp (edition 3, rule 13): known_at in seconds from m; "on the V-LAG30 rows too" means the known_at of that setting's V-LAG30 row, whose batch is its own.**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E36 | S05's stamp at a quarter hour | the plant alone (m 12:00: s_u = 11:45, readable at 12:00) | S05 OK; known_at = m, on the V-LAG30 row too (its batch 11:30, readable at 12:00); not stale |
| E37 | one minute after the quarter | m 12:01 (s_u = 11:45) | S04 1.0000 and S05 OK; known_at = m - 60 s for both, on their V-LAG30 rows too (the batch 11:30); S05 not stale |
| E38 | the last minute before the next quarter | m 11:59 (s_u = 11:30, readable at 11:45) | S01 10 and S05 OK; known_at = m - 840 s for both, on their V-LAG30 rows too (the batch 11:15, readable at 11:45); S05 not stale |
| E39 | S05 with no file, between quarters | m 11:59; no day file for D | S01 empty NO_FILE, known_at = m (an empty row's as_of), not stale; S05 NO_FILE, known_at = m - 840 s, not stale |
| E40 | S05 with its batch never fetched, between quarters | m 11:59; 11:30 MISSING | S01 empty STAMP_MISSING, stale, known_at = m; S05 STAMP_MISSING, known_at = m - 840 s, not stale |
| E41 | S05 at a fire between quarters | a fire 30 s after m = 11:59 | S05 OK, known_at = m - 840 s (as_of: the last full minute end, 11:59); not stale |
| E42 | S05's stamp after midnight | m 00:14 (s_u = 23:45 of D-1, readable at 00:00 of D) | S04 1.0000 and S05 OK; known_at = m - 840 s, on the V-LAG30 rows too (the batch 23:30 of D-1, readable at 00:00); S05 not stale |

E36 to E42 by hand: S05's known_at is the last quarter hour at or before as_of (12:00 at 12:00 and 12:01; 11:45 at 11:59; 00:00 at 00:14), whatever its word. E37: s_u = 11:45 holds 11, its baseline 48 of 11 and 48 of 10, so S04 = 1.0000 as in E3. E38: s_u = 11:30 (index 46) holds 10. E42: s_u = 23:45 of D-1 (index 95) holds 11; its baseline, 23:30 of D-1 back to 23:45 of D-2, holds 48 of 10 and 48 of 11, so S04 = 1.0000 as in E26.

E23 by hand: the baseline holds 47 stamps of 11, one of 58, 48 of 10: mean 1,055 / 96 = 10.98958; the deviation 4.84874; z = (11 - 10.98958) / 4.84874 = 0.00215, so 0.0021. E25: 48 of 11, 47 of 10, one of 13: mean 10.53125; deviation 0.55814; z = 0.46875 / 0.55814 = 0.83984, so 0.8398.

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (code/plant_Y_v1.py: the GDELT day files of D-2 to D and the manifest), run through the producer: a minute end through day() at m, a fire through at() | every setting the case is about gives its exact answer, flags, stated stamps and stated variants |
| T2 Two readings | each case through the independent reading (code/oracle_Z2_v2.py), before building: edges_check_v14.py --card | it equals the hand answer |
| T3 Real days | 20 and 21 Jul (20260720, 20260721: days with rows, the outside check's days), 17 Sep (20260917: no GDELT file, every value NO_FILE) and 19 Aug (20260819: a day with rows and a baseline hole): every setting and V-LAG30 at the 1,440 minute ends and at() at 24 moments, against the independent reading (code/oracle_Z2_v2.py real(): the raw GDELT files and the manifest read apart from the reader): value, flags, known_at, stale; every known_at and stale against rule 13 itself; every row against edition 1's built l0b file of 20 Jul, 21 Jul and 17 Sep | every value equal; rule 13 on every row; edition 1's rows differ in S05's known_at only; every difference explained |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | each day built twice | the same hash |
| T6 Levels | from T3 | the scale written (part 1) |

**Results of edition 2 (the JUDGE lane F, 5 Oct 2026; edition 2 = edition 1 with these lines, nothing else changed; of prod_Z2_v1 94384b5ea9c86d93, kept as the record: its S05 known_at was the minute end, which neither its reading nor its cases looked at):**
- T2: edges_check_v14.py --card CARD_Z2_V1.md --selftest: SELFTEST ALL EXPECTATIONS HOLD; EDGES Z2: 34 cases, 5 settings: PASS, against oracle_Z2_v1.py d45096b41be89386.
- T1: prove_Z2_v1.py --root plants_Z2_r1: 34 cases through prod_Z2_v1 94384b5ea9c86d93: PASS (3.4 s).
- Breaks, each caught: LAG (rule 3, s + 16 min) 60 failures; BASE (rule 7, s_u in its baseline) 8; POP (rule 7, the sample deviation) 13; HALF (rule 6, the tone rounded down) 2; DUP (rule 1, a repeat counted twice) 2.
- T3 (runner job 5017): 17 Sep, 14,640 values against oracle_Z2_v1.real(): ALL EQUAL, 11,520 empty NO_FILE (no GDELT file: the pull ends on 7 Sep; S05 reads NO_FILE); 19 Aug, 14,640 values: ALL EQUAL, 45 empty BASELINE_HOLE, explained: 17 Aug's stamps have no line in SOURCE_MANIFEST.csv, so they are missing (rule 2), and the baselines of the stamps 23:30 and 23:45 of 18 Aug reach into 17 Aug: 15 minute ends with the 15-minute lag and 30 with V-LAG30. In the manifest, 7 to 17 Aug (11 day files, 10 of them links to newsfill1's pull root) have no line: Z2 reads those days as STAMP_MISSING.
- T4: 14,400 values stamped each day (11,520 and 45 empty with a reason), 0 stamps wrong; the stamper refused 2 of 2 planted faults: PASS.
- T5: day() twice: 17 Sep d80082ad878dae3f twice, 19 Aug ee5b2c24b15d06ef twice: SAME; one day() run 0.49 s (17 Sep) and 1.31 s (19 Aug, three GDELT files of about 75 MB) on the Mac.

**Results of edition 3 (Z2S for the JUDGE, 5 Oct 2026; prod_Z2_v2.py 5627b9f0aa360bb2, oracle_Z2_v2.py 7b199a0600504e8a, prove_Z2_v2.py 142fafea397f2515, EDGES_Z2_V2.tsv 5ee300bf7964dea3, SETTINGS_Z2_V1.tsv 9356d1b297015d07; runner job 6743, its log ${DATA_DRIVE}/judge_scratch/work_Z2S/JOB6743.log 69fcc039ab4052de):**
- T2: edges_check_v14.py --producer Z2 --tag Z2 --card ../registers/CARD_Z2_V3.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES Z2: 41 cases, 5 settings: PASS (first on this card's draft in a scratch copy, 17:14Z, then on this card in code/). Edition 1's reading oracle_Z2_v1 on the same cases: FAIL (13): S05's known_at 0 where the card says -60 and -840 (E37 to E42), and no known_at_lag30.
- T1: prove_Z2_v2.py, 41 cases through prod_Z2_v2: PASS in the workspace (root plants_Z2_r1, 6.4 s) and on the Mac (job 6743, root plants_Z2_r2, 2.8 s). The stamp key known_at_lag30 is the known_at of the setting's V-LAG30 row.
- Breaks, each caught (job 6743, and the same counts in the workspace; each run in the parent process, no pool): STAMP (rule 13: S05 known at its minute end u, edition 1's fault) 9 failures; KA (rule 13: S01 to S04 known at u, both lines) 7; KA30 (rule 13: every V-LAG30 row known at its batch + 15 min, all three lines) 7; LAG (rule 3) 70; BASE (rule 7) 8, one of them a crash (E29, KeyError: the broken baseline reaches a stamp of the missing D-2; a crash is not counted as a pass); POP (rule 7) 15; HALF (rule 6) 2; DUP (rule 1) 2.
- T3 (job 6743): 20260720, 20260721, 20260917 and 20260819, 14,640 values each (5 settings x 2 at the 1,440 minute ends, and 24 at() reads x 5 x 2) against oracle_Z2_v2.real() on the raw GDELT files: ALL EQUAL on each; empty by reason: 20 and 21 Jul none; 17 Sep NO_FILE 11,520 (no GDELT file: the pull ends on 7 Sep; S05 reads NO_FILE); 19 Aug BASELINE_HOLE 45 (edition 2's explanation: 17 Aug's stamps have no manifest line). Rule 13 itself, on the 14,640 rows of day() and at() of each day: ALL HOLD (every value known at the last quarter hour at or before its as_of, every empty at its as_of, stale only on a STAMP_MISSING empty). Every row against edition 1's built l0b file of 20 Jul (volat_l0b/20260720/Z2.tsv.gz a37a68875d41b37e), 21 Jul (the sealed 20260721/Z2.tsv.gz d65d64566262341b) and 17 Sep (20260917/Z2.tsv.gz f9c0bf109db680a6): 14,400 rows each, the same rows; the one field that differs is known_at_us of S05 at 1,344 rows and of S05.lag30_off at 1,344 rows, on each day: the fix, nothing else.
- T4: every row stamped, 14,400 a day (empty with a reason and no value: 20 and 21 Jul 0, 17 Sep 11,520, 19 Aug 45), 0 stamps wrong; the stamper refused 2 of 2 planted faults: PASS on each day.
- T5: day() twice, the same hash (prove_Z2_v2.digest): 20260720 dd26bf7afa7f49ef, 20260721 8c7645a950e8f440, 20260917 c0cebc9170c1e6d1, 20260819 8196fcfc417acf0e, each SAME; one day() run 0.02 s (17 Sep) to 1.23 s (19 Aug) on the Mac; the job's peak memory 393 MB.
- T6: no value changed in edition 3, so the scale is edition 2's (not filled).
