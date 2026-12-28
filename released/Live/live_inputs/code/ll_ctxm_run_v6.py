#!/usr/bin/env python3
"""ll_ctxm_run_v6.py = ll_ctxm_run_v5.py + the restart self-fill (live_inputs V0_14_1, LIVE4 27 Nov 2026; the owner: a restart fills its own missed minutes): the loop starts at the
minute after this runner's newest published row of today (ll_selffill_v1.last_published), so every minute missed while down is ticked by the
same tick lines, known late (known_at = the fill time); the "behind, skipped" rule applies only after the catch-up. Its export is written as text AND typed binary (ll_store_v1).
ll_ctxm_run_v5.py = v4 on the shared kit, WARM in seconds (LIVE4 lane KIT2, live_inputs V0_14; LIVE4 judge 22:4xZ design B): every start named by the kit's slot rule (ll_warm_v1.Warm) with its downtime row and warm-up mark; the context caches that depend only on days before today (ll_ctx_live_v4.day_part) are a SEALED-DAY part written ONCE per day by the slot child and put back at a later start of the same day, so the load does not rebuild them; today's inputs are read again from the published exports (the transport of the values as used, about 4 s), the slot (every LL_SLOT_S, 60 s, forked child) holds the clock; the day clock and the guard are the kit's. v4 text follows.
ll_ctxm_run_v4.py = v3 run 24/7 (LIVE4 6 Nov 2026, LIVE_CHANGE T4; the owner D202611060548_live "on 24/7", D202611061410_b4e8 "FULLY INDEPENDENT FROM ANY BACKTEST"): no loop end at the UTC day end (minutes <= 0: forever); at the first tick of a new day the day rolls in place (ll_ctx_live_v3.CtxLive.roll_day; follow() moves to the new day's files); the load asks a minute in 0..1439 (v3 asked -1 at 00:00:xx and crash-looped); past days from the one-time SEED copy (<lab_days> is now that copy) and this tool's own rows; the roster from the release table (ll_roster_v1); the first-known values from the one-time copy of CTXPROD's store (<coin store>); every start named WARM or COLD (ll_state_v1). v3 text follows.
ll_ctxm_run_v3.py = v1 on ll_ctx_live_v2: past days' inputs held as read-only memory maps of their own bytes in $LL_MM_DIR (unset: as v1); coin and market processes map the same files, so the Mac holds them once (8 GB is key; merging the two processes was 2.6 s a minute, J20267599). v1: ll_ctxm_run_v1.py (from ll_coin_run_v1.py) (LIVE4 V72, 2 Nov 2026: finish tonight; decision: a second process, so its long load and its cost never touch the main tick): CTXPROD's market families windows, curves, metrics13, xcurves (857 names) each minute, by its own family_at(minutes=[k]) (V0.36: 0.16 to 0.37 s a family a minute after a load, J20267431). Reads only rows already published: this tool's export_inputs and the live layer's export (B1.S01, S02, known about 5 s after the minute). First-known values from CTXPROD's store, last built day, not rebuilt (a walk of 417 days at each start). Writes <out>/day=D/export_HH.tsv and TICKS_HH.tsv in the export's columns.
  python3 -B ll_coin_run_v1.py <here> <context code> <lab3 parent> <lab_days> <inputs export> <layer export> <roster root> <coin store> <store's last day> <out> <wait s> <minutes>"""
import ll_store_v2 as ST
import csv, os, select, sys, time
here, code, l3, lab, inp, layer, roster, store, last, out, wait_s, run_min, own_root, seed_last, state_dir = sys.argv[1:]
sys.path[:0] = [here, code, l3]; sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lab3.days import Days, NotBuilt
import ctxp_build_v1 as B, ctxp_kernels_v1 as K, ctxp_registry_v1 as REG, ll_ctx_live_v4 as CL, ll_roster_v1 as RO, ll_warm_v1 as W
import lk_l0_time as DR, lk_l4_dayclock as DCK                         # V0_14: the kit's clock words and day clock (vendored)
W.guard([lab, inp, layer, roster, out, own_root, state_dir, os.environ.get('LL_MM_DIR') or ''] + [p for p in sys.path if not p.startswith(os.path.dirname(here))], os.path.join(os.path.dirname(here), 'settings', 'data', 'ROOTS.tsv'))
CN = B.CN; MIN = 60_000_000; now = lambda: time.time_ns() // 1000; D = time.strftime('%Y%m%d', time.gmtime()); d = int(D); d0 = int(time.mktime(time.strptime(D + ' UTC', '%Y%m%d %Z'))) * 1_000_000
import calendar
d0 = calendar.timegm(time.strptime(D, '%Y%m%d')) * 1_000_000; wait = int(float(wait_s) * 1e6)
ro = RO.coins(roster)                                                    # v4: the release's table, every day ( O2)
VERSION = 'LIVE_LIVE_INPUTS_V0_14 ctxm 1'; warm = W.Warm(state_dir, 'ctxm', VERSION, float(os.environ.get('LL_SLOT_S') or 60), int(os.environ.get('LL_MAX_GAP_S') or 120), int(os.environ.get('LL_PLANNED_GAP_S') or 7200))
T_START = time.time(); WST, WINFO = warm.start(time.time_ns())
if WST is not None:
    D = WST['D']; d = int(D); d0 = DR.d0_of(D)                          # V0_14 WARM: the day the slot holds (a slot of yesterday rolls at the first tick)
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
DAYP = [warm.parts.have('day', D, 'ctx')]
if WST is not None:
    t0 = time.time(); n_ = CL.put_day_part(ctx, warm.parts.get('day', D, 'ctx')); print('day part put back: %d caches %.1f s' % (n_, time.time() - t0), warm.parts.seen, flush=True)
src.live_day = None; src.live_k = None
def fh(u, name):
    day = time.strftime('%Y%m%d', time.gmtime(u / 1e6)); p = '%s/day=%s' % (out, day); os.makedirs(p, exist_ok=True)
    return ST.TeeFile('%s/%s_%s.tsv' % (p, name, time.strftime('%H', time.gmtime(u / 1e6))))   # V0_14_1: text + typed binary (ll_store_v1)
k0 = min(max(0, (now() - d0) // MIN - 1), 1439); ctx.k = k0;   # V0_14: a WARM start on a slot of yesterday stays in its day (it rolls at the first tick)
                # v4: never -1 (a start at 00:00:xx; 36 tracebacks a night in V0_12_7)
t0 = time.time()
for f_ in FAMS4:
    B.family_at(src, d, f_, [k0])
print('loaded %.1f s' % (time.time() - t0), flush=True)
nextm = (now() // MIN + 1) * MIN; end = time.time() + float(run_min) * 60 if float(run_min) > 0 else float('inf')   # v4: no stop at the day end
if WST is not None and WST.get('lastu') is not None:                     # V0_14 WARM: the minute that ended while down is ticked now (late, not a gap); older ones are gaps
    nextm = max(WST['lastu'] + MIN, now() // MIN * MIN)
clock = DCK.DayClock(D) if WST is None else WST['clock']
def roll(u):
    """the day roll in place at the first tick of a new day (as ll_coin_run_v4.roll)"""
    global D, d, d0, pos
    t_ = time.perf_counter(); n_ = follow(); old = D
    D = DR.day_of(u); d = int(D); d0 = DR.d0_of(D); gone = ctx.roll_day(d); pos = {}; src.live_day = None; src.live_k = None; CL.TODAY[0] = D
    print('ROLL ctxm %s -> %s, last rows %d, caches let go %d, %.0f ms' % (old, D, n_, gone, (time.perf_counter() - t_) * 1e3), flush=True)
def make_state():
    """V0_14: the slot (in the forked child, on its frozen copy); first the day's SEALED-DAY part, once, when not on disk yet"""
    if not DAYP[0] and not warm.parts.have('day', D, 'ctx'):
        try:
            dp_ = CL.day_part(ctx); warm.parts.put('day', D, 'ctx', dp_); print('PART day %s written, %d caches, skipped %s' % (D, len(dp_['cache']), dp_['skipped'][:5]), flush=True)
        except Exception as e_:                                          # a part never blocks the slot: named, tried again at the next write
            print('PART day %s NOT written: %r' % (D, e_), flush=True)
    return dict(D=D, lastu=LASTU[0], clock=clock)
FIRSTT = [True]; LASTU = [None if WST is None else WST.get('lastu')]
import ll_selffill_v2 as SF                                              # V0_14_1: the restart self-fill
SF_LAST = SF.last_published(out, D); SF_TO = (now() // MIN) * MIN
if SF_LAST is not None and SF_LAST >= d0 and SF_LAST + MIN < nextm:
    print('SELF-FILL %s: missed minutes %s to %s ticked now (known late)' % ('ctxm', time.strftime('%H:%M', time.gmtime((SF_LAST + MIN) / 1e6)), time.strftime('%H:%M', time.gmtime((nextm - MIN) / 1e6))), flush=True)
    nextm = SF_LAST + MIN
if SF_LAST is not None and SF_LAST >= d0 and nextm <= SF_LAST:                       # V0_14_5: never a minute this runner already published
    print('SELF-FILL floor: the loop starts at %s (minute %s already published)' % (time.strftime('%H:%M', time.gmtime((SF_LAST + MIN) / 1e6)), time.strftime('%H:%M', time.gmtime(SF_LAST / 1e6))), flush=True)
    nextm = SF_LAST + MIN
print('READY ctxm %s %.1f s after the start; first minute due %s' % (WINFO['kind'], time.time() - T_START, time.strftime('%H:%M', time.gmtime(nextm / 1e6))), flush=True)   # V0_14: the load done; the first tick follows when its minute is due
while time.time() < end:
    select.select([], [], [], 0.2)
    warm.step(time.time_ns(), make_state)
    if DAYP[0] is False and warm.slots.pid is None and warm.parts.have('day', D, 'ctx'):
        DAYP[0] = True
    if now() < nextm + wait:
        continue
    u = nextm; nextm += MIN
    for ev_ in clock.events(u):                                          # V0_14: the kit's day clock ('roll'; 'gap' days named; 'seal': none here)
        if ev_ == 'roll':
            roll(u); DAYP[0] = warm.parts.have('day', D, 'ctx')
        elif ev_ == 'gap':
            print('DAY GAP ctxm: days never held', clock.gap_days, flush=True)
    if now() > nextm and u > SF_TO:                                      # V0_14_1: never during the self-fill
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
    LASTU[0] = u
    if FIRSTT[0]:
        FIRSTT[0] = False; print('FIRST TICK ctxm %s %.1f s after the start' % (WINFO['kind'], time.time() - T_START), flush=True)
    print('tick', u, 'feed %.0f ctxm %.0f write %.0f ms, publish delay %.2f s' % ((b - a) * 1e3, (c_ - b) * 1e3, (time.perf_counter() - c_) * 1e3, (now() - u) / 1e6), flush=True)
warm.stop(); print('END slots', warm.slots.n, flush=True)
