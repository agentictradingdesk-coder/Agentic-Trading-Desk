#!/usr/bin/env python3
"""drive_STREAM_HEALTH_day_v7.py (= drive_STREAM_HEALTH_day_v6.py c29ca87742bbe4ff with ONLY the import order: code/ first, the draft folder last, so that once installed the edition is read from code/). drive_STREAM_HEALTH_day_v6.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE). DRAFT. = drive_STREAM_HEALTH_day_v5.py
(b41a505e74cc0ac2) on code/prod_STREAM_HEALTH_v5.py's day_digest: THE BUILD READS ONLY THE DIGESTS of D-1 and D (made before the build by
drive_STREAM_HEALTH_digest_v1.py, the PREP DAY step, which also checks each digest against an independent read of the packs and raw logs),
the roster, the settings and the klines files: no pack, no raw file, nothing on the Expansion; one process (no workers). Steps:
(1) the digests checked (npz sha16, roster, modules: a missing or stale digest stops the member, nothing is rebuilt here);
(2) day_digest(D), timed; its T5 hash (sha256 of repr(sorted(out.items())), as before);
(3) T4 as v5 (every row through the stamper, every value of its kind);
(4) --t3: the card's rules written again (v5's recompute, unchanged) on the digest's numbers: the arrivals it reads are the digest's last
    arrivals at the minute ends (the latest arrival at or before each minute end is all rules 1 to 11 and 28 read), the trades' counts of
    rules 17 to 25 the digest's, the candles straight from the klines JSON; the independent read of the packs is the PREP step's --check;
(5) --l0b-root: the l0b file through code/l0b_write_v2.py (only with T3 0 differences and T4 0 faults);
(6) --t5-file <built STREAM_HEALTH.tsv.gz>: this day's text against the built file's, the banner line apart (it names the edition).
  python3 drive_STREAM_HEALTH_day_v6.py <D> --digest <root> [--t3] [--klines <root>] [--l0b-root <root>] [--t5-recorded <h>]
          [--t5-file <file>]  (--ro, --own, --workers are taken and not used, so the builder's argv of v5 runs unchanged)"""
import argparse, csv, datetime, gzip, hashlib, json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = next(p for p in ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code',
                        os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')) if os.path.isdir(p))
SH3 = next(p for p in ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_A1E/sh3/final/install/drivers',
                       os.path.expanduser('~/mnt/WDBLACK/judge_scratch/work_A1E/sh3/final/install/drivers')) if os.path.isdir(p))
sys.path.insert(0, CODE); sys.path.append(os.path.join(HERE, '..', 'code')); sys.path.insert(1, SH3)   # v7: the code folder first (an installed edition), the draft's own folder last
US = 1_000_000; MIN = 60 * US; DAY = 86400 * US


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def t3_digest(V5, DRV, D, root, kroot):
    """v5's recompute on the digest's numbers: {name: {(who, as_of): row}}"""
    P = V5.V4; Dm = P.shift(D, -1); g = {Dm: V5.load(Dm, D, root)[0], D: V5.load(D, D, root)[0]}
    cut = {Dm: slice(1440, 2880), D: slice(0, 1440)}

    def arr(s, key, day):
        pre = '%s|%s|' % (s, key); L = g[day][pre + 'last'][cut[day]]
        return bool(g[day][pre + 'has']), np.unique(L[L >= 0]).astype(np.int64)          # the latest arrival at each minute end of D

    saved = DRV.arrivals_t3, DRV.market_t3, DRV.recompute_s06
    DRV.arrivals_t3 = lambda P_, packs, s, c, sym, day, store, hs, va: arr(s, c, day)
    DRV.market_t3 = lambda s, day, va: arr(s, 'MARKET', day)
    DRV.recompute_s06 = lambda P_, D_, packs, store, kroot_, R: s06_digest(P_, D_, g, kroot_, R)
    try:
        return DRV.recompute(P, D, None, None, None, None, P.SETTINGS, kroot)
    finally:
        DRV.arrivals_t3, DRV.market_t3, DRV.recompute_s06 = saved


def s06_digest(P, D, g, kroot, R):
    """v5's recompute_s06 (rules 17 to 25, A: the minute read at e is [e - 120 s, e - 60 s)) on the digest's counts"""
    d0 = int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US
    Dm = P.shift(D, -1); E = d0 + np.arange(1440, dtype=np.int64) * MIN
    ro = [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in csv.DictReader(l for l in open(P.roster(D)[0]) if not l.startswith('#'))]
    have = []; nofile = []
    for c, sym in ro:
        if not bool(g[D]['trades|%s|has' % c]):
            nofile.append(c); continue
        cnt = g[Dm]['trades|%s|cnt' % c][1440:2880].astype(np.int64) + g[D]['trades|%s|cnt' % c][0:1440].astype(np.int64)
        kl = {}
        for day in (Dm, D):
            p = os.path.join(kroot, D, 'klines', '%s_%s.json' % (sym, day))
            try:
                js = json.load(open(p)) if os.path.exists(p) else None
            except ValueError:
                js = None
            kl.update({int(x[0]) * 1000: int(x[8]) for x in js} if isinstance(js, list) else {})
        cand = [kl.get(int(d0 - DAY + (k + 1438) * MIN)) for k in range(1440)]
        have.append((c, cnt, cand))
    names = ('S06', 'S07', 'S08')
    for nm in names:
        R[nm] = {}
    for k in range(1440):
        e = int(E[k])
        if not have:
            for nm in names:
                R[nm][('trades', e)] = (None, 'NO_FILE', e, False, '')
            continue
        miss = [c for c, cnt, cand in have if cand[k] is None]
        if len(miss) == len(have):
            for nm in names:
                R[nm][('trades', e)] = (None, 'NO_KLINES', e, False, '')
            continue
        sh = sorted((c, cand[k] - int(cnt[k])) for c, cnt, cand in have if cand[k] is not None and int(cnt[k]) < cand[k])
        fl = ','.join(sorted(['NO_FILE:%s' % c for c in nofile] + ['NO_KLINES:%s' % c for c in miss]))
        R['S06'][('trades', e)] = (len(sh), None, e, False, fl)
        R['S07'][('trades', e)] = (','.join(c for c, _ in sh) if sh else 'NONE', None, e, False, fl)
        R['S08'][('trades', e)] = (sum(x for _, x in sh), None, e, False, fl)
    return R


def body_sha16(lines):
    h = hashlib.sha256()
    for l in lines:
        h.update(l.encode() + b'\n')
    return h.hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('D'); ap.add_argument('--digest', required=True)
    ap.add_argument('--ro'); ap.add_argument('--own'); ap.add_argument('--workers', type=int, default=1)
    ap.add_argument('--t3', action='store_true'); ap.add_argument('--klines'); ap.add_argument('--l0b-root'); ap.add_argument('--t5-recorded')
    ap.add_argument('--t5-file')
    a = ap.parse_args(); D = a.D; t0 = time.time()
    import prod_STREAM_HEALTH_v5 as V5, drive_STREAM_HEALTH_day_v5 as DRV
    from l0b_write_v1 import _row
    P = V5.V4; kroot = a.klines or P.KLINES
    print('drive_STREAM_HEALTH_day_v7.py@%s; prod_STREAM_HEALTH_v5.py@%s; prod_STREAM_HEALTH_v4.py@%s; settings %s@%s; klines %s; digests %s; day %s' % (
        sha16(__file__), sha16(V5.THIS), sha16(P.THIS), os.path.basename(P.SETTINGS), sha16(P.SETTINGS), kroot, a.digest, D), flush=True)
    t1 = time.time(); out, man = V5.day_digest(D, a.digest, klines=kroot); secs_day = time.time() - t1
    h = DRV.t5_hash(out); nrows = sum(len(v) for v in out.values())
    print('DAY %s: %d rows, %d names, %.1f s, T5 hash %s' % (D, nrows, len(out), secs_day, h), flush=True)
    n4, f4 = DRV.t4(P, out, man, D)
    print('T4 %s: %d rows stamped, %d faults%s' % (D, n4, len(f4), (': ' + '; '.join(f4[:5])) if f4 else ''), flush=True)
    nd = None
    if a.t3:
        R = t3_digest(V5, DRV, D, a.digest, kroot); n3, d3, miss = DRV.compare(out, R); nd = len(d3) + miss
        print('T3 %s: %d rows compared, %d differences, %d rows only in the recompute' % (D, n3, len(d3), miss), flush=True)
        for x in d3[:25]:
            print('  ' + x)
    if a.t5_file:
        mine = sorted((_row(nm, r) for nm, rows in out.items() for r in rows), key=lambda t: (t[0], t[1], int(t[2]) if t[2] else -1))   # l0b_write_v2's order
        with gzip.open(a.t5_file, 'rt') as f:
            built = [l.rstrip('\n') for l in f]
        lines = ['\t'.join(t) for t in mine]
        print('T5 %s: built %s (sha16 %s): banner %r; body (header and rows) %s %s against mine %s %s: %s' % (
            D, a.t5_file, sha16(a.t5_file), built[0], len(built) - 1, body_sha16(built[1:]), len(lines) + 1, body_sha16([built[1]] + lines),
            'EQUAL' if built[2:] == lines else 'DIFFERENT'), flush=True)
    if a.l0b_root:
        if nd != 0 or f4:
            raise SystemExit('NOT WRITTEN: T3 %s differences, T4 %d faults' % (nd, len(f4)))
        from l0b_write_v2 import write_day_file
        info = write_day_file(D, 'STREAM_HEALTH', V5.THIS, out, seconds=secs_day, t5_hash=h, t5_recorded=a.t5_recorded, root=a.l0b_root)
        print('L0B %s' % json.dumps(info, sort_keys=True), flush=True)
    print('DONE %s in %.1f s' % (D, time.time() - t0))


if __name__ == '__main__':
    main()
