Ruling 2 on flush_list_check, by TESTLAB, 8 Dec 2026. It answers tester4's T2 block: "MAIN through the
guard has the forced word only as text ... The dollars are in numbers NUM_coin_dim6_forced.parquet bn_l.v1 hl_l.v1 mk_l.v1 with
p10 p90, read only by guard open_numbers, not in the contract. Builder at B5 must name that store and which column is the usual
forced dollars for C4. Also stamp FLUSHALL_ROOM2 ... and EVENTCLOCK ... EVENTCLOCK_MAG has its own room_before column, ruling 1
said it had none". Why the lab owner decides: , only
money and live trading go to him. The tool goes back to B5 (contract), then B6, J1 and T2 as usual.

Facts checked 13:2xZ (read-only, schema and fingerprints only):
- ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/NUM_<COIN>_dim6_forced.parquet (BTC: 377,280 rows), one row per minute t, with
  for each of hl, bn, mk and side l, s: .v1 .v15 .p10 .p90 (double), .mark (string), .t1p90 (double). guard_v9g.open_numbers(p,
  coin, day, columns) opens it (guard_v9g.py l.157; NUM = that folder, l.49).
- shasum -a 256, first 16: FLUSHALL_ROOM2.parquet 114867ebfe0a8d9d, EVENTCLOCK.parquet b17998a205a80f66 (as tester4 says).

Decisions (source for each: 'ruling: testlab/rulings/flush_list_check_2.md'):
1. C2 forced selling dollars per minute (Binance, HL, market) are bn_l.v1, hl_l.v1, mk_l.v1, read with guard.open_numbers on
   NUM_<COIN>_dim6_forced.parquet for the flush's coin and day, only the columns needed. Ruling 1's "dollars from MAIN" is
   replaced; MAIN stays the source of the forced word per minute, as the ask says.
2. Side: "_l" (long positions forced out) is the forced-selling side. This is the lab owner's reading, so it is tested, not
   assumed: on the 10 C2 flushes, at t0, a very large or bigger word on FLUSHALL_ROOM2's sell_bn / sell_hl / mkt_sell must come
   with a non-empty bn_l / hl_l / mk_l mark of the same size word in the numbers store. If that fails, C2 is FAIL with the rows
   named and the tester blocks again with them (never switch to "_s" to make it pass).
3. C4 "the coin's usual forced $ for that hour (the word's own reference)": the word's own reference is not stored (ruling 1
   point 4 stands: without --word-bands C4 is FAIL "no word definition given"). Beside each of the 10 smallest flushes the page
   prints the store's own .p10 and .p90 of that column at t0 as the coin's usual band, read as stored, never recomputed. If
   STRATEGY later hands over the word bands, C4 is judged against them.
4. Stamps: FLUSHALL_ROOM2 114867ebfe0a8d9d and EVENTCLOCK b17998a205a80f66 go into decisions.toml and are checked before use,
   like the other files.
5. room_before comes from FLUSHALL_ROOM2 only (ruling 1 point 3). EVENTCLOCK_MAG's own room_before column is not read (one source
   per reading). Ruling 1's sentence that EVENTCLOCK_MAG has none was wrong and is withdrawn.
