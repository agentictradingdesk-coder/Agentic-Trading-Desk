#!/usr/bin/env python3
"""t3_recompute_TM_v3.py (the JUDGE lane, v2 on prod_TRUTH_MINUTE_v2, 5 Oct 2026). PAPER F258. T3, T4, T5 and the timed day() of TRUTH_MINUTE on a real day.
The producer: prod_TRUTH_MINUTE_v2.day(D) on fire_rows(D) (the engine CUSUM EXHAUSTION list of D-1 and D) and TRUTH_GRADE's rows (run
here on TRUTH_PATH's rows of the fires of D and of D-1's last minute). THE RECOMPUTE, written apart from the producer: the raw
layer2_fires_<day>.jsonl lines read by json (never the reader), its own validity, minute, silence and roster scans, the verdicts by fid
from TRUTH_GRADE's rows; every value, reason, known_at, stale and flag compared.  python3 t3_recompute_TM_v1.py 20260917 [workers]"""
import calendar, csv, datetime as dt, gzip, hashlib, json, os, sys, time
from decimal import Decimal
from fractions import Fraction
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
if not os.path.isdir(CODE):
    CODE = os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')
sys.path.insert(0, CODE)
US = 1_000_000; GAP = 739 * US; KNOWN = 14_400 * US
TYPES = ('CUSUM', 'CUSUM_W30', 'CUSUM_W40')
PILES = (('S01', 'S19', 'GOOD_ENTER'), ('S02', 'S19', 'GOOD_WAIT'), ('S03', 'S19', 'GOOD_SKIP'),
         ('S05', 'S38', 'GOOD_ENTER'), ('S06', 'S38', 'GOOD_WAIT'), ('S07', 'S38', 'GOOD_SKIP'))


def d0(D):
    return calendar.timegm(dt.datetime.strptime(D, '%Y%m%d').timetuple()) * US


def prev(D):
    return (dt.datetime.strptime(D, '%Y%m%d') - dt.timedelta(days=1)).strftime('%Y%m%d')


def raw_file(VA, D):
    for ext in ('.jsonl', '.jsonl.gz'):
        p = os.path.join(VA, 'db', 'data_storage', 'layer2_fires_%s%s' % (D, ext))
        if os.path.exists(p):
            return p
    return None


def read_raw(VA, D):
    """(fires, seen) of one day's raw file read by json; None when there is no file"""
    p = raw_file(VA, D)
    if p is None:
        return None
    op = gzip.open if p.endswith('.gz') else open
    fires, seen, fids = [], [], set()
    with op(p, 'rt') as fh:
        for line in fh:
            try:
                r = json.loads(line, parse_float=Decimal)
                t = int(Decimal(str(r['t'])) * US)
            except Exception:
                continue
            seen.append(t)
            ok = (dt.datetime.utcfromtimestamp(t // US).strftime('%Y%m%d') == D and isinstance(r.get('coin'), str) and r['coin']
                  and r.get('dir') in ('LONG', 'SHORT') and r.get('mode') and r.get('trigger_type') and r.get('fid'))
            fid = r.get('fid'); dup = fid in fids; fids.add(fid)
            if ok and not dup and r['trigger_type'] in TYPES and r['mode'] == 'EXHAUSTION':
                fires.append(dict(fid=str(fid), coin=r['coin'], t=t, side=-1 if r['dir'] == 'LONG' else 1))
    return fires, seen


def roster(FOR, D):
    d = dt.datetime.strptime(D, '%Y%m%d'); mon = (d - dt.timedelta(days=d.weekday())).strftime('%Y%m%d')
    p = os.path.join(FOR, 'knowledge', 'roster', 'ROSTER_%s.csv' % mon)
    if not os.path.exists(p):
        return None
    return {r['coin'] for r in csv.DictReader(x for x in open(p) if not x.startswith('#')) if r.get('coin')}


def seen_all(S, A, B):
    import bisect
    i = bisect.bisect_right(S, A) - 1
    if i < 0 or A - S[i] > GAP:
        return False
    last = S[i]
    for r in S[i + 1:]:
        if r > B:
            break
        if r - last > GAP:
            return False
        last = r
    return B - last <= GAP


def half_up(k, n):
    q = Fraction(k * 10_000, n) + Fraction(1, 2)
    return format((Decimal(q.numerator // q.denominator) / 10_000).normalize(), 'f')


def recompute(D, VA, FOR, V):
    """{(setting, side, i): (as_of, shown value, known_at, stale, reason, flags)} written apart from the producer"""
    days = {d: read_raw(VA, d) for d in (prev(D), D)}
    S = sorted(t for x in days.values() if x for t in x[1])
    F = [f for x in days.values() if x for f in x[0]]
    ro = roster(FOR, D); out = {}
    for sd in (1, -1):
        for i in range(1440):
            m = d0(D) + i * 60 * US; A = m - 60 * US
            need = [D] + ([prev(D)] if A - GAP < d0(D) else [])
            if any(days[d] is None for d in need):
                for k in range(1, 12):
                    out[('S%02d' % k, sd, i)] = (m, 'EMPTY:NO_FILE', m, False, 'NO_FILE', '')
            elif not seen_all(S, A, m):
                for k in range(1, 12):
                    out[('S%02d' % k, sd, i)] = (m, 'EMPTY:LIST_SILENT', m, True, 'LIST_SILENT', '')
            else:
                mf = sorted([f for f in F if f['side'] == sd and A <= f['t'] < m], key=lambda f: (f['t'], f['fid']))
                ka = max([f['t'] for f in mf], default=m)
                out[('S09', sd, i)] = (m, str(len(mf)), ka, False, None, '')
                out[('S10', sd, i)] = (m, str(len({f['coin'] for f in mf})), ka, False, None, '')
                out[('S11', sd, i)] = ((m, 'EMPTY:NO_ROSTER', ka, False, 'NO_ROSTER', '') if ro is None else
                                       (m, str(len([f for f in mf if f['coin'] not in ro])), ka, False, None, ''))
                for vs, cls in (('S19', 'S04'), ('S38', 'S08')):
                    sids = [p for p in PILES if p[1] == vs] + [(cls, vs, None)]
                    if not mf:
                        for sid, _, _ in sids:
                            out[(sid, sd, i)] = (m, 'EMPTY:NO_FIRE', m, False, 'NO_FIRE', '')
                        continue
                    rows = [V[f['fid']][vs] for f in mf]; kv = max(r[3] for r in rows)
                    got = [r for r in rows if r[2] is not None]
                    if not got:
                        rs = rows[0][5]
                        for sid, _, _ in sids:
                            out[(sid, sd, i)] = (kv, 'EMPTY:' + rs, kv, rs == 'FEED_HOLE', rs, '')
                        continue
                    fl = ','.join(sorted({x for r in got for x in r[6].split(',') if x}))
                    c = {p: sum(1 for r in got if r[2] == p) for p in ('GOOD_ENTER', 'GOOD_WAIT', 'GOOD_SKIP')}
                    for sid, _, pile in sids:
                        if pile:
                            out[(sid, sd, i)] = (kv, half_up(c[pile], len(got)), kv, False, None, fl)
                        else:
                            best = max(c.values())
                            w = [x for x in ('GOOD_SKIP', 'GOOD_WAIT', 'GOOD_ENTER') if c[x] == best][0]
                            out[(sid, sd, i)] = (kv, w[5:], kv, False, None, fl)
            for k in range(12, 16):
                out[('S%02d' % k, sd, i)] = (m, 'EMPTY:NOT_DEFINED', m, False, 'NOT_DEFINED', '')
    return out, F, days


def shown(v, rs):
    if v is None:
        return 'EMPTY:' + rs
    return format(v.normalize(), 'f') if isinstance(v, Decimal) else str(v)


def main():
    D = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    import paths_v1 as PT, prod_TRUTH_MINUTE_v2 as TM, prod_TRUTH_PATH_v1 as TP, prod_TRUTH_GRADE_v1 as TG, prove_TRUTH_PATH_v2 as PV
    t0 = time.time(); fires = TM.fire_rows(D); t1 = time.time()
    print('FIRES %s: %d engine EXHAUSTION fires of D-1 and D, %d rows seen, days %s (%.1f s)' % (D, len(fires['rows']), len(fires['seen']), fires['days'], t1 - t0))
    inputs = {'TRUTH_GRADE': {}}
    for d in (prev(D), D):
        sub = [f for f in fires['rows'] if TP.day_of(f['e']) == d and (d == D or f['e'] >= d0(D) - 60 * US)]
        fd = dict(fires, rows=sub); a = time.time()
        if not sub:
            inputs['TRUTH_GRADE'][d] = ({'S19': [], 'S38': []}, 'no fires'); print('TRUTH_GRADE %s: no fires' % d); continue
        pout, pman = TP.day(d, fd, packs=PV.PACKS, workers=W)
        inputs['TRUTH_GRADE'][d] = TG.day(d, fd, inputs={'TRUTH_PATH': {d: (pout, pman)}})
        print('TRUTH_PATH + TRUTH_GRADE %s: %d fires in %.1f s' % (d, len(sub), time.time() - a))
    a = time.time(); out, man = TM.day(D, fires=fires, inputs=inputs); t_day = time.time() - a
    print('DAY TRUTH_MINUTE %s: %d rows, %d names in %.2f s' % (D, sum(len(v) for v in out.values()), len(out), t_day))
    a = time.time(); out2, man2 = TM.day(D, fires=fires, inputs=inputs); t2 = time.time() - a
    h1 = hashlib.sha256(repr(sorted(out.items())).encode()).hexdigest()[:16]; h2 = hashlib.sha256(repr(sorted(out2.items())).encode()).hexdigest()[:16]
    print('T5 TRUTH_MINUTE %s: %s and %s, manifests %s: %s (the second day() %.2f s)' % (D, h1, h2, 'equal' if man == man2 else 'DIFFER', 'PASS' if h1 == h2 and man == man2 else 'FAIL', t2))
    nv = ne = nf = 0
    for name, rows in out.items():
        try:
            st = TM.stamp_rows(name, rows, man, D)
            nv += sum(1 for r in rows if r[2] is not None); ne += sum(1 for r in rows if r[2] is None)
            nf += sum(1 for r in rows if (r[2] is None) == (r[5] is None) or r[3] > r[1] or r[2] == 0 and r[5])
            nf += sum(1 for x in st if not all(k in x for k in ('name', 'value')))
        except Exception as ex:
            nf += 1; print('T4 FAULT', name, ex)
    print('T4 TRUTH_MINUTE %s: %d values and %d empties stamped, %d faults: %s' % (D, nv, ne, nf, 'PASS' if nf == 0 else 'FAIL'))
    V = TM.verdict_rows(inputs); VA = os.path.dirname(PT.FOR)
    R, F, days = recompute(D, VA, PT.FOR, V)
    print('RECOMPUTE %s: %d fires read by json, files %s' % (D, len(F), {d: (x is not None) for d, x in days.items()}))
    diff = []; cnt = {}
    for name, rows in out.items():
        for j, (k, P, v, ka, st, rs, fl) in enumerate(rows):
            sd = 1 if j < 1440 else -1; i = j % 1440
            got = (P, shown(v, rs), ka, st, rs, fl); want = R[(name, sd, i)]
            if got != want:
                diff.append((name, k, got, want))
            if name in ('S04', 'S08', 'S09'):
                cnt[(name, shown(v, rs))] = cnt.get((name, shown(v, rs)), 0) + 1
    for x in diff[:12]:
        print('DIFF', x)
    print('SCALE', sorted(cnt.items()))
    print('T3 TRUTH_MINUTE %s: %d values compared, %d differences' % (D, sum(len(v) for v in out.values()), len(diff)))


if __name__ == '__main__':
    main()
