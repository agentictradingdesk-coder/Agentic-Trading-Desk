# INTERFACE_HLPX_V1 (BUILD3, 24 Oct 2026; rev 2 08:2xZ: the contract grid, STRATEGY 08:08:18Z + LAB1 08:11:11Z; carry chain; tail rule LAB1 08:06:23Z)
# The functions TEST1's tests call (cards: RAWCHECK/notes/BUILD/HLPX, signed LAB1 + QUANT)
Code: prod_HLPX_v1.py (this folder). Tests: tests/test_prod_HLPX_v1.py (TEST1, written first). The same family form as
INTERFACE_HLLIQX_V1 (BUILD2). Planted inputs are plain dicts of numpy arrays (or pyarrow tables) with hl_node_read's fills column names;
no file is read by the kernel.

compute_day(day, fills, prev_fills, hole_hours, prev_hole_hours, coin_map, prev_built=True, carry_in=None, prev_tail_complete=True,
            carry_chained=None) -> dict
  day             'YYYYMMDD'
  fills           D's fills: {'block_time_us' int64, 'block_number' int64, 'coin' str, 'px' f8, 'sz' f8, 'side' 'A'|'B', 'tid' int64,
                  optional 'coin_kind' str} in the reader's order (block order, then row order inside a block: the order is the
                  tie-break of "last trade"); only side B rows are used (one row per trade); a coin_kind other than PERP is never used
  prev_fills      D-1's fills in the same form: its last 6 s (D0 - 6 s, D0) feed D's points 00:00:00 and 00:00:05, and its last buyer
                  row per coin at or before D0 - 6 s joins the CARRY of S01; None or prev_built=False = D-1 not built
  carry_in        D-1's carry_out {hl coin: (px, block_time_us)}: the last buyer row per coin ever seen (the chained CARRY); None = no chain
  carry_chained   whether carry_in is unbroken from 1 Sep 2025 (None = carry_in is not None); only then is a coin absent from it NO_HISTORY
  prev_tail_complete  False when D-1's manifest says its tail (its last blocks, from D/0.lz4's head) is not complete
  hole_hours      D's HOLE hours from the reader's manifest (0..23); prev_hole_hours the same for D-1
  coin_map        {hl coin name: our coin name}; a coin absent from the map, or mapped to None, is NOT written (NOT_ON_HL)
  returns         {our coin: {'u_us' int64[17280], 'S01'..'S04' f8[17280] (NaN where EMPTY), 'empty_reason' {name: obj[17280]}
                  ('' | 'HOLE' | 'NO_TRADE' | 'STALE_PRICE' | 'NO_HISTORY'), 'flags' obj[17280] ('' | 'CARRIED'),
                  'stale' int8[17280] (S01: 1 when the carried trade is older than 5 s), 'age_s' f8[17280] (S01's age, NaN when empty)}}
  clock           u = D 00:00:00 + 5 s x k, k = 0..17279 (addon_contract_v1.grid, 00:00:00 .. 23:59:55); as_of = known_at = u; a trade
                  with block time b counts at the one u with u - 6 s < b <= u - 1 s (k = ceil((b - D0 + 1 s) / 5 s)); day D covers
                  b in (D0 - 6 s, D0 + 24 h - 6 s]; S01 at u = the last buyer row with b <= u - 1 s if u - b <= 60 s
  EMPTY           HOLE: the point's window (u - 6 s, u - 1 s] touches a HOLE hour of D or of D-1, D-1's last second when its tail is not
                  complete, or D-1 time when D-1 is not built (all four names; an inner hour = 721 points, D's hour 23 = 719 on D).
                  S02 NO_TRADE when S03 = 0. S01: STALE_PRICE past 60 s; D-1 not built: HOLE until D's first trade of the coin;
                  NO_HISTORY when no trade is known and the carry is chained (or day <= 20250901); with no chain, STALE_PRICE.
                  S03 and S04 of a complete bin with no trade are a real 0.
carry_out(day, fills, carry_in, coin_map) -> {hl coin: (px, b)}   carry_in updated by D's buyer rows with b <= D0 + 24 h - 6 s

raw_check(day, out, fills, prev_fills, hole_hours, coin_map, prev_built=True, rel=1e-6) -> {'ok': bool, 'lines': [...], 'named': [...]}
  the producer card's (a)-(c) before any write, by an independent path (each buyer row placed by scanning the window rule)

write_day(day, out, root, coins, sources, prev_out=None) -> the part index (lab3.write.write_part, part 'X1.HLPX', codes X1.HLPX.S01..S04,
  step 5; lab3 cell k = point k; prev_out = D-1's output for C1's first hour, None = no_prev)
  candidate store only, after the release and LAB1's START PASS; tests write to a temp root
