# STATE: FEED seat (written 2026-10-26T17:23:03Z from HANDOVER_FEED_V1.md sections 2 and 4, updated with the 17:20Z swap)

Source: team/FEED/HANDOVER_FEED_V1.md (sha16 e30c3ebcc03992f3, as of 17:10Z). Changed since: the v17_2 swap was pasted by the owner at 17:20:47Z.

## Running live (checked 2026-10-26T17:23:03Z)
- Binance recorder: LaunchDaemon `system/com.volat.feed_v2_v17_2d18`, pid 34050, user user, nice -10, since 17:20:52Z. Code
  team/FEED/release_v17_2 (index 131218a38369c71b; feed_v17_2_main.py c24e8e8741133289, gap fill with refill ceiling 1,800
  (--fill-ceil 1800), live kline refill; the V1_7 hook and 5 s pulse underneath). The seal is still the signed feed_v2_seal
  86a11bc5, so sealed files have no feed_known_ns (the avail side files fill that, see below).
  - Swap check 17:22Z: every stream flowing; 89 refill calls in the first minute, peak weight 1,782 (< 1,800), 0 x 429/418;
    health AMBER, no RED. Planned downtime 12 s (DOWNTIME marks begin/end; just over the 10 s line).
- Health: agent `gui/com.volat.feed_health_v17_1`, pid 30092, release_v17_1_1 (38d230ef218c8839), writes _feed_ssd/feed_v2_health.
- HL recorder: agent `gui/com.volat.feed_hl_v17`, pid 33455, since 17:20:47Z (release_v17_1/feed_v17_hl_main.py 471f46b9523aac07
  = the signed HL recorder + keep-list BONK and OP): 74 coins, kBONK and OP writing.
- Disabled: com.volat.feed_v2, com.volat.feed_v2_v17, com.volat.feed_health_v17, com.volat.feed_v2_v17d (the V1_7 daemon,
  stopped by the swap), com.volat.feed_hl (the signed HL agent, stopped by the swap).
- Coin list: knowledge/roster/ROSTER_20261019.csv, 84 coins (ROSTER_20261026 not yet published; a new ROSTER file restarts the
  recorder within 5 s: publish only HH:30-HH:50).
- Sealed through hour 16 (SEALED_2026102616.ok written 17:14:47Z by the V1_7 recorder, before the swap; the swap guard required it).
- Netprobe pid 49965, writing _feed_ssd/feed_v2_health/netprobe_20261026.tsv until 27 Oct 08Z.

## Built in TEST, not installed
- release_v17_3_2 (avail lane + reader twin v17_3_1). Index 4c178971240765bb; plist com.volat.feed_avail_v17_3_2 a136837c122b4804;
  160 tests exit 0; hour 14 EXACT on 6 streams (exact14_check.log 73632fd1693d0eab). Reviewer close CLOSE_FEED_V1_7_3_AVAIL_R2_INDEP.md
  READY. SIGNOFF builder line 228 in team/RESEARCH/LEAD/SIGNOFF_V1.tsv.
  - Condition: when FEED-B records again, one real A+B hour of each stream must pass check_avail_exact_v1 before the build reads
    two-connection hours.
- Hand backfill of side files, pid 60871 (running 1 h 04 min at 2026-10-26T17:23:03Z), writing ONLY to ${DATA_DRIVE}/judge_scratch/work_FEED/avail_staging/.
  Done: hour 03 (5 streams; the rest NO_LIVE_PARTS), hours 05 and 06 (all streams), hour 14 (6 streams). Hour 04 NO_LIVE_PARTS.
  Left: hours 07-13 and the rest of 14. ETA about 19:50Z at today's load (the guard pauses it over load 50).

## Open items and next steps
1. v17_2 swap: DONE at 17:20:47Z (above). Watch the next seal (hour 17, ~18:02Z) on the new recorder: SEALED_2026102617.ok by 18:30Z.
2. 27 Oct 08:00Z: manual vision refill of 26 Oct raw trades (refill code 15699ac5). There is a coordinator reminder for it.
3. After the backfill ends: the owner pastes the avail plist (release_v17_3_2/plists/com.volat.feed_avail_v17_3_2.plist: cp to
   ~/Library/LaunchAgents/ then launchctl bootstrap gui/$(id -u) ...). Hours 03 (rest) and 04 come from the SEAGATE8 tars. After
   review, move the .avail files into sealed/ with AVAIL.tsv.
4. Backlog: tune ticker's 2 s AMBER line; add an HL heartbeat; record ratio polls S11-S13; A/B split (O3 open); RECV_P99 has 17 streams
   vs 15 in the seal (noted); signed sealed files can repeat a key (openInterest 14 has 22); bookTicker lag p99 up to 10 s under Mac load.
