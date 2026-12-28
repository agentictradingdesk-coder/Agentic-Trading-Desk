"""hl_l5_recorder.py (Live/feed V1.6, LIVE4 31 Oct 2026; layer L5, FEED-HL): THE HYPERLIQUID RECORDER process, moved verbatim from
feed_hl_v1 (42001bf996b0a859): HLRecorder (one signed Connection with the router, the signed Writers for the three streams, the pinger
thread, the health loop) and recorder_main (V1.5's feed_hl_v1.main, renamed: code/ defines `main` only in entries, guard S02; the same
options, lock, refusals and lines). The service's entry, code/feed_v17_hl_main.py, calls recorder_main with --coins (as V1.5's twin
called feed_hl_v1.main).
WHAT IS SHARED (the signed library, tree/team/FEED/code, never copied): V.Connection (reconnect, silent replacement, held stamps),
V.Writers / feed_v2_segment (the live segments and their fsync logs), M.load_settings, M.rss_mb, the blocks in feed_v2_blocks and the
hourly sealer in feed_v2_main (it seals every registered block, hl_* too).
V1.6 changes (listed in tests/hl/verbatim_v1.py): mark and write_health call hl_l4_store; the literals are hl_l0_base's names."""
import argparse
import fcntl
import os
import threading
import time

import pyarrow as pa

from hl_l0_base import (BOOK_POLL_COINS, BOOK_POLL_LEAD_S, BOOK_POLL_TIMEOUT_S, BOOK_POLL_CONN, INFO_URL, CHANNELS, COINS_STATE, CONN_NAME, HEALTH_S, HL_MAX_SUBS, IDS_STATE, LOCK_FILE, PING_S, PING_TEXT,
                        SILENT_S, WS_URL, M, V, B)
from hl_l0_base import HL_STREAMS as STREAMS                              # V1.5's name, kept in this module (the methods, the moved test)
from hl_l2_inputs import listed_coins
from hl_l3_coins import hl_name
from hl_l3_router import HLRouter, subscriptions
from hl_l4_store import append_health, write_mark


class HLRecorder(object):
    def __init__(self, settings, coins, ws_url=WS_URL, client=None):
        self.s = settings; self.root = settings['root']; self.coins = coins; self.ws_url = ws_url
        self.held = V.Held(); self.stop_ev = threading.Event(); self.sessions = 0
        self.writers = V.Writers(self.root, list(STREAMS), held=self.held,
                                 seg_kw={'batch_s': settings['batch_s'], 'batch_bytes': settings['batch_bytes'], 'fsync_s': settings['fsync_s']})
        self.writers.state_path = os.path.join(self.root, 'state', IDS_STATE)   # never the Binance feed's last_ids.json
        self.router = HLRouter(self.writers.put)
        kw = {} if client is None else {'client': client}
        self.conn = V.Connection(CONN_NAME, ws_url, self.router, silent_s=SILENT_S, on_open=self._on_open, held=self.held, **kw)

    def _on_open(self, ws):
        self.sessions += 1
        for m in subscriptions(self.coins): ws.send_text(m)
        if self.sessions > 1: self.mark('RECONNECT', 'session %d' % self.sessions)

    def mark(self, kind, detail):
        write_mark(self.root, kind, detail)

    def _pinger(self):
        while not self.stop_ev.wait(PING_S):
            ws = self.conn.ws
            if ws is not None:
                try: ws.send_text(PING_TEXT)
                except Exception: self.router.stats['ping_error'] += 1

    def _book_poller(self):
        """V1.10: one info l2Book call per polled coin, all at once, BOOK_POLL_LEAD_S before each minute end -> hl_book rows, src 'rest'"""
        import json as _j, urllib.request as _u
        from concurrent.futures import ThreadPoolExecutor
        coins = [c for c in BOOK_POLL_COINS if c in self.coins]; seq = [0]
        def one(c):
            body = _j.dumps({'type': 'l2Book', 'coin': c}).encode(); sent = time.time_ns()
            try:
                with _u.urlopen(_u.Request(INFO_URL, data=body, headers={'Content-Type': 'application/json'}), timeout=BOOK_POLL_TIMEOUT_S) as r:
                    raw = r.read()
                rw, rm = time.time_ns(), time.monotonic_ns(); rows = B.BLOCKS['hl_book'].parse(_j.loads(raw))
            except Exception as e:
                self.router.stats['book_poll_error'] += 1; self.router.stats['book_poll_error_' + type(e).__name__] += 1; return
            first = True
            with self.router.lock:
                seq[0] += 1
                for row in rows:
                    self.router.seq += 1
                    row.update({'recv_wall_ns': rw, 'recv_mono_ns': rm, 'conn': BOOK_POLL_CONN, 'frame_seq': seq[0], 'other_recv_mono_ns': None,
                                'arrival_seq': self.router.seq, 'write_wall_ns': None, 'src': 'rest', 'raw': raw if first else None,
                                'req_sent_ns': sent, 'used_weight': None})
                    first = False; self.router.stats['rows_hl_book_rest'] += 1
                    self.writers.put('hl_book', row)
        with ThreadPoolExecutor(max_workers=max(1, len(coins)), thread_name_prefix='hl-book-poll') as ex:   # a fixed pool: no thread per call
            while not self.stop_ev.is_set():
                now = time.time(); nxt = (int(now) // 60 + 1) * 60 - BOOK_POLL_LEAD_S
                if self.stop_ev.wait(max(0.0, nxt - now)): return
                list(ex.map(one, coins))

    def health(self):
        # 23 Oct trace: Python's own objects stayed flat at 25 MB while the footprint rose 100 -> 190 MB after a trade burst: the Arrow pool
        # kept freed buffers. Each health tick reports the pool and hands unused memory back.
        pool = pa.default_memory_pool(); arrow = {'backend': pool.backend_name, 'allocated_mb': round(pool.bytes_allocated() / 2**20, 1),
                                                  'peak_mb': round(pool.max_memory() / 2**20, 1)}
        try: pool.release_unused()
        except Exception: arrow['release_error'] = True
        c = self.conn
        st = {s: {'rows_written': self.writers.w[s].rows, 'queued': self.writers.queued[s], 'last_T': self.router.last_T.get(s)} for s in STREAMS}
        return {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'pid': os.getpid(), 'rss_mb': M.rss_mb(), 'coins': len(self.coins),
                'conn': {'frames': c.frames, 'connects': c.stats['connects'], 'drops': c.stats['drops'], 'silent': c.stats['silent_replaced'],
                         'drop_why': dict(c.drop_why), 'last_error': c.last_error, 'sessions': self.sessions},
                'streams': st, 'router': dict(self.router.stats), 'unlisted': {'%s.%s' % k: v for k, v in self.router.unlisted.items()},
                'fatal': self.writers.fatal, 'arrow': arrow}

    def write_health(self):
        h = self.health(); append_health(self.root, h)
        return h

    def run(self, run_s=None):
        t0 = time.monotonic(); self.writers.start(); self.conn.start()
        threading.Thread(target=self._pinger, daemon=True, name='hl-ping').start()
        threading.Thread(target=self._book_poller, daemon=True, name='hl-book-poll').start()     # V1.10
        last_h = 0.0
        try:
            while not self.stop_ev.is_set():
                time.sleep(0.5); now = time.monotonic()
                if now - last_h >= HEALTH_S: self.write_health(); last_h = now
                if self.writers.fatal: print('FATAL %s' % self.writers.fatal, flush=True); return 3
                if run_s is not None and now - t0 >= run_s: break
        finally:
            self.stop_ev.set(); self.conn.stop(); self.writers.stop.set()
            if self.writers.t is not None: self.writers.t.join(30)
            self.write_health()
        return 0


def recorder_main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('--settings', required=True); ap.add_argument('--run-s', type=float)
    ap.add_argument('--ws-url', default=WS_URL); ap.add_argument('--coins')
    a = ap.parse_args(argv); s = M.load_settings(a.settings, env=os.environ)
    lock = open(os.path.join(s['root'], LOCK_FILE), 'a+')
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: print('REFUSED: another feed_hl_v1 holds %s' % lock.name, flush=True); return 2
    if a.coins: coins = a.coins.split(',')
    else:
        listed, src = listed_coins(os.path.join(s['root'], 'state', COINS_STATE))
        coins = [c for c in (hl_name(x, listed) for x in s['symbols']) if c]
        missing = [x for x in s['symbols'] if not hl_name(x, listed)]
        print('coins %d from %s; not on Hyperliquid: %s' % (len(coins), src, ','.join(missing)), flush=True)
    if not coins: print('REFUSED: no Hyperliquid coin', flush=True); return 2
    if len(coins) * len(CHANNELS) > HL_MAX_SUBS: print('REFUSED: %d subscriptions over HL limit %d' % (len(coins) * len(CHANNELS), HL_MAX_SUBS), flush=True); return 2
    print('up: %d coins, %s, root %s, pid %d' % (len(coins), a.ws_url, s['root'], os.getpid()), flush=True)
    return HLRecorder(s, coins, a.ws_url).run(a.run_s)
