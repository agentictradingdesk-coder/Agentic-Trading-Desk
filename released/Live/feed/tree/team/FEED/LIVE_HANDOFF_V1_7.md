# LIVE HANDOFF: FEED V1_7 on this Mac, for the build thread (26 Oct 2026, 15:3xZ)

The V1_7 recorder twin has been the live Binance recorder since 14:05:57Z. Everything below was read from the running system
(nothing changed while writing it).

## What runs
| job | label | pid | user / nice | program |
|---|---|---|---|---|
| Binance recorder (FEED-A) | system daemon com.volat.feed_v2_v17d (/Library/LaunchDaemons) | 32292 | user / -10 | release_v17_1/feed_v17_main.py record --settings team/FEED/launchd/settings_prod.json |
| health monitor | agent com.volat.feed_health_v17_1 | 30092 | user / 5 | release_v17_1_1/feed_v17_1_health_main.py |
| Hyperliquid recorder (FEED-HL) | agent com.volat.feed_hl (unchanged, signed) | 17164 | user / 0 | code/feed_hl_v1.py |
Disabled (never start at login): com.volat.feed_v2 (the old signed recorder), com.volat.feed_v2_v17, com.volat.feed_health_v17.
The hourly sealer is still the signed code/feed_v2_main.py seal, started by the recorder (under the daemon it runs at nice 0).

## Code paths and fingerprints (sha16 = first 16 hex of sha256)
- Installed code: ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/FEED/release_v17_1/ (index RELEASE_V1_7_1.tsv **e45d46d87df722eb**, 24 files, every line re-hashes equal)
  - feed_v17_main.py **44d945afaf7e1ef2** (the recorder entry) · feed_v16_recvhook.py 3445c7736072bbb1 · feed_v16_pulse.py 073c6bd8a2804ff3 · feed_v16_recvp99.py a668ec7e79848c4c
- Health code: team/FEED/release_v17_1_1/ (index RELEASE_V1_7_1_1.tsv **38d230ef218c8839**; the 24 release_v17_1 files byte-identical, plus 2 new)
  - feed_v17_1_health_main.py **8657728b5d07f422** · feed_v17_1_health.py 89eb269ee9a78432 (kline1m judged on frames) · feed_v16_health_proc.py 714edaf0c90721f7
- Daemon plist /Library/LaunchDaemons/com.volat.feed_v2_v17d.plist **c44b90f5a58ecd12** (= release_v17_1/plists copy); health plist b0a6d1d3c8e1de42
- Signed code it runs underneath (unchanged): code/feed_v2_main.py 5c381fa58ec0fd90 · feed_v2_recv.py 0379db4c5744fe64 · feed_v2_seal.py 86a11bc5d42e1a0d · feed_v2_read.py 35c444dbfb77cb3e · feed_v2_rest.py c33aea7da88e2a8a
- Settings unchanged: team/FEED/launchd/settings_prod.json (fsync_s default 0.8 s, weight_hold 1,200, weight_ceil 1,300)

## Where the data is
- **Live feed root (ROOT):** ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2 (live/, sealed/, marks/, health/ with the
  recorder's health lines, PULSE_FEED-A.json every 5 s and the RECV_EPOCH_/RECV_HIST_ parts)
- **Health dir:** ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2_health (HEALTH_NOW.json every 5 s, alerts_<day>.tsv,
  RECV_P99_<H>.tsv/.ok). The released HEALTH refuses to write inside ROOT, so these files are NOT in ROOT/health as FEED_SCOPE_ARCH_V1_7 s5.4 says:
  **the build's wait_for must read RECV_P99 from the health dir above.**

## First sealed hour on the new recorder: 2026102614
- sealed/day=20261026/SEALED_2026102614.ok, written 2026-10-26T15:26:29Z, "all 15 streams", code sha16 7b872d56a4f3d631 (the signed sealer, unchanged).
- Seal check: all 15 MANIFEST rows of hour 14 re-hash equal to their files (0 mismatches). Re-seal of forceOrder 14 by the V1_6 twin
  (tests_v17/check_v16_seal_real.py): same key set, 1,739 = 1,739 rows, every row declared, declare lag p50 462 ms / p99 1,256 ms.
- Rows: aggTrade 1,346,097 · trade 3,774,635 · bookTicker 17,084,740 · depth 1,978,655 · markPrice 283,480 · ticker 117,338 · kline1m 4,704 ·
  openInterest 6,506 · topLongShort 690 · depthSnapshot 572 · dvol 7,173 · forceOrder 1,739 · hl_trade 144,666 · hl_ctx 251,496 · hl_book 48,168.
- Hour 14 is not clean data: Binance connection storms at 14:06, 14:08, 14:18-20, 14:23-29, 14:35, 14:43-44 (packet loss on the route to
  Binance Tokyo, NET_ISP_REPORT_20261026.md). All aggTrade gaps were refilled by REST (rest_fill); raw trade gaps wait for the next-day
  refill (INCIDENT_20261026_1406.md); kline1m has 4,704 of 5,040 bars (336 missed minutes, refill not live).
- Hour 13 was sealed at 14:39:54Z by the new recorder after one unverified file of the stopped old seal was moved aside
  (_feed_ssd/feed_v2_to_delete/MOVE_NOTE_trade_hour13.tsv; the re-seal is byte-identical to it).

## RECV_P99
- Path: ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2_health/RECV_P99_<YYYYMMDDHH>.tsv and .ok
- **First complete hour: 2026102614**: .ok committed_at_ns 1793026808642392000 (15:00:08.6Z, inside H end + 30 s), expected
  FEED-A.1793023557517224000, missing none, TSV sha16 00551b67dea4227d. p99 recv_delay_wall (ms): aggTrade 24,377 · trade 17,356 ·
  depth 17,791 · ticker 18,723 · markPrice 13,420 · kline1m 13,248 · bookTicker 7,461 · forceOrder 2,186 (storm hour: real values).
- HL streams have rows 0 (the HL recorder has no histogram hook yet), so their p99 is EMPTY and the build uses w_cap for them.
- Hours before 14 have no RECV_P99 (no hook before the swap): w_cap.

## The reader (FEED_SCOPE_ARCH_V1_7 s3.3, N01)
`read_hour(root, hour, stream, coins=None, columns=None, mode='RECONSTRUCT', cutoff_ns=None, grade=None, window=None)`
in release_v17_1/feed_v16_read.py (= release_v17_1_1/feed_v16_read.py) **7d914248f6c244d8**. feed_known_ns = first_declared_ns (first
declaration). Pass mode by keyword (tests_v17/test_v16_contract_adapter.py binds the BUILD adapter's calls; 4/4 OK today).

## Open items the build should know
- Kline fills, raw trade refill and the FINAL lanes are not live (go-live step 7 not done): hours stay PROVISIONAL.
- The recorder's coin list is still the weekly ROSTER (no COINLIST lane yet); BONK and OP are not recorded on Binance.
- A live gap-fill twin (per-coin aggTrade windows, live kline bars) is built and tested (release_v17_2, not installed).
