#!/usr/bin/env python3
# A1E (6 Oct 2026, board gE; FOR A1E 21:42:06Z, FOR ALL 21:41:50Z): work_A1E/build/drive_l0b_A5v2_day.py e12992135f518ae4 with ONLY the editions prod_A5_v2 -> prod_A5_v3 and prove_A5_v1 -> prove_A5_v2 (both with A1 through code/edition_loader_v1.py); WORK unchanged. PAPER F258. EDITION 2 FOLLOWS.
# A1E (6 Oct 2026, board 2f; the JUDGE FOR A1E 15:13:48Z (2)): ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v2/drive_l0b_A5_day_v2.py a49eb1f522282fc9 with ONLY the edition names changed: prod_A5_v1 -> prod_A5_v2 (EDITION and the import); WORK unchanged (work_DB2/links, the folder day_build_v32 line 393 records). The build copy for the register. PAPER F258.
# DB2 (5 Oct 2026, 14:2xZ): ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v1/drive_l0b_A5_day_v2.py e2f8e586ea784a70 with NEEDS widened to registers/L0B_READER_MAP_V1.tsv (the days the producer reads; 17 Jul job 6641: this driver's reader built 50 liquidations_v6 packs of a day from the raw files, the shared ones were there). PAPER F258.
# DB2 (the JUDGE lane, 5 Oct 2026): ${DATA_DRIVE}/judge_scratch/work_DAYB/drivers_v1/drive_l0b_A5_day_v2.py 1c88196e2aa73204 with: WORK work_DAYB/links -> work_DB2/links. PAPER F258.
# drive_l0b_A5_day.py (DJa, the JUDGE lane, 5 Oct 2026). PAPER F258. The l0b day <D> of A5 (prod_A5_v1.py), any day: the same producer
# edition and the same call as its 17 Sep driver work_DBa/drive_l0b_A5.py (A.day(D, workers=4), the readers' default packs), the day an argument, no T5 for the day (t5_recorded None: the
# writer's verdict NO_T5), hashed the 17 Sep way (prove_A5_v1.digest(out), the prover own function).
# THE PACKS: the shared packs of PK (${DATA_DRIVE}/judge_scratch/packs_l0b, read only) through a links folder of this job
# (work_DJa/packs_<job>_A5_<D>, new: real folders, one symlink per shared pack file of the reader-days A5 reads: reader_v6 D-1 and D; trades_v1 D-1 and D);
# VOLAT_PACKS points at it before any producer module is imported (paths_v1.PACKS reads it at import); a pack missing there is built
# by the reader into the links folder (this job's own folder on the WDBLACK), never into the shared folder, never on the internal disk.
# Prints: the links, the day (rows, names, seconds), the hash, the packs this job built itself, the peak memory (this process and the
# largest worker), the writer's info. Second run of a day: --root <dir> writes there and compares text_sha16 with the first run's.
# Usage: drive_l0b_A5_day.py <YYYYMMDD> <job id> [--root <dir>]. Written by gen_drivers_v1.py from drive_template_v1.txt.
import datetime, hashlib, os, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
WORK = '${DATA_DRIVE}/volat_year_20250910/work/work_DB2/links'
SHARED = '${DATA_DRIVE}/volat_year_20250910/packs'
L0B = '${DATA_DRIVE}/volat_year_20250910/l0b'
P_NAME = 'A5'; WORKERS = 4; T5_RECORDED = None
EDITION = CODE + '/prod_A5_v3.py'
NEEDS = {'reader_v6': [-2, -1, 0], 'trades_v1': [-1, 0]}


def plus(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def make_links(D, J):
    links = os.path.join(WORK, 'packs_%s_%s_%s' % (J, P_NAME, D))
    os.makedirs(links)                                            # new folder: an existing one stops the job
    n = 0; miss = []
    for rdir, offs in sorted(NEEDS.items()):
        days = set(plus(D, k) for k in offs); seen = set()
        src = os.path.join(SHARED, rdir); os.makedirs(os.path.join(links, rdir))
        if os.path.isdir(src):
            for sub in sorted(os.listdir(src)):
                sp = os.path.join(src, sub)
                if not os.path.isdir(sp):
                    continue
                dp = os.path.join(links, rdir, sub); os.makedirs(dp)
                for f in sorted(os.listdir(sp)):
                    if f[:8] in days and f.endswith('.npz') and '.tmp' not in f:
                        os.symlink(os.path.join(sp, f), os.path.join(dp, f)); n += 1; seen.add(f[:8])
        miss += ['%s/%s' % (rdir, d) for d in sorted(days - seen)]
    return links, n, miss


def self_built(links):
    got = {}
    for dirpath, dirs, files in os.walk(links):
        for f in files:
            p = os.path.join(dirpath, f)
            if f.endswith('.npz') and not os.path.islink(p):
                k = '%s/%s' % (os.path.relpath(dirpath, links).split(os.sep)[0], f[:8]); got[k] = got.get(k, 0) + 1
    return got


def peak_mb():
    k = 1e6 if sys.platform == 'darwin' else 1e3                 # ru_maxrss: bytes on macOS, KB on Linux
    return (round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / k), round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / k))


def t5_hash(out, man):
    import prove_A5_v2 as PV
    return PV.digest(out)


def main():
    a = sys.argv[1:]
    D, J = a[0], a[1]
    root = a[a.index('--root') + 1] if '--root' in a else None
    if not (len(D) == 8 and D.isdigit() and J.isdigit()):
        print('USAGE: drive_l0b_%s_day.py <YYYYMMDD> <job id> [--root <dir>]' % P_NAME); sys.exit(2)
    t00 = time.time()
    links, n, miss = make_links(D, J)
    os.environ['VOLAT_PACKS'] = links
    print('LINKS %s %s: %d pack links in %s (%.1f s); reader-days with no shared pack: %s' % (P_NAME, D, n, links, time.time() - t00,
          ' '.join(miss) or 'none'), flush=True)
    sys.path.insert(0, CODE)
    import paths_v1 as PT
    if os.path.abspath(PT.PACKS) != os.path.abspath(links):
        print('PACKS NOT THE LINKS FOLDER: %s' % PT.PACKS, flush=True); sys.exit(6)
    import prod_A5_v3 as A
    t0 = time.time()
    out, man = A.day(D, workers=WORKERS)
    s = round(time.time() - t0, 1)
    print('DAY %s %s: %d rows, %d names, in %.1f s with %d workers' % (P_NAME, D, sum(len(v) for v in out.values()), len(out), s, WORKERS), flush=True)
    h = t5_hash(out, man)
    print('HASH %s %s: %s (prove_A5_v2.digest(out), the prover own function); no T5 recorded for this day (NO_T5)' % (P_NAME, D, h), flush=True)
    sb = self_built(links)
    print('SELF-BUILT %s %s: %d packs built by this job into its links folder%s' % (P_NAME, D, sum(sb.values()),
          (': ' + ' '.join('%s x%d' % (k, v) for k, v in sorted(sb.items()))) if sb else ''), flush=True)
    pk = peak_mb()
    print('PEAK %s %s: this process %d MB, largest worker %d MB, workers %d' % (P_NAME, D, pk[0], pk[1], WORKERS), flush=True)
    from l0b_write_v1 import write_day_file
    info = write_day_file(D, P_NAME, EDITION, out, seconds=s, t5_hash=h, t5_recorded=T5_RECORDED, root=root)
    print(info, flush=True)
    if root:
        first = os.path.join(L0B, D, 'parts', P_NAME + '.manifest.tsv')
        with open(first) as f:
            hd = f.readline().rstrip('\n').split('\t'); v = dict(zip(hd, f.readline().rstrip('\n').split('\t')))
        print('TWICE %s %s: text_sha16 first %s second %s: %s; rows %s and %s' % (P_NAME, D, v.get('text_sha16'), info['text_sha16'],
              'SAME' if v.get('text_sha16') == info['text_sha16'] else 'DIFFERENT', v.get('rows'), info['rows']), flush=True)


if __name__ == '__main__':
    main()
