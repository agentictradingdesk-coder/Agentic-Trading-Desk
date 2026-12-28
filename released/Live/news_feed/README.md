# Live/news_feed: the live news feed's home (news tool 1) (V1.2, TEST)

Edition: LIVE_NEWS_FEED_V1_3_1 (pages only; code byte-identical to LIVE_NEWS_FEED_V1_3).

LIVE4, 31 Oct 2026 (V1.0 30 Oct). The architecture is ARCHITECTURE.md (made from the team template ARCHITECTURE_TEMPLATE_V1); the
design of record is docs/ARCH_NEWS_FEED_V2.md (LIVE5). Run and update rules: PROTOCOL_LIVE_V1.md (Live/ in GitHub and volat_release).

## What it does
Polls every source of code/SOURCES_NEWS_V1.tsv (48: exchange announcements, instrument lists, policy and desk RSS, macro calendars, the
GDELT batch time), stamps known_at when the answer came back, writes each item once at first sight, keeps the venues' instrument lists
and writes each source's health (health/now.json). It does not judge items (that is news_class).

## How it runs
com.volat.news_feed (LaunchAgent, KeepAlive, nice 10, background I/O):
`code/news_feed.py --root NEWS_ROOT --agg <this home>/tree/_runtime/tools/news_pull/aggregator.py --agg-sha 41bc350b2e766a8e --stop-file NEWS_ROOT/STOP --gate GATE_FILE`
from the installed edition (`~/volat_release/Live/news_feed/LIVE_NEWS_FEED_V<x>_<y>/`), never from the dev tree.

## The one command
```
bash news_feed.sh check  settings/SETTINGS_<machine>.env
bash news_feed.sh units  settings/SETTINGS_<machine>.env                       # tests, guards, mutants, the planted run twice EQUAL
bash news_feed.sh equal  settings/SETTINGS_<machine>.env <old edition folder>  # the change gate: old vs this home, every file EQUAL
bash news_feed.sh render settings/SETTINGS_<machine>.env                       # the plist -> OUT (nothing installed)
bash news_feed.sh read   settings/SETTINGS_<machine>.env <run folder>
bash news_feed.sh release settings/SETTINGS_<machine>.env <NAME>
bash news_feed.sh submit settings/SETTINGS_<machine>.env units <claim>
```
Exit 0 done, 2 refused, 3 a check or suite failed. Outputs only in OUT; one ledger line per run.

## Data and settings (inputs checked first; data never copied)
| key | what | read/write |
|---|---|---|
| NEWS_ROOT | the feed's root: live/, sealed/, state/, health/, raw/, logs/, lock, STOP | write (the record of what we saw and when) |
| GATE_FILE | the recorder's BACKFILL_GATE.txt (PAUSE skips the big list polls) | read |
| PYTHON, OUT, FORBID, QUEUE, MAX_JOB_MIN | the interpreter, this command's outputs, the isolation proof's forbidden roots, the runner queue | - |

## Where things are
- `code/`: the feed's own code by layer (l0_base, l2_readback, l2_net, l2_collectors, news_feed_read, l3_rules, l4_store, l5_feed,
  news_feed), the source list and the catalog (the data dictionary). This home is the code's only source (V1.2).
- `tests/`: TEST1's 25 tests + F18b, the structure guards, the toy and its teeth, the mutants on the real code, the change gate's
  scenarios, this home's own tests and the kit's.
- `tree/`: other tools' exact copies (the aggregator, pinned 41bc350b2e766a8e; the plist as installed). `bin/`: the home kit, render.
- `docs/`: the design, the interface, the V1.1 READMEs and receipts. Machine paths: none outside PATH_ALLOW.tsv (path scan).
