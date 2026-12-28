# drive_l0b_Z3_v3_day.py (BED for the JUDGE, 8 Oct 2026, PAPER F258; the JUDGE 20:11:48Z (2): the owner's rule, one computation per quantity;
# DAY_BUILD_PROCESS_V15 1.9 R2 and R3: a part never recomputes an upstream inside itself) = work_ARC/im_ed/drivers/drive_l0b_Z3_v2_day.py
# 06333ac0fc736dc5 with ONLY: Z3 READS E1's day: E1's S03 rows of D come from E1's built day file <root>/<D>/E1.tsv.gz by load_l0b(D, 'E1',
# {'S03'}) (the lines of work_JUDGE/health8/drive_l0b_HEALTH_v10_day.py 98ad477681d861e8 that read a built day: L0B, l0b_value(), load_l0b(),
# copied verbatim), passed to prod_Z3_v2.day as e1=(rows, manifest), the manifest being E1's day file and its sha16 (T5's digest takes it);
# <root> is --l0b-root=<root> (the row's argv '{D} --l0b-root={ROOT}', the builder's write root, as HEALTH's driver since its v7), else the
# writer's roots; no E1.day() here (the row needs E1); no pack linked (only E1 read packs: SHARED, READERS, WHOLE, shift() and link_packs()
# dropped); WORKERS 1 (prod_Z3_v2.day runs no worker when e1 is given). Z3's rows byte for byte as v2's (work_BED/bed_z3_v3_unit_v1.py).
# USE: python3 drive_l0b_Z3_v3_day.py <D> [--r2] [--l0b-root=<root>]    (--r2 as v2: written into WORK/r2_l0b). EDITION 2 FOLLOWS.
# drive_l0b_Z3_v2_day.py (ARC for the JUDGE, 6 Oct 2026, board im; FOR ARC 20:08:44Z (2) (3), 21:01:05Z (2)): = work_DB2/drivers_v1/drive_l0b_Z3_day.py
# 1d2a8d169f6f5850 with ONLY: the edition prod_Z3_v2.py (Z3 v1 with E1 through code/edition_loader_v1.py); E1 of D through the same loader (the
# edition in force, never prod_E1_v1 by name); the T5 digest computed here by the same lines as prove_Z3_v1.digest and canon (3f669019607363a3,
# which imports prod_E1_v1 and so may not be loaded by a build member, the import guard). Everything else unchanged. EDITION 1 FOLLOWS.
# drive_l0b_Z3_day.py (DJc, the JUDGE lane, 5 Oct 2026): one l0b day <D> of Z3 (prod_Z3_v1.py 4e40ca9e6082c17b), any day: the same edition and the same
# call as its 17 Sep build (work_DBd/drive_l0b_Z3.py dc0cdc9b0f2db535, EQUAL to its T5), the day an argument, no T5 hash for July (NO_T5).
# USE: python3 drive_l0b_Z3_day.py <D> [--r2]    (--r2: the second run, written by the same writer into WORK/r2_l0b, never into volat_l0b)
# CALL: out, man = A.day(D, packs=pk, workers=WORKERS, e1=e1) (17 Sep: E1 day(D, packs, workers=8) then day(D, packs, workers=8, e1=e1)); only the packs folder differs, and the readers check every pack against its raw file
# PACKS: PK's shared packs (${DATA_DRIVE}/judge_scratch/packs_l0b, read only) linked into this job's own folder WORK/packs_Z3_<D>[_r2]
# (the job exports VOLAT_PACKS to that folder too): derivative_ticker_v2 of D-1 to D; hl_derivative_ticker_v1 of D-22 to D. A pack missing there is built by the reader into that folder on the
# WDBLACK, never into the shared folder, never on the internal disk. Written only through the JUDGE's writer l0b_write_v1.write_day_file. PAPER F258.
import datetime, os, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
WORK = '${DATA_DRIVE}/volat_year_20250910/work/work_BED'   # L0_y52 (LAYERS EDITS_L0_y52_v1, ARCH 11:59:43Z): the year's own work folder
sys.path.insert(0, CODE)
P_NAME = 'Z3'; WORKERS = 1; EDITION = CODE + '/prod_Z3_v2.py'


# ---- the lines of work_JUDGE/health8/drive_l0b_HEALTH_v10_day.py 98ad477681d861e8 that read a built l0b day (its lines 38, 39, 43
# and 69 to 105; prove_HEALTH_v5.py 4618dd66c8b23d2e's l0b_value() and load_l0b()), copied verbatim ----
import gzip, hashlib, re
from decimal import Decimal
L0B = ['${DATA_DRIVE}/volat_year_20250910/l0b', os.path.expanduser('~/mnt/WDBLACK/volat_l0b')]


def l0b_value(x):
    """edition 4: a value of the l0b writer's form back (code/l0b_write_v1.py): '' empty; an integer as written; a float (its repr) read
    exact as a Decimal; anything else a word (a word is never 0, card rule 18)"""
    if x == '':
        return None
    if re.match(r'^-?\d+$', x):
        return int(x)
    try:
        return Decimal(x)
    except ArithmeticError:
        return x


def load_l0b(D, P, names):
    """edition 4: P's built rows of D from the l0b store (<root>/<D>/<P>.tsv.gz), the names of P's settings only, never day(): ((rows, the
    manifest text: the file and its sha16), the folder)"""
    p = next((os.path.join(r, D, '%s.tsv.gz' % P) for r in L0B if os.path.exists(os.path.join(r, D, '%s.tsv.gz' % P))), None)
    if p is None:
        raise SystemExit('no l0b file of %s %s' % (P, D))
    t = time.time(); out = {}; h = hashlib.sha256()
    with open(p, 'rb') as fb:
        for chunk in iter(lambda: fb.read(1 << 20), b''):
            h.update(chunk)
    with gzip.open(p, 'rt', encoding='utf-8') as f:
        banner = f.readline().rstrip('\n'); head = f.readline().rstrip('\n').split('\t')
        if head != ['name', 'coin', 'as_of_us', 'value', 'known_at_us', 'stale', 'empty_reason', 'flags']:
            raise SystemExit('%s: not the l0b writer form: %s' % (p, head))
        for line in f:
            nm, coin, asof, val, ka, st, rs, fl = line.rstrip('\n').split('\t')
            if nm not in names:
                continue
            if not asof:
                raise SystemExit('%s: a row of %s %s without as_of: refused' % (p, nm, coin))
            out.setdefault(nm, []).append((coin, int(asof), l0b_value(val), int(ka) if ka else None, st == '1', rs or None, fl))
    print('LOADED %s (%.1f s, sha16 %s): %s; %d names, %d rows' % (p, time.time() - t, h.hexdigest()[:16], banner, len(out), sum(len(v) for v in out.values())), flush=True)
    return (out, '%s\t%s\n' % (p, h.hexdigest()[:16])), os.path.dirname(p)
# ---- end of the copied lines ----


def canon(x):
    """prove_Z3_v1.canon, the same lines"""
    from decimal import Decimal
    if isinstance(x, Decimal):
        s = format(x.normalize(), 'f')
        return '0' if s in ('-0', '0') else s
    return str(x)


def digest(out, man):
    """prove_Z3_v1.digest, the same lines (T5)"""
    import hashlib
    h = hashlib.sha256(man.encode())
    for name in sorted(out):
        for r in out[name]:
            h.update(repr((name, r[0], r[1], canon(r[2]) if r[2] is not None else None, r[3], r[4], r[5], r[6])).encode())
    return h.hexdigest()[:16]


def run(D):
    import prod_Z3_v2 as A
    t0 = time.time(); e1, where = load_l0b(D, 'E1', {'S03'})                                 # edition 3: E1's day READ, never run here
    print('INPUTS Z3 %s: E1 S03 from E1\'s day file in %s, %.1f s, %d rows; no E1.day() here (the row needs E1)' % (
        D, where, time.time() - t0, sum(len(v) for v in e1[0].values())), flush=True)
    return A.day(D, workers=WORKERS, e1=e1)


def main():
    a = sys.argv[1:]
    lr = [x[11:] for x in a[1:] if x.startswith('--l0b-root=')]                             # edition 3: the build's l0b root ({ROOT})
    if not a or len(a[0]) != 8 or not a[0].isdigit() or [x for x in a[1:] if not x.startswith('--l0b-root=')] not in ([], ['--r2']) or len(lr) > 1 or '' in lr:
        sys.exit('usage: drive_l0b_%s_v3_day.py <D> [--r2] [--l0b-root=<root>]' % P_NAME)
    D = a[0]; r2 = '--r2' in a[1:]
    global L0B
    if lr:
        if not os.path.isdir(os.path.join(lr[0], D)):
            sys.exit('STOP: no day folder %s under the l0b root %s' % (D, lr[0]))
        L0B = [lr[0]]
    print('L0B ROOTS %s' % L0B, flush=True)
    t0 = time.time(); out, man = run(D); s = round(time.time() - t0, 1)
    mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20; mc = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2**20
    print('DAY %s %s: %d rows, %d names, in %.1f s with %s workers; peak RSS parent %.0f MB, largest worker %.0f MB' % (
        P_NAME, D, sum(len(v) for v in out.values()), len(out), s, WORKERS, mb, mc), flush=True)
    h = digest(out, man)
    print('T5 %s %s: computed %s recorded None: NO_T5 (no T5 hash for July)' % (P_NAME, D, h), flush=True)
    from l0b_write_v1 import write_day_file
    info = write_day_file(D, P_NAME, EDITION, out, seconds=s, t5_hash=h, t5_recorded=None,
                          root=os.path.join(WORK, 'r2_l0b') if r2 else None)
    print(info, flush=True)


if __name__ == '__main__':
    main()
