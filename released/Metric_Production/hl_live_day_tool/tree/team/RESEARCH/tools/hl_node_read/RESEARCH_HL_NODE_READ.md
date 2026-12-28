# RESEARCH_HL_NODE_READ (research-tool-design V4.6 step 1; a reader, so short; STRATEGY/LEAD drafts, 24 Oct 2026)

## How professionals read exchange node data
They decode the raw export once into a columnar store (Parquet or Arrow) partitioned by day and stream. Every later job reads columns,
not JSON. They keep the exchange's own event time and ids (block number, trade id) on every row, so any aggregate can be traced back
to the raw rows. Hyperliquid's node writes hourly lz4 files of JSON lines, one line per block, as `<stream>/hourly/<YYYYMMDD>/<H>.lz4`
(the public `hl-mainnet-node-data` bucket we copied).

## What the lab already has (where_v2, 24 Oct 07:08Z)
- SCOUT's `hl_prices_v1`: Hyperliquid prints for 12 Sep-26 Oct 2025 only, a different earlier source.
- `hl_mark_2025`, `hl_funding_2025`, `hl_oi_2025` npz stores (Tardis derivative_ticker, to Dec 2025).
- Nothing reads `/Volumes/SEAGATE8/volat_archive/hl_node_data`. This is a NEW SOURCE, so by 0c(c) it gets its own registered reader
  and writer before any producer uses it.

## Facts checked on the real files today (no outcome read)
| fact | evidence |
|---|---|
| fills: one JSON line per block: local_time, block_time, block_number, events = [[account, fill], ...] | 20250901/10.lz4: 45,008 blocks, 265,116 fills |
| fill keys: coin, px, sz, side (B/A), time (ms), startPosition, dir, closedPnl, hash, oid, crossed (taker), fee, feeToken, tid, twapId; sometimes cloid, builder, builderFee; on liquidation trades a `liquidation` object {liquidatedUser, markPx, method} | same file, key census |
| every trade appears twice (buyer and seller rows, same tid); the `liquidation` object is on both rows and names the liquidated account | same file: a maker 'Open Long' row carries liquidation with another account as liquidatedUser |
| dir values: Open Long, Close Long, Open Short, Close Short, Long > Short, Short > Long (perps); Buy, Sell (spot '@<n>' coins) | same file census |
| coins: 213 in one hour, 38 of them spot '@<n>'; our roster has 60 of 84 coins on HL in that hour; names differ for some (kPEPE ...) | same file + ROSTER_20261019.csv |
| positions: one JSON line per block; events {time, hash, inner: {...}}; once an hour inner.Funding.deltas = [{user, coin, funding_amount, szi, funding_rate}] = every open position; also LedgerUpdate, CDeposit, CWithdrawal, Delegation, ValidatorRewards | misc 20251015/10.lz4: 45,144 blocks |
| coverage: fills 1 Sep 2025 to today, positions 27 Sep 2025 (from 09:00) to today, 24 hour files a day except the first positions day and today | DOWNLOAD_LOG.txt + per-day file count 24 Oct 06:20Z |
| speed: one fills hour (24 MB lz4, 111 MB JSON): lz4 decode 0.16 s, json parse + walk 0.35 s (stdlib json, one core) | measured 24 Oct 07:20Z |

## Finding -> design choice
| finding | design choice |
|---|---|
| JSON parse is the cost; 10,000+ hour files | convert ONCE to columnar files (3b INPUT-SHAPED), producers read columns only |
| trades appear twice | keep both rows (each is one account's fill); producers that count trades dedupe by tid, stated on their cards |
| the liquidation object sits on both rows | the reader writes a column `is_liquidated_account` = (account == liquidatedUser) so no producer re-derives it |
| spot and non-roster coins | kept in the converted files (raw record), with a `coin_kind` column (perp/spot); the roster map is a separate table |
| exact ids exist (block_number, tid, hash) | carried on every row: the trace-to-source key |
| hourly funding snapshot = every position | positions stream converted to one row per (funding time, account, coin) |
