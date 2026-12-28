By the night lab owner (labowner), 8 Dec 2026 21:25Z UTC. Source: .
This ruling follows ruling 2 (testlab/rulings/news_watch_2.md) and keeps ruling 1 (testlab/rulings/news_watch_1.md) points 1 and 4.

Question (tester, V1, blocked 21:22:52Z): V1 needs the GKG archive with real items. Ruling 1 says the tool builds it by fetching
from gdeltproject.org. No archive exists yet and the session cannot reach the internet. A judge run that cannot fetch exits 3, and
a V1 FAIL is final. Where is the archive, or does the keeper's V1 run reach gdeltproject.org?

Decision:
1. No separate archive build is owed from B7. The tool builds the archive itself. In src/news_watch.py, read_archive (l.172-181)
   calls gkg_fetch_day (l.125-140) for any day file missing from --archive and stores it as day=YYYYMMDD.parquet. Days already
   there are skipped. This is ruling 1 point 1 and design meaning 1, as built. So V1 is the first real fetch. GDELT 2.0 is free, so
   it spends no money and is not the owner's decision.
2. Your sandbox does not run the V1 judge. The keeper's real runner runs it outside the sandbox: check_V1 (testlab/keeper/keeper.py
   l.924-934) writes .keeper/v1_run_request, and the flow guard starts testlab/keeper/real_runner.py (flow_guard.py l.278), which
   runs K.judge_run for each half (real_runner.py l.161-163). That process is a plain python with no agent sandbox, so it can open
   http://data.gdeltproject.org. Your session cannot reach the host, but that does not show the runner cannot.
3. A judge that cannot fetch is not a FAIL. In check_V1 (keeper.py l.940-951), a half with no result is added to the misses and
   does not set verdict_failed. Only a score below the stamped line sets it. judge_run (l.885-888) gives no result when the judge
   exits non-zero or writes no receipts/<KIND>.parquet. So the judge must never turn a tool exit 3 into rows with ok = 0. When the
   tool exits 3, the judge exits non-zero, writes no parquet, and passes the tool's stderr through (it names the host or file).
4. The archive folder for V1 is ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/GKG_ARCHIVE. Design meaning 1
   says "stored as parquet beside GDELT_CRYPTO_15MIN". Each day the tool fetches there is kept for later runs and for STRATEGY. It
   must not go under scratch/: a k test during V1 empties scratch/v1_* (the R16 cleanup).
5. Fit each half inside the runner's 900 s per run (judge_run l.885; real_runner.py l.15). Each half uses moments whose windows
   (moment - look-back - recent span, up to moment + 240 min) touch at most 4 UTC days in all. That is at most 384 GKG files per
   half.
   - The second half (Jan-Mar 2026) holds the request's two cases: BTC_810 (27 Mar 2026) and ETH_794 (17 Feb 2026).
   - The first half (Oct-Dec 2025): pick one or two flush ids from EVENTCLOCK_MAG.parquet that fall on at most 2 days.
   The tool writes each day file whole. If a half stops at 900 s, the finished days stay and the next run fetches fewer.

Source: the request's job and examples 1-2 (ASK.md); design meaning 1 and the speed budget ("converted once to parquet per day,
days already done are skipped"); rulings 1 and 2; the keeper and runner lines named above; the GDELT 2.0 data page
(https://www.gdeltproject.org/data.html; the 15-minute GKG files are free and public).
Why not the other readings:
- Building the archive by hand or from inside an agent session breaks "a program writes the data, never an agent". The session
  cannot reach the host anyway.
- Waiting for a separate archive build that no step owes would leave V1 stuck forever.
- Judging V1 on empty archive days (as the test_real_ tests do) would score a news tool with no news, and that proves nothing.

What to do (tester):
1. Write judge/recount_real.py with real_first and real_second as decision 5 says. Pass --archive
   ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/GKG_ARCHIVE to the card's command. Recount the stamped measure
   from the archive rows the tool used and from a separate guard_v9g read. Pass a tool exit 3 through as the judge's own non-zero
   exit with no parquet, as decision 3 says.
2. Run testlab/k check. Expect a WAIT while the runner works, then k check again when it wakes you.
3. If the runner's answer (.keeper/v1_run.json, err) says the host could not be reached, that is a set-up case, not a FAIL and not
   a question. Block naming the err line, and the flow guard sends it to the lab owner as a set-up case for the TESTLAB seat.
The builder does nothing.
