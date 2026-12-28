"""test_livelayer_v1_feed_v5.py (BUILD1, 22 Oct 2026) = test_livelayer_v1_feed_v4.py on feed_v5 (the final watermark on LIVE4's F4 4th fsync
column, read 386dbf41) + two tests:
  G10 HELD ROWS: the writer's stamp names rows held in a planted receiver queue for 3 s; feed_v5's wm stays below them: rows behind a given
      wm 0 (feed_v4 on the same files, wm = fsync - batch_s, counts them late_behind_wm > 0)
  G11 3-COLUMN LOG: a log without the 4th column is still read; wm = last_wall - batch_s, counted wm_uncapped (never silent)
v4 text follows.
test_livelayer_v1_feed_v4.py (BUILD1, 22 Oct 2026) = test_livelayer_v1_feed_v3.py fb73710a on feed_v4 (the one reader: follow_declared and
read_marks; wm = last fsync - batch_s, LAB1 14:37:31Z; holes from the GAP marks, LAB1 14:25:07Z). G5 back to: a quiet stream's wm moves
(fsync heartbeat - 100 ms), a stalled writer's stops. G8: the planted feed writes the GAP mark (feed_v2_marks, as the Router) when the trade
after the hole arrives. G9 BUGS: a GAP mark with no hole in the rows and a hole in the rows with no mark are each counted (bug_mark_only,
bug_hole_only); the mark is still handed on (window [utc - 10 s, utc]), the unmarked hole is not. v3 text follows.
test_livelayer_v1_feed_v3.py (BUILD1, 22 Oct 2026) = test_livelayer_v1_feed_v2.py 8c5b711b on feed_v3 (LAB1 MUST 14:25:07Z: wm = the newest
declared batch's cut time): G2 adds NEVER BEHIND (no row read after a poll has a receive time below the wm that poll gave: BUILD2 F3);
G5 now: a quiet stream's wm stops at its last batch's cut, a stalled writer's too. v2 text follows.
test_livelayer_v1_feed_v2.py (BUILD1, 22 Oct 2026) = test_livelayer_v1_feed_v1.py a2764d10 on feed_v2 + engine v6, + G8 HOLE (LAB1 ruling
14:08:49Z (1)): five raw trade ids of X dropped from the record: the follower names the hole (ids, the exchange times either side) once; of that
window's X bins, those closed after the hole is known are stale and those closed before are listed (gaps_late, as used); Y none; values = (a). v1 text follows.
test_livelayer_v1_feed_v1.py (BUILD1, 22 Oct 2026): BUILD1's own small tests of adapter (b), livelayer_v1_feed_v1.Follower, on REAL live
segments written by LIVE4's own SegmentWriter and blocks (team/FEED/code, env LIVELAYER_FEED_CODE) under a planted clock. Seconds, temp
roots. BUILD2's F1-F8 (13:53:25Z) are the team's tests of the same API; these never replace them.
  G1 ROWS: every planted row comes back once, as adapter (a)'s dict (texts exact, floats = float(text)); unlisted symbols and USDC trades
     counted, never fed
  G2 GROWING FILE: polled while it is written: no row twice, none lost, and no row before an fsync line declares its batch
  G3 TORN TAIL + RESTART: r1 ends mid-batch (planted bytes), r2 follows: r1's declared rows, then r2's, the torn bytes counted, no error
  G4 HOUR ROLL: rows of hour H then H+1, in order; the follower moves to H+1
  G5 WATERMARK (v4): wm = the last fsync line - batch_s; it moves on a quiet stream and stops on a stalled writer
  G6 w: w_us(stream, hour) = the p99 of (visible - key) computed by hand from the whole files (feed_v2_read.read_segment + the fsync
     logs), trades on exchange time, forceOrder on receive time; w_for(now) takes the last whole hour, else the default
  G7 ENGINE: engine v5 fed by the follower (polled every 250 ms, w 2 s) = engine v5 fed the same rows in key order (adapter (a)'s way):
     every PRICE bin and A1 step equal; a writer stall gives STALE steps on that stream only
USE: python3 -B test_livelayer_v1_feed_v1.py   (env LIVELAYER_FEED_CODE, and the engine's: LIVELAYER_E_PX2, LIVELAYER_LAB3)"""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(os.path.dirname(HERE))      # V1.2: moved to tests/ll
sys.path.insert(0, os.path.join(HOME, 'tree', 'team', 'LIVELAYER', 'code')); sys.path.insert(0, os.path.join(HOME, 'code'))
import numpy as np
import livelayer_v1_feed_v5 as FD, livelayer_v1_feed_v4 as FD4
assert os.path.dirname(os.path.abspath(FD.__file__)) == os.path.join(HOME, 'code'), 'feed_v5 not from code/: %s' % FD.__file__

RD, BL, FEED_DIR = FD.feed_modules()
import feed_v2_segment as SEG

NS = 1_000_000_000; MS = 1_000_000; US = 1_000_000
H0 = 1792544400 * NS            # 2026-10-21 01:00:00Z
ROSTER = {'X': ('XUSDT', 'XUSDC'), 'Y': ('YUSDT', None)}
res = []


def ok(name, cond, txt):
    res.append(bool(cond)); print('%s %s %s' % (name, 'PASS' if cond else 'FAIL', txt), flush=True)


def common(recv, i):
    return dict(recv_wall_ns=recv, recv_mono_ns=recv, conn='T1', frame_seq=i, other_recv_mono_ns=None, arrival_seq=i, src='ws',
                req_sent_ns=None, used_weight=None, raw=b'{}')


def trade_row(sym, tid, T_ms, recv, px_s, q_s, m, i):
    r = dict(symbol=sym, t=tid, T=T_ms, E=T_ms + 1, m=m, X='MARKET'); r['p_m'], r['p_e'] = BL.dec(px_s); r['q_m'], r['q_e'] = BL.dec(q_s)
    r.update(common(recv, i)); return r


def liq_row(sym, T_ms, recv, side, p_s, q_s, i):
    r = dict(symbol=sym, S=side, o_type='LIMIT', tif='IOC', X='FILLED', T=T_ms, E=T_ms + 2)
    ap_s = '%.4f' % (float(p_s) * 1.0003); l_s = '%.3f' % (float(q_s) / 2)        # ap and l differ from p and q: the fields are told apart
    for n, t in (('p', p_s), ('ap', ap_s), ('q', q_s), ('l', l_s), ('z', q_s)):
        r[n + '_m'], r[n + '_e'] = BL.dec(t)
    r.update(common(recv, i)); return r


def planted(t0, t1, seed=7):
    """trades of X, Y (USDT), X USDC, an unlisted ZZ; liquidations of X (USDT, USDC), Y, ZZ; in receive order"""
    rng = np.random.default_rng(seed); ev = []; i = 0; tid = {'XUSDT': 10, 'YUSDT': 5000, 'XUSDC': 90, 'ZZUSDT': 1}
    px = {'XUSDT': 100.0, 'YUSDT': 3.0, 'XUSDC': 100.0, 'ZZUSDT': 1.0}
    for recv in np.sort(rng.integers(t0, t1, int(4 * (t1 - t0) / NS))):
        recv = int(recv); sym = ('XUSDT', 'XUSDT', 'YUSDT', 'XUSDC', 'ZZUSDT')[int(rng.integers(0, 5))]
        px[sym] *= float(np.exp(rng.normal(0, 3e-4))); i += 1; tid[sym] += 1
        T = (recv - int(rng.integers(20, 400)) * MS) // MS
        ev.append(('trade', trade_row(sym, tid[sym], T, recv, '%.4f' % px[sym], '%.3f' % float(rng.exponential(2) + .001), bool(rng.random() < .5), i)))
        if rng.random() < .08:
            ls = ('XUSDT', 'XUSDC', 'YUSDT', 'ZZUSDT')[int(rng.integers(0, 4))]; i += 1
            ev.append(('forceOrder', liq_row(ls, T, recv, 'SELL' if rng.random() < .5 else 'BUY', '%.2f' % px.get(ls, 100.0),
                                             '%.3f' % float(rng.exponential(5) + .001), i)))
    return ev


def expect(ev, start_ns=0):
    """adapter (a)'s dicts of the planted rows, made here from the texts (not by the follower's code)"""
    tr, lq = [], []
    for s, r in ev:
        sym = r['symbol']
        if sym.startswith('ZZ') or r['recv_wall_ns'] < start_ns:
            continue
        coin = sym[:-4]; ct = sym[-4:]
        p_s = BL.undec(r['p_m'], r['p_e']); q_s = BL.undec(r['q_m'], r['q_e'])
        if s == 'trade':
            if ct == 'USDT':
                tr.append(dict(coin=coin, symbol=sym, id=r['t'], t_ex_us=r['T'] * 1000, t_recv_us=r['recv_wall_ns'] // 1000, px=float(p_s),
                               qty=float(q_s), buyer_maker=r['m']))
        else:
            lq.append(dict(coin=coin, symbol=sym, contract=ct, t_ex_us=r['T'] * 1000, t_recv_us=r['recv_wall_ns'] // 1000, side=r['S'],
                           p=float(p_s), ap=float(p_s), q=float(q_s), z=float(q_s), px_str=p_s, am_str=q_s))
    return tr, lq


class Sim(object):
    """the feed's writers under a planted clock: W wall ns, mono = W; tick every step_ns; fsync = no-op (the log is still written)"""

    def __init__(self, root, t0):
        self.W = [t0]; self.root = root
        self.w = {s: self._writer(s) for s in ('trade', 'forceOrder')}

    def _writer(self, s):
        return SEG.SegmentWriter(self.root, s, batch_s=0.1, fsync_s=0.8, clock_ns=lambda: self.W[0], mono=lambda: self.W[0] / NS,
                                 fsync=lambda fd: None)

    def run(self, ev, t1, step_ns=50 * MS, on_step=None, stall=None):
        i = 0
        while self.W[0] <= t1:
            while i < len(ev) and ev[i][1]['recv_wall_ns'] <= self.W[0]:
                s, r = ev[i]
                if not (stall and s == stall[0] and stall[1] <= self.W[0] < stall[2]):
                    self.w[s].add(dict(r))
                    i += 1
                else:
                    break
            for s, w in self.w.items():
                if not (stall and s == stall[0] and stall[1] <= self.W[0] < stall[2]):
                    w.tick()
            if on_step:
                on_step(self.W[0])
            self.W[0] += step_ns
        return i

    def close(self):
        for w in self.w.values():
            w.close()


def collect(fol, now, acc):
    got = fol.poll(now)
    for s in got:
        acc[s].extend(got[s][0])
    return got


def main():
    tmp = tempfile.mkdtemp(prefix='b1feed_')
    try:
        # G1 + G2: one hour of planted rows, polled every 250 ms while written, then closed and polled once more
        root = os.path.join(tmp, 'g12'); ev = planted(H0 + 5 * NS, H0 + 300 * NS)
        sim = Sim(root, H0); fol = FD.Follower(root, ROSTER, H0); acc = {'trade': [], 'liq': []}; early = [0]

        seen = lambda s: sum(fol.counts[s][k] for k in ('rows', 'unlisted', 'not_usdt', 'before_start'))
        declared = lambda fs: sum(int(open(p[:-6] + '.fsync.tsv').read().splitlines()[-1].split('\t')[2] or 0)
                                  if len(open(p[:-6] + '.fsync.tsv').read().splitlines()) > 1 else 0
                                  for p in RD.live_parts(root, FD.hour_of_ns(H0), fs))
        off = [0]

        behind = [0]; wm_prev = {'trade': None, 'liq': None}

        def step(W):
            if (W - H0) % (250 * MS) == 0:
                got = collect(fol, W, acc)
                for s, fs in (('trade', 'trade'), ('liq', 'forceOrder')):
                    for r in got[s][0]:
                        if r['t_recv_us'] * 1000 > W:
                            early[0] += 1
                        if wm_prev[s] is not None and r['t_recv_us'] < wm_prev[s]:
                            behind[0] += 1                 # a row read after a wm that already claimed its receive time
                    wm_prev[s] = got[s][1]
                    if seen(s) != declared(fs):            # after a poll: every declared row read, and not one more
                        off[0] += 1
        sim.run(ev, H0 + 310 * NS, on_step=step); sim.close(); collect(fol, H0 + 320 * NS, acc)
        tr, lq = expect(ev)
        key_t = lambda r: (r['t_recv_us'], r['symbol'], r['id']); key_l = lambda r: (r['t_recv_us'], r['symbol'], r['side'], r['px_str'], r['am_str'])
        ids = [(r['symbol'], r['id']) for r in acc['trade']]
        c = fol.counts
        ok('G1', sorted(acc['trade'], key=key_t) == sorted(tr, key=key_t) and sorted(acc['liq'], key=key_l) == sorted(lq, key=key_l)
           and c['trade']['unlisted'] > 0 and c['trade']['not_usdt'] > 0 and c['liq']['unlisted'] > 0,
           'trades %d = planted %d, liq %d = planted %d; counted unlisted %d / %d, USDC trades %d; X %s' % (
               len(acc['trade']), len(tr), len(acc['liq']), len(lq), c['trade']['unlisted'], c['liq']['unlisted'], c['trade']['not_usdt'], c['trade']['x']))
        logs = sum(1 for _ in open(os.path.join(root, 'live', 'hour=%s' % FD.hour_of_ns(H0), 'trade.r1.fsync.tsv'))) - 1
        ok('G2', len(ids) == len(set(ids)) and early[0] == 0 and off[0] == 0 and behind[0] == 0 and c['trade'].get('late_behind_wm') == 0 and c['trade']['batches'] > 100,
           'polled every 250 ms while written: rows twice %d, lost %d, read before received %d, polls whose rows read != rows the fsync logs declared %d, rows behind an earlier wm %d; batches %d over %d fsync lines' % (
               len(ids) - len(set(ids)), len(tr) - len(set(ids)), early[0], off[0], behind[0], c['trade']['batches'], logs))

        # G3 TORN TAIL + RESTART: r1 written 20 s, planted half batch appended, then a new writer (restart) writes r2
        root = os.path.join(tmp, 'g3'); ev = planted(H0 + 1 * NS, H0 + 40 * NS, seed=3)
        cut = sum(1 for s, r in ev if r['recv_wall_ns'] <= H0 + 20 * NS)
        sim = Sim(root, H0); sim.run(ev[:cut], H0 + 20 * NS)
        for w in sim.w.values():
            w.flush(); w._sync(); w.f.write(b'\xff\xff\xff\xff\x88\x01\x00\x00garbage-half-batch'); w.f.flush()     # crash mid-batch
        sim2 = Sim(root, H0 + 20 * NS); sim2.run(ev[cut:], H0 + 41 * NS); sim2.close()
        fol = FD.Follower(root, ROSTER, H0); acc = {'trade': [], 'liq': []}
        collect(fol, H0 + 50 * NS, acc)
        tr, lq = expect(ev)
        names = [os.path.basename(p.path) for p in fol.parts['trade']]
        ok('G3', [r['t_recv_us'] for r in acc['trade']] == [r['t_recv_us'] for r in tr] and len(acc['liq']) == len(lq)
           and fol.counts['trade']['tail_bytes'] == 26 and names == ['trade.r1.arrow', 'trade.r2.arrow'],
           'parts %s; trades %d of %d in order; liq %d of %d; torn bytes counted %d (trade) %d (liq)' % (
               names, len(acc['trade']), len(tr), len(acc['liq']), len(lq), fol.counts['trade']['tail_bytes'], fol.counts['liq']['tail_bytes']))

        # G4 HOUR ROLL
        root = os.path.join(tmp, 'g4'); ev = planted(H0 + 3540 * NS, H0 + 3660 * NS, seed=4)
        sim = Sim(root, H0 + 3530 * NS); fol = FD.Follower(root, ROSTER, H0); acc = {'trade': [], 'liq': []}
        sim.run(ev, H0 + 3670 * NS, on_step=lambda W: collect(fol, W, acc) if (W - H0) % NS == 0 else None); sim.close()
        collect(fol, H0 + 3680 * NS, acc); tr, lq = expect(ev)
        hours = sorted({p.hour for p in fol.parts['trade']})
        ok('G4', [r['t_recv_us'] for r in acc['trade']] == [r['t_recv_us'] for r in tr] and len(hours) == 2 and fol.hour['trade'] == hours[0],
           'hours %s read in order: trades %d of %d; follower at hour %s (the H+1 part is still open)' % (hours, len(acc['trade']), len(tr), fol.hour['trade']))

        # G5 WATERMARK: rows for 10 s, quiet 20 s (writer ticking), then the trade writer stalls 20 s
        root = os.path.join(tmp, 'g5'); ev = planted(H0 + 1 * NS, H0 + 10 * NS, seed=5)
        sim = Sim(root, H0); fol = FD.Follower(root, ROSTER, H0); wm = {}

        def step5(W):
            if (W - H0) % NS == 0:
                g = fol.poll(W); wm[W] = (g['trade'][1], g['liq'][1])
        sim.run(ev, H0 + 50 * NS, on_step=step5, stall=('trade', H0 + 30 * NS, H0 + 60 * NS))
        q = [wm[H0 + k * NS][0] for k in (12, 20, 29)]; st = [wm[H0 + k * NS][0] for k in (32, 40, 50)]
        ok('G5', q[0] < q[1] < q[2] and (H0 + 27 * NS) // 1000 <= q[2] <= (H0 + 29 * NS) // 1000 and st[0] == st[1] == st[2]
           and st[0] < (H0 + 30 * NS) // 1000,
           'quiet stream wm moves %s s; stalled trade writer wm %s s (frozen)' % ([(x - H0 // 1000) / US for x in q], sorted({(x - H0 // 1000) / US for x in st})))

        # G6 w by hand from the whole files
        root = os.path.join(tmp, 'g12')
        fol = FD.Follower(root, ROSTER, H0); fol.poll(H0 + 400 * NS)
        hand = {}
        for s, fs in (('trade', 'trade'), ('liq', 'forceOrder')):
            lags = []
            for p in RD.live_parts(root, FD.hour_of_ns(H0), fs):
                t, info = RD.read_segment(p)
                lines = [tuple(int(x) for x in ln.split('\t')[:3]) for ln in open(p[:-6] + '.fsync.tsv').read().splitlines()[1:]]
                d = t.to_pydict()                                      # row i is visible at the first line with rows_through > i
                for i in range(t.num_rows):
                    vis = next(w for w, bt, rt in lines if rt > i)
                    key = d['T'][i] * MS if s == 'trade' else d['recv_wall_ns'][i]
                    lags.append(max(0, (vis - key) // MS))
            lags.sort(); n = len(lags); need = -(-99 * n // 100)
            hand[s] = (lags[need - 1] + 1) * 1000
        got6 = {s: fol.w_us(s, FD.hour_of_ns(H0)) for s in hand}
        wf_same = fol.w_for('trade', H0 + 1800 * NS); wf_next = fol.w_for('trade', H0 + 3600 * NS + 5 * NS)
        ok('G6', got6 == hand and wf_same == FD.W_DEFAULT_US and wf_next == hand['trade'],
           'p99 (visible - key) us: follower %s = by hand %s; w_for inside the hour %d (default), next hour %d' % (got6, hand, wf_same, wf_next))

        # G7 ENGINE: (b) = (a) on the same planted rows; then a trade writer stall gives STALE PRICE bins only
        import livelayer_v1_engine_v6 as EN
        root = os.path.join(tmp, 'g7'); ev = planted(H0 + 1 * NS, H0 + 600 * NS, seed=9)
        cfg = dict(coins=['X', 'Y'], start_us=H0 // 1000, w_us={'trade': 2 * US, 'liq': 2 * US}, alarms='none')
        eb = EN.Engine(dict(cfg)); sim = Sim(root, H0); fol = FD.Follower(root, ROSTER, H0)

        def step7(W):
            if (W - H0) % (250 * MS) == 0:
                g = fol.poll(W)
                for s in ('trade', 'liq'):
                    rows, w = g[s]
                    eb.feed(s, rows, w if w is not None else H0 // 1000)
                eb.advance(W // 1000)
        sim.run(ev, H0 + 640 * NS, on_step=step7, stall=('trade', H0 + 400 * NS, H0 + 430 * NS)); sim.close()
        tr, lq = expect(ev)
        ea = EN.Engine(dict(cfg)); now = H0 // 1000; i = j = 0
        tr.sort(key=lambda r: (r['t_ex_us'], r['symbol'], r['id'])); lq.sort(key=lambda r: r['t_recv_us'])
        while now <= (H0 + 640 * NS) // 1000:
            a = i
            while i < len(tr) and tr[i]['t_ex_us'] < now:
                i += 1
            b = j
            while j < len(lq) and lq[j]['t_recv_us'] < now:
                j += 1
            ea.feed('trade', tr[a:i], now); ea.feed('liq', lq[b:j], now); ea.advance(now); now += 250_000
        # compared outside the stall and its catch-up (rows held by a stalled writer arrive after their steps closed: LATE rows, by design)
        inside = lambda t_us: (H0 // 1000 < t_us <= (H0 + 395 * NS) // 1000) or ((H0 + 445 * NS) // 1000 < t_us <= (H0 + 600 * NS) // 1000)
        pa_ = [(x[0], x[1], x[3]) for x in ea.out.iter_px() if inside(x[2])]; pb = [(x[0], x[1], x[3]) for x in eb.out.iter_px() if inside(x[2])]
        aa = [x[:5] + x[7:] for x in ea.out.iter_a1() if inside(x[2])]; ab = [x[:5] + x[7:] for x in eb.out.iter_a1() if inside(x[2])]
        # values compared (the feed STALE flag is not a value; v3's wm flags quiet stretches, counted in the line)
        late_b = eb.counts.get('late_rows', 0)
        stale_px = sorted({x[1] * 3 - H0 // NS for x in eb.out.iter_px() if x[6]}); stale_a1 = sum(1 for x in eb.out.iter_a1() if x[6])
        nz = sum(1 for x in ab if (x[3] or 0) > 0)
        stall_bins = [te for te in range(402, 427, 3)]                 # the stall's bins must be stale (the quiet ones may be too, v3 wm)
        ok('G7', pa_ == pb and aa == ab and len(pa_) > 300 and nz > 0 and all(t in stale_px for t in stall_bins) and late_b > 0,
           'PRICE bins (b) = (a): %s of %d; A1 steps equal: %s of %d (%d with dollars); trade writer stalled 400..430 s: STALE PRICE bins at s %d..%d, STALE A1 steps %d, LATE rows %d' % (
               pa_ == pb, len(pa_), aa == ab, len(aa), nz, min(stale_px) if stale_px else -1, max(stale_px) if stale_px else -1, stale_a1, late_b))

        # G8 HOLE: X's raw trade ids n..n+4 never reach the record
        root = os.path.join(tmp, 'g8'); ev = planted(H0 + 1 * NS, H0 + 300 * NS, seed=11)
        xs = [k for k, (s_, r) in enumerate(ev) if s_ == 'trade' and r['symbol'] == 'XUSDT']
        drop = set(xs[200:205]); ids_drop = [ev[k][1]['t'] for k in sorted(drop)]
        prev_r = ev[xs[199]][1]; next_r = ev[xs[205]][1]; ev8 = [x for k, x in enumerate(ev) if k not in drop]
        want = [('X', prev_r['T'] * 1000, next_r['T'] * 1000, ids_drop[0], ids_drop[-1])]
        eb = EN.Engine(dict(cfg)); sim = Sim(root, H0); fol = FD.Follower(root, ROSTER, H0); got_g = []
        import feed_v2_marks as MK
        mk8 = MK.Marks(root, clock_ns=lambda: sim.W[0]); put = [False]

        def step8(W):
            if not put[0] and W >= next_r['recv_wall_ns']:                 # the Router marks the GAP when the next id arrives
                mk8.add('GAP', 'trade', 'XUSDT', ids_drop[0], ids_drop[-1], len(ids_drop), 'planted'); put[0] = True
            if (W - H0) % (250 * MS) == 0:
                g = fol.poll(W)
                for gg in fol.take_gaps():
                    got_g.append(gg); eb.gap(gg[0], gg[1], gg[2])
                for s_ in ('trade', 'liq'):
                    rows, w = g[s_]
                    eb.feed(s_, rows, w if w is not None else H0 // 1000)
                eb.advance(W // 1000)
        sim.run(ev8, H0 + 320 * NS, on_step=step8); sim.close()
        tr, lq = expect(ev8)
        ea = EN.Engine(dict(cfg)); ea.gap('X', want[0][1], want[0][2]); now = H0 // 1000; i = j = 0
        tr.sort(key=lambda r: (r['t_ex_us'], r['symbol'], r['id'])); lq.sort(key=lambda r: r['t_recv_us'])
        while now <= (H0 + 320 * NS) // 1000:
            a = i
            while i < len(tr) and tr[i]['t_ex_us'] < now:
                i += 1
            b = j
            while j < len(lq) and lq[j]['t_recv_us'] < now:
                j += 1
            ea.feed('trade', tr[a:i], now); ea.feed('liq', lq[b:j], now); ea.advance(now); now += 250_000
        inside8 = lambda t_us: H0 // 1000 < t_us <= (H0 + 300 * NS) // 1000
        # the hole is known only when the trade after it is visible: a bin of its window that closed before is AS USED (not stale),
        # counted and listed (gaps_late); every bin of the window closed after is stale; the values are (a)'s either way
        pa8 = [x[:4] for x in ea.out.iter_px() if inside8(x[2])]; pb8 = [x[:4] for x in eb.out.iter_px() if inside8(x[2])]
        stx = [x[2] for x in eb.out.iter_px() if x[0] == 'X' and x[6]]; sty = [x for x in eb.out.iter_px() if x[0] == 'Y' and x[6]]
        exp_st = [te for te in sorted({x[2] for x in eb.out.iter_px()}) if want[0][1] < te and want[0][2] >= te - 3 * US]
        stx = [t for t in stx if t in exp_st]                              # the hole window's bins (v3 wm may flag quiet bins elsewhere)
        late8 = [jj * 3 * US for c_, jj in eb.gaps_late if c_ == 'X']
        ok('G8', got_g == want and fol.counts['trade']['holes'] == 1 and all(t in stx for t in exp_st if t not in late8) and late8
           and all(t in exp_st for t in late8) and not (set(stx) & set(late8)) and pa8 == pb8 and eb.counts['gap_after_close'] == len(late8),
           'hole named %s (want ids %s); window bins at s %s: stale %s, closed before the hole was known (listed, as used) %s; Y stale %d; values (b) = (a): %s of %d' % (
               [(g[0], (g[1] - H0 // 1000) / US, (g[2] - H0 // 1000) / US, g[3], g[4]) for g in got_g], [(w[3], w[4]) for w in want],
               [(t - H0 // 1000) // US for t in exp_st], [(t - H0 // 1000) // US for t in stx], [(t - H0 // 1000) // US for t in late8],
               len(sty), pa8 == pb8, len(pa8)))

        # G9 BUGS: a GAP mark of Y with no hole in Y's rows; a hole in Y's rows (3 ids dropped) with no mark
        root = os.path.join(tmp, 'g9'); ev = planted(H0 + 1 * NS, H0 + 120 * NS, seed=13)
        ys = [k for k, (s_, r) in enumerate(ev) if s_ == 'trade' and r['symbol'] == 'YUSDT']
        drop = set(ys[60:63]); ev9 = [x for k, x in enumerate(ev) if k not in drop]
        sim = Sim(root, H0); fol = FD.Follower(root, ROSTER, H0); got9 = []
        import feed_v2_marks as MK
        mk9 = MK.Marks(root, clock_ns=lambda: sim.W[0]); put9 = [False]

        def step9(W):
            if not put9[0] and W >= H0 + 30 * NS:
                mk9.add('GAP', 'trade', 'YUSDT', 900000001, 900000002, 2, 'planted, no such hole'); put9[0] = True
            if (W - H0) % (250 * MS) == 0:
                fol.poll(W); got9.extend(fol.take_gaps())
        sim.run(ev9, H0 + 140 * NS, on_step=step9); sim.close()
        mc = fol.mcount
        ok('G9', mc['bug_mark_only'] == 1 and mc['bug_hole_only'] == 1 and mc['matched'] == 0 and len(got9) == 1 and got9[0][3] == 900000001
           and (got9[0][2] - got9[0][1]) == 10 * US and [b[0] for b in fol.bugs] == ['MARK_ONLY', 'HOLE_ONLY'],
           'marks %d, matched %d, BUG mark only %d, BUG hole only %d (%s); handed on %s' % (
               mc['marks'], mc['matched'], mc['bug_mark_only'], mc['bug_hole_only'], fol.bugs,
               [(g[0], (g[1] - H0 // 1000) / US, (g[2] - H0 // 1000) / US, g[3], g[4]) for g in got9]))
        # G10 HELD ROWS (F4): trades received in [20 s, 22 s) wait in a planted receiver queue until 23 s; the writer's stamp names the
        # oldest held; feed_v5 and feed_v4 follow the same files, polled every 250 ms
        root = os.path.join(tmp, 'g10'); ev = planted(H0 + 1 * NS, H0 + 40 * NS, seed=10)
        q = []; qa, qb, rel = H0 + 20 * NS, H0 + 22 * NS, H0 + 23 * NS

        class QSim(Sim):
            def _writer(self, s):
                return SEG.SegmentWriter(self.root, s, batch_s=0.1, fsync_s=0.8, clock_ns=lambda: self.W[0], mono=lambda: self.W[0] / NS,
                                         fsync=lambda fd: None,
                                         stamp=(lambda: (self.W[0], min([r['recv_wall_ns'] for r in q]) if q else None)) if s == 'trade' else None)
        ev_now = [(s, r) for s, r in ev if not (s == 'trade' and qa <= r['recv_wall_ns'] < qb)]
        held = [r for s, r in ev if s == 'trade' and qa <= r['recv_wall_ns'] < qb]
        sim = QSim(root, H0); f5 = FD.Follower(root, ROSTER, H0); f4 = FD4.Follower(root, ROSTER, H0)
        a5 = {'trade': [], 'liq': []}; a4 = {'trade': [], 'liq': []}; wmax = {'5': 0, '4': 0}; beh = {'5': 0, '4': 0}

        def step10(W):
            if not q and qa <= W < qb:
                pass
            for r in held:
                if r['recv_wall_ns'] <= W and r not in q and not r.get('_done'):
                    q.append(r)
            if W >= rel and q:
                for r in sorted(q, key=lambda r: r['recv_wall_ns']):
                    sim.w['trade'].add(dict((k, v) for k, v in r.items() if k != '_done')); r['_done'] = True
                q[:] = []
            if (W - H0) % (250 * MS) == 0:
                for k, fo, ac in (('5', f5, a5), ('4', f4, a4)):
                    got = collect(fo, W, ac)
                    for r in got['trade'][0]:
                        if r['t_recv_us'] < wmax[k]:
                            beh[k] += 1
                    if got['trade'][1] is not None:
                        wmax[k] = max(wmax[k], got['trade'][1])
        sim.run(ev_now, H0 + 41 * NS, on_step=step10); sim.close(); collect(f5, H0 + 50 * NS, a5); collect(f4, H0 + 50 * NS, a4)
        tr, lq = expect(ev); key_t = lambda r: (r['t_recv_us'], r['symbol'], r['id'])
        ok('G10', beh['5'] == 0 and f5.counts['trade'].get('late_behind_wm', 0) == 0 and beh['4'] > 0
           and f4.counts['trade'].get('late_behind_wm', 0) > 0 and sorted(a5['trade'], key=key_t) == sorted(tr, key=key_t)
           and f5.counts['trade'].get('wm_uncapped', 0) == 0,
           'rows held 3 s %d: feed_v5 rows behind a given wm %d (late_behind_wm %d), feed_v4 %d (late_behind_wm %d); v5 trades %d = planted %d' % (
               len(held), beh['5'], f5.counts['trade'].get('late_behind_wm', 0), beh['4'], f4.counts['trade'].get('late_behind_wm', 0),
               len(a5['trade']), len(tr)))

        # G11 3-COLUMN LOG: the G10 files with every fsync log cut to its first 3 columns (an old writer's), read by feed_v5
        import shutil
        root11 = os.path.join(tmp, 'g11'); shutil.copytree(root, root11)
        for dp, dn, fs in os.walk(root11):
            for f in fs:
                if f.endswith('.fsync.tsv'):
                    pth = os.path.join(dp, f); lines = open(pth).read().splitlines()
                    open(pth, 'w').write(''.join('\t'.join(x.split('\t')[:3]) + '\n' for x in lines))
        f11 = FD.Follower(root11, ROSTER, H0); a11 = {'trade': [], 'liq': []}; got11 = collect(f11, H0 + 50 * NS, a11)
        last = int(open(os.path.join(root11, 'live', 'hour=%s' % FD.hour_of_ns(H0), 'trade.r1.fsync.tsv')).read().splitlines()[-1].split('\t')[0])
        ok('G11', f11.counts['trade'].get('wm_uncapped', 0) > 0 and got11['trade'][1] == (last - 100 * MS) // 1000 and len(a11['trade']) == len(tr),
           '3-column logs read: trades %d of %d; wm %s = last fsync - batch_s %s; counted wm_uncapped %d' % (
               len(a11['trade']), len(tr), got11['trade'][1], (last - 100 * MS) // 1000, f11.counts['trade'].get('wm_uncapped', 0)))
    finally:
        print('temp root %s (kept for reading; never removed by this test)' % tmp)
    print('ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    sys.exit(main())
