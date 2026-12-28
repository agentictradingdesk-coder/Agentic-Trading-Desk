# Paste sheet V1_7_2_1: gap-fill recorder (V1_7_2) + Hyperliquid twin (BONK, OP), one paste (26 Oct 2026)

Twin of PASTE_SWAP_V1_7_2.md with ONE change: two "enable" lines before the bootstraps. The mistaken rollback paste at 16:52Z
DISABLED com.volat.feed_v2_v17_2d18 (system) and com.volat.feed_hl_v17 (gui); a disabled label cannot be bootstrapped.

What it does: swaps the Binance recorder from com.volat.feed_v2_v17d (V1_7) to com.volat.feed_v2_v17_2d18 (the same recorder plus the
live gap fill: one refill window per coin, refill ceiling 1,800 of Binance's 2,400 a minute with an instant back-off on 429/418, retries
at 30/120/600 s, missed kline bars fetched live), and the Hyperliquid recorder from com.volat.feed_hl to com.volat.feed_hl_v17 (+ BONK, OP).
Fingerprints: com.volat.feed_v2_v17_2d18 aa798a601ab4536f (variant at today's ceiling 1,300: com.volat.feed_v2_v17_2d 0a4683c4d22dc60c) ·
com.volat.feed_hl_v17 3d003397f9bf5fb2 · release index RELEASE_V1_7_2.tsv 131218a38369c71b · all pass check_plist_v17_1.py; 144 tests OK.
Rule change to note: live kline_rest_fill rows (FEED_SCOPE_ARCH_V1_7 s6 had kline fills FINAL-only).

## The paste (it does NOTHING unless the last hour is sealed and the minute is 20 to 50)
```
H1=$(date -u -v-1H +%Y%m%d%H); MIN=$(date -u +%M); F=${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/FEED
if [ -e ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=${H1:0:8}/SEALED_$H1.ok ] && [ $MIN -ge 20 ] && [ $MIN -le 50 ]; then
  sudo cp $F/release_v17_2/plists/com.volat.feed_v2_v17_2d18.plist /Library/LaunchDaemons/ && sudo chown root:wheel /Library/LaunchDaemons/com.volat.feed_v2_v17_2d18.plist && sudo chmod 644 /Library/LaunchDaemons/com.volat.feed_v2_v17_2d18.plist
  /Library/Frameworks/Python.framework/Versions/3.11/bin/python3 -B $F/code/feed_v2_main.py downtime --settings $F/launchd/settings_prod.json --reason "planned swap to V1_7_2 gap-fill twin"
  sudo launchctl bootout system/com.volat.feed_v2_v17d; sudo launchctl disable system/com.volat.feed_v2_v17d
  sudo launchctl enable system/com.volat.feed_v2_v17_2d18
  sudo launchctl bootstrap system /Library/LaunchDaemons/com.volat.feed_v2_v17_2d18.plist
  cp $F/release_v17_1/plists/com.volat.feed_hl_v17.plist ~/Library/LaunchAgents/
  launchctl bootout gui/$(id -u)/com.volat.feed_hl; launchctl disable gui/$(id -u)/com.volat.feed_hl
  launchctl enable gui/$(id -u)/com.volat.feed_hl_v17
  launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.volat.feed_hl_v17.plist
  echo "SWAP DONE $(date -u +%H:%M:%S)"
else
  echo "NOT NOW: wait for SEALED_$H1.ok and a minute between 20 and 50 (now $MIN)"
fi
```

## Rollback (paste the part you need)
Binance recorder back to V1_7:
```
sudo launchctl bootout system/com.volat.feed_v2_v17_2d18; sudo launchctl enable system/com.volat.feed_v2_v17d; sudo launchctl bootstrap system /Library/LaunchDaemons/com.volat.feed_v2_v17d.plist
```
Hyperliquid back to the signed recorder:
```
launchctl bootout gui/$(id -u)/com.volat.feed_hl_v17; launchctl enable gui/$(id -u)/com.volat.feed_hl; launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.volat.feed_hl.plist
```
Rollback triggers (the feed session checks and reports): no pulse after 60 s; any stream RED for 2 minutes that is not the known network
storm; DOWNTIME over 10 s; the next SEALED_<H> missing at H+1:30; HL: no hl_trade rows for 60 s, or kBONK/OP absent.
