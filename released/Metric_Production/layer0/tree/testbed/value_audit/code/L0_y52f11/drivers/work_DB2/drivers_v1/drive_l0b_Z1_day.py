# drive_l0b_Z1_day.py (DJc, the JUDGE lane, 5 Oct 2026): one l0b day <D> of Z1 (prod_Z1_v1.py 834a46727580e8b7), any day: the same edition and the same
# call as its 17 Sep build (work_DBd/drive_l0b_Z1.py 4c3424ef76fcf151, EQUAL to its T5), the day an argument, no T5 hash for July (NO_T5).
# USE: python3 drive_l0b_Z1_day.py <D> [--r2]    (--r2: the second run, written by the same writer into WORK/r2_l0b, never into volat_l0b)
# CALL: out, man = A.day(D, packs=os.path.join(pk, 'news_v1')) (17 Sep: day(D, packs=<its own folder>), no workers argument); only the packs folder differs, and the readers check every pack against its raw file
# PACKS: PK's shared packs (${DATA_DRIVE}/judge_scratch/packs_l0b, read only) linked into this job's own folder WORK/packs_Z1_<D>[_r2]
# (the job exports VOLAT_PACKS to that folder too): news_v1 of D-7 to D. A pack missing there is built by the reader into that folder on the
# WDBLACK, never into the shared folder, never on the internal disk. Written only through the JUDGE's writer l0b_write_v1.write_day_file. PAPER F258.
import datetime, os, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
SHARED = '${DATA_DRIVE}/volat_year_20250910/packs'
WORK = '${DATA_DRIVE}/volat_year_20250910/work/work_DB2/drivers_v1'   # L0_y52 (LAYERS EDITS_L0_y52_v1, ARCH 11:59:43Z): the year's own work folder
sys.path.insert(0, CODE)
P_NAME = 'Z1'; WORKERS = None; EDITION = CODE + '/prod_Z1_v1.py'
READERS = (('news_v1', (7, 6, 5, 4, 3, 2, 1, 0)),)
WHOLE = {('news_v1', 'calendar')}


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def link_packs(D, tag):
    pk = os.path.join(WORK, 'packs_%s_%s%s' % (P_NAME, D, tag))
    if os.path.exists(pk):
        print('PACKS %s exists (this driver made it): used as it is' % pk, flush=True); return pk
    os.makedirs(pk); n = 0; per = []
    for r, back in READERS:
        days = tuple(shift(D, -k) for k in back); m = 0; src = os.path.join(SHARED, r)
        for sub in (sorted(os.listdir(src)) if os.path.isdir(src) else []):
            sd = os.path.join(src, sub)
            if not os.path.isdir(sd):
                continue
            for f in sorted(os.listdir(sd)):
                if '.tmp' in f or not (f.startswith(days) or (r, sub) in WHOLE):
                    continue
                os.makedirs(os.path.join(pk, r, sub), exist_ok=True)
                os.symlink(os.path.join(sd, f), os.path.join(pk, r, sub, f)); m += 1
        per.append('%s %d (%s to %s)' % (r, m, days[0], days[-1])); n += m
    print('PACKS %s: %d links to the shared packs: %s' % (pk, n, '; '.join(per)), flush=True)
    return pk


def run(D, pk):
    import prod_Z1_v1 as A
    return A.day(D, packs=os.path.join(pk, 'news_v1'))


def main():
    a = sys.argv[1:]
    if not a or len(a[0]) != 8 or not a[0].isdigit() or a[1:] not in ([], ['--r2']):
        sys.exit('usage: drive_l0b_%s_day.py <D> [--r2]' % P_NAME)
    D = a[0]; r2 = a[1:] == ['--r2']
    import prove_Z1_v1 as PV
    pk = link_packs(D, '_r2' if r2 else '')
    t0 = time.time(); out, man = run(D, pk); s = round(time.time() - t0, 1)
    mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20; mc = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2**20
    print('DAY %s %s: %d rows, %d names, in %.1f s with %s workers; peak RSS parent %.0f MB, largest worker %.0f MB' % (
        P_NAME, D, sum(len(v) for v in out.values()), len(out), s, WORKERS, mb, mc), flush=True)
    h = PV.digest(out, man)
    print('T5 %s %s: computed %s recorded None: NO_T5 (no T5 hash for July)' % (P_NAME, D, h), flush=True)
    from l0b_write_v1 import write_day_file
    info = write_day_file(D, P_NAME, EDITION, out, seconds=s, t5_hash=h, t5_recorded=None,
                          root=os.path.join(WORK, 'r2_l0b') if r2 else None)
    print(info, flush=True)


if __name__ == '__main__':
    main()
