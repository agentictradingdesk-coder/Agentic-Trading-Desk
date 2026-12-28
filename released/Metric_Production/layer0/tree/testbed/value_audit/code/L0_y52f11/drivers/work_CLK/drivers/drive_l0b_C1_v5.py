# CLK (the JUDGE lane), 7 Oct 2026 13:4xZ (FOR CLK 13:23:53Z SPEED C1): = work_CLK/drivers/drive_l0b_C1_v4.py a91ab87083f7c5ec (the driver in force) with ONLY the edition prod_C1_v4 -> prod_C1_v5 and day(..., budget_mb=3000) (pool_budget_v2; workers 8 as before, never more). PAPER F258.
# CLK (the JUDGE lane, board p4, 6 Oct 2026; the JUDGE 15:55:15Z YES): work_WIN/drive_l0b_C1_v3.py 1762d7a91c8dbe03 with ONLY the edition import changed: C1 edition 10, prod_C1_v4.py cea2f4525d925542. PAPER F258.
"""drive_l0b_C1_v3.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. One l0b day of C1 edition 7 (prod_C1_v3.py 9e8be90c7710975f, CARD_C1_V7: S25
g_ret_60s; S25.engine_off is given by at() only, not by day()), as its T5 ran it (job 6590: prove_C1_v4.py --t45 20260917 --workers 8: day(D, workers=8),
hashed sha256 of repr(sorted((k, [tuple(str(x) for x in r) for r in v])))[:16]: 20260917 ac4588a156984e32). The form of work_P1A/drive_l0b_C1_v2_day.py
and drive_l0b_C1_v2_0917.py (P1A). Packs: VOLAT_PACKS, the job's own folder of links (read only); a pack missing there is built into it.
Usage: drive_l0b_C1_v3.py <YYYYMMDD> [--rec=<the recorded T5>] [--root=<dir>] (--root: a second run written into <dir>, to compare text_sha16)."""
import hashlib, os, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
P = 'C1'; ED = CODE + '/prod_C1_v5.py'; W = 8; BUDGET_MB = 3000


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    opt = dict(x[2:].split('=', 1) for x in sys.argv[1:] if x.startswith('--'))
    if len(a) != 1 or len(a[0]) != 8 or not a[0].isdigit() or set(opt) - {'rec', 'root'}:
        raise SystemExit('usage: drive_l0b_C1_v3.py <YYYYMMDD> [--rec=<hash>] [--root=<dir>]')
    D, rec, root = a[0], opt.get('rec'), opt.get('root')
    sys.path.insert(0, CODE)
    import prod_C1_v5 as A
    print('edition %s@%s; day %s; VOLAT_PACKS %s' % (os.path.basename(A.__file__), sha16(A.__file__), D, os.environ.get('VOLAT_PACKS')), flush=True)
    t0 = time.time(); out, man = A.day(D, workers=W, budget_mb=BUDGET_MB); s = time.time() - t0
    rows = sum(len(v) for v in out.values())
    h = hashlib.sha256(repr(sorted((k, [tuple(str(x) for x in r) for r in v]) for k, v in out.items())).encode()).hexdigest()[:16]
    coins = len(set(r[0] for v in out.values() for r in v))
    mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20; mc = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2**20
    print('DAY %s %s: %d rows, %d names, %d coins, day() %.1f s (workers %d); peak RSS parent %.0f MB, largest worker %.0f MB' % (P, D, rows, len(out), coins, s, W, mb, mc), flush=True)
    print('T5 %s %s: computed %s, recorded %s: %s' % (P, D, h, rec, 'NO_T5' if not rec else ('EQUAL' if h == rec else 'DIFFERENT')), flush=True)
    if rec and h != rec:
        sys.exit('STOP: the day differs from its T5 hash; nothing written')
    from l0b_write_v1 import write_day_file
    info = write_day_file(D, P, ED, out, seconds=round(s, 1), t5_hash=h, t5_recorded=rec, root=root)
    print(info, flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
