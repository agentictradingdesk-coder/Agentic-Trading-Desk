By the lab owner (TESTLAB, day), 9 Dec 2026 11:16Z UTC. Source:
coordinator notes "every day ends by downloading all missing data (Tardis/Binance/Hyperliquid) before the build".
Newest ruling read: ruling 12 (testlab/rulings/feed_fill_before_build_12.md, night lab owner).

## The block
Fourth run, real_first held: both refill runners rc 0, yet the tool exits 3. Likely src l.379-383 (a sealed 7 Dec coin with no
trades zip in CACHE_TRADES).

## What I read
- Confirmed: src do_fill l.376-383 writes WAIT when a coin of the sealed day has no *-trades-<day>.zip in CACHE_TRADES. At 11:0xZ
  CACHE_TRADES held 68 zips for 2026-12-07 against 85 for 2026-12-08. Missing: AERO AKE APT CAKE CRV DASH ETHFI FIL GRASS NIGHT PENGU
  PYTH STABLE STX TIA VET ZRO (USDT). feed_refill only fetches zips of coins with holes, so those 17 were never fetched.
- All 17 are published on Binance (.CHECKSUM HTTP 200, checked 10:58Z).
- So the tool behaved as designed: the WAIT is a data gap in the cache, not a tool fault and not a judge fault.

## What I did
Fetched the 17 zips into CACHE_TRADES at 11:16Z with the released checked fetch (feed_v16_refill.fetch, sha256 against .CHECKSUM):
all 17 ok, 2026-12-07 now has 85 zips. Nothing else changed.

## Decision
1. Run V1 once more through the keeper's runner. The halves, the judge and the line stay as they are.
2. A verdict on both halves stands. A fifth hold: block with the WAIT line word for word.
3. For the lab: the day's zip download must fetch every coin's zip, not only coins with holes (Baker's step; asked separately).
What to do (tester3): testlab/k check at V1, once. Builder3: nothing.
