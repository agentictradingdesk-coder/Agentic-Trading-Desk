"""ll_state_v1.py (LIVE4, 6 Nov 2026; LIVE_CHANGE T4 step 7): how a live_inputs process starts, named, and the open-path guard.
WARM / COLD by live_layer's rule (code/livelayer_v1_shadow_v18.py docstring: WARM when the last sign of life is within max_gap_s, 120 s,
or within planned_max_gap_s, 7,200 s, after a planned stop with a note; else COLD, named). Here the checkpoint IS the process's own
export: the transport of the values as used (live_layer v1 TRANSPORT); every value a process holds for today is re-read from it at a
start (main: ctx_hydrate, z_start, retx; coin, ctxm: follow; flush: its own fires), so a WARM start loses no minute it published.
  start_kind(ticks_dirs, now_us, max_gap_s=120, planned_max_gap_s=7200, note=None) -> dict(kind WARM|COLD, last_tick_us, down_s, why)
  mark(state_dir, proc, info) -> path of STATE_DIR/warm_up/warm_up_<proc>_<ns>.json (every start, WARM or COLD, is named)
  guard(paths, forbid) -> refuses (exit 2) a start whose settings or sys.path name a path under a forbidden root (ARCHITECTURE 6.5)
  FORBID: lab_days, research, the dev repo, playground, the Daily_Build feed union, judge work folders, GitHub, other releases' code"""
import glob, json, os, sys, time

FORBID = ('${HOME_DIR}/volat_store/lab_days/', '${DATA_DRIVE}/research/', '${HOME_DIR}/dev/TradingPlatform_repo/',
          '${DATA_DRIVE}/playground', '${DATA_DRIVE}/feed_union', '${DATA_DRIVE}/judge_scratch/work_', '${HOME_DIR}/Documents/GitHub',
          '${HOME_DIR}/volat_release/Metric_Production/', '${HOME_DIR}/volat_release/Daily_Build/', '${HOME_DIR}/volat_release/Alarm/',
          '${HOME_DIR}/volat_release/Live/feed/', '${HOME_DIR}/volat_release/Live/live_layer/')


def last_tick(ticks_dirs, before_us):
    last = None
    for d in ticks_dirs:
        for f in sorted(glob.glob(os.path.join(d, 'TICKS_*.tsv')))[-2:]:
            try:
                for l in open(f):
                    a = l.split('\t', 1)[0]
                    if a.isdigit() and int(a) < before_us and int(a) % 60_000_000 == 0:
                        last = int(a) if last is None else max(last, int(a))
            except OSError:
                pass
    return last


def start_kind(ticks_dirs, now_us, max_gap_s=120, planned_max_gap_s=7200, note=None):
    last = last_tick(ticks_dirs, now_us)
    if last is None:
        return dict(kind='COLD', last_tick_us=None, down_s=None, why='no own minute tick today or yesterday')
    down = (now_us - last) / 1e6; lim = planned_max_gap_s if note else max_gap_s
    if down <= lim:
        return dict(kind='WARM', last_tick_us=last, down_s=round(down, 1), why='own export %s s old (limit %d s%s)' % (round(down, 1), lim, ', planned' if note else ''))
    return dict(kind='COLD', last_tick_us=last, down_s=round(down, 1), why='own export %s s old, over %d s: minutes between are a gap (GAPS.tsv)' % (round(down, 1), lim))


def mark(state_dir, proc, info):
    d = os.path.join(state_dir, 'warm_up'); os.makedirs(d, exist_ok=True); ns = time.time_ns()
    p = os.path.join(d, 'warm_up_%s_%d.json' % (proc, ns)); tmp = p + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(dict(info, proc=proc, start_ns=ns, start_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(ns / 1e9))), f)
    os.replace(tmp, p)
    print('START %s %s: %s' % (proc, info.get('kind'), info.get('why')), flush=True)
    return p


def guard(paths, forbid=FORBID, what='settings'):
    bad = [p for p in paths if isinstance(p, str) and any(p.rstrip('/') + '/' == f or (p.rstrip('/') + '/').startswith(f) or p.startswith(f) for f in forbid)]
    if bad:
        print('REFUSED OUTSIDE_PATH in %s: %s' % (what, bad), file=sys.stderr, flush=True); sys.exit(2)
