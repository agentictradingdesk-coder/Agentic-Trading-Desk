"""gk_l0_base.py (Live/feed V1.3, LIVE4 31 Oct 2026; layer L0 of ARCHITECTURE.md, the gatekeeper): the gatekeeper's numbers and names.
V3's (feed_gatekeeper.py: the backfill gate from the recorder's health) and V4's (feed_gatekeeper_v4.py: the load gate) constants, moved
verbatim; V4's own STALE_S (300) and HEAVY (= V3's LAG_STREAMS) are V3's names now (one definition: the same values).
V1.10.1 (LIVE4 27 Nov 2026): RECORDER_HEALTH (see below).
V1.7 (LIVE4 helper, DESIGN_feed_V1_7_fa.md D-FA3): the stream names come from the stream registry (code/fa_l0_streams.py: gate_heavy,
gate_ignore) and the health file the gate reads is the gated recorder's (gate_health_file); the same values as V1.6."""
from fa_l0_streams import gate_health_file, gate_heavy, gate_ignore      # V1.7: the stream registry (R12, R14)

WINDOW, LAG_MAX, STALL_ROWS, CALM_ROWS, STALE_S = 30, 15, 3, 60, 300
LAG_IGNORE = gate_ignore()                                            # ('bookTicker',)
LAG_STREAMS, LAG_BAR_MS, STALL_DROPS = gate_heavy(), 1000.0, 3        # ('trade', 'aggTrade', 'depth')
WRITE_PAUSE_MS, WRITE_RUN_MS, LOAD_PAUSE, IDLE_PAUSE_PCT, LOAD_RUN = 500.0, 300.0, 20.0, 30.0, 12.0
CALM_TICKS, RISE_ROWS, RISE_FLOOR_MS, CALM_S = 5, 3, 500.0, 300                 # TEST2 13:42:41Z readings
MACHINE = 'gate_machine_v4.tsv'
GATE_HEALTH = gate_health_file()                                      # 'health_%s.jsonl': FEED-A's (the one gated recorder)
IGNORE_MAX_S = 12 * 3600
FREE_FLAG = 'RESEARCH_ALWAYS_RUN'                                     # while <stops>/RESEARCH_ALWAYS_RUN exists the gate file always reads RUN
RECORDER_STATE = 'RECORDER_STATE.txt'                                 # (research is never held); the real RUN/PAUSE goes to <stops>/RECORDER_STATE.txt
                                                                      # for downloads and the monitor. No expiry; remove the file to undo.
RECORDER_HEALTH = 'RECORDER_HEALTH.txt'                               # V1.10.1 (owner 27 Nov 16:26Z: the recorder never holds a research, build or
                                                                      # test job; only the RAM guards do): while FREE_FLAG exists the real reading
                                                                      # goes to <stops>/RECORDER_HEALTH.txt as OK or WARN (same rules, same reason)
                                                                      # and RECORDER_STATE.txt always reads RUN for the jobs that read it.
IGNORE_FLAG = 'IGNORE_RECV_LAG'                                       # owner 19:11-19:29Z (HL download at full speed, its lag accepted):
                                                                      # while <stops>/IGNORE_RECV_LAG exists (12 h at most from its mtime),
                                                                      # receive lag and drop stalls do not pause the gate (LAB1 19:34Z,
                                                                      # revised 19:40Z); write lag, load, stale health and a stopped disk do.
