# PRICES: the PRICE maker (kanban 6.17, 6.12d; owner BED; reviewers EDGE1, LAB4, TREE)

**What it is.** The tools that write the PRICE part of lab_days (ARCH 14.3, BIN kind: present 3 s bins te, tl, px, hi, lo, n, buy,
sell by coin with off) through the one writer half `team/LAB3/code/lab3/bins.py` (write_bins, read_bins; landed v5 a5b57d0e).
**The question it answers.** For a day D: what was each roster coin's price, last trade, high, low, trade count and buy and sell
dollar volume in every 3 s bin that had trades, from the raw trades, exactly as prices_rec held it.

| file | what |
|---|---|
| code/make_price_tardis_v4.py | days after 9 Mar 2026: Tardis trades (D-1, D, D+1 files, window [D, D+1)) -> PRICE, one day a process; a part only on a COMPLETE day (every roster coin CHECKED, NOT_LISTED or NOSUCH); exit 0, 3 INCOMPLETE, 4 REFUSED, 5 a PRICE part exists |
| code/make_price_tardis_v5.py | = v4 with memory lines only in day_bins_lm (N9: 20260605 stopped twice at 3.6 GiB on v4, 2,952 MB on v5, J27705); values unchanged (its test = v4's, 10 of 10); jobs/priceday_home_v2.tpl runs it |
| code/make_price_tardis_v7.py | = v5 + several tardis roots 'A:B' (each file by its exact name, the first root holding it; a name in 2 roots must be the same bytes, else the coin is REFUSED): a day split over the Expansion pull and the SEAGATE8 tardis_dl_20261020 pulls (N9, 20261004 and 1005, J28863); jobs/priceday_home_v3.tpl runs it on both roots |
| code/make_price_tardis_v8.py | = v7 + a NAMED replace: env PRICE_REPLACE="<D>=<sha16 of day D's PRICE/index.json>" (no name or another: exit 5, untouched); the new part replaces the old only when COMPLETE, through lab3.bins.write_bins (old kept as PRICE.aside_<UTC>, named in the new index); N9: BONK, OP added to 6 to 14 Oct (LAB1 16:50:46Z (c)); test v8 T14, J31640; LAB3 PASS 17:49:40Z |
| code/rosters_both/ROSTER_BOTH_<monday>.csv | 20261005 412a3f80 (82), 20261012 1fc09bbd (84), 20261019 2f647ddb (86): the week's ROSTER_RULE rows (knowledge/roster, bytes as there, 1005 has CRLF) + the YEAR52 coins it lacks (BONK, OP): the roster of PRICE from 6 Oct 2026 (LAB1 16:50:46Z ruling (c)) |
| code/make_price_v2.py | the 181 old days 10 Sep 2025 to 9 Mar 2026: PX3S2 text -> PRICE (make needs --coins or --expect; check; p3 vs prices_rec) |
| code/read_all_price_v1.py | every PRICE part of a root read back whole (frame sha16s, index dtypes) + coins listed with 0 rows |
| code/e_px2/px3s_tardis_v3.py (imports px3s_tardis_v1 for the file-name and row rules), px3s_tardis_v1.py, px3s_tardis_day_v4.py, px3s_v2.py, ROSTER_20260112.csv | the bins definition (bins_3s_v2), the Tardis row rules, the roster |
| code/expect_prices_rec_181.tsv | the coins of each of prices_rec's 181 days (the want for make_price_v2 on the old days) |
| jobs/priceday_home_v1.tpl | the runner job form for one Tardis day (sed J, D, queue) |

**Inputs.** /Volumes/Expansion/volat_archive/pulled_20260910_eramap/tardis (binance-futures/, exact file names only, never listed);
for old days ${HOME_DIR}/volat_store/prices_tardis/px3s2 and prices_rec. **Cross-home tools (read, never copied here; LAB4 item 2 09:46:58Z):** team/BED/seats/EDGE2/scripts/relief_run_v1.py b2de8b20 (EDGE2's; hands freed memory back, --lim 3.6) and team/BED/seats/TREE/scripts/meaning/guard_rss_v2.py 8b5e0ff6 (TREE's; kills at 3,900 MB); the job prints both sha16s; if either moves to a shared home, the job form follows it. **Output.** ${HOME_DIR}/volat_store/lab_days/day=D/PRICE.
**Run (a runner job, one day a job).** Copy jobs/priceday_home_v3.tpl (maker v7, both tardis roots; v2.tpl = maker v5, v1.tpl = maker v4, kept), sed J, the day and the queue (from 6 Oct 2026 also ROS = code/rosters_both/ROSTER_BOTH_<monday>.csv of the day's week; to replace a made day, maker v8 with PRICE_REPLACE); it runs the maker inside EDGE2's
relief_run_v1 (team/BED/seats/EDGE2/scripts/relief_run_v1.py, --lim 3.6) under TREE's guard_rss_v2 at 3,900 MB, MEM_MB 3300.
**Memory law.** 10 days in one process reached 4,694 MiB (J27059); one day without relief up to 3,955 MB (J27061); with relief every
day 902 to 2,538 MB (J27074 to J27343). One day a process, always.
**Tests (seconds, planted only).**
`python3 -B tests/test_make_price_tardis_v4.py code code/e_px2 team/LAB/code team/LAB3/code <scratch>` (10, T8 = bins_3s_v2 on 60 worlds)
`python3 -B tests/test_make_price_v2.py code team/LAB/code team/LAB3/code <scratch>` (10, M1 to M10)
The definitions' own tests (LAB4 item 1 09:46:58Z): `python3 -B tests/test_px3s_tardis_v3.py code/e_px2` (34df3781, 21; its known answer
tests/px3s_tardis_v2.py 24c09bd0, the frozen previous edition) and `PRICES_E_PX2=code/e_px2 PRICES_FROZEN=team/BED/scripts/cusum/frozen_c22_7e2a11d33f0ed7f4
python3 -B -m unittest -v test_px3s_v2` from tests/ (home edition of 1f89afdb: 2 path lines from env; known answer the frozen cusum reader).
T8 of the tardis v4 test proves day_bins_lm = px3s_tardis_v3.day_bins on 60 random worlds.
**Proofs.** P3 181 old days = prices_rec bit for bit (J27124, J27129 to J27134; again in lab_days J27225). Tardis days: LAB4 oracle
J27204 5/5, 10/10 mutants; TREE J20260656. All PRICE parts in lab_days read back clean (J27350).
**Last receipt.** see BASELINE.tsv. **Limits.** A Tardis day needs D+1's file (else NOT_READY, nothing written); a damaged raw row
refuses the coin (REFUSED: no part that day). The roster is ROSTER_20260112 (52 coins) for every Tardis day (EDGE1 item 2,
09:55:39Z): right for every day of the Tardis pull (to 9 Sep 2026; 52 coins to 5 Oct, kanban 6.5); from 6 Oct 2026 the roster is
ROSTER_BOTH of the day's week (the week's live 80 + BONK, OP; LAB1 16:50:46Z (c)): PRICE 1015..1018 J32062, 1006..1014 replaced by v8.
