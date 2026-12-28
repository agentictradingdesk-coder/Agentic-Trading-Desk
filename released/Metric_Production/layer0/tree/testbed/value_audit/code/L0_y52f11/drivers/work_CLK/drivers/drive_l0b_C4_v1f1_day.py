# drive_l0b_C4_v1f1_day.py (CLK for the JUDGE, 7 Oct 2026 14:3xZ, PAPER F258; SPEED, FOR CLK 14:05:59Z C4, as A1E's C7 driver row 139)
# = ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v1/drive_l0b_C4_day.py cdd400dcdeda3398 with ONLY: the edition's own pool path
# (workers 8) taking a FRESH POOL: one process at a time, each child one coin (maxtasksperchild=1), then replaced, so a coin's packs
# and arrays leave memory with its process; the edition prod_C4_v1.py 9540eb256ac9d200 is unchanged (no reader of C4 is touched), its
# jobs, its map (chunksize 1, results in order) and every value unchanged.
"""DJb driver for any day of the new layer 0 (l0b), producer C4 (prod_C4_v1.py 9540eb256ac9d200), PAPER F258. Written 5 Oct 2026.
From ${DATA_DRIVE}/judge_scratch/work_DBb/drive_l0b_C4.py 68fe68922cc51b33 (built 17 Sep EQUAL to its T5): the same edition and the same call, the day the first argument:
day(D, packs_new=<argument 2>, workers=8)
Hashed the prover's way (prove_C4_v2._hash: sha256 updated with repr((name, out[name])) over sorted names, [:16]); no T5 is recorded for July days: the writer's verdict is NO_T5.
Packs: VOLAT_PACKS (set by the job before python) is the shared root packs_l0b, read only: a pack is taken there when fresh; packs_new (argument 2) is the job's own folder on the WDBLACK, where a pack missing or not fresh there is built.
Usage: drive_l0b_C4_day.py <YYYYMMDD> <packs_new> [--root=<dir>] (--root: a second run writes into <dir>, to compare text_sha16)."""
import hashlib, os, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
P = 'C4'; ED = CODE + '/prod_C4_v1.py'; W = 8; FRESH = 1


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def args():
    a = [x for x in sys.argv[1:] if not x.startswith('--root=')]
    r = [x[7:] for x in sys.argv[1:] if x.startswith('--root=')]
    if not a or len(a[0]) != 8 or not a[0].isdigit() or len(a) != 1 + 1:
        raise SystemExit('usage: drive_l0b_C4_day.py <YYYYMMDD> <packs_new> [--root=<dir>]')
    return a[0], a[1:], (r[0] if r else None)


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2**20


def write(D, out, s, h, root):
    print('T5 %s %s: computed %s; no recorded T5 for this day: NO_T5' % (P, D, h), flush=True)
    from l0b_write_v1 import write_day_file
    info = write_day_file(D, P, ED, out, seconds=round(s, 1), t5_hash=h, t5_recorded=None, root=root)
    print(info, flush=True)


def hsum(out):
    h = hashlib.sha256()
    for name in sorted(out):
        h.update(repr((name, out[name])).encode())
    return h.hexdigest()[:16]


def main():
    D, rest, root = args()
    sys.path.insert(0, CODE)
    import prod_C4_v1 as A
    fresh_pool()
    pn = rest[0]
    print('edition %s@%s; day %s; packs_new %s; VOLAT_PACKS %s' % (os.path.basename(A.__file__), sha16(A.__file__), D, pn, os.environ.get('VOLAT_PACKS')), flush=True)
    t0 = time.time(); out, man = A.day(D, packs_new=pn, workers=W); s = time.time() - t0
    rows = sum(len(v) for v in out.values()); h = hsum(out)
    coins = len(set(r[0] for v in out.values() for r in v)); mb, mc = rss()
    print('DAY %s %s: %d rows, %d names, %d coins, day() %.1f s (workers %d); peak RSS parent %.0f MB, largest worker %.0f MB' % (P, D, rows, len(out), coins, s, W, mb, mc), flush=True)
    write(D, out, s, h, root)
    del out
    return 0


def fresh_pool():
    """FRESH POOL: multiprocessing.Pool(n), as the edition's own pool path calls it, gives a pool of FRESH processes in which each child
    serves ONE task (one coin) and is then replaced (maxtasksperchild=1); the edition, its jobs, its map and every value unchanged"""
    import multiprocessing
    real = multiprocessing.Pool

    def pool(processes=None, *a, **k):
        return real(FRESH, maxtasksperchild=1)
    multiprocessing.Pool = pool
    print('FRESH POOL: %d process(es) at a time, one task each (maxtasksperchild=1)' % FRESH, flush=True)


if __name__ == '__main__':
    sys.exit(main())
