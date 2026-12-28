# REVIEW ASK: FEED-A receive-lag re-anchor (LIVE4, 29 Oct 2026)
Owner go: via LAYERS 10:20:00Z (, tests first).
Bug: signed Router/RpcRouter take anchor_ns = time.time_ns() - time.monotonic_ns() once (code/feed_v2_recv.py:88, code/feed_v2_main.py:227);
lag = recv_mono_ns + anchor_ns - exchange time drifts ~20 ms/h (173 ms 27 Oct 08Z -> 1,066 ms 29 Oct 17:19Z, receipt q_20263844).
Fix (no signed file touched): new feed_v17_2_anchor.py; RecorderV172.health() (release twin, runs every 60 s) re-anchors router and rpc
before the signed health. Diff vs release_v17_2/feed_v17_2_main.py c24e8e87: +1 import, +7 lines (health override), +1 doc line.
Proof: receipts q_20263847 (Mac): unit 7/7, wiring 4/4, mutants 10/10 killed. Also VM unit 7/7, mutants 6/6.
Land: twin release_v17_2/feed_v17_2_main.py (.pre_LIVE4_<stamp>), copy both files in, update RELEASE_V1_7_2.tsv, restart at HH:20-44
after SEALED_<H-1>.ok (job form J20263844). No plist change. Rollback: put the twin back, restart.
Check please: (1) health() is the right hook (called at start, every 60 s, at stop); (2) no race worth caring about (int write);
(3) RECV_HIST/hook uses wall time, not the anchor (feed_v16_recvhook.observe), so it is unaffected; (4) tests and mutants are real.
