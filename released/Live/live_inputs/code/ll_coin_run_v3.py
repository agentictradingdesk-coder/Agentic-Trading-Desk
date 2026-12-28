#!/usr/bin/env python3
"""ll_coin_run_v3.py = v1 on ll_ctx_live_v2: past days' inputs held as read-only memory maps of their own bytes in $LL_MM_DIR (unset: as v1); coin and market processes map the same files, so the Mac holds them once (8 GB is key; merging the two processes was 2.6 s a minute, J20267599). v1: ll_coin_run_v1.py (LIVE4 V72, 2 Nov 2026: finish tonight; decision: a second process, so its long load and its cost never touch the main tick): CTXPROD's coin readings each minute, by its own fam_coin(minutes=[k]). Reads only rows already published: this tool's export_inputs and the live layer's export (B1.S01, S02, known about 5 s after the minute). First-known values from CTXPROD's store, last built day, not rebuilt (a walk of 417 days at each start). Writes <out>/day=D/export_HH.tsv and TICKS_HH.tsv in the export's columns.
  python3 -B ll_coin_run_v1.py <here> <context code> <lab3 parent> <lab_days> <inputs export> <layer export> <roster root> <coin store> <store's last day> <out> <wait s> <minutes>"""
import csv, os, select, sys, time
here, code, l3, lab, inp, layer, roster, store, last, out, wait_s, run_min = sys.argv[1:]
sys.path[:0] = [here, code, l3]; sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lab3.days import Days, NotBuilt
import ctxp_build_v1 as B, ctxp_kernels_v1 as K, ctxp_registry_v1 as REG, ll_ctx_live_v2 as CL
CN = B.CN; MIN = 60_000_000; now = lambda: time.time_ns() // 1000; D = time.strftime('%Y%m%d', time.gmtime()); d = int(D); d0 = int(time.mktime(time.strptime(D + ' UTC', '%Y%m%d %Z'))) * 1_000_000
import calendar
d0 = calendar.timegm(time.strptime(D, '%Y%m%d')) * 1_000_000; wait = int(float(wait_s) * 1e6)
mon = time.strftime('%Y%m%d', time.gmtime(d0 / 1e6 - time.gmtime(d0 / 1e6).tm_wday * 86400)); ro = [r['coin'] for r in csv.DictReader(l for l in open('%s/knowledge/roster/ROSTER_%s.csv' % (roster, mon)) if not l.startswith('#'))]
_cl = B.coin_list; B.coin_list = lambda src_, d_: sorted(ro) if d_ == d else _cl(src_, d_)   # today's list is the roster, fixed: a coin's first row of the day must not change the list inside the day
CL.MM_DIR = os.environ.get('LL_MM_DIR') or None; CL.LAB_ROOT = lab; CL.patch_wday(B, D); ctx = CL.CtxLive(B, K, REG, Days(lab, 'build'), NotBuilt, D, ro, (inp, layer)); src = ctx.src; codes = set(CL.COIN) | {x[0] for x in CL.ROW}; pos = {}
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
sd = Days(store, 'build'); last = int(last); src.carry = {}; cs = sorted(B.Source.roster(src, last) or [])
for kind, parts in (('cl', [p for p in CN.LEVELS if p[0] != 'c_beta']), ('cc', CN.CURVES)):
    for r, w in parts:
        v = sd.read(REG.BY_LABEL[CN.part_name(kind, r, w) + '_first_known']['code'], 'v', [last], cs)[0]
        for i, c in enumerate(cs):
            if v[i, -1] == v[i, -1]:
                src.carry[(kind, r, w, c)] = float(v[i, -1])
src.carry_day = B.day_add(d, -1)
def fh(u, name):
    day = time.strftime('%Y%m%d', time.gmtime(u / 1e6)); p = '%s/day=%s' % (out, day); os.makedirs(p, exist_ok=True)
    return open('%s/%s_%s.tsv' % (p, name, time.strftime('%H', time.gmtime(u / 1e6))), 'a')
k0 = (now() - d0) // MIN - 1; ctx.k = k0; t0 = time.time(); B.fam_coin(src, d, minutes=[k0]); print('loaded %.1f s' % (time.time() - t0), flush=True)
nextm = (now() // MIN + 1) * MIN; end = min(time.time() + float(run_min) * 60, (d0 + 86_400_000_000) / 1e6)
while time.time() < end:
    select.select([], [], [], 0.2)
    if now() < nextm + wait:
        continue
    u = nextm; nextm += MIN
    if now() > nextm:
        print('behind, skipped', u, flush=True); continue
    a = time.perf_counter(); nf = follow(); b = time.perf_counter(); k = (u - d0) // MIN; ctx.k = k; r = B.fam_coin(src, d, minutes=[k]); c_ = time.perf_counter(); coins = B.coin_list(src, d); pub = now()
    with fh(u, 'export') as f:
        for lab_, (v, why) in r.items():
            n = REG.BY_LABEL.get(lab_)
            if n is None:
                continue
            for i, cc in enumerate(coins):
                x = v[i, 0]; s = why[i, 0]
                val = ('NaN' if x == '' else x) if isinstance(x, str) else ('NaN' if x != x else repr(float(x)))
                f.write('%s\t%s\t%d\t%d\t%s\t0\t\t%s\n' % (n['code'], cc, u, pub, val, s))
    with fh(u, 'TICKS') as f:
        f.write('%d\tcoin_feed\t%d\t%.1f\t%d\n%d\tcoin\t%d\t%.1f\t%d\n' % (u, nf, (b - a) * 1e3, pub, u, len(coins), (c_ - b) * 1e3, pub))
    print('tick', u, 'feed %.0f coin %.0f write %.0f ms, publish delay %.2f s' % ((b - a) * 1e3, (c_ - b) * 1e3, (time.perf_counter() - c_) * 1e3, (now() - u) / 1e6), flush=True)
print('END', flush=True)
