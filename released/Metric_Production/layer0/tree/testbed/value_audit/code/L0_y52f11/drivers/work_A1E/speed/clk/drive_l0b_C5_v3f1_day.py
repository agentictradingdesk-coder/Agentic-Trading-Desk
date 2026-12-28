# drive_l0b_C5_v3f1_day.py (A1E for the JUDGE, 7 Oct 2026 14:0xZ, PAPER F258; SPEED, FOR A1E 13:23:53Z (2): to 6 GB at most) = drive_l0b_C5_v3w1_day.py 8676e97b91e152dd with ONLY: the edition's own pool path (workers 2) with a FRESH POOL: one process at a time, each serving one coin and then replaced (maxtasksperchild=1), so a coin's packs and arrays leave memory with its process; the values do not depend on the workers (the pool keeps the order).
"""drive_l0b_C5_v3_day.py (ARC for the JUDGE, 6 Oct 2026, board im; FOR ARC 20:08:44Z (2) (3), 21:01:05Z (2)) = work_P1A/drive_l0b_C5_v2_day.py
26acd230cf1d18b3 with ONLY the edition prod_C5_v3.py (C5 v2 with C1 through code/edition_loader_v1.py). EDITION 1 FOLLOWS.
drive_l0b_C5_v2_day.py (P1A, 5 Oct 2026): work_DJb/drive_l0b_C5_day.py 41155fd293e590d2 with the edition prod_C5_v2.py on prod_C1_v2.py (CARD_C5_V4, the
owner's ruling 5). From: DJb driver for any day of the new layer 0 (l0b), producer C5 (prod_C5_v1.py 6c33aea7bb2206cd on C1 at the points from prod_C1_v1.py e06d875acb82843a), PAPER F258. Written 5 Oct 2026.
From ${DATA_DRIVE}/judge_scratch/work_DBb/drive_l0b_C5.py 760eb59f3418f21f (built 17 Sep EQUAL to its T5): the same edition and the same call, the day the first argument:
ends, pts = C5.points_of_day(D); c1 = C5.c1_points(pts, D, workers=8) computed inside this job; out, man = C5.day(D, c1=c1); the seconds are C5.day() (C1 at the points beside them)
Hashed the prover's way (prove_C5_v1.t45: sha256 of repr(sorted((k, [tuple(str(x) for x in r) for r in v])))[:16]); no T5 is recorded for July days: the writer's verdict is NO_T5.
Packs: VOLAT_PACKS (set by the job before python) is the job's own folder of links to the shared packs (packs_l0b, read only) of book_ticker_v2 and quotes_v2 of D-2 to D; a pack missing there is built by the reader into that folder, never into the shared one.
Usage: drive_l0b_C5_day.py <YYYYMMDD> [--root=<dir>] (--root: a second run writes into <dir>, to compare text_sha16)."""
import hashlib, os, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
P = 'C5'; ED = CODE + '/prod_C5_v3.py'; W = 2; FRESH = 1


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def args():
    a = [x for x in sys.argv[1:] if not x.startswith('--root=')]
    r = [x[7:] for x in sys.argv[1:] if x.startswith('--root=')]
    if not a or len(a[0]) != 8 or not a[0].isdigit() or len(a) != 1 + 0:
        raise SystemExit('usage: drive_l0b_C5_day.py <YYYYMMDD> [--root=<dir>]')
    return a[0], a[1:], (r[0] if r else None)


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2**20


def write(D, out, s, h, root):
    print('T5 %s %s: computed %s; no recorded T5 for this day: NO_T5' % (P, D, h), flush=True)
    from l0b_write_v1 import write_day_file
    info = write_day_file(D, P, ED, out, seconds=round(s, 1), t5_hash=h, t5_recorded=None, root=root)
    print(info, flush=True)


def h45(out):
    return hashlib.sha256(repr(sorted((k, [tuple(str(x) for x in r) for r in v]) for k, v in out.items())).encode()).hexdigest()[:16]


def main():
    D, rest, root = args()
    sys.path.insert(0, CODE)
    import prod_C5_v3 as A
    fresh_pool()
    print('edition %s@%s; day %s; VOLAT_PACKS %s' % (os.path.basename(A.__file__), sha16(A.__file__), D, os.environ.get('VOLAT_PACKS')), flush=True)
    ends, pts = A.points_of_day(D); t0 = time.time(); c1 = A.c1_points(pts, D, workers=W); t1 = time.time()
    out, man = A.day(D, c1=c1); t2 = time.time(); s = t2 - t1
    rows = sum(len(v) for v in out.values()); h = h45(out)
    coins = len(set(r[0] for v in out.values() for r in v)); mb, mc = rss()
    print('DAY %s %s: %d rows, %d names, %d coins, C5.day() %.1f s (C1 at %d points before it %.1f s, workers %d); peak RSS parent %.0f MB, largest worker %.0f MB' % (P, D, rows, len(out), coins, s, len(pts), t1 - t0, W, mb, mc), flush=True)
    del c1
    write(D, out, s, h, root)
    del out
    return 0


def fresh_pool():
    """A1E SPEED (FOR A1E 13:23:53Z (2)): multiprocessing.Pool(n), as the edition's own pool path calls it, gives a pool of FRESH processes
    in which each child serves ONE task (one coin) and is then replaced (maxtasksperchild=1): a coin's packs and arrays leave memory with
    its process; the edition, its jobs, its map (chunksize 1, results in order) and every value unchanged"""
    import multiprocessing
    real = multiprocessing.Pool

    def pool(processes=None, *a, **k):
        return real(FRESH, maxtasksperchild=1)
    multiprocessing.Pool = pool
    print('FRESH POOL: %d process(es) at a time, one task each (maxtasksperchild=1)' % FRESH, flush=True)


if __name__ == '__main__':
    sys.exit(main())
