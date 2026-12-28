# CLK (the JUDGE lane), 7 Oct 2026 13:2xZ (FOR CLK 12:31:06Z SPEED: cpu at most 100 s, peak at most 6 GB): = drive_l0b_C3_v3_day.py 59e4d22f09e1ab76 (the driver in force) with ONLY the edition prod_C3_v3 -> prod_C3_v5 and day(..., budget_mb=4500) (pool_budget_v2: at most 4,500 MB of expected coin peaks at once, one coin per process; workers 8 as before, never more). Draft v4 (62d72d48db035ebb, prod_C3_v4, 6,500 MB) never used. PAPER F258.
# CLK (the JUDGE lane, board p4, 6 Oct 2026; the JUDGE 15:55:15Z YES): work_DB2/drivers_v1/drive_l0b_C3_v2_day.py 4b03d377fac1e153 with ONLY the edition import changed: C3 edition 6, prod_C3_v3.py 8738d4506d4fbacc. PAPER F258.
"""drive_l0b_C3_v2_day.py (P1A, 5 Oct 2026): work_DJb/drive_l0b_C3_day.py d86caccfe6c6b2a6 with the edition prod_C3_v2.py (the owner's ruling 5 of 5 Oct 2026; no rule changed).
From: DJb driver for any day of the new layer 0 (l0b), producer C3 (prod_C3_v1.py db1e58a22c57044e), PAPER F258. Written 5 Oct 2026.
From ${DATA_DRIVE}/judge_scratch/work_DBb/drive_l0b_C3.py 865b6151ac849e17 (built 17 Sep EQUAL to its T5): the same edition and the same call, the day the first argument:
day(D, workers=8)
Hashed the prover's way (prove_C3_v1.t45: sha256 of repr(sorted((k, [tuple(str(x) for x in r) for r in v])))[:16]); no T5 is recorded for July days: the writer's verdict is NO_T5.
Packs: VOLAT_PACKS (set by the job before python) is the job's own folder of links to the shared packs (packs_l0b, read only) of book_ticker_v2 and quotes_v2 of D-2 to D; a pack missing there is built by the reader into that folder, never into the shared one.
Usage: drive_l0b_C3_day.py <YYYYMMDD> [--root=<dir>] (--root: a second run writes into <dir>, to compare text_sha16)."""
import hashlib, os, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
P = 'C3'; ED = CODE + '/prod_C3_v5.py'; W = 8; BUDGET_MB = 4500


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def args():
    a = [x for x in sys.argv[1:] if not x.startswith('--root=')]
    r = [x[7:] for x in sys.argv[1:] if x.startswith('--root=')]
    if not a or len(a[0]) != 8 or not a[0].isdigit() or len(a) != 1 + 0:
        raise SystemExit('usage: drive_l0b_C3_day.py <YYYYMMDD> [--root=<dir>]')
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
    import prod_C3_v5 as A
    print('edition %s@%s; day %s; VOLAT_PACKS %s' % (os.path.basename(A.__file__), sha16(A.__file__), D, os.environ.get('VOLAT_PACKS')), flush=True)
    t0 = time.time(); out, man = A.day(D, workers=W, budget_mb=BUDGET_MB); s = time.time() - t0
    rows = sum(len(v) for v in out.values()); h = h45(out)
    coins = len(set(r[0] for v in out.values() for r in v)); mb, mc = rss()
    print('DAY %s %s: %d rows, %d names, %d coins, day() %.1f s (workers %d); peak RSS parent %.0f MB, largest worker %.0f MB' % (P, D, rows, len(out), coins, s, W, mb, mc), flush=True)
    write(D, out, s, h, root)
    del out
    return 0


if __name__ == '__main__':
    sys.exit(main())
