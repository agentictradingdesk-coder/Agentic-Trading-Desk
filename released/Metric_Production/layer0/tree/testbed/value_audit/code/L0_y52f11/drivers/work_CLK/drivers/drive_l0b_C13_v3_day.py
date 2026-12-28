# CLK (the JUDGE lane), 7 Oct 2026 13:3xZ (FOR CLK 12:31:06Z SPEED (2) C13: peak at most 6 GB): = work_DB2/drivers_v1/drive_l0b_C13_v2_day.py 109a89a0ef430a51 (the driver in force) with ONLY the edition prod_C13_v2 -> prod_C13_v3 and day(..., budget_mb=5000) (pool_budget_v2: at most 5,000 MB of expected coin peaks at once, one coin per process; workers 8 as before, never more). PAPER F258.
"""drive_l0b_C13_v2_day.py (P1A, 5 Oct 2026): work_DJb/drive_l0b_C13_day.py f9fd0dfaf0337e7a with the edition prod_C13_v2.py (CARD_C13_V2, the owner's ruling 5).
From: DJb driver for any day of the new layer 0 (l0b), producer C13 (prod_C13_v1.py 87efdabe7b3d443a), PAPER F258. Written 5 Oct 2026.
From ${DATA_DRIVE}/judge_scratch/work_DBb/drive_l0b_C13.py d3d6766e607002b9 (built 17 Sep EQUAL to its T5): the same edition and the same call, the day the first argument:
day(D, workers=8)
Hashed the prover's way (prove_C13_v2.digest(out, man): sha256 of the manifest, then each name and each row's repr, [:16]); no T5 is recorded for July days: the writer's verdict is NO_T5.
Packs: VOLAT_PACKS (set by the job before python) is the job's own folder of links to the shared packs (packs_l0b, read only) of trades_v1 D-1 to D, reader_v7 D-2 to D, book_ticker_v2 and quotes_v2 D-1 to D; a pack missing there is built by the reader into that folder, never into the shared one.
Usage: drive_l0b_C13_day.py <YYYYMMDD> [--root=<dir>] (--root: a second run writes into <dir>, to compare text_sha16)."""
import hashlib, os, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
P = 'C13'; ED = CODE + '/prod_C13_v3.py'; W = 8; BUDGET_MB = 5000


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def args():
    a = [x for x in sys.argv[1:] if not x.startswith('--root=')]
    r = [x[7:] for x in sys.argv[1:] if x.startswith('--root=')]
    if not a or len(a[0]) != 8 or not a[0].isdigit() or len(a) != 1 + 0:
        raise SystemExit('usage: drive_l0b_C13_day.py <YYYYMMDD> [--root=<dir>]')
    return a[0], a[1:], (r[0] if r else None)


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2**20


def write(D, out, s, h, root):
    print('T5 %s %s: computed %s; no recorded T5 for this day: NO_T5' % (P, D, h), flush=True)
    from l0b_write_v1 import write_day_file
    info = write_day_file(D, P, ED, out, seconds=round(s, 1), t5_hash=h, t5_recorded=None, root=root)
    print(info, flush=True)


def digest(out, man):
    h = hashlib.sha256(man.encode())
    for n in sorted(out):
        h.update(n.encode())
        for r in out[n]:
            h.update(repr(r).encode())
    return h.hexdigest()[:16]


def main():
    D, rest, root = args()
    sys.path.insert(0, CODE)
    import prod_C13_v3 as A
    print('edition %s@%s; day %s; VOLAT_PACKS %s' % (os.path.basename(A.__file__), sha16(A.__file__), D, os.environ.get('VOLAT_PACKS')), flush=True)
    t0 = time.time(); out, man = A.day(D, workers=W, budget_mb=BUDGET_MB); s = time.time() - t0
    rows = sum(len(v) for v in out.values()); h = digest(out, man)
    coins = len(set(r[0] for v in out.values() for r in v)); mb, mc = rss()
    print('DAY %s %s: %d rows, %d names, %d coins, day() %.1f s (workers %d); peak RSS parent %.0f MB, largest worker %.0f MB' % (P, D, rows, len(out), coins, s, W, mb, mc), flush=True)
    write(D, out, s, h, root)
    del out
    return 0


if __name__ == '__main__':
    sys.exit(main())
