"""hc_l5_process.py (Live/feed V1.4, LIVE4 31 Oct 2026; layer L5, the health service): THE HEALTH PROCESS. Every 5 s it reads the
recorders' health lines (health_<day>.jsonl, the signed format) and 5 s pulses, the seal markers, the RECV_P99 parts and the disks,
runs every row through the table (hc_l3_table: one reducer, dwell, 60 s recovery) and writes HEALTH_NOW.json plus alert start/end
lines; at each hour end it publishes RECV_P99_<H> from the recorders' histogram parts (fd_recvp99). It never touches a socket and never
writes inside the feed root. feed_v16_health_proc's Health and run, moved verbatim: the class reads its table as the module name H
(hc_l3_table; a test may set HP.H to another table, as test_v17_1_health_kline does for its control); the alert line, the HEALTH_NOW
write and the disk read are L4's and L2's functions now. Stdlib only."""
import os
import time

import fd_pulse as PU
import fd_recvp99 as RP
import hc_l3_table as H
from hc_l0_base import CYCLE_S
from hc_l2_inputs import _utc_s, disk_free_gb, last_health_row, seal_level
from hc_l3_rules import disk_level, mem_level, process_level
from hc_l4_store import write_alert, write_now


class Health(object):
    def __init__(self, root, out_dir, sources, disks=None, ceilings_mb=None, clock_fn=None, code_sha16='test'):
        """sources: {process name: health_dir or (health_dir, file prefix)}; disks: {'mac'|'wdblack'|'seagate8': path}; clock_fn() -> offset ms or None."""
        ro, oo = os.path.realpath(root), os.path.realpath(out_dir)
        if oo == ro or oo.startswith(ro + os.sep): raise ValueError('TEST: out_dir must be outside the feed root')
        self.root = root; self.out = out_dir; self.sources = dict(sources); self.disks = dict(disks or {})
        self.ceil = dict(ceilings_mb or {}); self.clock_fn = clock_fn; self.code_sha16 = code_sha16
        self.trackers = {}; self.proof = {}; self.rows_seen = {}; self.clock = (None, None); self.recv_p99_done = set()
        os.makedirs(out_dir, exist_ok=True)

    def _track(self, key, dwell, raw, now_s):
        t = self.trackers.get(key)
        if t is None: t = self.trackers[key] = H.Tracker(dwell)
        before = t.level; lvl = t.update(now_s, raw)
        if lvl != before: write_alert(self.out, now_s, key, before, lvl)
        return lvl

    def cycle(self, now_s):
        out = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now_s)), 'mode': 'TEST', 'processes': {}, 'streams': {}}
        levels = []
        for name, src in sorted(self.sources.items()):
            hd, prefix = (src, 'health_') if isinstance(src, str) else src
            row = last_health_row(hd, now_s, prefix)
            pulse = PU.read_pulse(hd, name)                      # V1.7: the 5 s pulse, when the recorder writes one
            seen_s = [x for x in ((None if row is None else _utc_s(row['utc'])), (None if pulse is None else pulse['utc_ns'] // 10**9)) if x is not None]
            age = None if not seen_s else now_s - max(seen_s)
            lv = [self._track(('PROCESS DOWN', name), 0, process_level(age, name), now_s)]
            p_level = lv[0]                                     # the process's own rows; its streams have their own status
            if row is not None:
                lv.append(self._track(('MEMORY', name), 0, mem_level(row.get('rss_mb'), self.ceil.get(name)), now_s))
                p_level = H.reduce(lv)
            pstreams = {} if pulse is None else pulse['streams']
            for st in sorted(set((row or {}).get('streams') or {}) | set(pstreams)):
                if st not in H.STREAMS: continue
                v = ((row or {}).get('streams') or {}).get(st) or {}
                kind = H.STREAMS[st][0]
                if st in pstreams:                                  # V1.7: liveness from the 5 s pulse, judged at the pulse's own time
                    pv = pstreams[st]; cnt = pv['rows'] if kind == 'poll' or H.STREAMS[st][2] == 'rows' else pv['frames']
                    alive = cnt != self.rows_seen.get((name, st, 'pulse')); self.rows_seen[(name, st, 'pulse')] = cnt
                    assert pulse is not None                            # V1.4: typed (a stream in pstreams means a pulse was read)
                    row_s = pulse['utc_ns'] // 10**9
                else:
                    rows = v.get('rows_written')
                    if kind == 'poll' or 'frames_s' not in v:          # polls, and FEED-HL lines (no frames_s): new rows prove life
                        alive = rows is not None and rows != self.rows_seen.get((name, st))
                    else:
                        alive = (v.get('frames_s') or 0) > 0
                    self.rows_seen[(name, st)] = rows
                    assert row is not None                              # V1.4: typed (a stream not in the pulse came from the row)
                    row_s = _utc_s(row['utc'])
                if alive or (name, st) not in self.proof: self.proof[(name, st)] = row_s
                since = row_s - self.proof[(name, st)]          # judged on the input's own time: a stale input is PROCESS DOWN, not STREAM DEAD
                lag = v.get('lag_ms') or {}; p99 = lag.get('p99'); p99_s = p99 / 1000.0 if p99 is not None else None   # V1.4: typed
                s_lv = [self._track(('STREAM DEAD', name, st), 0, H.liveness_level(st, since), now_s),
                        self._track(('LAG', name, st), 60, H.lag_level(st, p99_s), now_s)]
                wl = v.get('write_lag_ms') or {}
                out['streams']['%s/%s' % (name, st)] = {
                    'status': H.NAMES[H.reduce(s_lv)], 'frames_s': v.get('frames_s'), 'seconds_since_proof': since,
                    'liveness_from': 'pulse' if st in pstreams else 'health_line',
                    'recv_delay_mono_ms': {'p50': lag.get('p50'), 'p99': lag.get('p99'),
                                           'basis': 'diagnostic: monotonic receive on a wall anchor minus T (signed recorder)'},
                    'declare_lag_p99_ms': None, 'flush_latency_p99_ms': wl.get('p99'), 'queued': v.get('queued')}
                lv.extend(s_lv)
            out['processes'][name] = {'status': H.NAMES[p_level], 'pid': None if row is None else row.get('pid'),
                                      'health_age_s': age, 'rss_mb': None if row is None else row.get('rss_mb'),
                                      'cpu_pct': None if row is None else row.get('cpu_pct')}
            levels.extend(lv)
        if self.clock_fn is not None and (self.clock[1] is None or now_s - self.clock[1] >= 60):
            off = self.clock_fn()
            if off is not None: self.clock = (off, now_s)
        c_age = None if self.clock[1] is None else now_s - self.clock[1]
        levels.append(self._track(('CLOCK',), 0, H.clock_level(self.clock[0], c_age), now_s))
        out['clock'] = {'ntp_offset_ms': self.clock[0], 'measured_age_s': c_age}
        sl, hh = seal_level(self.root, now_s)
        levels.append(self._track(('SEAL',), 0, sl, now_s)); out['seal'] = {'judged_hour': hh, 'status': H.NAMES[sl]}
        out['disk'] = {}
        for kind, path in sorted(self.disks.items()):
            gb = disk_free_gb(path)
            levels.append(self._track(('DISK', kind), 0, disk_level(kind, gb), now_s)); out['disk'][kind] = None if gb is None else round(gb, 1)
        levels.append(self._track(('RECV_P99',), 0, self._recv_p99(now_s), now_s))
        out['status'] = H.NAMES[H.reduce(levels)]
        write_now(self.out, out)
        return out

    def _recv_p99(self, now_s):
        """V1.7 B07: publish RECV_P99_<H> for the hour just ended once every started epoch has its part; at H end + 30 s publish what is
        there, marked incomplete (empty p99: the build uses w_cap). Published once, so committed_at never moves. Level: one hour not
        published complete by H end + 30 s AMBER, three in a row RED."""
        hd = os.path.join(self.root, 'health')
        late = 0
        for k in (1, 2, 3):
            h0 = (now_s // 3600) * 3600 - k * 3600; hh = time.strftime('%Y%m%d%H', time.gmtime(h0))
            if k == 1 and hh not in self.recv_p99_done:
                exp, parts = RP.contributions(hd, hh)
                complete = bool(exp) and all(e in parts for e in exp)
                if complete or (exp and now_s >= h0 + 3600 + 30):
                    RP.write_recv_p99(self.out, hh, parts, sorted(H.STREAMS), self.code_sha16, time.time_ns, expected=exp)
                    self.recv_p99_done.add(hh)
            got = RP.read_recv_p99(self.out, hh)
            if got is None or got[0] > (h0 + 3600 + 30) * 10**9 or not RP.recv_p99_complete(self.out, hh):
                if now_s >= h0 + 3600 + 30: late += 1
            else:
                break
        return H.RED if late >= 3 else H.AMBER if late >= 1 else H.GREEN


def run(h, cycles=None):
    n = 0
    while cycles is None or n < cycles:
        t0 = time.time(); h.cycle(int(t0)); n += 1
        time.sleep(max(0.0, CYCLE_S - (time.time() - t0)))
