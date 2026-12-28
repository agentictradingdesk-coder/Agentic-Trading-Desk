# SCOPE: Live/feed V1.5 (V1.0 30 Oct)

## Purpose and user
The home from which the market-data feed can be checked, tested, rendered for a machine and (after release and install) run, with
nothing read from the dev tree. Users: LIVE4 (the feed's owner), reviewers, the owner (installs), and any machine that clones the repo.

## In scope
- The five feed services as they run on 30 Oct: FEED-A recorder (release_v17_2 with the 29 Oct re-anchor), FEED-HL recorder
  (release_v17_1), health (release_v17_1_1), gatekeeper V4, availability lane (release_v17_3_2).
- V1.3: the gatekeeper's own code (code/, by layer; ARCHITECTURE.md) and its tests (tests/gatekeeper/); V1.4: the health's own code
  (code/hc_*, fd_pulse, fd_recvp99) and its tests (tests/health/); V1.5: the availability lane's own code (code/av_*,
  code/feed_v17_3_avail.py) and its tests (tests/avail/); the other services' code as
  exact copies of every file they and their test suites load; machine paths turned into settings (PATCHES_V1.json).
- One command: check, units (isolation proven), render (settings json + plists for this machine), read, submit.

## Out of scope
- Changing what the feed records or how: the copied services' code changes happen in the dev tree (team/FEED), reviewed, then
  vendored here; the gatekeeper's and the health's code changes here (code/), each behaviour change its own edition on the owner's word.
- Installing or starting services by hand (no-sudo services: the release job, rule book V19 0.20 (5); the recorder: the owner; PROTOCOL_LIVE_V1).
- The gap refill from Binance's daily files (its own home: feed_refill), the nightly archive copy (feed_copy_night), the live layer,
  the news services.
- The data itself (FEED_ROOT and the stores): never copied.
- The T1-T27 harness tests (real processes, soaks: run in the dev tree before a recorder release).

## Success means
`feed.sh check` CHECK OK, `feed.sh units` UNITS PASS with ISOLATION OK, from the GitHub copy on the Mac and on a second machine
with only its settings file changed; `feed.sh render` gives plists whose every path is this home or a settings value.
