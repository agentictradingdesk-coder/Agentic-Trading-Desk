# INTERFACE_HLFLOWX_V1 (BUILD4, 24 Oct 2026; for TEST1's tests-first; the same family form as INTERFACE_HLPX_V1 rev 2)
# The functions TEST1's tests call (cards: RAWCHECK/notes/BUILD/HLFLOWX, signed LAB1 07:33:14Z + QUANT 07:35:04Z)
Code: prod_HLFLOWX_v1.py (this folder, not written until TEST1 agrees this page). Tests: tests/test_prod_HLFLOWX_v1.py (TEST1, written first).
Rulings applied as for HLPX (they go into the cards' edition 2 at landing): the add-on contract grid (STRATEGY 08:08:18Z, ANSWER
BUILD3-080749: the same grid for HLFLOWX), D-1 not built = HOLE, D-1's tail not complete = HOLE (LAB1 08:06:23Z), the window rule for HOLE
points (TEST1 08:30:22Z). Planted inputs are plain dicts of numpy arrays (or pyarrow tables) with hl_node_read's fills column names; no
file is read by the kernel.

compute_day(day, fills, prev_fills, hole_hours, prev_hole_hours, coin_map, prev_built=True, prev_tail_complete=True) -> dict
  day             'YYYYMMDD'
  fills           D's fills: {'block_time_us' int64, 'block_number' int64, 'coin' str, 'px' f8, 'sz' f8, 'side' 'A'|'B', 'taker' bool,
                  'start_position' f8 (signed coins before the fill), 'dir' str, 'tid' int64, 'account' str, optional 'coin_kind' str
                  (absent = PERP)}; only coin_kind PERP rows are used anywhere (SPOT and HIP3 never)
  prev_fills      D-1's fills, same form: its last 61 s (D0 - 61 s, D0 - 1 s] feed D's first points; None or prev_built=False = D-1 not built
  hole_hours      D's HOLE hours (0..23); prev_hole_hours the same for D-1
  prev_tail_complete  False when D-1's manifest says its tail is not complete (HOLE on every point whose window reaches D-1's last second)
  coin_map        {hl coin: our coin}; absent or None = NOT written
  returns         {our coin: {'u_us' int64[17280], 'S01'..'S13' f8[17280] (NaN where EMPTY), 'empty_reason' {name: obj[17280]}
                  ('' | 'HOLE' | 'NO_TRADE' | 'NO_HISTORY'), 'flags' obj[17280] ('' | 'UNMAPPED_DIR'), 'unmapped' int64[17280] (the count
                  of UNMAPPED dir rows in the 60 s window), 'stale' int8[17280] (always 0: no carry)}}
  clock           u_k = D 00:00:00 + 5 s x k, k = 0..17279; as_of = known_at = u. A row with block time b falls in bin
                  k = ceil((b - D0 + 1 s) / 5 s), i.e. u_k - 6 s < b <= u_k - 1 s. S01, S02 = bin k alone; S03-S13 = bins k-11..k
                  (block time in (u_k - 61 s, u_k - 1 s]). D-1's last 61 s fill bins -11..0.
  names           S01 taker buy USD (taker rows side B, sum px x sz); S02 taker sell USD (side A).
                  S03-S06 net taker USD (+px x sz for B, -px x sz for A) grouped by |start_position| x px in [0,1e4), [1e4,1e5),
                  [1e5,1e6), [1e6,inf) (left closed).
                  S07-S10 opened long, opened short, closed long, closed short USD from every PERP row (both sides) by dir:
                  Open Long/Short, Close Long/Short as named; 'Long > Short' = close_long |start_position| + open_short (sz - |start_position|);
                  'Short > Long' = close_short |start_position| + open_long (sz - |start_position|); Liquidated Cross/Isolated Long = close_long;
                  ... Short = close_short; Auto-Deleveraging = close by the sign of start_position (> 0 close_long, < 0 close_short, 0 UNMAPPED);
                  any other word UNMAPPED (counted in 'unmapped', flag UNMAPPED_DIR, never in S07-S10); dollars = coins x px.
                  S11 = (S07 + S08) / (S07 + S08 + S09 + S10), EMPTY NO_TRADE when the denominator is 0.
                  S12 = the number of tids whose taker row has px x sz >= 1,000,000; S13 = distinct accounts over all PERP rows of the
                  window (the window's row set, not a sum of bin counts).
  EMPTY           HOLE (every name): the point's window touches a HOLE hour of D or of D-1, D-1's last second when its tail is not
                  complete, or any D-1 time when D-1 is not built. An inner HOLE hour H empties u in [H:00:05, H+1:00:05] for S01-S02
                  (721 points) and u in [H:00:05, H+1:01:00] for S03-S13 (732 points).
                  NO_HISTORY: on 20250901 only, points whose window starts before D0 (S01-S02: u = 00:00:00, 00:00:05;
                  S03-S13: u <= 00:01:00), instead of HOLE.
                  A complete window with no rows is a real 0 (S11 EMPTY NO_TRADE).
  anomalies       a flip row with sz < |start_position| books open = 0 and is named in raw_check (never a negative open).

raw_check(day, out, fills, prev_fills, hole_hours, coin_map, positions=None, prev_built=True, rel=1e-6) -> {'ok', 'lines', 'named'}
  the producer card's (a)-(d) before any write, by an independent path: (a) per coin, the day's S01 + S02 = sum px x sz of the taker rows
  of (D0 - 6 s, D0 + 24 h - 6 s] within rel; (b) taker rows per tid = 1, the tids with 0 or 2 named; (c) when positions (hl_node_read
  positions table: funding_hour_us, block_number, account, coin, szi) is given, per coin and snapshot interval [b_k, b_k+1) and per side:
  long opened - long closed (coins) = change of long OI, the same for short, within 1e-9 relative plus one size step; UNMAPPED words
  named with counts; (d) HOLE points counted per HOLE hour (721 / 732).

write_day(day, out, root, coins, sources) -> the part index (lab3.write.write_part, part 'X1.HLFLOWX', codes X1.HLFLOWX.S01..S13, step 5;
  lab3 cell k = point k); candidate store only after the release and LAB1's START PASS; tests write to a temp root.

Speed bar (PRODUCER card): compute 30 s, 2.5 GB on a crash day (20251010) after the reader; vectorised, the only Python loop over coins.
