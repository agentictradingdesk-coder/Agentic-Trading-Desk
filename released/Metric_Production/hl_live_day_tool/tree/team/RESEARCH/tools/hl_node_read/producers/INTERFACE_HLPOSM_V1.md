# INTERFACE_HLPOSM_V1 (BUILD3, 24 Oct 2026): the functions TEST1's tests call (cards: RAWCHECK/notes/BUILD/HLPOSM, signed LAB1 + QUANT)
Code: prod_HLPOSM_v1.py (this folder). Tests: tests/test_prod_HLPOSM_v1.py (TEST1, written first). The family form of INTERFACE_HLPX_V1
and INTERFACE_HLLIQX_V1. Planted inputs are plain dicts of numpy arrays (or pyarrow tables) with hl_node_read's column names.

compute_day(day, positions, prev_positions, fills, prev_fills, hole_hours, prev_hole_hours, coin_map, px, liq, prev_built=True,
            carry_in=None) -> dict
  day             'YYYYMMDD'
  positions       D's positions table: {'funding_time_us' int64, 'block_number' int64, 'account' str, 'coin' str, 'szi' f8, optional
                  'coin_kind' str}; one snapshot k = the rows of one (funding_time_us, block_number); t_k = funding_time_us, b_k = block_number
  prev_positions  D-1's positions (its snapshots govern D's first minutes); None or prev_built=False = D-1 not built
  fills, prev_fills  D's and D-1's fills: {'block_time_us', 'block_number', 'account', 'coin', 'sz', 'side' 'A'|'B', optional
                  'coin_kind'} in the reader's order; only PERP rows (spot, HIP-3 never)
  hole_hours, prev_hole_hours  the FILLS stream's HOLE hours of D and D-1 (0..23)
  coin_map        {hl coin: our coin}; absent or None = not written
  px              {our coin: {'u_us' int64[], 'S01' f8[], 'reason' obj[]}}: HLPX's 5 s points of D, and D-1's last minute (for u = 00:00's
                  u - 60 s), as HLPX wrote them ('' = valued)
  liq             {our coin: {'u_us' int64[], 'S01' f8[], 'S02' f8[], 'reason' obj[]}}: HLLIQX's 5 s points of D and D-1's last minute
  carry_in        D-1's carry_out: {our coin: {'S01', 'S02', 'reason_S01', 'reason_S02'}} at D-1 23:59 (HM2's u - 60 s at u = 00:00);
                  None = HM2 at 00:00 is EMPTY HOLE
  returns         {our coin: {'u_us' int64[1440], 'S01'..'S06' f8[1440] (NaN where EMPTY), 'empty_reason' {name: obj[1440]},
                  'stale' int8[1440] (1 when the snapshot in force is older than 3,600 s), 'snapshot_age_s' f8[1440], 'flags' obj[1440]
                  ('SNAPSHOT_AGE' wherever a snapshot is in force), 'accounts' int64[1440] (non-zero positions at u)}}
  clock           u = D 00:00 + 60 s x m, m = 0..1439 (addon_contract_v1 minute grid, LAB1 08:11:11Z); as_of = known_at = u.
                  The snapshot in force: the last k with t_k + 1 s <= u (D-1's included); pos_a(u) = szi_a(k) + the account's PERP
                  fills of the coin with block_number >= b_k and block time <= u - 1 s (+sz for B, -sz for A); pos 0 dropped.
  HM1             S01 = sum(pos > 0); S02 = -sum(pos < 0); S03 = sum(pos > 0) / sum(|pos|) over the 100 largest |pos| (ties: account
                  address ascending; fewer than 100: all); S04 = sum(pos) over |pos| x HLPX S01(u) >= 1,000,000.
  HM2             S05 = L / (HM1 S01(u - 60 s) x HLPX S01(u - 60 s)), L = sum of HLLIQX S01 over its 5 s points in (u - 60 s, u];
                  S06 = the same with HLLIQX S02 and HM1 S02.
  EMPTY           HM1: NO_HISTORY (no snapshot ever known); STALE_SNAPSHOT (the snapshot in force older than 3,900 s); HOLE (a fills
                  HOLE hour meets (t_k, u - 1 s]: until the next snapshot); NO_POSITIONS (no account holds the coin); S04 NO_PRICE
                  (HLPX S01 EMPTY at u). HM2: HOLE (an HLLIQX point of the window, or HM1 at u - 60 s, is HOLE); STALE_SNAPSHOT (HM1 at
                  u - 60 s STALE_SNAPSHOT or NO_HISTORY); NO_PRICE (HLPX S01 EMPTY at u - 60 s); NO_POSITIONS (the denominator 0 or HM1
                  NO_POSITIONS).

carry_out(out) -> {our coin: HM1 S01, S02 and their reasons at 23:59}
raw_check(day, out, positions, prev_positions, fills, prev_fills, coin_map, prev_built=True, rel=1e-9, max_share=0.001, hole_hours=(),
          prev_hole_hours=())
  -> {'ok', 'lines', 'named', 'tie': [rows]}: (a) the snapshot tie per coin and pair (k, k+1) of D (rows: coin, t_k, t_k1, accounts,
  differ, share); a pair above max_share refuses the day; (b) S01 = S02 within 1e-9 relative (plus 1e-6 coins) at every valued minute;
  (c) HOLE until the next snapshot (never a partial rebuild)
write_day(day, out, root, coins, sources, prev_out=None) -> the part index (lab3.write.write_part, part 'X1.HLPOSM', codes
  X1.HLPOSM.S01..S06, step 60; cell m = point m)

Defaults named (STRATEGY to confirm): t_k = the Funding event's own time (funding_time_us), not the hour; b_k's own fills included (E5);
(b)'s tolerance 1e-9 relative plus 1e-6 coins (the card says 'within the size step', which the reader does not carry).
