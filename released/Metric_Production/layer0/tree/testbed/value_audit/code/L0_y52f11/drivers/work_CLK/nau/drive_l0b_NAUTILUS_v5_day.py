# CLK (the JUDGE lane), 7 Oct 2026 13:1xZ (the import fast path of NAUTILUS after C13's speed install, job 9013's guard): = work_NAU/drive_l0b_NAUTILUS_v4_day.py 3a49134b26fc96f4 (the driver in force) with ONLY the edition prod_NAUTILUS_v3 -> prod_NAUTILUS_v4. PAPER F258.
"""drive_l0b_NAUTILUS_v4_day.py (NAU, 6 Oct 2026 16:5xZ, board 1g: HCK2's O6 A; the JUDGE's FOR NAU 13:15:20Z (3)): drive_l0b_NAUTILUS_v3_day.py 9a50a9042fe8c834 with only the edition: ED = prod_NAUTILUS_v3.py 2d7fb2f22f1d1b64 (the chain from 00:00 of D-2, registers/CARD_NAUTILUS_V3.md 4983e4481a6d561f). Its packs are the editions row's job_links (trades_v1 D-3 to D, reader_v7 D-4 to D: the Coin of D-2, D-1 and D). PAPER F258.
Edition 3's text: drive_l0b_NAUTILUS_v3_day.py (NAU, 6 Oct 2026, the JUDGE's YES 11:23:32Z (1)): drive_l0b_NAUTILUS_v2_day.py 1ec04d1eb91fe45a with only day(D, workers=2), W = 2 (the way of working: 2 workers; job 8304: 2 workers as fast as 8, 1.9 cores, 8,141 MB peak for two days). Its packs are the editions row's job_links (trades_v1 D-2 to D, reader_v7 D-3 to D: the Coin of D-1 and of D), not the C13 list in the text below. PAPER F258.
Edition 2's text: drive_l0b_NAUTILUS_v2_day.py (NAU, 6 Oct 2026, the JUDGE's YES 09:00:08Z): work_DB2/drivers_v1/drive_l0b_C13_v2_day.py 109a89a0ef430a51 with only P = NAUTILUS, ED = prod_NAUTILUS_v2.py (CARD_NAUTILUS_V1, ruled by the owner 08:1xZ) and the digest of prove_NAUTILUS_v1. PAPER F258.
From: DJb driver for any day of the new layer 0 (l0b), producer C13 (prod_C13_v1.py 87efdabe7b3d443a), PAPER F258. Written 5 Oct 2026.
From ${DATA_DRIVE}/judge_scratch/work_DBb/drive_l0b_C13.py d3d6766e607002b9 (built 17 Sep EQUAL to its T5): the same edition and the same call, the day the first argument:
day(D, workers=8)
Hashed the prover's way (prove_NAUTILUS_v1.digest(out, man): sha256 of the manifest, then each name and each row's repr, [:16]); no T5 is recorded for July days: the writer's verdict is NO_T5.
Packs: VOLAT_PACKS (set by the job before python) is the job's own folder of links to the shared packs (packs_l0b, read only) of trades_v1 D-1 to D, reader_v7 D-2 to D, book_ticker_v2 and quotes_v2 D-1 to D; a pack missing there is built by the reader into that folder, never into the shared one.
Usage: drive_l0b_NAUTILUS_v2_day.py <YYYYMMDD> [--root=<dir>] (--root: a second run writes into <dir>, to compare text_sha16)."""
import hashlib, os, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
P = 'NAUTILUS'; ED = CODE + '/prod_NAUTILUS_v4.py'; W = 2


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def args():
    a = [x for x in sys.argv[1:] if not x.startswith('--root=')]
    r = [x[7:] for x in sys.argv[1:] if x.startswith('--root=')]
    if not a or len(a[0]) != 8 or not a[0].isdigit() or len(a) != 1 + 0:
        raise SystemExit('usage: drive_l0b_NAUTILUS_v2_day.py <YYYYMMDD> [--root=<dir>]')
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
    import prod_NAUTILUS_v4 as A
    print('edition %s@%s; day %s; VOLAT_PACKS %s' % (os.path.basename(A.__file__), sha16(A.__file__), D, os.environ.get('VOLAT_PACKS')), flush=True)
    t0 = time.time(); out, man = A.day(D, workers=W); s = time.time() - t0
    rows = sum(len(v) for v in out.values()); h = digest(out, man)
    coins = len(set(r[0] for v in out.values() for r in v)); mb, mc = rss()
    print('DAY %s %s: %d rows, %d names, %d coins, day() %.1f s (workers %d); peak RSS parent %.0f MB, largest worker %.0f MB' % (P, D, rows, len(out), coins, s, W, mb, mc), flush=True)
    write(D, out, s, h, root)
    del out
    return 0


if __name__ == '__main__':
    sys.exit(main())
