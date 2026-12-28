# INTERFACE_HLLIQX_V1 (BUILD2, 24 Oct 2026): the functions TEST2's tests call (cards: RAWCHECK/notes/BUILD/HLLIQX, signed LAB1 + QUANT)
Code: prod_HLLIQX_v1.py (this folder). Tests: tests/test_prod_HLLIQX_v1.py (TEST2, written first). Planted inputs are plain dicts of
numpy arrays with hl_node_read's fills column names; no file is read by the kernel.

compute_day(day, fills, prev_fills, manifest, prev_manifest, coin_map) -> dict        (V1.1: STRATEGY 08:08:18Z grid, LAB1 08:06:23Z manifests)
  day             'YYYYMMDD'
  fills           D's fills: {'block_time_us' int64, 'coin' str, 'px' f8, 'sz' f8, 'side' 'A'|'B', 'tid' int64, 'liq_user' str|None,
                  'liq_method' str|None, 'is_liquidated_account' bool} (any row order; only is_liquidated_account rows are used)
  prev_fills      D-1's fills in the same form (only its last 66 s are read)
  manifest        D's reader manifest: {'hole_hours': [0..23], 'tail_complete': bool, ...}; without tail_complete: ValueError
  prev_manifest   D-1's manifest; None = D-1 not built (its fills are not read; the CARRY points are EMPTY HOLE)
  coin_map        {hl coin name: our coin name}; a coin absent from the map is NOT written (NOT_ON_HL)
  returns         {our coin: {'u_us' int64[17280], 'S01'..'S06' f8[17280] (NaN where EMPTY), 'empty_reason' {name: obj[17280]}
                  ('' | 'HOLE' | 'NO_LIQUIDATION' | 'NO_HISTORY'), 'flags' obj[17280] ('' | 'OTHER_METHOD')}}
  clock           the add-on grid u = D 00:00:00 + 5 s x k, k = 0..17279 (to 23:59:55); as_of = known_at = u; a piece with block time b
                  counts in the 5 s names at the u with u - 6 s < b <= u - 1 s, and in S05/S06 when u - 61 s < b <= u - 1 s. Day D covers
                  b in (D-1 23:59:54, D 23:59:54]. An incomplete tail empties the windows touching that day's blocks (23:59:49, 24:00).
raw_check(day, out, fills, prev_fills, manifest, prev_manifest, coin_map) -> {'ok': bool, 'lines': [...]}   the producer card's (a)-(d), before any write
write_day(day, out, root, ...) -> part sha16   through lab3.write to the candidate store (after LAB1's START PASS only)
