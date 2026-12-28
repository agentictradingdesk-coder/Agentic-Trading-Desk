# news_class tests (TEST1, 23 Oct 2026, PAPER): step 1 of HANDOVER_NEWS_BUILD_V1, written before any code

Written from ARCH_NEWS_CLASS_V2 d3be7588ce35fae3, ARCH_NEWS_FEED_V2 04636f0807a4b7f9 (section 5, the item interface),
HANDOVER_NEWS_BUILD_V1 023971a8 and LAB1's NEWS_CODES_V1.tsv 9cfc52011fa58170. The builder (BUILD1) builds against these tests; the
tester never fixes the builder's code; LAB1 reviews; LIVE5 owns the design. Names and shapes the tests call:
INTERFACE_NEWS_CLASS_V1.md (with TEST1's READINGS for LIVE5 to confirm).

## Files

| File | What |
|---|---|
| INTERFACE_NEWS_CLASS_V1.md | the functions, fields and READINGS the tests assume |
| test_news_class_v1.py | 68 tests T01 to T66 (T41 runs twice: WARM, COLD; T56b is the stored calendar check) |
| kit_news_v1.py | planted items, the fake GDELT reader v2, the test roster, the build-or-toy switch |
| toy/ | the TOY reference (news_class.py, adapters_v1.py, news_class_live.py, toy rules and coins): only to prove the tests |
| run_teeth_v1.py | runs the 35 planted mutants on the toy: each must fail a test; the control must pass |
| fixtures/ | known answers from STORED data only (no download): the 10 Oct 2025 tariff day, Binance listing titles, the macro key |
| receipts/ | teeth runs |
| pytest.ini | marker 'stored' (a check of stored data, not of code) |

## How to run (Mac; never in the 23:30 to 00:15Z window)

```
cd team/RESEARCH/tools/news_class/tests
export TMPDIR=${DATA_DRIVE}/judge_scratch/work_TEST1/tmp
PY=${HOME_DIR}/dev/venvs/analyst/bin/python3          # 3.11 with numpy and pytest (homebrew python3 has neither)
/usr/sbin/taskpolicy -b nice -n 10 $PY -m pytest -q test_news_class_v1.py                       # the build in the home
NEWS_CLASS_IMPL=toy /usr/sbin/taskpolicy -b nice -n 10 $PY -m pytest -q -m 'not stored' test_news_class_v1.py   # the toy
/usr/sbin/taskpolicy -b nice -n 10 $PY run_teeth_v1.py --out receipts/TEETH_V1_runN.tsv           # mutants (4 processes)
```
A run takes about 30 s on the toy, one core, a few MB of memory, writes only under TMPDIR.

## Status 23 Oct

- On the empty home: every test fails (import error at collection), as the handover asks.
- On the toy: 64 code tests pass; 35 of 35 mutants killed (receipts/TEETH_V1_run2.tsv).
- STORED checks: T56b FAILS on the year calendar (MACROCAL_V2 3f0ad13c lacks the 10 Dec 2025 FOMC press conference; the live repo's
  copy 7a7a2564 lacks 16 of the 28 key rows). T59 (Binance A4 history) waits for the owner's download yes. T65 and T66 wait for the
  classified history (step 7; set NEWS_CLASS_HISTORY).

## What each group covers (section of ARCH_NEWS_CLASS_V2)

| Tests | What |
|---|---|
| T01-T03 | catalog = NEWS_CODES_V1 (33 codes), class.csv columns, rules and roster sha16 on every row |
| T04-T10 | which coin: symbol fields first, longer span, word bounds (Q, MON), two coins two rows, MARKET or OTHER, every roster coin has a coin row, a past day's roster |
| T11-T25 | kind and level P0 to P3, every rule R1 to R11 with a near miss, first rule wins, freshness, first poll, the GDELT cap, the political-file guard |
| T17, T24, T57 | the tariff and sanctions MARKET rule (R5b) and the 10 Oct 2025 shock on the real stored rows |
| T26-T27 | stories: join, sources, the third-source row and spread_min |
| T28-T34 | received time: GDELT batch + D (never under 900 s), midnight, feed first sight, calendar, A4 lag, one item in two files, NO_TITLE |
| T35-T43 | no look-ahead and live = history: shuffled batch, prefix, a plant after t, day seam, one code path, replay equality, WARM and COLD restart, echo, determinism |
| T44-T51 | the per-minute values: minute end, G and F never pooled, windows, MARKET row, C01 to C03, labels (30 min, known 60 min later), labels never live, coverage |
| T52 | the attention budget: P2 at most 12 an hour and 2 per coin in 6 h, P1 never dropped |
| T53-T55 | calendars: the date rule on Binance, Bybit, OKX texts, last-Friday expiries, calendar.json |
| T56, T56b, T58, T59 | answer keys: CPI, jobs and FOMC (MACRO_KEY_V1), Binance listings (hand-labelled), A4 |
| T60-T66 | files whole, 6 h memory, new rules = new class name, no seal dates in code, settings from the rules file, crowding, coverage per coin and month |

## Not covered here (said plainly)

- Tool 1 (the live feed) has its own tests to write from ARCH_NEWS_FEED_V2 section 8; only its item interface is used here.
- RAM of the history job on the busiest real day, and the live process CPU and RSS budgets: measured at the smoke runs (steps 7 and 9).
- The gold set bars (section 7.3) are scored by LIVE5 and QUANT on labels, not by these tests.
- On the real build the mutants are planted again on a copy of the builder's code (same 35 guards) before PASS.

## Checklist (TOOL_DESIGN_V3, the parts a test folder owns)
- [x] looked first (no news_class code, no tests existed; reader v1 read; NEWS_CODES_V1 read)
- [x] tests: known-at, prefix, signs (n/a: no prices), history before only, catalog, determinism, memory (6 h bound), seal, mutants
- [x] standard Python plus pytest; temp only under TMPDIR; no network; no rm
