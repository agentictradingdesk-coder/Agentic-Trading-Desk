# SCOPE: live_watch V1.1.3

IS: a small read-only check of the live side, run every hour by the LaunchAgent com.volat.live_watch ( YES), one line per finding: independence of every live service
running or not (README.md item 1 says exactly which paths, each judged as written and as real), freshness of each tool's newest
output, stale rows outside the band codes, the live layer's band table day, restarts against the previous run. Exit 0 GREEN,
1 AMBER, 2 RED.

IS NOT: a fixer (it never restarts, edits or moves anything); a proof that a tool never reads outside between two runs, or that its
child processes do not (the sandbox smoke of each release, LESSONS_LIVE4_V1 lesson 11); a reader of settings files other than .json
and .env, or of settings named inside settings; the check of its own absence (LIVE4's hourly HISTORY check, ARCHITECTURE.md 11.2); a value checker (each tool's units and equal); stream health (feed health); the
installer of its own schedule (a release job installs or repoints the LaunchAgent, ARCHITECTURE.md 11.2); a judge of what a tool
refuses (a deny-list key of DENY_KEYS is said with its count, not judged as reads).

Services: com.volat.feed_* (FEED-A in the system domain, HL, health, gatekeeper, availability lane), com.volat.livelayer_shadow,
com.volat.live_inputs_main/coin/ctxm/flush, com.volat.fdaoi, com.volat.news_feed, com.volat.news_class (settings SERVICES).
