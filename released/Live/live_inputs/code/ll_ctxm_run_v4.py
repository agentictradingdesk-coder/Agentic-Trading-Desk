#!/usr/bin/env python3
"""ll_ctxm_run_v4.py = v3 run 24/7 (LIVE4 6 Nov 2026, LIVE_CHANGE T4; the owner D202611060548_live "on 24/7", D202611061410_b4e8 "FULLY INDEPENDENT FROM ANY BACKTEST"): no loop end at the UTC day end (minutes <= 0: forever); at the first tick of a new day the day rolls in place (ll_ctx_live_v3.CtxLive.roll_day; follow() moves to the new day's files); the load asks a minute in 0..1439 (v3 asked -1 at 00:00:xx and crash-looped); past days from the one-time SEED copy (<lab_days> is now that copy) and this tool's own rows; the roster from the release table (ll_roster_v1); the first-known values from the one-time copy of CTXPROD's store (<coin store>); every start named WARM or COLD (ll_state_v1). v3 text follows.
ll_ctxm_run_v3.py = v1 on ll_ctx_live_v2: past days' inputs held as read-only memory maps of their own bytes in $LL_MM_DIR (unset: as v1); coin and market processes map the same files, so the Mac holds them once (8 GB is key; merging the two processes was 2.6 s a minute, J20267599). v1: ll_ctxm_run_v1.py (from ll_coin_run_v1.py) (LIVE4 V72, 2 Nov 2026: finish tonight; decision: a second process, so its long load and its cost never touch the main tick): CTXPROD's market families windows, curves, metrics13, xcurves (857 names) each minute, by its own family_at(minutes=[k]) (V0.36: 0.16 to 0.37 s a family a minute after a load, J20267431). Reads only rows already published: this tool's export_inputs and the live layer's export (B1.S01, S02, known about 5 s after the minute). First-known values from CTXPROD's store, last built day, not rebuilt (a walk of 417 days at each start). Writes <out>/day=D/export_HH.tsv and TICKS_HH.tsv in the export's columns.
  python3 -B ll_coin_run_v1.py <here> <context code> <lab3 parent> <lab_days> <inputs export> <layer export> <roster root> <coin store> <store's last day> <out> <wait s> <minutes>"""
import csv, os, select, sys, time
here, code, l3, lab, inp, layer, roster, store, last, out, wait_s, run_min, own_root, seed_last, state_dir = sys.argv[1:]
sys.path[:0] = [here, code, l3]; sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lab3.days import Days, NotBuilt
import ctxp_build_v1 as B, ctxp_kernels_v1 as K, ctxp_registry_v1 as REG, ll_ctx_live_v3 as CL, ll_dayroll_v2 as DR, ll_roster_v1 as RO, ll_state_v1 as STT
STT.guard([lab, inp, layer, roster, out, own_root, state_dir, os.environ.get('LL_MM_DIR') or ''] + [p for p in sys.path if not p.startswith(os.path.dirname(here))])
CN = B.CN; MIN = 60_000_000; now = lambda: time.time_ns() // 1000; D = time.strftime('%Y%m%d', time.gmtime()); d = int(D); d0 = int(time.mktime(time.strptime(D + ' UTC', '%Y%m%d %Z'))) * 1_000_000
import calendar
d0 = calendar.timegm(time.strptime(D, '%Y%m%d')) * 1_000_000; wait = int(float(wait_s) * 1e6)
ro = RO.coins(roster)                                                    # v4: the release's table, every day ( O2)
SK = STT.start_kind([os.path.join(out, 'day=%s' % DR.shift(D, -1)), os.path.join(out, 'day=%s' % D)], now()); STT.mark(state_dir, 'ctxm', SK)
CL.MM_DIR = os.environ.get('LL_MM_DIR') or None; CL.LAB_ROOT = lab; CL.SEED_LAST = seed_last; CL.OWN_ROOT = own_root; CL.patch_wday(B, D); ctx = CL.CtxLive(B, K, REG, Days(lab, 'build'), NotBuilt, D, ro, (inp, layer), narrow=False); FAMS4 = ('windows', 'curves', 'metrics13', 'xcurves'); src = ctx.src; codes = set(CL.COIN) | {x[0] for x in CL.ROW}; pos = {}
def follow():
    n = 0
    for root in (inp, layer):
        for h in range(24):
            q = '%s/day=%s/export_%02d.tsv' % (root, D, h)
            if not os.path.exists(q):
                continue
            k_ = pos.get(q, 0)
            if os.path.getsize(q) <= k_:
                continue
            with open(q) as f:
                f.seek(k_); t = f.read(); e = t.rfind('\n') + 1; pos[q] = k_ + len(t[:e].encode())
            for l in t[:e].split('\n'):
                c = l[:l.find('\t')]
                if c in codes:
                    a = l.split('\t')
                    if len(a) > 7 and (int(a[2]) - d0) % MIN == 0:
                        ctx.put(c, a[1], (int(a[2]) - d0) // MIN, None if a[4] == 'NaN' else a[4], not a[7]); n += 1
    return n
t0 = time.time(); print('hydrated', follow(), '%.1f s' % (time.time() - t0), flush=True)
src.live_day = None; src.live_k = None
def fh(u, name):
    day = time.strftime('%Y%m%d', time.gmtime(u / 1e6)); p = '%s/day=%s' % (out, day); os.makedirs(p, exist_ok=True)
    return open('%s/%s_%s.tsv' % (p, name, time.strftime('%H', time.gmtime(u / 1e6))), 'a')
k0 = max(0, (now() - d0) // MIN - 1); ctx.k = k0;                # v4: never -1 (a start at 00:00:xx; 36 tracebacks a night in V0_12_7)
t0 = time.time()
for f_ in FAMS4:
    B.family_at(src, d, f_, [k0])
print('loaded %.1f s' % (time.time() - t0), flush=True)
nextm = (now() // MIN + 1) * MIN; end = time.time() + float(run_min) * 60 if float(run_min) > 0 else float('inf')   # v4: no stop at the day end
clock = DR.DayClock(D)
def roll(u):
    """the day roll in place at the first tick of a new day (as ll_coin_run_v4.roll)"""
    global D, d, d0, pos
    t_ = time.perf_counter(); n_ = follow(); old = D
    D = DR.day_of(u); d = int(D); d0 = DR.d0_of(D); gone = ctx.roll_day(d); pos = {}; src.live_day = None; src.live_k = None; CL.TODAY[0] = D
    print('ROLL ctxm %s -> %s, last rows %d, caches let go %d, %.0f ms' % (old, D, n_, gone, (time.perf_counter() - t_) * 1e3), flush=True)
while time.time() < end:
    select.select([], [], [], 0.2)
    if now() < nextm + wait:
        continue
    u = nextm; nextm += MIN
    if clock.due(u) == 'roll':
        roll(u)
    if now() > nextm:
        print('behind, skipped', u, flush=True); continue
    a = time.perf_counter(); nf = follow(); b = time.perf_counter(); k = (u - d0) // MIN; ctx.k = k; r = {}
    for f_ in FAMS4:
        r.update(B.family_at(src, d, f_, [k]))
    c_ = time.perf_counter(); pub = now()
    with fh(u, 'export') as f:
        for lab_, (v, why) in r.items():
            n = REG.BY_LABEL.get(lab_)
            if n is None:
                continue
            x = v[0]; s = why[0]
            val = ('NaN' if x == '' else x) if isinstance(x, str) else ('NaN' if x != x else repr(float(x)))
            f.write('%s\tMARKET\t%d\t%d\t%s\t0\t\t%s\n' % (n['code'], u, pub, val, s))
    with fh(u, 'TICKS') as f:
        f.write('%d\tctxm_feed\t%d\t%.1f\t%d\n%d\tctxm\t%d\t%.1f\t%d\n' % (u, nf, (b - a) * 1e3, pub, u, len(r), (c_ - b) * 1e3, pub))
    print('tick', u, 'feed %.0f ctxm %.0f write %.0f ms, publish delay %.2f s' % ((b - a) * 1e3, (c_ - b) * 1e3, (time.perf_counter() - c_) * 1e3, (now() - u) / 1e6), flush=True)
print('END', flush=True)
