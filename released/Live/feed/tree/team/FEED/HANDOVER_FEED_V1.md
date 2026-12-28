# HANDOVER: FEED seat, 26 Oct 2026 (as of 17:10Z)

R = ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics. The live data root is a different tree: ROOT = ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2.

## 1. What this seat owns
- The live market data recorders: Binance futures (WebSocket plus REST refill) and Hyperliquid.
- The hourly seal, health monitoring, and the gap refill.
- The scope doc FEED_SCOPE_ARCH_V1_7.md 443c55ed (copy in /mnt/project-files/feed_v1/).
- Not ours: the coin list (LAYERS writes it), the daily build (BUILD), and disk cleanup (DSK).

## 2. State now
**Running live:**
- Binance recorder: LaunchDaemon `system/com.volat.feed_v2_v17d`, pid 32292, user user, nice -10. Code is R/team/FEED/release_v17_1 (index e45d46d8, feed_v17_main.py 44d945af). The seal is still the signed feed_v2_seal 86a11bc5, so sealed files have no feed_known_ns.
- Health: agent `gui/com.volat.feed_health_v17_1`, pid 30092, release_v17_1_1 (38d230ef). It writes to _feed_ssd/feed_v2_health.
- HL recorder: agent `gui/com.volat.feed_hl`, pid 17164 (signed, since 23 Oct).
- Disabled: com.volat.feed_v2, com.volat.feed_v2_v17, com.volat.feed_health_v17. Also com.volat.feed_v2_v17_2d18 and com.volat.feed_hl_v17, which a mistaken rollback paste at 16:52Z turned off.
- Coin list: knowledge/roster/ROSTER_20261019.csv, 84 coins.
- Sealed through hour 15 (SEALED_2026102615.ok).
- Netprobe pid 49965, writing _feed_ssd/feed_v2_health/netprobe_20261026.tsv until 27 Oct 08Z.

**Built in TEST, not installed:**
- release_v17_2 (gap-fill twin: aggTrade REST refill with weight ceiling 1,800, live kline refill; HL twin adds BONK and OP). Index 131218a3. Reviewed READY. Paste sheet: release_v17_2/PASTE_SWAP_V1_7_2_1.md fb885b36. Use this one; it includes the enable lines.
- release_v17_3_2 (avail lane plus reader twin v17_3_1). Index 4c178971; plist com.volat.feed_avail_v17_3_2 a136837c; 160 tests, exit 0. Hour 14 is EXACT on 6 streams (exact14_check.log 73632fd1). Reviewer close: team/OUTSIDE/DATA/CLOSE_FEED_V1_7_3_AVAIL_R2_INDEP.md, READY. SIGNOFF builder line 228 in R/team/RESEARCH/LEAD/SIGNOFF_V1.tsv.
  - Condition: when FEED-B records again, one real A+B hour of each stream must pass check_avail_exact_v1 before the build reads two-connection hours.
- Hand backfill of side files, pid 60871, writing ONLY to ${DATA_DRIVE}/judge_scratch/work_FEED/avail_staging/. ETA about 19:45Z.

## 3. Key files
- Live plists: /Library/LaunchDaemons/com.volat.feed_v2_v17d.plist (c44b90f5), ~/Library/LaunchAgents/com.volat.feed_health_v17_1.plist (b0a6d1d3), ~/Library/LaunchAgents/com.volat.feed_hl.plist.
- Settings: R/team/FEED/launchd/settings_prod.json. Signed code is in R/team/FEED/code/.
- Incidents and reports: R/team/FEED/INCIDENT_20261026_1353.md 43fbc571, INCIDENT_20261026_1406.md 8f39d08b, NET_ISP_REPORT_20261026.md 44486ed4.
- The hour-13 half-written file is in _feed_ssd/feed_v2_to_delete/. Keep it until 26 Oct is FINAL.

## 4. Open items and next steps
1. **v17_2 swap.** the owner pastes `sudo launchctl enable system/com.volat.feed_v2_v17_2d18; launchctl enable gui/$(id -u)/com.volat.feed_hl_v17`, then the PASTE_SWAP_V1_7_2_1 block, in the HH:20–HH:28Z window after SEALED_<H-1>.ok. Then run one after-check: new pid, nice, rows flowing, health, HL with BONK and OP.
2. **27 Oct 08:00Z.** Manual vision refill of 26 Oct raw trades (refill code 15699ac5). There is a coordinator reminder for it.
3. **After the backfill ends.** the owner pastes the avail plist (lines below). Hours 03–04 come from the SEAGATE8 tars. After that, move the reviewed .avail files into sealed/ with AVAIL.tsv.
4. **Backlog:**
   - tune ticker's 2 s AMBER line;
   - add an HL heartbeat;
   - record ratio polls S11–S13;
   - A/B split (O3 open);
   - RECV_P99 has 17 streams vs 15 in the seal (noted);
   - signed sealed files can repeat a key (openInterest 14 has 22).

## 5. What waits on the owner
- Every launchctl or sudo paste: the swap, the avail plist, and any rollback.
- Tokyo relay or server: declined ("too much effort", no money).
- The 186-day news backfill (not FEED).

## 6. Rollback and avail commands
- Undo a v17_2 swap:
  `sudo launchctl bootout system/com.volat.feed_v2_v17_2d18; sudo launchctl disable system/com.volat.feed_v2_v17_2d18; sudo launchctl enable system/com.volat.feed_v2_v17d; sudo launchctl bootstrap system /Library/LaunchDaemons/com.volat.feed_v2_v17d.plist`
  then `launchctl bootout gui/$(id -u)/com.volat.feed_hl_v17; launchctl disable gui/$(id -u)/com.volat.feed_hl_v17; launchctl enable gui/$(id -u)/com.volat.feed_hl; launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.volat.feed_hl.plist`
- Back to the signed agent:
  `sudo launchctl bootout system/com.volat.feed_v2_v17d; launchctl enable gui/$(id -u)/com.volat.feed_v2; launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.volat.feed_v2.plist`
- Install the avail job:
  `cp R/team/FEED/release_v17_3_2/plists/com.volat.feed_avail_v17_3_2.plist ~/Library/LaunchAgents/ && launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.volat.feed_avail_v17_3_2.plist`
  Stop it with `launchctl bootout gui/$(id -u)/com.volat.feed_avail_v17_3_2`. Never use the older v17_3 plist: it writes to the internal disk.

## 7. Gotchas
- **Recorder restarts:**
  - Swap only in HH:20–HH:50 and only after SEALED_<H-1>.ok exists. A restart during a seal (HH:02–HH:25) leaves a half-written file that blocks every retry.
  - A new ROSTER_<date>.csv makes the recorder restart itself within 5 s. LAYERS must publish only in HH:30–HH:50, or future-dated, with an atomic rename.
- **What Claude can't do on the Mac:** the safety check blocks Claude from launchctl and from ~/Library/LaunchAgents. the owner pastes those lines.
- **Load and disk:**
  - No load or replay tests on the live Mac.
  - No test output on the internal disk. Use WDBLACK, including TMPDIR.
- **Drops:** drop storms come from Telekom route loss to Binance Tokyo, not from the Mac. Binance REST is unaffected. Raw trades, liquidations and depth cannot be refilled live.
- **Where the Codex app is open:** its git status loop eats 4–5 cores. Close it when no review is running.
- **Signed files:** twin before every edit, with new names. Never rm without a verified copy. Run Python with -B.
