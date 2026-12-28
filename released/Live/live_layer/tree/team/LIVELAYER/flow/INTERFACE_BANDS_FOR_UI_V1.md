# Live bands for the UI heat bars (BUILD1, 23 Oct 2026; for UI, owner LIVE4; LAB1 09:14:44Z: the UI draws the engine's band, never computes one)

Engine v16 (live since the owner's 15:36Z install, shadow v18). The bands live in the ENGINE STATE of the live checkpoint, the same pickle the
UI snapshot already reads for the indicators: `state/shadow_ckpt_{A,B}.pkl` -> `pickle.loads(ckpt['engine'])` (the newer of the two).
Nothing new is written for the UI; only the engine's state is read.

## Which metrics have a band
- A1.S01 and A1.S02 (every A1 step), and every flow code B1.Sxx, B2.Sxx, B3.Sxx (every row). These are the codes of the newest built PCT24
  table (lab_days), cut by the build's own band maker.
- NOT the price averages (NAUTILUS.S01 SMA, S02 EMA, S09 VWAP): . The coverage rows (codes ending '.coverage') carry no band either.

## Where each band sits
- A1: `engine['a1_band'][day_start_us][coin]` = dict of typed arrays, one entry per A1 step of that coin:
  `k` (the A1 step index, the same k as the A1 rows), `p1` (band of S01), `p2` (band of S02), `bd` (the PCT table day used, YYYYMMDD).
- Flow: `engine['flow_store'][day_start_us]['<group>.<code>'][coin]` (e.g. 'B1.S04', coin 'BTC') = dict of typed arrays, one entry per row:
  `t` (the row's minute or step end, us), `v` (value, NaN = empty), `why` (index into `engine['flow_names']`: the reason word, '' = a value),
  `st` (1 = stale), `kn` (known at, us), `p` (its band), `bd` (the PCT table day used), plus `pk`, `fl`.
- Join a band to its value by the same index of the same arrays (A1: by `k`; flow: by position = by `t`).

## What a band value means (lab3 bands, the Day tab's own scale)
- `-128` = NO_BAND (no table row for that code and coin, or no table yet, or a code without a none-value row): draw nothing.
- `0` = the code's 'none' value (e.g. no event); positive = the plus side, negative = the minus side; the size is the band step of the
  table's cuts, the same integers the Day tab's BAND parts hold, so `u2_lab3day.band_of` / dayone.js draw them unchanged.
- `bd` = the table day: normally yesterday (D-1); show it beside the bar. `bd` 0 = no
  table at all (NO_BAND everywhere). A newer table is taken once a day by the engine (after the build of D-1 lands); every band carries
  the day it came from, so a bar never mixes two tables silently.

## Checked on the live process (15:5xZ)
19,854 flow rows and 5,550 A1 band rows, every one on table day 20261022.
