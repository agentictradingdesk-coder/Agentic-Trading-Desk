#!/usr/bin/env python3
"""ll_flush_run_v2.py = v1 run 24/7 (LIVE4 6 Nov 2026, LIVE_CHANGE T4; the owner D202611060548_live, D202611061410_b4e8): no loop end at the UTC day end (minutes <= 0: forever); at the first tick of a new day the day rolls in place: yesterday's minute prices and A1.S08 stay in RAM as the day before (Pb, Ab), new day arrays start, the prices and fires kept only as far back as a reading needs; the own lines read the one-time SEED copy for days up to its last day and, after it, this tool's own rows (ll_ownday_v1) and the live layer's own sealed PRICE (lab_days_live); the roster from the release table; every start named WARM or COLD. v1 text follows.
ll_flush_run_v1.py (LIVE4 V72, 2 Nov 2026; card FREEZE_FLUSH14_V1; replay J20267251: 5,196 of 5,196 fires and 160 of 160 trades to May): FDAOIV and the flush rule live, a third process, reading published rows only (export_inputs: A1.S08, E2.S06, C4.S01; live layer export: PRICE.px). Own lines from lab_days, re-read when a new built day appears. Writes <out>/day=D/export_HH.tsv: FDAOIV.fire (value 1, every fire) and FLUSH14.enter (value = rv5_pct, the flush rule passed; setting column holds others_5m). A reading, not an order: nothing here trades.
  python3 -B ll_flush_run_v2.py <here> <lab3 with bins> <onset_band dir> <asof dir> <seed days> <inputs export> <layer export> <roster tsv> <out> <wait s> <minutes, 0 forever> <own days> <seed last day> <state dir> <live layer days>"""
import calendar, csv, datetime, os, select, sys, time
here, l3, ob, irp, lab, inp, layer, roster, out, wait_s, run_min, own_root, seed_last, state_dir, layer_days = sys.argv[1:]
sys.path[:0] = [here, l3, ob, irp]
import numpy as np
from lab3.days import Days, NotBuilt
import ll_dayroll_v2 as DR, ll_roster_v1 as RO, ll_state_v1 as STT, ll_ownday_v1 as OD
STT.guard([lab, inp, layer, roster, out, own_root, state_dir, layer_days] + [p for p in sys.path if not p.startswith(os.path.dirname(here))])
import lab3.bins as LB, onset_band_v6 as OB, i2g_rules_v1_2 as IR, ll_fdaoiv_v1 as F
now = lambda: time.time_ns() // 1000; MIN = 60_000_000; M = 1440; D = time.strftime('%Y%m%d', time.gmtime()); d0 = calendar.timegm(time.strptime(D, '%Y%m%d')) * 1_000_000; wait = int(float(wait_s) * 1e6)
coins = sorted(RO.coins(roster)); pos = {c: i for i, c in enumerate(coins)}; rd = Days(lab, 'build'); rdl = Days(layer_days, 'build')   # v2: the release's roster table; SEED copy; the live layer's own sealed days
past = OD.Past(rd, own_root, (inp,), coins, seed_last, NotBuilt)
SK = STT.start_kind([os.path.join(out, 'day=%s' % DR.shift(D, -1)), os.path.join(out, 'day=%s' % D)], now()); STT.mark(state_dir, 'flush', SK)
def shift(x, k):
    return (datetime.date(int(x[:4]), int(x[4:6]), int(x[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')
def col(code, dd):
    v = past.coin(code, dd, coins)                                      # v2: SEED up to its last day, then own rows
    if v is None:
        raise NotBuilt('%s %s: not in the seed or own rows' % (code, dd))
    v = np.asarray(v, float)
    return v[:, ::v.shape[1] // M] if v.shape[1] != M else v
def price(dd):
    o = np.full((len(coins), M), np.nan); g = (calendar.timegm(time.strptime(dd, '%Y%m%d')) + 60 * np.arange(M)) * 1_000_000; r_ = rd if past.seed(dd) else rdl   # v2: PRICE of a later day from the live layer's own sealed day
    cs = [c for c in coins if c in r_.index(dd, 'PRICE')['coins']]; off, b = LB.read_bins(r_, dd, cs)
    for i, c in enumerate(cs):
        te = np.asarray(b['te'][off[i]:off[i + 1]], np.int64); px = np.asarray(b['px'][off[i]:off[i + 1]], float)
        if len(te):
            j = np.searchsorted(te, g, side='right') - 1; o[pos[c]] = np.where(j >= 0, px[np.maximum(j, 0)], np.nan)
    return o
hist = {}
def built(dd):
    try:
        if past.seed(dd):
            rd.part_of('A1.S08', dd); rd.index(dd, 'PRICE'); return True
        rdl.index(dd, 'PRICE'); return past.have(dd)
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
fi = F.Fires(coins); fired = []; nextm = (now() // MIN + 1) * MIN; end = time.time() + float(run_min) * 60 if float(run_min) > 0 else float('inf'); firstk = (nextm - d0) // MIN   # v2: no stop at the day end
clock = DR.DayClock(D); yb = None
def roll(u):
    """the day roll in place: yesterday's minute prices and A1.S08 stay as the day before (RAM, no read), new day arrays, old prices and fires let go"""
    global D, d0, P, A, OI, V, MAP, Pb, Ab, yb, pos_
    t_ = time.perf_counter(); n_ = follow(); old = D
    Pb, Ab, yb = P, A, old
    D = DR.day_of(u); d0 = DR.d0_of(D); P = np.full((len(coins), M), np.nan); A = P.copy(); OI = P.copy(); V = P.copy(); MAP = {'A1.S08': A, 'E2.S06': OI, 'C4.S01': V}; pos_ = {}
    lim = u / 1e6 - 7200
    for c in coins:
        te, p = px[c]; j = int(np.searchsorted(te, lim)) if te else 0
        px[c] = (te[j:], p[j:])
    fired[:] = [x for x in fired if x[1] >= u // 1_000_000 - 86400]
    for dd in [dd for dd in hist if dd < DR.shift(D, -17)]:
        del hist[dd]
    past.forget(DR.shift(D, -17))
    print('ROLL flush %s -> %s, last rows %d, %.0f ms' % (old, D, n_, (time.perf_counter() - t_) * 1e3), flush=True)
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
    u = nextm; nextm += MIN
    if clock.due(u) == 'roll':
        roll(u)
    a_ = time.perf_counter(); nf = follow(); k = (u - d0) // MIN; t = u // 1_000_000
    for c in coins:
        P[pos[c], k] = px_at(c, u)
    if k % 60 == 0 and built(shift(D, -1)) and lastb != shift(D, -1):
        e_ar, e_ll, e_v, lastb, Pb, Ab = lines()                        # yesterday's table landed: the lines read 14 built days
    yok = lastb == shift(D, -1) or yb == shift(D, -1); pp = np.concatenate([Pb if yok else np.full(P.shape, np.nan), P], axis=1); aa = np.concatenate([Ab if yok else np.full(A.shape, np.nan), A], axis=1); ar, sg = F.ar15(pp[:, k - 15 + M:k + M + 1] if False else pp); ll = F.ll15(aa); j = k + M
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
