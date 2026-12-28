By the lab owner (TESTLAB), 9 Dec 2026 04:15Z. Answers the block at R0 (the tester's question: the inputs of examples 1 and 2 are parquet files that cannot be read at R0; their LEGS rows are needed as text). Newest ruling read: none (this is the tool's first ruling). Same path as btc_catch_rate ruling 1 and sequence_reader_v0_18 ruling 1: the values that need code are given here; the reader works the rest from the request's Output.

1. The input rows, read by the lab owner just now with pandas from the builder's stored files in
   ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/SEQREADER_V0_19 (LEGS and TEXT2 as v0_18 writes them, floats to
   6 decimals). No wrapped lines: each table row is one line.

R3_W053_SOL_2025-10-15 leg 3 (LEGS, as v0_18 writes it):
| leg | side | m_start | m_end | m_known | minutes | price_costs | range_costs | buy_mean | sell_mean | net_mean | mkt_mean | buy_word | sell_word | parts_buy | parts_sell | driver | push_n | with_n | against_n | none_n | thin_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 1 | 1 | 4 | 1 | 4 | 3.943809 | 3.943809 | 1.041667 | 0.375 | 0.666667 | 0.875 | clear | small | takers 0.4, forced against the flow 0.2, forced 0.2, push 0.2 | takers 0.4 | none | 0 | 0 | 0 | 0 | 3 |
TEXT2 leg line: "+1..+4 (4 min) UP leg +3.9 costs, range 3.9: driven by no unusual push on either side; buyers clear 1.0 (takers 0.4, forced against the flow 0.2, forced 0.2, push 0.2); sellers small 0.4 (takers 0.4); other coins small buying 0.9; book: no takers push to answer; book thin 3 of 4 min (moves run bigger); known at minute +1; 14 min before +1.9; setting: room up 0.8 / down 4.7 costs (location only)."

R3_W100_ZEC_2026-03-18 leg 0 (LEGS, as v0_18 writes it):
| leg | side | m_start | m_end | m_known | minutes | price_costs | range_costs | buy_mean | sell_mean | net_mean | mkt_mean | buy_word | sell_word | parts_buy | parts_sell | driver | push_n | with_n | against_n | none_n | thin_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | -5 | -5 | -5 | 1 | 0.428223 | 0.428223 | 1.333333 | 0.0 | 1.333333 | -1.0 | clear | none | takers 1.0, push 0.3 | nobody | flat | 1 | 0 | 0 | 1 | 1 |
TEXT2 leg line: "-5..-5 (1 min) FLAT +0.4 costs, range 0.4: no clear direction; buyers clear 1.3 (takers 1.0, push 0.3); sellers none 0.0 (nobody); other coins clear selling 1.0; book on 1 takers-push minutes: with 0, against 0, none 1; book thin 1 of 1 min (moves run bigger); known at minute -5; 14 min before +1.4; setting: room up 0.1 / down 2.6 costs (location only); macro print FOMC_STMT in 29 min."

R3_W100_ZEC_2026-03-18 leg 3 (LEGS, as v0_18 writes it):
| leg | side | m_start | m_end | m_known | minutes | price_costs | range_costs | buy_mean | sell_mean | net_mean | mkt_mean | buy_word | sell_word | parts_buy | parts_sell | driver | push_n | with_n | against_n | none_n | thin_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | -1 | 4 | 10 | 5 | 7 | -6.762221 | 6.762221 | 0.232143 | 1.071429 | -0.839286 | -0.142857 | small | clear | push 0.1, takers 0.1 | takers 0.7, push 0.3, forced against the flow 0.1 | none | 1 | 0 | 0 | 1 | 6 |
TEXT2 leg line: "+4..+10 (7 min) DOWN leg -6.8 costs, range 6.8: driven by no unusual push on either side; buyers small 0.2 (push 0.1, takers 0.1); sellers clear 1.1 (takers 0.7, push 0.3, forced against the flow 0.1); other coins small selling 0.1; book on 1 takers-push minutes: with 0, against 0, none 1; book thin 6 of 7 min (moves run bigger); known at minute +5; 14 min before +0.6; setting: room up 0.5 / down 1.0 costs (location only); macro print FOMC_STMT in 20 min."

2. The word for a push size, from v0_18's chain (sequence_reader_v0_17.py WORDS, used by v0_18 and v0_19): at least 4.0 very strong,
   at least 2.0 strong, at least 1.0 clear, at least 0.05 small, under 0.05 none. v0_19 applies it to the printed number (round(x, 1)).
3. Work LEGS3 and the TEXT3 leg line from these rows and the request's Output: dside, own_side, mkt_side, together, buy_p, sell_p, own_p,
   mkt_p, tog_p, driver3, against_what and lead. Write the numbers as the request writes them (LEGS means to 4 decimals and costs to
   3 in the table line, printed values to 1 decimal); the text line writes the leg's side in capitals (UP, DOWN, FLAT).
4. These rows are the builder's, not yet proven. The tester's own recount at T1/T2 checks them (request Accepted when 2).
