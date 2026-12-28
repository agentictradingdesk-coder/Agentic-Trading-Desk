# news_feed tests (TEST1, 23 Oct 2026, PAPER): step 1 of HANDOVER_NEWS_BUILD_V1 for tool 1, written before any code

From ARCH_NEWS_FEED_V2 04636f0807a4b7f9 (section 8 and the sections it names). The builder (BUILD2) codes against
INTERFACE_NEWS_FEED_V1.md; the tester never fixes the builder's code; LAB1 reviews; LIVE4 owns and runs the tool.

| File | What |
|---|---|
| INTERFACE_NEWS_FEED_V1.md | the calls, files and 5 READINGS the tests assume |
| test_news_feed_v1.py | 25 tests F01 to F25, planted pages and a fake clock, no network |
| toy/ | the TOY reference (news_feed.py, news_feed_read.py, sources, catalog): only to prove the tests |
| run_teeth_v1.py | 14 planted mutants on the toy, each must fail a test |
| receipts/ | teeth runs |

Run (Mac): `TMPDIR=${DATA_DRIVE}/judge_scratch/work_TEST1/tmp /usr/sbin/taskpolicy -b nice -n 10 ${HOME_DIR}/dev/venvs/analyst/bin/python3 -m pytest -q test_news_feed_v1.py`
(NEWS_FEED_IMPL=toy for the toy). Seconds, one core.

Status 23 Oct: empty home: all fail (import error). Toy: 25 pass; 14 of 14 mutants killed (receipts/TEETH_FEED_V1_run1.tsv).

Covered (section 8's list): first sight once across passes (F04); restart reading 14 days of ids (F05, F22); midnight seam (F06); a torn
page (F07); erroring then recovering, AMBER, RED, GREEN (F08); silence bars (F09); a list diff on a planted change and no rows on the
first run (F11); a cut segment never adopted (F19); the sealer refuses when segments do not read back (F20); canonical links (F02, F03);
health bars and files (F08 to F10, F12); the gate PAUSE skips S1, S2, S4 and nothing else (F13); first_poll_after_start (F14); and the
four named mutants (drop the read-back, ignore the gate, write in place, backdate known_at). Also: OLD items, fields for tool 2, no socket
opened, 50,000-id memory, determinism, no meaning filter, the source list.
Not here: the real-network smoke (1 h), CPU and network budgets, the external check week (LIVE4 steps 9 and 10); the collectors' parsing
of each real page (needs saved real pages: the probe's receipts team/LIVE5/receipts/PROBE_SOURCES_V1 can feed a later test, F26 owed).
