"""test_live_book_proc_v1.py (BUILD1, 23 Oct 2026): planted checks of the live book PROCESS (the book rule itself: test_live_book_v1 P1).
  W1 nothing is fed past the lower of the two streams' watermarks (a row received after it stays pending, then is fed once both pass)
  W2 a cold start in the first max_catchup_min (40) minutes reads this hour; later, it follows the next hour (never a whole hour of depth)
  W3 a coin with no book drops depth rows below the newest snapshot's lastUpdateId (counted), and its view names why it has no book
  W4 a second process refuses the lock
  W5 a coin with no book holds at most buffer_max (300) depth rows (smoke 2: 4000 held 945 MB)
  MUTANT (--mutant no_wm): rows are fed up to the HIGHER watermark: W1 must FAIL
USE: python3 -B test_live_book_proc_v1.py [--mutant no_wm]"""
import fcntl, os, subprocess, sys, tempfile
import pyarrow as pa
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import live_book_proc_v1 as P
res = []


def ok(n, c, t=''):
    res.append(bool(c)); print('%s %s %s' % (n, 'PASS' if c else 'FAIL', t), flush=True)


def lv(b, a):
    r = {}
    for side, xs in (('b_', b), ('a_', a)):
        for i, f in enumerate(('px_m', 'px_e', 'q_m', 'q_e')):
            r[side + f] = [x[i] for x in xs]
    return r


def batch(stream, rows):
    return pa.RecordBatch.from_pylist(rows).select(P.COLS[stream])


class FakeTail(object):
    def __init__(self):
        self.q = []; self.wm = None; self.rows = 0; self.tail_bytes = 0; self.mismatch = 0; self.hour = 'x'

    def poll(self, now_ns):
        q, self.q = self.q, []
        return q


def proc(mutant):
    p = P.Proc(dict(out_dir='/nonexistent'), now_ns=1792771200 * 10 ** 9)
    p.tails = {'depthSnapshot': FakeTail(), 'depth': FakeTail()}
    if mutant == 'no_wm':
        f0 = p._feed
        p._feed = lambda cut: f0(max(t.wm for t in p.tails.values()))
    return p


def dep(U, u, pu, t, b):
    return dict(symbol='X', U=U, u=u, pu=pu, T=t, E=t, recv_wall_ns=t, **lv(b, []))


def snap(uid, t, b):
    return dict(symbol='X', lastUpdateId=uid, E=t, T=t, recv_wall_ns=t, **lv(b, [(101, 0, 1, 0)]))


def w1(mutant):
    p = proc(mutant); S, D = p.tails['depthSnapshot'], p.tails['depth']
    S.q = [batch('depthSnapshot', [snap(10, 500, [(100, 0, 1, 0)])])]; S.wm = 1000
    D.q = [batch('depth', [dep(9, 11, 8, 600, [(100, 0, 5, 0)]), dep(12, 12, 11, 1500, [(100, 0, 7, 0)])])]; D.wm = 2000
    p.step(0)
    a = p.last.get('X'); first = a is not None and a['bids'][0] == (100, 0, 5, 0) and len(p.pend['depth']) == 1
    S.wm = 3000; p.step(0)
    b = p.last.get('X'); second = b is not None and b['bids'][0] == (100, 0, 7, 0) and not p.pend['depth']
    return first and second, (first, second)


def w3():
    p = proc(None); S, D = p.tails['depthSnapshot'], p.tails['depth']
    S.q = [batch('depthSnapshot', [snap(50, 5000, [(100, 0, 1, 0)])])]; S.wm = 4000      # snapshot read, not yet past the wm
    D.q = [batch('depth', [dep(30, 31, 29, 3000, []), dep(32, 33, 31, 3500, [])])]; D.wm = 4000
    p.step(0); v = p.view(0)
    return p.counts['pre_snapshot_skipped'] == 2 and v['coins'].get('X', {}).get('book', 1) is None, (dict(p.counts), v['coins'])


def w5():
    p = proc(None); S, D = p.tails['depthSnapshot'], p.tails['depth']
    D.q = [batch('depth', [dict(dep(i, i, i - 1, 1000 + i, []), symbol='Y') for i in range(1, 1001)])]; D.wm = 5000; S.wm = 5000
    p.step(0); k = p.books.c['Y']
    return len(k.buf) == p.cfg['buffer_max'] == 300 and p.books.counts['buffer_dropped'] == 700, (len(k.buf), dict(p.books.counts))


def main(mutant):
    g, t = w1(mutant); ok('W1', g, 'fed only below min(wm); %s' % (t,))
    if mutant:
        return 0 if all(res) else 1
    base = 1792771200 * 10 ** 9                                                     # an hour start
    a = P.Proc(dict(out_dir='/x'), now_ns=base + 5 * 60 * 10 ** 9).start_hour; b = P.Proc(dict(out_dir='/x'), now_ns=base + 45 * 60 * 10 ** 9).start_hour
    ok('W2', a == '2026102316' and b == '2026102317', 'minute 5 -> %s, minute 45 -> %s' % (a, b))
    g, t = w3(); ok('W3', g, '%s' % (t,))
    g, t = w5(); ok('W5', g, 'a coin with no book holds at most buffer_max rows: %s' % (t,))
    d = tempfile.mkdtemp(prefix='lbp_', dir=os.environ.get('TMPDIR')); open(os.path.join(d, 's.json'), 'w').write('{"out_dir": "%s"}' % d)
    lk = open(os.path.join(d, 'live_book.lock'), 'a'); fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    r = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'live_book_proc_v1.py'), '--settings', os.path.join(d, 's.json'), '--run_s', '1'],
                       capture_output=True, text=True)
    ok('W4', r.returncode != 0 and 'REFUSED' in r.stderr, r.stderr.strip()[-80:])
    print('LIVEBOOK_PROC ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    m = sys.argv[sys.argv.index('--mutant') + 1] if '--mutant' in sys.argv else None
    rc = main(m)
    if m:
        print('MUTANT %s %s' % (m, 'CAUGHT' if rc else 'MISSED')); sys.exit(0 if rc else 1)
    sys.exit(rc)
