#!/usr/bin/env python3
"""equality_scenario_v1.py (Live/feed V1.5, LIVE4 V71 31 Oct 2026; ARCHITECTURE.md 12.3, the change gate of the availability lane): ONE
planted scenario run through ONE code folder, its outputs into OUT, so two code folders (the old edition's lane and this home's code/)
can be compared byte for byte (equality_gate_v1.py). Run once per code folder, each in its own process (both import the same module
names). Made as tests/health/equality_scenario_v1.py (V1.4).
THE RECORD (written by the SIGNED segment writer and sealed by the SIGNED sealer, in a temporary folder under TMPDIR):
  aggTrade and trade, BTCUSDT and ETHUSDT, hours 2026102622 .. 2026102703; role A parts in every hour, a role B part (process B of the
  split recorder) in 23; a restart twin (an id in two parts, first declared in the first) in 22; a row arriving after 22's cutoff
  (sealed with 23 as late), one across midnight (exchange 23, sealed with 00 of 27 Oct as late); 01: its live parts removed after the
  seal (NO_LIVE_PARTS); 02: aggTrade's signed file changed after the seal (its MANIFEST sha16 differs: FAILED, trade goes on); 03:
  sealed but no SEALED_<H>.ok (--auto leaves it).
THE RUNS (stdout and rc of each into OUT/RUN.txt; clocks fixed, so written_utc is the same in both runs):
  hours   --hours 22,23,00,01,02 --streams aggTrade,trade, the load over --max-load twice (PAUSE, a 60 s wait asked for, not waited)
  again   the same: everything listed, nothing done
  auto    --auto, every stream (the default), now = 27 Oct 04:30 (12 hours back: 26 Oct 16 .. 27 Oct 03)
  refuse  --out = the root; --out inside the root; neither --hours nor --auto
USE: python3 -B equality_scenario_v1.py <code folder> <OUT>   (OUT must not exist; exit 0 = every run as expected to run)
  code folder = this home's code/ (av_l0_base.py there: the seal twin and the signed code from ../tree/team/FEED) or an old edition's
  tree/team/FEED/release_v17_3_2 (feed_v17_3_avail.py beside its seal twin; the signed code from ../code)."""
import calendar, contextlib, io, os, shutil, sys, tempfile, time

CODE, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
if os.path.isfile(os.path.join(CODE, 'av_l0_base.py')):
    FEED = os.path.join(CODE, '..', 'tree', 'team', 'FEED'); RELEASE = os.path.join(FEED, 'release_v17_3_2')
else:
    FEED = os.path.join(CODE, '..'); RELEASE = CODE
for p in (os.path.join(FEED, 'code'), RELEASE, CODE):
    sys.path.insert(0, os.path.abspath(p))
os.environ.pop('FEED_RELEASE_V17', None); os.environ.pop('FEED_SIGNED_CODE', None)

FIXED_NOW = calendar.timegm((2026, 10, 27, 4, 30, 0))
_gmtime, _time = time.gmtime, time.time
time.gmtime = lambda *a: _gmtime(*a) if a and a[0] is not None else _gmtime(FIXED_NOW)          # written_utc: one fixed time
time.time = lambda: FIXED_NOW
import feed_v2_segment as S, feed_v2_seal as SL, feed_v2_blocks as B                              # noqa: E402 (signed)
import feed_v17_3_avail as AV                                                                     # noqa: E402 (the lane's entry)
assert os.path.dirname(os.path.abspath(AV.__file__)) == CODE, 'the lane was not loaded from %s: %s' % (CODE, AV.__file__)

HOURS = ['2026102622', '2026102623', '2026102700', '2026102701', '2026102702', '2026102703']


def ms(hh, m=0, s=0.0):
    return int((calendar.timegm((int(hh[:4]), int(hh[4:6]), int(hh[6:8]), int(hh[8:]), 0, 0)) + 60 * m + s) * 1000)


def ws(r, recv, seq, conn):
    r.update({'recv_wall_ns': recv * 10**6, 'recv_mono_ns': recv * 10**6, 'conn': conn, 'frame_seq': seq, 'other_recv_mono_ns': None,
              'arrival_seq': seq, 'write_wall_ns': None, 'src': 'ws', 'raw': b'{}', 'req_sent_ns': None, 'used_weight': None})
    return r


def agg(sym, a, T, recv, conn='AGG1A'):
    return ws(B.BLOCKS['aggTrade'].parse({'e': 'aggTrade', 'E': T, 's': sym, 'a': a, 'p': '%d.5' % a, 'q': '2', 'f': a, 'l': a, 'T': T, 'm': a % 2 == 0})[0], recv, a, conn)


def trd(sym, t, T, recv, conn='TRD1A'):
    return ws(B.BLOCKS['trade'].parse({'e': 'trade', 'E': T, 's': sym, 't': t, 'p': '%d.25' % t, 'q': '0.1', 'T': T, 'm': t % 3 == 0, 'X': 'MARKET'})[0], recv, t, conn)


def write_part(root, stream, decl_ms, rows):
    clk = {'ns': decl_ms * 10**6}
    w = S.SegmentWriter(root, stream, clock_ns=lambda: clk['ns'], fsync_s=0.0, mono=lambda: decl_ms / 1000.0)
    for r in rows: w.add(r)
    w.flush(); w.close()


def build(root, spill):
    n = 0
    for i, hh in enumerate(HOURS):
        for sym in ('BTCUSDT', 'ETHUSDT'):
            n += 10
            write_part(root, 'aggTrade', ms(hh, 0, 3), [agg(sym, n + k, ms(hh, 0, 0.1 * k), ms(hh, 0, 1 + 0.1 * k)) for k in range(1, 4)])
            write_part(root, 'trade', ms(hh, 0, 4), [trd(sym, 1000 + n + k, ms(hh, 0, 0.2 * k), ms(hh, 0, 1.5 + 0.1 * k)) for k in range(1, 4)])
        if hh == '2026102622':                                                       # a restart: id 11 again (a twin), declared later
            write_part(root, 'aggTrade', ms(hh, 10), [agg('BTCUSDT', 11, ms(hh, 0, 0.1), ms(hh, 9), conn='AGG1B'), agg('BTCUSDT', 14, ms(hh, 5), ms(hh, 9, 1))])
        if hh == '2026102623':                                                       # late from 22 (received 23:05), and a role B part
            write_part(root, 'aggTrade', ms(hh, 6), [agg('ETHUSDT', 500, ms('2026102622', 30), ms(hh, 5)), agg('ETHUSDT', 501, ms(hh, 2), ms(hh, 5, 1))])
            d = os.path.join(root, 'live', 'hour=%s' % hh); k = max(int(f.split('.r')[1].split('.')[0]) for f in os.listdir(d) if f.startswith('trade.r') and f.endswith('.arrow'))
            write_part(root, 'trade', ms(hh, 7), [trd('BTCUSDT', 2000, ms(hh, 3), ms(hh, 6, 30), conn='TRD1B'), trd('BTCUSDT', 1032, ms(hh, 0, 0.4), ms(hh, 6, 31), conn='TRD1B')])
            for ext in ('.arrow', '.fsync.tsv'):                                     # the newest trade part -> process B's name
                os.rename(os.path.join(d, 'trade.r%d%s' % (k + 1, ext)), os.path.join(d, 'trade.b.r1%s' % ext))
        if hh == '2026102700':                                                       # late across midnight: exchange 23:30, received 00:05
            write_part(root, 'aggTrade', ms(hh, 6), [agg('BTCUSDT', 600, ms('2026102623', 30), ms(hh, 5)), agg('BTCUSDT', 601, ms(hh, 3), ms(hh, 5, 2))])
    for hh in HOURS:
        for st in ('aggTrade', 'trade'):
            SL.seal_hour(root, st, hh, '{}', 'scenario', spill)
        if hh != '2026102703':
            open(os.path.join(root, 'sealed', 'day=%s' % hh[:8], 'SEALED_%s.ok' % hh), 'w').write('2026-10-27T04:00:00Z\tscenario\tall\n')
    for st in ('aggTrade', 'trade'):                                                  # 01: live parts gone (DSK frees them after 12 h)
        d = os.path.join(root, 'live', 'hour=2026102701')
        for f in os.listdir(d):
            if f.startswith(st + '.'): os.rename(os.path.join(d, f), os.path.join(root, '_gone_' + f))
    p = os.path.join(root, 'sealed', 'day=20261027', 'aggTrade', 'hour=02.parquet'); os.chmod(p, 0o644)     # 02: changed after the seal
    with open(p, 'ab') as f: f.write(b'changed')


def run(name, argv, loads, log):
    it = iter(loads); slept = []
    real_load, real_sleep = os.getloadavg, time.sleep
    os.getloadavg = lambda: (next(it, 0.5), 0.0, 0.0); time.sleep = lambda s: slept.append(s)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            rc = AV.main(argv)
    finally:
        os.getloadavg, time.sleep = real_load, real_sleep
    log.append('RUN %s rc %s sleeps %s' % (name, rc, slept))
    log += ['  ' + l for l in buf.getvalue().splitlines()]
    return rc


def main():
    if os.path.exists(OUT): print('REFUSED: OUT exists: %s' % OUT); return 2
    os.makedirs(OUT)
    tmp = tempfile.mkdtemp(prefix='av_eq_', dir=os.environ.get('TMPDIR')); root = os.path.join(tmp, 'feed'); spill = os.path.join(tmp, 'spill')
    try:
        build(root, spill)
        log = []; want = []
        hours = ','.join(HOURS[:5])
        want.append(run('hours', ['--root', root, '--out', os.path.join(OUT, 'hours'), '--hours', hours, '--streams', 'aggTrade,trade',
                                  '--max-load', '40', '--code-sha16', 'SCENARIO'], [50.0, 50.0], log) == 0)
        want.append(run('again', ['--root', root, '--out', os.path.join(OUT, 'hours'), '--hours', hours, '--streams', 'aggTrade,trade',
                                  '--code-sha16', 'SCENARIO'], [], log) == 0)
        want.append(run('auto', ['--root', root, '--out', os.path.join(OUT, 'auto'), '--auto', '--code-sha16', 'SCENARIO'], [], log) == 0)
        want.append(run('refuse_root', ['--root', root, '--out', root, '--hours', hours], [], log) == 2)
        want.append(run('refuse_inside', ['--root', root, '--out', os.path.join(root, 'staging'), '--hours', hours], [], log) == 2)
        want.append(run('refuse_none', ['--root', root, '--out', os.path.join(OUT, 'none')], [], log) == 2)
        with open(os.path.join(OUT, 'RUN.txt'), 'w') as f:
            f.write('\n'.join(log) + '\n')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('SCENARIO %s: %d runs into %s' % ('DONE' if all(want) else 'UNEXPECTED rc', len(want), OUT))
    return 0 if all(want) else 3


if __name__ == '__main__':
    sys.exit(main())
