"""drive_day_SIDE_v2b.py (NAU, the JUDGE lane, 6 Oct 2026 18:4xZ, board 4e). PAPER F258. = drive_day_SIDE_v2.py (45b58e3590ae5d98) with only
the hash: the prover's digest of the rows and of the manifest's lines in sorted order, the same on every root (job 8552: the manifest lists
the sources by full path, and the reader resolves the engine's link to /Volumes/Expansion but keeps the replay under the root, so on BLD's
root_phase1 the two lines swap and the plain digest differs, the rows equal: rows only 1c77ad0e99cf0c95, 6017fee8480fac84, 731eaa322d4cea2e on
both roots; with the lines sorted the digest is the recorded T5 on both). Edition 1's text follows.
drive_day_SIDE_v2.py (NAU, the JUDGE lane, 6 Oct 2026, board 4e). PAPER F258. ONE driver for ANY day D of SIDE edition 2 (code/prod_SIDE_v2.py
dcd25efb722cab55, registers/CARD_SIDE_V5.md), in the form of work_WIN/drive_day_Y3_v4.py (2d4d906bc4abf018), for the day builder's style
'script' (argv {D}) and for a test root: python3 drive_day_SIDE_v2.py <YYYYMMDD> [--root=<dir>].
out, man = S.day(D) with the fire list packs of VOLAT_PACKS (the reader's default <VOLAT_PACKS>/fire_list_v1, set by the job); hashed
prove_SIDE_v2.digest(out, man) (e6b700bfb495b658); the T5 recorded by the T3 jobs 8531, 8532, 8533 (20260720 e0de0e12024616d9, 20260721
9325e15ada28faf3, 20260917 e410f3ec04c2b76e) is checked: a difference stops it and nothing is written; any other day is NO_T5. SIDE reads no
roster: a day built on fewer coins (37) gives the rows of the 50-coin day, so these hashes hold for it.
Every row of day() is keyed by its fid (rule 13: fid=<fid> in its flags); it is written as (the fire's coin, as_of_us, ...), the coin from the
producer's own lists (lists(D): the engine's fires for S01 to S04, the replay's for '.replay_off', the engine's of every mode for
'.all_modes_off'), the fid kept in the flags; rows that are not the fires of their list, in order, stop it. Through
l0b_write_v1.write_day_file only (the builder replaces it by l0b_write_v2's with its root); --root=<dir>: a test root. No side file.
Reads: the engine's layer2_fires of D and the replay's FIRES of D (V-REPLAY) through the reader; nothing else."""
import os, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
sys.path.insert(0, CODE)
P_NAME = 'SIDE'; EDITION = CODE + '/prod_SIDE_v2.py'
REC = {'20260720': 'e0de0e12024616d9', '20260721': '9325e15ada28faf3', '20260917': 'e410f3ec04c2b76e'}


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--root=')]; r = [x[7:] for x in sys.argv[1:] if x.startswith('--root=')]
    if len(a) != 1 or len(a[0]) != 8 or not a[0].isdigit():
        raise SystemExit('usage: drive_day_SIDE_v2.py <YYYYMMDD> [--root=<dir>]')
    D = a[0]; root = r[0] if r else None; rec = REC.get(D)
    import prod_SIDE_v2 as S, prove_SIDE_v2 as PV, paths_v1 as PT
    t0 = time.time(); out, man = S.day(D); s = round(time.time() - t0, 1); h = PV.digest(out, ''.join(sorted(man.splitlines(True))))
    print('DAY %s %s: %d rows, %d names in %.1f s; VOLAT_PACKS %s; VOLAT_FOR %s' % (P_NAME, D, sum(len(v) for v in out.values()), len(out), s,
          os.environ.get('VOLAT_PACKS'), os.environ.get('VOLAT_FOR')), flush=True)
    print('T5 %s %s: computed %s recorded %s: %s' % (P_NAME, D, h, rec, 'NO_T5' if not rec else ('EQUAL' if h == rec else 'DIFFERENT')), flush=True)
    if rec and h != rec:
        sys.exit('STOP: the day differs from its T5 hash; nothing written')
    rd, L = S.lists(D, PT.FOR, None, None)
    w = {}
    for n, rows in out.items():
        F = L[n.split('.', 1)[1]] if '.' in n else L['value']
        if [str(x[0]) for x in rows] != [f['fid'] for f in F.rows]:
            sys.exit('STOP: the rows of %s are not the fires of its list; nothing written' % n)
        w[n] = [(f['coin'],) + tuple(x[1:]) for f, x in zip(F.rows, rows)]
    print('KEYS %s %s: %d fires of D (engine), %d replay, %d engine of every mode; every row written as its fire\'s coin, fid in the flags' % (
        P_NAME, D, len(L['value'].rows), len(L['replay_off'].rows), len(L['all_modes_off'].rows)), flush=True)
    from l0b_write_v1 import write_day_file
    print(write_day_file(D, P_NAME, EDITION, w, seconds=s, t5_hash=h, t5_recorded=rec, root=root), flush=True)


if __name__ == '__main__':
    main()
