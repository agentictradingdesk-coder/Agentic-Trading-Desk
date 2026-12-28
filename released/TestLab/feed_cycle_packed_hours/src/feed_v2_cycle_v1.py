#!/usr/bin/env python3
"""feed_v2_cycle_v1 (DSK, 22 Oct 2026, PAPER F258): one pass of the new recorder's hourly upkeep, run as a runner job
at DSK's 15-minute check.
  1. every hour H with SEALED_<H>.ok and no feed_v2_sealed_hour=<H>.tar: copy_feed_v2_day_v1 --hour H --sealed-only.
     (13 Dec 2026, TESTLAB) not when the hour's receipt, feed_v2_sealed_day=<D>.tar and its receipt are all there: the
     packing job removed that hour tar after it had found its files in the sealed-day tar. Such an hour is counted in
     SEALED PACKED, not in bad copies: each pass tried it again, was refused and called a good hour a bad copy.
  2. every live/hour=<H> before the current hour, with no feed_v2_hour=<H>.tar and no file changed for 10 minutes:
     copy_feed_v2_day_v1 --hour H (the depthSnapshot fsync defect, LAB1 17:25:33Z, shows as BAD and is retried).
  3. purge_feed_v2_hours_v1 --keep-hours 12 --apply (owner yes 21:20Z via the LEAD).
  4. with --second: every sealed hour tar (+ receipt) also copied to --second, read back by its tar sha (LAB1 MUST 06:48Z);
     with --marks: purge_feed_v2_sealed_v1 --keep-days 1 --apply (a sealed day leaves after LAYERS' BUILT_<D>.ok).
  5. (30 Oct, the owner 12:52 Berlin) before that purge, every sealed day at least 2 days old without feed_v2_sealed_day=<D>.tar is
     copied whole (copy_feed_v2_day_v1 --sealed-day: the late_by_* files and the final MANIFEST.tsv, written ~01:10Z on D+1,
     are in no hour tar, so without it no day could ever leave the Mac).
A BAD copy leaves its .tmp_<pid> aside on SEAGATE8 (never removed by DSK); the next pass tries again under a new name.
usage: feed_v2_cycle_v1.py --src <feed_v2 root> --dst <archive dir> [--keep-hours 12] [--no-purge]
"""
import argparse, datetime, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import copy_feed_v2_day_v1 as cp  # noqa: E402
import purge_feed_v2_hours_v1 as pg  # noqa: E402
import purge_feed_v2_sealed_v1 as psd  # noqa: E402
import shutil


def quiet(d, secs=600):
    newest = max((os.path.getmtime(os.path.join(d, f)) for f in os.listdir(d)), default=0)
    return time.time() - newest >= secs


def day_copy_due(D, now):
    """the sealed-day tar (late files and the final MANIFEST.tsv, written ~01:10Z on D+1) is made from D+1 03:00Z.
    It waited 2 whole days (D+2 00:00Z) while sealed days were kept 2 days; with keep 1 day (the owner 18 Nov 08:57 London
    'C D yes') the purge then found the final MANIFEST in no copy and kept the day (19 Nov: day 18 'MANIFEST.tsv differs')."""
    end = datetime.datetime.strptime(D, '%Y%m%d') + datetime.timedelta(days=1, hours=3)
    return datetime.datetime.strptime(now[:10], '%Y%m%d%H') >= end


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--dst', required=True)
    ap.add_argument('--keep-hours', type=int, default=12)
    ap.add_argument('--no-purge', action='store_true')
    ap.add_argument('--second')
    ap.add_argument('--marks')
    a = ap.parse_args(argv)
    now = datetime.datetime.utcnow().strftime('%Y%m%d%H')
    os.makedirs(a.dst, exist_ok=True)
    bad = 0
    # 27 Nov 2026 DSK (L42): purge first. A slow SEAGATE8 made every cycle hit the 4 h runner watchdog before the
    # purge at the end, so no Mac hour left for 17 h. The purge only removes hours whose copies already read back GOOD.
    if not a.no_purge:
        print('PURGE FIRST rc', pg.main(['--src', a.src, '--dst', a.dst, '--keep-hours', str(a.keep_hours), '--apply',
                                          '--now-hour', now]), flush=True)
    sealed_root = os.path.join(a.src, 'sealed')
    packed = 0
    for dd in sorted(os.listdir(sealed_root)) if os.path.isdir(sealed_root) else []:
        for fn in sorted(os.listdir(os.path.join(sealed_root, dd))):
            if fn.startswith('SEALED_') and fn.endswith('.ok'):
                h = fn[7:-3]
                day = '%s-%s-%s' % (h[:4], h[4:6], h[6:8])
                tar, rec = cp.names(a.dst, day, h, True)
                if os.path.exists(tar):
                    continue
                if all(os.path.exists(x) for x in (rec, *cp.names(a.dst, day, None, False, True))):
                    packed += 1
                else:
                    print('SEALED COPY', h, flush=True)
                    bad += cp.copy(a.src, a.dst, day, now, h, True) != 0
    if packed:
        print('SEALED PACKED %d hours: in the sealed-day tar' % packed, flush=True)
    live = os.path.join(a.src, 'live')
    for dn in sorted(os.listdir(live)):
        if not (dn.startswith('hour=') and len(dn) == 15) or dn[5:] >= now:
            continue
        h = dn[5:]
        day = '%s-%s-%s' % (h[:4], h[4:6], h[6:8])
        if os.path.exists(cp.names(a.dst, day, h, False)[0]):
            continue
        if not quiet(os.path.join(live, dn)):
            print('LIVE WAIT', h, '(a file changed in the last 10 min)', flush=True)
            continue
        print('LIVE COPY', h, flush=True)
        bad += cp.copy(a.src, a.dst, day, now, h, False) != 0
    if a.second and a.second != 'ONE_COPY_OWNER_OK':  # owner 25 Oct 16:54:41Z: no second copy
        os.makedirs(a.second, exist_ok=True)
        for f in sorted(os.listdir(a.dst)):
            if f.startswith('feed_v2_sealed_hour=') and f.endswith('.tar') and not os.path.exists(os.path.join(a.second, f)):
                rec = os.path.join(a.dst, f + '.sha256.tsv')
                if not os.path.exists(rec):
                    continue
                tmp = os.path.join(a.second, f + '.tmp_%d' % os.getpid())
                shutil.copyfile(os.path.join(a.dst, f), tmp)
                if cp.sha_file(tmp) == psd.tar_sha(rec):
                    shutil.copyfile(rec, os.path.join(a.second, f + '.sha256.tsv'))
                    os.rename(tmp, os.path.join(a.second, f))
                    print('SECOND COPY', f, flush=True)
                else:
                    print('BAD SECOND COPY', f, flush=True)
                    bad += 1
    rc = 0
    if not a.no_purge and a.second and a.marks:
        today = datetime.datetime.strptime(now[:8], '%Y%m%d')
        for dd in sorted(os.listdir(sealed_root)) if os.path.isdir(sealed_root) else []:
            if not (dd.startswith('day=') and len(dd) == 12):
                continue
            D = dd[4:]
            if not day_copy_due(D, now):
                continue
            day = '%s-%s-%s' % (D[:4], D[4:6], D[6:8])
            if any(os.path.exists(x) for x in cp.names(a.dst, day, None, False, True)):
                continue
            r = cp.copy(a.src, a.dst, day, now, None, False, True)
            print('SEALED DAY COPY', D, 'rc', r, flush=True)
            bad += r == 5
        # the owner 18 Nov 08:57 London 'C D yes': a sealed day leaves 1 day after LAYERS' BUILT_<D>.ok (was 2)
        psd.main(['--src', a.src, '--dst', a.dst, '--second', a.second, '--marks', a.marks, '--keep-days', '1', '--apply',
                  '--compare-days', '',  # owner 26 Oct 07:23:40Z: the recorder days go once built and copied, no compare wait
                  '--now-hour', now])
    if not a.no_purge:
        rc = pg.main(['--src', a.src, '--dst', a.dst, '--keep-hours', str(a.keep_hours), '--apply', '--now-hour', now])
    print('CYCLE END bad copies %d purge rc %d' % (bad, rc), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
