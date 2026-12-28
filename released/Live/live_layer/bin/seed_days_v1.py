#!/usr/bin/env python3
"""seed_days_v1.py (Live/live_layer V1.4.1, LIVE4_LL 6 Nov 2026): THE ONE COPY of the band history DAYS into an OWN store
(14:11Z take what exists, copy once; LIVE4 judge 20:0xZ: the
own band table rolls from the first night). Run ONCE by a release or install job, never by the service; the service never reads research.
What it copies, from a BUILT lab days root (research's): the parts BASE.A1, BASE.B1, BASE.B2, BASE.B3 of the asked days, only the codes
the live layer bands (ll_l4_bandtable.live_codes: A1.S01, A1.S02 and the flow producers' settings), each code's block files byte for byte
(their sha16 stay the ones the index names) and the part index with its readings cut to those codes, 'inputs' emptied (the seed has no
other part) and a 'seed_copy' record (the source by name, never a machine path: the path scan; the source index sha16, copied UTC). FORMAT.json copied. A day or part missing is named.
Then SEED_DAYS_MANIFEST.tsv: every file with its sha16 (relative path, sha16, bytes), in the store and in <home>/history/.
LIVE4 judge 23:4xZ (7 Nov): the days are NOT in the release (release and GitHub stay small): they go to an OWN store (the settings'
SEED_DAYS, e.g. livelayer_shadow/seed_days), the manifest is in the release. The copy is deterministic (no time in a copied file), so the
release job's copy is checked against the release's manifest: when <home>/history/SEED_DAYS_MANIFEST.tsv exists the new store must match
it row for row (else rc 3, named; the store is left for the record, never used: the start refuses it); when it does not exist it is written.
USE: python3 -B bin/seed_days_v1.py copy <research lab_days root> <home> <first day> <last day> <store>   (refuses if the store exists)
     python3 -B bin/seed_days_v1.py check <store> <manifest>                                           (rc 0 equal, 3 named differences)"""
import hashlib, json, os, shutil, sys, time

PARTS = ('BASE.A1', 'BASE.B1', 'BASE.B2', 'BASE.B3')


def sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def days_between(a, b):
    import datetime
    d = datetime.datetime.strptime(str(a), '%Y%m%d'); e = datetime.datetime.strptime(str(b), '%Y%m%d'); out = []
    while d <= e:
        out.append(d.strftime('%Y%m%d')); d += datetime.timedelta(days=1)
    return out


def main(a):
    if len(a) == 3 and a[0] == 'check':
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'code'))
        from ll_l0_base import check_store
        bad = check_store(a[1], a[2], skip=('SEED_DAYS_MANIFEST.tsv',))
        print('SEED DAYS CHECK %s: %s' % ('OK' if not bad else 'FAILED', '; '.join(bad) or '%s matches %s' % (a[1], a[2]))); return 3 if bad else 0
    if len(a) != 6 or a[0] != 'copy':
        print(__doc__); return 2
    src, home, d0, d1, out = os.path.abspath(a[1]), os.path.abspath(a[2]), a[3], a[4], os.path.abspath(a[5])
    sys.path.insert(0, os.path.join(home, 'code'))
    import ll_l4_bandtable as BT
    from ll_l0_base import check_store
    want = BT.live_codes()
    if os.path.exists(out):
        print('REFUSED: %s exists (the seed days are copied once)' % out); return 2
    tmp = out + '.tmp_%d' % os.getpid(); os.makedirs(tmp)
    shutil.copy2(os.path.join(src, 'FORMAT.json'), os.path.join(tmp, 'FORMAT.json'))
    stamp = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()); missing = []; n = 0
    for d in days_between(d0, d1):
        for p in PARTS:
            sp = os.path.join(src, 'day=%s' % d, p); ix = os.path.join(sp, 'index.json')
            if not os.path.isfile(ix):
                missing.append('%s/%s' % (d, p)); continue
            j = json.load(open(ix)); keep = {c: r for c, r in j['readings'].items() if c in want}
            if not keep:
                continue
            dp = os.path.join(tmp, 'day=%s' % d, p); os.makedirs(dp)
            for c, r in keep.items():
                for f in r['files']:
                    shutil.copy2(os.path.join(sp, '%s.%s.lz4' % (c, f)), os.path.join(dp, '%s.%s.lz4' % (c, f))); n += 1
            for extra in ('REASONS.txt',):
                if os.path.isfile(os.path.join(sp, extra)):
                    shutil.copy2(os.path.join(sp, extra), os.path.join(dp, extra))
            if os.path.isdir(os.path.join(sp, 'WORDS')):
                os.makedirs(os.path.join(dp, 'WORDS'))
                for c in keep:
                    w = os.path.join(sp, 'WORDS', '%s.txt' % c)
                    if os.path.isfile(w):
                        shutil.copy2(w, os.path.join(dp, 'WORDS', '%s.txt' % c))
            j['readings'] = keep; j['inputs'] = {}
            j['seed_copy'] = dict(source='%s/day=%s/%s (a BUILT lab days root; its machine path is in the copy job receipt)' % (os.path.basename(src), d, p), source_index_sha16=sha16(ix), by='bin/seed_days_v1.py (LIVE4_LL V1.4.1), copied once')
            with open(os.path.join(dp, 'index.json'), 'w') as f:
                json.dump(j, f, sort_keys=True)
    rows = []
    for dp, dn, fs in sorted(os.walk(tmp)):
        dn.sort()
        for f in sorted(fs):
            p = os.path.join(dp, f); rows.append('%s\t%s\t%d' % (os.path.relpath(p, tmp), sha16(p), os.path.getsize(p)))
    with open(os.path.join(tmp, 'SEED_DAYS_MANIFEST.tsv'), 'w') as f:
        f.write('# seed days copied once %s from %s, days %s-%s, codes %s; missing: %s\nfile\tsha16\tbytes\n' % (
            stamp, os.path.basename(src) + ' (a BUILT lab days root)', d0, d1, ','.join(sorted(want)), ','.join(missing) or 'none') + '\n'.join(rows) + '\n')
    os.rename(tmp, out)
    tot = sum(int(r.split('\t')[2]) for r in rows)
    print('SEED DAYS %s-%s: %d block files, %d files, %.1f MB, missing %s, into %s' % (d0, d1, n, len(rows), tot / 2 ** 20, missing or 'none', out))
    man = os.path.join(home, 'history', 'SEED_DAYS_MANIFEST.tsv')
    if os.path.isfile(man):
        bad = check_store(out, man, skip=('SEED_DAYS_MANIFEST.tsv',))
        print('SEED DAYS against the release manifest: %s' % ('EQUAL' if not bad else 'DIFFERENT: ' + '; '.join(bad)))
        return 3 if bad else 0
    shutil.copy2(os.path.join(out, 'SEED_DAYS_MANIFEST.tsv'), man)
    print('SEED DAYS manifest written into the release home: %s' % man)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
