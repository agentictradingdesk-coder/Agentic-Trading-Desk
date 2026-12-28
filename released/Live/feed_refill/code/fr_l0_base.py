"""fr_l0_base.py (Live/feed_refill V1.2, LIVE4 31 Oct 2026; layer L0 of ARCHITECTURE.md): the names, paths and primitives both refill
runners share. No rule, no input, no state. V1.1's constants and functions (run_vision_refill_v1.py, run_vision_aggrefill_v1.py), moved
verbatim: TRADE_COLS and AGG_COLS are the two runners' COLS; the library and gate paths point at the copies in tree/; code_sha16 is new
(ARCHITECTURE.md D2). V1.1's unused RECORDER_GATE is gone (the gate is FEED_GATE_FILE, read by gate_wait_v1)."""
import calendar
import hashlib
import os
import time

CODE_DIR = os.path.dirname(os.path.abspath(__file__))
HOME_DIR = os.path.dirname(CODE_DIR)
FEED = os.path.join(HOME_DIR, 'tree', 'team', 'FEED')                         # the recorder's files this tool loads (exact copies)
REFILL_LIB = os.path.join(FEED, 'release_v17_2', 'feed_v16_refill.py'); REFILL_PIN = '15699ac599a971e2'
GATE_LIB = os.path.join(FEED, 'code', 'gate_wait_v1.py')
FORBIDDEN = ('_feed_ssd', '/sealed')
VISION_AGG = 'https://data.binance.vision/data/futures/um/daily/aggTrades/%s/%s-aggTrades-%s.zip'
# the sealed trade columns (sealed/day=20261026/trade/hour=05.parquet, read 27 Oct) + feed_known_ns (FEED_SCOPE_ARCH_V1_7 s6)
TRADE_COLS = [('symbol', 'string'), ('t', 'int64'), ('p_m', 'int64'), ('p_e', 'int8'), ('q_m', 'int64'), ('q_e', 'int8'), ('T', 'int64'),
        ('E', 'int64'), ('m', 'bool'), ('X', 'string'), ('recv_wall_ns', 'int64'), ('recv_mono_ns', 'int64'), ('conn', 'string'),
        ('frame_seq', 'int64'), ('other_recv_mono_ns', 'int64'), ('arrival_seq', 'int64'), ('write_wall_ns', 'int64'),
        ('src', 'string'), ('req_sent_ns', 'int64'), ('used_weight', 'int64'), ('feed_known_ns', 'int64')]
AGG_COLS = [('symbol', 'string'), ('a', 'int64'), ('p_m', 'int64'), ('p_e', 'int8'), ('q_m', 'int64'), ('q_e', 'int8'), ('f', 'int64'),
        ('l', 'int64'), ('T', 'int64'), ('E', 'int64'), ('m', 'bool'), ('recv_wall_ns', 'int64'), ('recv_mono_ns', 'int64'),
        ('conn', 'string'), ('frame_seq', 'int64'), ('other_recv_mono_ns', 'int64'), ('arrival_seq', 'int64'), ('write_wall_ns', 'int64'),
        ('src', 'string'), ('req_sent_ns', 'int64'), ('used_weight', 'int64'), ('feed_known_ns', 'int64')]


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()[:16]


def code_sha16():
    """the identity of this code: sha256 over code/*.py (by name: the name, a NUL, the bytes, a NUL), first 16 hex (D2)"""
    h = hashlib.sha256()
    for n in sorted(x for x in os.listdir(CODE_DIR) if x.endswith('.py')):
        with open(os.path.join(CODE_DIR, n), 'rb') as f:
            h.update(n.encode('utf-8') + b'\0' + f.read() + b'\0')
    return h.hexdigest()[:16]


def day_start_ns(day):
    if len(day) != 8 or not day.isdigit(): raise ValueError('day must be YYYYMMDD: %r' % day)
    return calendar.timegm(time.strptime(day, '%Y%m%d')) * 10**9
