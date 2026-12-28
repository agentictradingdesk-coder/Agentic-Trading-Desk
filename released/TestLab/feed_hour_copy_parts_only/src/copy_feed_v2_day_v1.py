#!/usr/bin/env python3
"""copy_feed_v2_day_v1 (DSK, 22 Oct 2026, PAPER F258).

Copies ONE closed UTC day of the new recorder (feed_v2, root TP/forensics/_feed_ssd/feed_v2) to SEAGATE8 as one tar,
reads every member back against its source sha256, and writes a receipt. Nothing is ever deleted or written over.
Why: ARCH_FEED_V3 s3 'copies' (sealed days to SEAGATE8 each night, read back equal, DSK); until the sealer writes
sealed days, the closed live hours are the record (coordinator 16:36Z: the nightly copy must cover feed_v2).

Day D takes: live/hour=<YYYYMMDD>HH/*, sealed/day=<YYYYMMDD>/** (LIVE4 16:52:30Z), health/health_<D>.jsonl, marks/marks_<D>.tsv
and a snapshot of state/last_ids.json (LAB1 review 16:51:50Z MUST) -> feed_v2_<D>.tar.
Hour H (--hour YYYYMMDDHH, coordinator 16:51Z: a second copy of each closed hour) takes live/hour=<H>/* only -> feed_v2_hour=<H>.tar.
Its sealed files are left out (13 Dec 2026, TESTLAB): the sealed-hour and sealed-day tars keep them. An hour without a live file is refused.
--hour H --sealed-only (LAB1 17:25:33Z: the sealed hour is final) takes sealed/day=<D>/<stream>/hour=<HH>.parquet, the day MANIFEST.tsv
and SEALED_<H>.ok, only once that .ok exists -> feed_v2_sealed_hour=<H>.tar.
--day D --sealed-day (DSK 30 Oct 2026, the owner 12:52 Berlin: finished days leave the Mac once copied): takes ALL of
sealed/day=<D>/** as it is now (the late_by_* parquets and the final MANIFEST.tsv written ~01:10Z on D+1 are in no hour tar)
-> feed_v2_sealed_day=<D>.tar; refused while the day is open, without SEALED_<D>HH.ok, or if a file changed in the last 60 min.
The state file and the day MANIFEST are rewritten while the feed runs: each is read once and stored as that snapshot (never re-read).
Before writing, the target must have the copy's bytes x 1.1 free (LAB1 S1), else rc 6.
usage: copy_feed_v2_day_v1.py --src <feed_v2 root> --dst <archive dir> (--day YYYY-MM-DD [--sealed-day] | --hour YYYYMMDDHH) [--now-hour YYYYMMDDHH]
       copy_feed_v2_day_v1.py --dst <archive dir> (--day YYYY-MM-DD | --hour YYYYMMDDHH) --verdict
rc: 0 GOOD, 3 refused (no hours, or the day still open), 4 the tar already exists, 5 BAD (read back differs), 6 no room.
"""
import argparse, datetime, hashlib, io, os, shutil, sys, tarfile, time

CHUNK = 1 << 20
STATE = 'state/last_ids.json'
QUIET_S = 3600  # --sealed-day: no file of the day changed in the last 60 min


def is_snap(n):
    return n == STATE or n.endswith('/MANIFEST.tsv')


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(CHUNK), b''):
            h.update(b)
    return h.hexdigest()


def sha_stream(f):
    h = hashlib.sha256()
    for b in iter(lambda: f.read(CHUNK), b''):
        h.update(b)
    return h.hexdigest()


def members(src, day, hour=None, sealed_only=False, sealed_day=False):
    if sealed_day:
        sd = 'sealed/day=%s' % day.replace('-', '')
        root = os.path.join(src, sd)
        oks, out = [], []
        for dp, dns, fns in os.walk(root):
            dns.sort()
            for fn in sorted(fns):
                rel = os.path.relpath(os.path.join(dp, fn), src)
                out.append(rel)
                if dp == root and fn.startswith('SEALED_') and fn.endswith('.ok'):
                    oks.append(rel)
        return oks, out
    if sealed_only:
        sd = 'sealed/day=%s' % day.replace('-', '')
        ok = '%s/SEALED_%s.ok' % (sd, hour)
        if not os.path.isfile(os.path.join(src, ok)):
            return [], []
        out = []
        for dp, dns, fns in os.walk(os.path.join(src, sd)):
            dns.sort()
            if 'hour=%s.parquet' % hour[8:] in fns:
                out.append(os.path.relpath(os.path.join(dp, 'hour=%s.parquet' % hour[8:]), src))
        out.sort()
        if os.path.isfile(os.path.join(src, sd, 'MANIFEST.tsv')):
            out.append(sd + '/MANIFEST.tsv')
        return [ok], out + [ok]
    pre = hour if hour else day.replace('-', '')
    live = os.path.join(src, 'live')
    hours = sorted(d for d in (os.listdir(live) if os.path.isdir(live) else [])
                   if d.startswith('hour=' + pre) and len(d) == len('hour=') + 10)
    out = []
    for h in hours:
        for fn in sorted(os.listdir(os.path.join(live, h))):
            if os.path.isfile(os.path.join(live, h, fn)):
                out.append('live/%s/%s' % (h, fn))
    sealed = os.path.join(src, 'sealed', 'day=' + day.replace('-', ''))
    for dp, dns, fns in (() if hour else os.walk(sealed)):
        dns.sort()
        for fn in sorted(fns):
            rel = os.path.relpath(os.path.join(dp, fn), src)
            out.append(rel)
    if not hour:
        for extra in ('health/health_%s.jsonl' % day, 'marks/marks_%s.tsv' % day, STATE):
            if os.path.isfile(os.path.join(src, extra)):
                out.append(extra)
    return hours, out


def names(dst, day, hour=None, sealed_only=False, sealed_day=False):
    if sealed_day:
        tar = os.path.join(dst, 'feed_v2_sealed_day=%s.tar' % day.replace('-', ''))
        return tar, tar + '.sha256.tsv'
    pre = 'feed_v2_sealed_hour=' if sealed_only else 'feed_v2_hour='
    tar = os.path.join(dst, pre + '%s.tar' % hour if hour else 'feed_v2_%s.tar' % day)
    return tar, tar + '.sha256.tsv'


def readback(tar, want):
    got = {}
    with tarfile.open(tar) as t:
        for m in t.getmembers():
            got[m.name] = sha_stream(t.extractfile(m))
    bad = [n for n in want if got.get(n) != want[n]] + [n for n in got if n not in want]
    return bad


def copy(src, dst, day, now_hour, hour=None, sealed_only=False, sealed_day=False):
    key = hour if hour else day.replace('-', '')
    if now_hour[:len(key)] <= key:
        print('REFUSED OPEN: %s is not closed (now hour %s)' % (hour or day, now_hour))
        return 3
    hours, mem = members(src, day, hour, sealed_only, sealed_day)
    if sealed_day:
        if not hours:
            print('REFUSED NOT SEALED: no SEALED_%sHH.ok under %s' % (key, src))
            return 3
        young = [n for n in mem if time.time() - os.path.getmtime(os.path.join(src, n)) < QUIET_S]
        if young:
            print('REFUSED CHANGING: %s changed in the last 60 min' % young[0])
            return 3
    if sealed_only and not hours:
        print('REFUSED NOT SEALED: no SEALED_%s.ok under %s' % (hour, src))
        return 3
    if not hours or (hour and not mem):
        print('REFUSED NO HOURS: no live/hour=%s under %s' % (hour or key + 'HH', src))
        return 3
    tar, rec = names(dst, day, hour, sealed_only, sealed_day)
    if os.path.exists(tar) or os.path.exists(rec):
        print('REFUSED EXISTS: %s (never written over)' % tar)
        return 4
    snap = {}
    for n in mem:
        if is_snap(n):
            with open(os.path.join(src, n), 'rb') as f:
                snap[n] = f.read()
    want = {n: (hashlib.sha256(snap[n]).hexdigest() if n in snap else sha_file(os.path.join(src, n))) for n in mem}
    size = {n: (len(snap[n]) if n in snap else os.path.getsize(os.path.join(src, n))) for n in mem}
    free = shutil.disk_usage(dst).free
    if free < sum(size.values()) * 1.1:
        print('REFUSED NO ROOM: %d bytes free on %s, need %d x 1.1' % (free, dst, sum(size.values())))
        return 6
    tmp = '%s.tmp_%d' % (tar, os.getpid())
    with open(tmp, 'xb') as f:
        with tarfile.open(fileobj=f, mode='w', format=tarfile.PAX_FORMAT) as t:
            for n in mem:
                if n in snap:
                    ti = t.gettarinfo(os.path.join(src, n), arcname=n)
                    ti.size = len(snap[n])
                    t.addfile(ti, io.BytesIO(snap[n]))
                else:
                    t.add(os.path.join(src, n), arcname=n, recursive=False)
        f.flush()
        os.fsync(f.fileno())
    bad = readback(tmp, want)
    # the source read again: a file that changed while copying makes the copy BAD
    bad += [n for n in mem if n not in snap and n not in bad and sha_file(os.path.join(src, n)) != want[n]]
    if bad:
        print('BAD %d of %d differ, first %s; kept aside as %s' % (len(bad), len(mem), bad[0], tmp))
        return 5
    tsha = sha_file(tmp)
    rtmp = '%s.tmp_%d' % (rec, os.getpid())
    with open(rtmp, 'x') as f:
        f.write('# copy_feed_v2_day_v1 %s src %s hours %d utc %s\n' % (
            hour or day, src, len(hours), datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')))
        for n in mem:
            f.write('%s\t%d\t%s\n' % (n, size[n], want[n]))
        f.write('# tar_sha256\t%s\n' % tsha)
    if os.path.exists(tar) or os.path.exists(rec):
        print('REFUSED EXISTS late: %s; copy kept as %s' % (tar, tmp))
        return 4
    os.rename(tmp, tar)
    os.rename(rtmp, rec)
    total = sum(size.values())
    print('GOOD %d EQUAL %s hours %d bytes %d tar %s sha16 %s' % (len(mem), hour or day, len(hours), total, tar, tsha[:16]))
    return 0


def verdict(dst, day, hour=None, sealed_only=False, sealed_day=False):
    tar, rec = names(dst, day, hour, sealed_only, sealed_day)
    if not (os.path.isfile(tar) and os.path.isfile(rec)):
        print('BAD missing %s or its receipt' % tar)
        return 5
    want, tsha = {}, None
    for r in open(rec).read().splitlines():
        if r.startswith('# tar_sha256\t'):
            tsha = r.split('\t')[1]
        elif r and not r.startswith('#'):
            n, _, h = r.split('\t')
            want[n] = h
    try:
        bad = readback(tar, want)
    except (tarfile.TarError, OSError) as e:
        print('BAD unreadable %s: %s' % (tar, e))
        return 5
    if sha_file(tar) != tsha:
        bad.append('<tar sha256>')
    if bad:
        print('BAD %d differ, first %s' % (len(bad), bad[0]))
        return 5
    print('GOOD %d EQUAL %s tar %s sha16 %s' % (len(want), hour or day, tar, tsha[:16]))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--src')
    ap.add_argument('--dst', required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--day')
    g.add_argument('--hour')
    ap.add_argument('--now-hour', default=datetime.datetime.utcnow().strftime('%Y%m%d%H'))
    ap.add_argument('--verdict', action='store_true')
    ap.add_argument('--sealed-only', action='store_true')
    ap.add_argument('--sealed-day', action='store_true')
    a = ap.parse_args(argv)
    if a.sealed_only and not a.hour:
        ap.error('--sealed-only needs --hour')
    if a.sealed_day and not a.day:
        ap.error('--sealed-day needs --day')
    if a.hour:
        datetime.datetime.strptime(a.hour, '%Y%m%d%H')
        day = '%s-%s-%s' % (a.hour[:4], a.hour[4:6], a.hour[6:8])
    else:
        datetime.date.fromisoformat(a.day)
        day = a.day
    if a.verdict:
        return verdict(a.dst, day, a.hour, a.sealed_only, a.sealed_day)
    if not a.src:
        ap.error('--src is needed to copy')
    return copy(a.src, a.dst, day, a.now_hour, a.hour, a.sealed_only, a.sealed_day)


if __name__ == '__main__':
    sys.exit(main())
