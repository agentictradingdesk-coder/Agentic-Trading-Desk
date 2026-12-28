# news_reader_v3: prod_reader_news_v3 (LAYERS, 23 Oct 2026; TOOL_DESIGN V3)
Owner LAYERS. Reviewer LAB1. Readers: LIVE5 and BUILD1 (news classifier, ARCH_NEWS_CLASS_V2; LAB1 08:14:40Z: one reader per store).

## Design note
1. QUESTION: what did each GDELT row of a UTC day say: its link and page title, beside v1's id, time, tone and themes?
2. UNIT: one GDELT GKG 2.1 row of the pull's filtered day file (gdelt_gkg_filtered_<D>.csv).
3. KNOWN AT: t = the 15-minute batch of the row (v1's rule, unchanged); the reader decides nothing about time (arr = -1; the producer applies its lag).
4. INPUTS: <pull>/gdelt_raw/gdelt_gkg_filtered_<D>.csv and SOURCE_MANIFEST.csv, by sha16 in each pack's manifest; MACROCAL_V2 for the calendar (as v1).
5. NOT IN IT: no classification, no parsing of the page itself, no decoding of HTML entities (exact text as GDELT wrote it).

## What v2 adds to v1 (3686aeac), nothing else
- `url`: field 5 (V2.1DOCUMENTIDENTIFIER), exact text.
- `title`: the text between the first `<PAGE_TITLE>` and `</PAGE_TITLE>` in field 27 (V2EXTRASXML).
- `has_title`: False when there is no tag or it is empty (named NO_TITLE).
- The site is v1's `src` (field 4).
- Packs go in <PACKS>/news_v2 and are written whole (tmp + replace).
- Methods `url(D, i)` and `title(D, i)`.

## Format (V3 section 3b)
The output is the reader's own pack (npz + manifest, sha16 checked), as v1. It is a reader, not a lab3 value. Values reach research only
through a producer that writes lab3.

## Tests (`test_prod_reader_news_v2.py`)
| test | what it checks |
|---|---|
| N1 | the planted rows: url, the first title, no tag, empty tag |
| N2 | a v1 tie on planted rows: every array and the meta are equal |
| N3 | determinism, and every file written whole |
| N5 | 3 mutants are caught |
| N4 `--real D` | a real-day tie with v1 |

Result on 20 Oct 2026: 7 of 7 OK; 5,039 rows, 5,039 with a url, 5,034 with a title; peak 77 MB.

## Checklist
- [x] looked first: v1 is the one reader of the store; v2 is a new file, v1 untouched
- [x] design note
- [x] own folder, README, catalog, tests; no rm
- [x] determinism and whole writes (tested)
- [x] tests: planted, v1 tie, mutants, real-day tie
- [ ] LAB1 review

## v3 (23 Oct 2026; BUILD1 08:28:51Z, LAB1 08:30:48Z: one reader for all three GDELT kinds)
- = v2 64f086552c2c179c + `gdelt(D, kind)` with kind filtered (the crypto-keyword pull, the default, v1/v2's file), macro or political:
  gdelt_gkg_<kind>_<D>.csv of the same gdelt_raw folder.
- The rules, packs and fields are v2's. Packs are kept per kind (<PACKS>/news_v3/gdelt_<kind>), and meta carries gdelt_kind.
- A missing kind-day is NO_FILE: it is never read from another kind's file. An unknown kind is refused.
- url, title, themes, has_theme, has and silences take the same kind.
- Tests `test_prod_reader_news_v3.py`, 13 of 13 OK:

| test | what it checks |
|---|---|
| N1 to N5 | as v2 |
| N6 | a planted macro file |
| N7 | a missing political day is NO_FILE |
| N8 | an unknown kind is refused |
| N9 | the default kind equals v2's arrays |
| N4 | real 20 Oct, for each kind (below) |

- N4 real 20 Oct:
  - filtered: v1 arrays equal, 5,039 rows, 5,039 with a url, 5,034 with a title;
  - macro: 6,786 rows, 6,767 with a title;
  - political: 40,892 rows, 40,835 with a title;
  - for macro and political, row 1's url equals the raw file's field 5.
- Peak 535 MB on the political day, from the url and title text arrays.
- Coverage, counted 23 Oct: filtered 415 days from 3 Sep 2025 to 22 Oct 2026; macro and political 324 days each, missing 2 Jul to 30 Sep 2026.
