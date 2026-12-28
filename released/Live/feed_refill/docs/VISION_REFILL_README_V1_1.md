# vision_refill_v1: the next-day raw trade refill (owner LIVE4)
What: fills the raw trade ids the live recorder missed on a day from Binance's daily trade files. Question: what were the missed trades?
Inputs: _feed_ssd/feed_v2/marks/marks_<YYYY-MM-DD>.tsv (read only); data.binance.vision daily trades (download: the owner's yes).
Outputs: ${DATA_DRIVE}/research/current/feed_refill/day=<D>/trade/hour=<HH>.refill.parquet + REFILL_REPORT_<D>.json.
Run (only as a runner job; form: team/LIVE4/jobs/20262744_judge_LIVE4_vision_refill_20261026.job.sh):
  python3 -B run_vision_refill_v1.py --marks <marks tsv> --day YYYYMMDD --cache /Volumes/SEAGATE8/volat_archive/binance_vision_trades_um --out ${DATA_DRIVE}/research/current/feed_refill
aggTrade twin: run_vision_aggrefill_v1.py (same arguments; holes = aggTrade GAP minus live FILLED/PARTIAL; out day=<D>/aggTrade/hour=<HH>.refill.parquet, REFILL_REPORT_AGG_<D>.json).
Note (J20262744): Binance daily trade files leave out X=NA trades, so NA ids end vision_missing (26 Oct: 488 ids).
Tests: python3 -B -m unittest tests/test_run_vision_refill_v1.py (13 + 6 aggTrade, seconds, planted zips, no network); mutants 7/7 + 6/6: TESTS_RESULT_V1.txt.
Reviewers: OX-DATA (asked 27 Oct 08:17Z). Status TEST. Last receipt: J20262744 (26 Oct: 381,602 of 382,090 ids) (team/LIVE4/notes/receipts/q_20262744/).
Docs: SCOPE.md, ARCHITECTURE.md, BASELINE.tsv, TOOL_CHECKLIST.md.
