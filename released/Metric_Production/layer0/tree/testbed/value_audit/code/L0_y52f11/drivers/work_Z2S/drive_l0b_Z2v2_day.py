# drive_l0b_Z2v2_day.py (Z2S for the JUDGE, 5 Oct 2026, board item 1m): one l0b day <D> of Z2 by edition 2 (prod_Z2_v2.py 5627b9f0aa360bb2: the
# stamp of S05, CARD_Z2_V3 rule 13), any day; DJc's drive_l0b_Z2_day.py (0f5edf6695edb972, edition 1, proven on 20 Jul and 17 Sep) with the edition,
# the packs folder name and a recorded T5 changed, nothing else.
# USE: python3 drive_l0b_Z2v2_day.py <D> [--r2] [--rec=<T5 sha16>]   (--r2: written by the same writer into WORK/r2_l0b, never into volat_l0b;
#      --rec: the T5 hash of step 3 (prove_Z2_v2.digest, job 6743); computed differs from it: nothing written, exit 3; none: NO_T5)
# CALL: out, man = A.day(D, packs=os.path.join(pk, 'news_v1')) (as edition 1's builds: no workers argument); hashed by prove_Z2_v2.digest.
# PACKS: PK's shared packs (${DATA_DRIVE}/judge_scratch/packs_l0b, read only) linked into this driver's own folder WORK/packs_Z2v2_<D>[_r2]
# (news_v1 gdelt of D-2 to D and the calendar); a pack missing there is built by the reader into that folder on the WDBLACK, never into the
# shared folder, never on the internal disk. Written only through the JUDGE's writer l0b_write_v1.write_day_file (no root unless --r2).
# PAPER F258.
import datetime, os, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
SHARED = '${DATA_DRIVE}/volat_year_20250910/packs'
WORK = '${DATA_DRIVE}/volat_year_20250910/work/work_Z2S'   # L0_y52 (LAYERS EDITS_L0_y52_v1, ARCH 11:59:43Z): the year's own work folder
sys.path.insert(0, CODE)
P_NAME = 'Z2'; WORKERS = None; EDITION = CODE + '/prod_Z2_v2.py'
READERS = (('news_v1', (2, 1, 0)),)
WHOLE = {('news_v1', 'calendar')}


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def link_packs(D, tag):
    pk = os.path.join(WORK, 'packs_Z2v2_%s%s' % (D, tag))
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
    import prod_Z2_v2 as A
    return A.day(D, packs=os.path.join(pk, 'news_v1'))


def main():
    a = sys.argv[1:]
    if not a or len(a[0]) != 8 or not a[0].isdigit() or any(x != '--r2' and not x.startswith('--rec=') for x in a[1:]):
        sys.exit('usage: drive_l0b_Z2v2_day.py <D> [--r2] [--rec=<T5 sha16>]')
    D = a[0]; r2 = '--r2' in a[1:]; rec = next((x[6:] for x in a[1:] if x.startswith('--rec=')), None) or None
    import prove_Z2_v2 as PV
    pk = link_packs(D, '_r2' if r2 else '')
    t0 = time.time(); out, man = run(D, pk); s = round(time.time() - t0, 1)
    div = 2**20 if sys.platform == 'darwin' else 2**10
    mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / div; mc = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / div
    print('DAY %s %s: %d rows, %d names, in %.1f s with %s workers; peak RSS parent %.0f MB, largest worker %.0f MB' % (
        P_NAME, D, sum(len(v) for v in out.values()), len(out), s, WORKERS, mb, mc), flush=True)
    h = PV.digest(out, man)
    verdict = 'NO_T5' if not rec else ('EQUAL' if h == rec else 'DIFFERENT')
    print('T5 %s %s: computed %s recorded %s: %s' % (P_NAME, D, h, rec, verdict), flush=True)
    if verdict == 'DIFFERENT':
        print('NOT WRITTEN: the day differs from its tested T5', flush=True); sys.exit(3)
    from l0b_write_v1 import write_day_file
    info = write_day_file(D, P_NAME, EDITION, out, seconds=s, t5_hash=h, t5_recorded=rec,
                          root=os.path.join(WORK, 'r2_l0b') if r2 else None)
    print(info, flush=True)


if __name__ == '__main__':
    main()
