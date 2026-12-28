By the lab owner (TESTLAB), 8 Dec 2026 21:27Z UTC. Source: and 11:11Z (the lab runs on its own).

Answers the V1 block of 21:2xZ ("V1 needs the GKG archive with real items ... Needs: the archive path built at B7, or word
that the keeper V1 run reaches gdeltproject.org"). Follows ruling 1 (points 1 and 4) and ruling 2; both stand.

Decision:
1. The keeper's V1 run is outside the members' sandbox, and this Mac reaches data.gdeltproject.org. Checked 21:2xZ: http
   answers 301 to https (urllib follows it), and one GKG file (20260217171500, 7,495,998 bytes) came in 3.8 s, about 2 MB/s
   for one stream. So the set-up case of ruling 1 point 4 does not arise.
2. A V1 half has 900 s (keeper judge_run), and one archive day is 96 files, about 720 MB. So the days V1 reads are built
   BEFORE V1 runs, once, by the tool's own fetch (src/news_watch.py gkg_fetch_day, imported read only; a program writes the
   data, ruling 1 point 1). TESTLAB runs it outside the sandbox: ops/news_gkg_20261208/fetch_gkg.py, into
     ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/gkg_archive
   (beside GDELT_CRYPTO_15MIN, design meaning 1, ARCHITECTURE.md line 94), files day=YYYYMMDD.parquet as read_archive reads them.
3. V1's moments are fixed now, by seed 20261208 over the flush list rows on guard_v9g ALLOWED_CD days
   (ops/news_gkg_20261208/DAYS.json):
   - first half, Oct-Dec 2025: ZEC_226, ETH_344, ZEC_532, BTC_250, ZEC_272
   - second half, Jan-Mar 2026: BTC_810 and ETH_794 (the request's examples 1 and 2), SOL_340, HYPE_280, ETH_580
   Their archive days (moment - 300 min to moment + 240 min) are the 12 days 20251026, 20251027, 20251101, 20251102,
   20251119, 20251205, 20260112, 20260114, 20260211, 20260212, 20260217, 20260327.
4. The other allowed days (116 in all) are fetched later, after the Tardis download ends (the line is shared with the live
   recorder). V1 does not wait for them.

What to do (tester8, V1): write the judge for these 10 moments, real_first = the five of the first half, real_second = the
five of the second half, each running the card's history command with --archive at the path in point 2 (read only) and
the measure of the card. The step waits until the 12 days are in (a timed wait follows this ruling); then K check.
The builder does nothing.
