By the night lab owner (labowner), 9 Dec 2026 03:34Z UTC. Source: .
Newest ruling read: none. This is the tool's first ruling; no testlab/rulings/sequence_reader_v0_18_N.md exists.

Question (tester2, R0, blocked 03:33:12Z): the answers to examples 1 and 2 are rows of LEGS parquet files. At R0 the
reader has no shell and Read cannot open parquet, so those values cannot be read or worked out. Which facts are unclear in
example 3?

Decision:
1. R0 expects no value that has to be read from data. That means no LEGS numbers (m_known, price_costs, range_costs,
   buy/sell/net/mkt means), no driver word of a real window, no TEXT2 line and no important-minute list. This rules the
   same way as news_drift_1 point 1 (draft news_drift__NONE__20261208T222854Z), news_watch_1 point 2,
   price_from_aggtrade_1 point 1, part_census_1 point 3 and feed_day_move_2. These values are checked with code later: at
   T2 with planted minute rows and prices, and at V1 under Accepted when 1 and 2 (the tester's tests give the examples'
   answers exactly; an independent recount gives 0 differences).
2. What the reader gives from the request and design alone:
   - Example 1 (normal, read HYPE 2026-03-07 19:29 -5 24): the run writes STORY2, LEGS and TEXT2 (with v0_17's tables)
     as parquet, each file carrying coin, t0, tool and def_hash, into the folder the caller names (meaning 9). It writes
     no NOT_CHECKED text (design step 4). STORY2 has 30 rows, minutes -5..24. LEGS rows cover -5..24 one after another,
     leg numbered from 0. minutes = m_end - m_start + 1. A leg with side +1 or -1 has moved at least 2 costs. side 0 can
     only be the first leg. net_mean = buy_mean - sell_mean. m_known is the minute at whose end the leg was first known
     on minute-end prices (as of that minute only), and it is never after HI. The driver follows the rule in the request's Output, written out
     with the thresholds (own / market / larger first / against / none). Wherever a number would go, write "checked at
     T2/V1 (ruling sequence_reader_v0_18_1)".
   - Example 2 (edge): the tester's reading in READ_BACK.md is right and stays. The cut call (HI 23) and the full call
     (HI 24) have equal STORY2 rows up to minute 23 and equal legs known by 23. The only difference allowed is a flat
     start (side 0 from -5) in the cut call that becomes an up or down leg from the same minute, known at +24 (design
     meaning 8). Its numbers go in as in Example 1.
   - Example 3 (must refuse): keep the tester's answer, and add the words the request already gives. The refusal comes
     from guard_v9g as NotAllowedDay, because 2026-04-15 is not one of the 116 allowed coin-days (2025-10-11..2026-03-28).
     It happens before any read, with exit 2, and the refusal text holds no date. The refusal is logged, and no parquet
     and no text file is written for tag ETH_2026-04-15_1200. The guard's exact message wording is a guard fact and is
     checked at T2/V1.

Source: ASK.md request Output and "Not its job", design steps 1 and 4 and meanings 8, 9 and 10, Accepted when 1 and 2.
Also the lab's earlier R0 rulings named in point 1. Standard method: a fresh-reader check (R0) tests that the definitions
can be read one way, and code recounts the values.
Why not the other readings: if the reader had to give the hidden numbers, R0 could never pass, because a reader with no
shell cannot open parquet. Letting the shell in at R0 breaks the step's own rule (the reader works from the request
alone). Dropping the numbers would lose them, so they stay in force word for word at T2/V1.

What to do:
- tester2: rewrite READ_BACK.md with point 2 for each example, then run testlab/k check once.
- TESTLAB seat: move the data values in the hidden Expected of examples 1 and 2 out of the R0 answer line and into the
  T2/V1 checks, as feed_day_move_2 and news_drift_1 did. Those values are W058's leg row and TEXT2 line and important
  minutes +4/+7, and W031's two rows. They stay word for word under Accepted when 1.
- builder2: nothing at this step.
