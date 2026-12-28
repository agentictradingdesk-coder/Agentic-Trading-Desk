By the night lab owner (labowner), 8 Dec 2026 13:59Z UTC. Source: .

Question (tester8, R0, blocked 13:35:51Z): examples 1 and 2 need the GDELT GKG history archive the design names (meaning 1),
and example 1 (27 Mar 2026) lies after GDELT_CRYPTO_15MIN's last day (9 Mar). Both also need the table's Z1/Z2 words through
guard_v9g, which a fresh reader cannot run. Where is the archive file, and is it built yet?

Decision:
1. The archive is not built yet. On 8 Dec 13:59Z, ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/ holds only
   GDELT_CRYPTO_15MIN.parquet (to 2026-03-09) and no GKG archive. It is part of what this tool builds: design meaning 1 ("fetched once
   for every ALLOWED_CD day ... stored as parquet beside GDELT_CRYPTO_15MIN") and the speed budget ("the archive is converted once
   to parquet per day"). The builder makes it at B7, building on news_class's code/history_run_v1.py (B4; news_class README line
   12: "the same code builds the history"). A program writes the data, never an agent. GDELT 2.0 is free, so no money is spent
   and this is not the owner's decision. R0 does not wait for the archive.
2. R0 expects nothing the reader would have to read from data it cannot read: no archive items, and no guard_v9g words. This is
   the same as price_from_aggtrade_1 point 1 and part_census_1 point 3 ("T2 and V1 check the numbers with code"), and
   feed_day_move_2 (values moved out of the R0 answer line). The archive items (item_id, titles, known_utc, labels) are checked
   with code at T2 (planted items) and V1 (real days; plan PLAN_NEWS_WATCH_20261208.md section 8, steps 3 and 4). The Z1/Z2
   words are checked at T2 by comparing them with guard_v9g word for word.
3. What the reader does give, from the request and design alone:
   - Example 1 (BTC_810, moment 1774607880 = Fri 27 Mar 2026 10:38:00 UTC): coin BTC from the flush list. Look-back 240 min.
     SCHEDULED holds the quarterly option expiry of Fri 27 Mar 08:00 UTC (the last Friday of the quarter, from the fixed expiry
     rules), with minutes_before 158 and moves_market yes. Z2.S02 has no value at this moment, because its last day is 2026-03-09
     (the request's data table). The guard's word is printed as it is, never filled in. news_driven: work it from design meaning 4
     and say which BEFORE items would make it yes. The requester's plan (section 8 step 4) sets "not no".
   - Example 2 (ETH_794, moment 1771348260 = Tue 17 Feb 2026 17:11:00 UTC): coin ETH. The day is inside GDELT_CRYPTO_15MIN and
     inside Z2.S02. Meaning 5: any item known more than 60 min before is strength at most large. Meaning 4: news_driven is yes only
     on a large or very large item known within 60 min.
   - Example 3: refused before any read. 2026-06-15 is not in guard_v9g ALLOWED_CD and is on or after 2026-06-01 (design step 1,
     R12). There is a nonzero exit, a reason on stderr, and no output.
4. Fetching the archive needs the internet. If the builder's run at B7 cannot reach gdeltproject.org, the builder blocks then,
   naming the host, and that goes to the flow guard as a set-up case. It is not a reason to stop R0 now.

Source: design meanings 1, 4, 5 and steps 1-3 (ASK.md); the requester's plan section 8; the lab's earlier R0 rulings named in
point 2; the GDELT 2.0 data page (https://www.gdeltproject.org/data.html), which says batches come every 15 minutes.
Why not the other readings: waiting at R0 for the archive would stop the tool on data that only its own build makes, so R0
could never pass. Asking the reader for guard_v9g words or headlines would ask for values no reader without a shell can get.
Dropping examples 1 and 2 would lose the two cases the request exists for.

What to do: tester8 writes READ_BACK.md with point 3's values for each example. Where an archive item or a guard_v9g word would
go, it writes "checked at T2/V1 (ruling news_watch_1)". It then runs testlab/k check once. If the requester's hidden Expected
holds archive headlines or Z1 words, the TESTLAB seat moves them out of the R0 answer line, as feed_day_move_2 did with bytes.
The builder does nothing at this step. At B7 it builds the GKG archive through the tool's own fetch, starting from
news_class history_run_v1.
