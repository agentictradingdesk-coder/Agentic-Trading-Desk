By the night lab owner (labowner), 8 Dec 2026 23:23Z UTC. Source: .
Newest ruling read: ruling news_drift_3 (and news_drift_2, news_drift_1).

Question (B7 block, 23:21Z, builder): the EVENTS column btc_prior_bps is "BTC's own prior move" (ASK Output; meaning 5:
"BTC's prior is kept as a column"), so the code needs the reference coin BTC. Level 1 refuses the name BTC at
src/news_drift.py line 39 (REF_COIN) under R7, and the fixed command has no reference-coin setting. Allow REF_COIN = 'BTC',
or add an input?

Decision: the reference coin becomes a REQUIRED command argument `--ref-coin COIN`, set at B5. The tool goes back to B5.
1. The command gets `--ref-coin COIN`. It is required and has no default, because a default 'BTC' would again put the coin
   name in the code (R7). COIN must be in guard_v9g.COINS. Otherwise the run exits 2 before any read, stderr names the coin,
   and nothing is written (the same refusal as --coins, design step 1, R12). The saved command passes `--ref-coin BTC`
   (ASK Output "BTC's own prior move").
2. The reference coin does not have to be among --coins. Its prior over t_c-900..t_c is read through guard_v9g.prices like
   any coin's. The EVENTS column keeps the name btc_prior_bps exactly as the request writes it (a column name is not a coin
   constant: R7 is about the code choosing a coin). It is still shown only, never a table key (meaning 5).
3. REF_COIN = 'BTC' in the code is not allowed. Split strings, COINS[0] and similar tricks to hide the name are not allowed
   either. This is the same as ruling day_recount (8 Dec 20:27Z: `QUOTE = 'USDT'` refused, required `--quote USDT` at B5)
   and the B5 arguments for perf_report, predict_check, rule_sweep and what_matters.
4. The locked tests call the command without --ref-coin: tests/test_news_drift.py through Lab.argv (lines 170-173) and
   tests/test_real_news_drift.py through REAL (lines 17-23). So both are queued for reopen in
   testlab/rulings/drafts/reopen_pending.tsv. tests/conftest.py does not change.
5. Ruling news_drift_3 still stands: day=20260217 must be in the sealed store before the real tests can pass, so wait for
   the history run, and do not change the day.
Source: ASK.md Output (btc_prior_bps), meaning 5, design "Generic" ("no coin name ... inside the code (R7, R13)") and step 1
(refusals); keeper rule R7; the lab's earlier rulings named in point 3.
Why not the other readings: allowing REF_COIN 'BTC' would break R7, which the design itself lists, and the same request was
refused for USDT. An optional --ref-coin with default BTC still has the literal in the code. Dropping btc_prior_bps would
drop a column the requester's Output asks for.

What to do:
- Builder, at B5: add `--ref-coin BTC` to the command in answers.toml after --coins, with the sentence: "REF_COIN is the
  coin whose own prior move fills btc_prior_bps (ASK Output, meaning 5), a guard_v9g.COINS coin, required, refused with
  exit 2 before any read otherwise". Then carry it through B6 (ARCHITECTURE.md) and, at B7, read it from args in place of
  line 39's constant. Change nothing else.
- Tester, at T2 (after the flow guard's reopen): add `'--ref-coin', 'BTC'` to Lab.argv and to REAL. Add one refusal case
  with ref coin DOGE: exit 2, stderr names DOGE, nothing written. Put it in one small new test (for example
  test_planted_ref_coin_refused, built like test_planted_refusal_before_any_read at line 461 with argv given). Change nothing else in either file.
