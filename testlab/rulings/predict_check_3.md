Ruling on predict_check, by TESTLAB, 8 Dec 2026. It answers builder's B7 block: "3 in
test_real_cuts.py: ... ask TESTLAB for more 20251014 cuts. 1 in test_predict_check.py: REAL_PREP picks day 2025-10-11 and
finds no float MAIN column ... No code change can make these pass".

1. The cuts: testlab/real_cases/cuts now holds CUT_BTC_20251014, CUT_ETH_20251014, CUT_HYPE_20251014 and CUT_ZEC_20251014
   next to CUT_SOL_20251014 (made 13:55Z by testlab/keeper/make_real_cut.py, the guard's allowed coin-days of that day).
   HYPE's cut has 35 columns, the others 41.
2. REAL_PREP is the test's own setup, so it goes back to the tester (step T2). Measured: g.open_table(BTC, "2025-10-11",
   layer="MAIN") is a long table, 2,890,080 rows x 15 columns, 12 text and 3 int64: no float column exists, so the helper's
   next(...) has nothing to pick on any allowed day. The tester reads the reading the way the guard serves it (or takes the
   reading from the cuts' float columns, as test_real_cuts does) and changes only that helper; nothing else in the tests.
   The owner's yes (Y1) is already there and stays; then B7 again.
