#!/usr/bin/env python3
"""ll_flush_run_v1.py (LIVE4 V72, 2 Nov 2026; card FREEZE_FLUSH14_V1; replay J20267251: 5,196 of 5,196 fires and 160 of 160 trades to May): FDAOIV and the flush rule live, a third process, reading published rows only (export_inputs: A1.S08, E2.S06, C4.S01; live layer export: PRICE.px). Own lines from lab_days, re-read when a new built day appears. Writes <out>/day=D/export_HH.tsv: FDAOIV.fire (value 1, every fire) and FLUSH14.enter (value = rv5_pct, the flush rule passed; setting column holds others_5m). A reading, not an order: nothing here trades.
  python3 -B ll_flush_run_v1.py <here> <lab3 with bins> <onset_band dir> <asof dir> <lab_days> <inputs export> <layer export> <roster root> <out> <wait s> <minutes>"""
import calendar, csv, datetime, os, select, sys, time
here, l3, ob, irp, lab, inp, layer, roster, out, wait_s, run_min = sys.argv[1:]
sys.path[:0] = [here, l3, ob, irp]
import numpy as np
from lab3.days import Days
import lab3.bins as LB, onset_band_v6 as OB, i2g_rules_v1_2 as IR, ll_fdaoiv_v1 as F
now = lambda: time.time_ns() // 1000; MIN = 60_000_000; M = 1440; D = time.strftime('%Y%m%d', time.gmtime()); d0 = calendar.timegm(time.strptime(D, '%Y%m%d')) * 1_000_000; wait = int(float(wait_s) * 1e6)
mon = time.strftime('%Y%m%d', time.gmtime(d0 / 1e6 - time.gmtime(d0 / 1e6).tm_wday * 86400)); coins = sorted(r['coin'] for r in csv.DictReader(l for l in open('%s/knowledge/roster/ROSTER_%s.csv' % (roster, mon)) if not l.startswith('#'))); pos = {c: i for i, c in enumerate(coins)}; rd = Days(lab, 'build')
def shift(x, k):
    return (datetime.date(int(x[:4]), int(x[4:6]), int(x[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')
def col(code, dd):
    v = np.asarray(rd.read(code, 'v', [dd], coins)[0], float)
    return v[:, ::v.shape[1] // M] if v.shape[1] != M else v
def price(dd):
    o = np.full((len(coins), M), np.nan); g = (calendar.timegm(time.strptime(dd, '%Y%m%d')) + 60 * np.arange(M)) * 1_000_000
    cs = [c for c in coins if c in rd.index(dd, 'PRICE')['coins']]; off, b = LB.read_bins(rd, dd, cs)
    for i, c in enumerate(cs):
        te = np.asarray(b['te'][off[i]:off[i + 1]], np.int64); px = np.asarray(b['px'][off[i]:off[i + 1]], float)
        if len(te):
            j = np.searchsorted(te, g, side='right') - 1; o[pos[c]] = np.where(j >= 0, px[np.maximum(j, 0)], np.nan)
    return o
hist = {}
def built(dd):
    try:
        rd.part_of('A1.S08', dd); rd.index(dd, 'PRICE'); return True
    except Exception:
        return False
def past_day(dd):
    if dd not in hist:
        p, a, v = price(dd), col('A1.S08', dd), col('C4.S01', dd); hist[dd] = (p, a, v)
    return hist[dd]
def lines():
    """the three own lines, on the built days before D; the first of 15 back days gives the day before each its first row"""
    L = {'ar': [], 'll': [], 'v': []}; ds = [shift(D, -k) for k in range(16, 0, -1)]; ds = [x for x in ds if built(x)]; P = A = None; used = []
    for dd in ds:
        p, a, v = past_day(dd); n = (np.full(p.shape, np.nan) if P is None else P); m = (np.full(p.shape, np.nan) if A is None else A)
        ar, sg = F.ar15(np.concatenate([n, p], axis=1)); ll = F.ll15(np.concatenate([m, a], axis=1)); P, A = p, a
        L['ar'].append(ar[:, M:]); L['ll'].append(ll[:, M:]); L['v'].append(v); used.append(dd)
    print('own lines on', used[-14:] and (used[-14:][0], used[-1]), len(used), flush=True)
    return OB.edges(L['ar'], 99.0, None), OB.edges(L['ll'], 90.0, None), OB.edges(L['v'], 99.0, None), used[-1], P, A
t0 = time.time(); e_ar, e_ll, e_v, lastb, Pb, Ab = lines(); print('loaded %.1f s' % (time.time() - t0), flush=True)
P = np.full((len(coins), M), np.nan); A = P.copy(); OI = P.copy(); V = P.copy(); px = {c: ([], []) for c in coins}; pos_ = {}; MAP = {'A1.S08': A, 'E2.S06': OI, 'C4.S01': V}
def follow():
    n = 0
    for root in (inp, layer):
        for h in range(24):
            q = '%s/day=%s/export_%02d.tsv' % (root, D, h)
            if not os.path.exists(q):
                continue
            k_ = pos_.get(q, 0)
            if os.path.getsize(q) <= k_:
                continue
            with open(q) as f:
                f.seek(k_); t = f.read(); e = t.rfind('\n') + 1; pos_[q] = k_ + len(t[:e].encode())
            for l in t[:e].split('\n'):
                c = l[:l.find('\t')]
                if c == 'PRICE.px' or c in MAP:
                    a = l.split('\t'); i = pos.get(a[1])
                    if i is None or a[4] == 'NaN':
                        continue
                    n += 1
                    if c == 'PRICE.px':
                        px[a[1]][0].append(int(a[2]) / 1e6); px[a[1]][1].append(float(a[4]))
                    elif (int(a[2]) - d0) % MIN == 0 and not a[7]:
                        MAP[c][i, (int(a[2]) - d0) // MIN] = float(a[4])
    return n
def px_at(c, t_us):
    te, p = px[c]; j = np.searchsorted(te, t_us / 1e6, side='right') - 1
    return p[j] if j >= 0 and te and t_us / 1e6 - te[j] <= 60 else np.nan
print('hydrated', follow(), flush=True)
def fh(u, name):
    p = '%s/day=%s' % (out, time.strftime('%Y%m%d', time.gmtime(u / 1e6))); os.makedirs(p, exist_ok=True); q = '%s/%s_%s.tsv' % (p, name, time.strftime('%H', time.gmtime(u / 1e6))); new = not os.path.exists(q); f = open(q, 'a')
    if new and name == 'export':
        f.write('code\tcoin\tas_of_us\tknown_at_us\tvalue\tstale\tside\tsetting\n#contract_version\t1\n')    # the export's contract: the paper node follows this file
    return f
for c in coins:                                                          # today's minute prices so far
    for k in range((now() - d0) // MIN + 1):
        P[pos[c], k] = px_at(c, d0 + k * MIN)
fi = F.Fires(coins); fired = []; nextm = (now() // MIN + 1) * MIN; end = min(time.time() + float(run_min) * 60, (d0 + 86_400_000_000) / 1e6); firstk = (nextm - d0) // MIN
for dd in (shift(D, -1), D):                                            # this tool's own fires before a restart: the refractory and the flush count read them
    for h in range(24):
        q = '%s/day=%s/export_%02d.tsv' % (out, dd, h)
        if os.path.exists(q):
            with open(q) as f:
                for l in f:
                    if l.startswith('FDAOIV.fire\t'):
                        a_ = l.split('\t'); y = int(a_[2]) // 1_000_000; fired.append((a_[1], y)); fi.last[a_[1]] = y
while time.time() < end:
    select.select([], [], [], 0.2)
    if now() < nextm + wait:
        continue
    u = nextm; nextm += MIN; a_ = time.perf_counter(); nf = follow(); k = (u - d0) // MIN; t = u // 1_000_000
    for c in coins:
        P[pos[c], k] = px_at(c, u)
    if k % 60 == 0 and built(shift(D, -1)) and lastb != shift(D, -1):
        e_ar, e_ll, e_v, lastb, Pb, Ab = lines()                        # yesterday's table landed: the lines read 14 built days
    pp = np.concatenate([Pb if lastb == shift(D, -1) else np.full(P.shape, np.nan), P], axis=1); aa = np.concatenate([Ab if lastb == shift(D, -1) else np.full(A.shape, np.nan), A], axis=1); ar, sg = F.ar15(pp[:, k - 15 + M:k + M + 1] if False else pp); ll = F.ll15(aa); j = k + M
    fires = fi.step(t, ar[:, j], sg[:, j], e_ar, ll[:, j], e_ll, OI[:, k], V[:, k], e_v); b_ = time.perf_counter(); rows = []
    for c in fires:
        oth = {x for x, y in fired if t - 300 <= y < t and x != c}; te, p = px[c]; mv, rv = IR.asof_features(np.array(te), np.array(p), [t]); rv = float(np.round(rv[0], 4)); rows.append(('FDAOIV.fire', c, 1, len(oth)))
        if len(oth) >= 10 and rv >= 1.5:
            rows.append(('FLUSH14.enter', c, rv, len(oth)))
    fired += [(c, t) for c in fires]; pub = now()
    with fh(u, 'export') as f:
        for code, c, v, o in rows:
            f.write('%s\t%s\t%d\t%d\t%s\t0\t\t%d\n' % (code, c, u, pub, v, o))
    with fh(u, 'TICKS') as f:
        f.write('%d\tflush\t%d\t%.1f\t%d\n' % (u, len(fires), (time.perf_counter() - a_) * 1e3, pub))
    print('tick', u, 'rows', nf, 'fires', len(fires), 'ms %.0f' % ((time.perf_counter() - a_) * 1e3), flush=True)
print('END', flush=True)
