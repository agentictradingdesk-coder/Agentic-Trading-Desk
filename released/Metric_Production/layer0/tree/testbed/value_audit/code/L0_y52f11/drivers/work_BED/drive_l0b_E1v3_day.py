# drive_l0b_E1v3_day.py (BED for the JUDGE, 8 Oct 2026; E1 edition 3, the JUDGE 16:32:56Z (2)). PAPER F258. = work_E1F/drive_l0b_E1v2_day.py
# 488e6a3126443583 with ONLY: the edition code/prod_E1_v3.py (853f31ca8f4257ef, CARD_E1_V6: the market on Binance, rule C) and its import, the
# Binance ticker packs of D-22 to D (edition 3's base reads Binance's clock hours back to D-22, as the Hyperliquid packs already were), the
# driver's own names (usage, packs_E1v3_<D>). The digest stays prove_E1_v2.digest (generic: every name and row). EDITION 2'S TEXT FOLLOWS.
# drive_l0b_E1v2_day.py (E1F, the JUDGE lane, 5 Oct 2026). PAPER F258. One l0b day <D> of E1 EDITION 2 (code/prod_E1_v2.py
# c308421889b31bb7), any day: edition 1's call, out, man = A.day(D, packs=<folder>, workers=8), hashed the T5 way (prove_E1_v2.digest, the
# prover's own function), written only through the JUDGE's writer l0b_write_v1.write_day_file (no root argument: a day job may route it).
# USE: python3 drive_l0b_E1v2_day.py <D> [<t5_recorded>|-] [--src <packs root>]     ('-' or none: NO_T5)
# PACKS (derivative_ticker_v2 of D-1 and D; hl_derivative_ticker_v1 of D-22 to D): VOLAT_PACKS when it is set (the readers build a missing
# pack there); else this driver's own new folder WORK/packs_E1v2_<D> of links to the packs of --src (default PK's shared packs
# ${DATA_DRIVE}/judge_scratch/packs_l0b, read only), a pack missing there built by the reader into the driver's folder, never into --src.
import datetime, os, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
SHARED = '${DATA_DRIVE}/volat_year_20250910/packs'
WORK = '${DATA_DRIVE}/volat_year_20250910/work/work_BED'   # L0_y52 (LAYERS EDITS_L0_y52_v1, ARCH 11:59:43Z): the year's own work folder
P_NAME = 'E1'; WORKERS = 8; EDITION = CODE + '/prod_E1_v3.py'
READERS = (('derivative_ticker_v2', tuple(range(22, -1, -1))), ('hl_derivative_ticker_v1', tuple(range(22, -1, -1))))


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def packs_for(D, src):
    env = os.environ.get('VOLAT_PACKS')
    if env:
        print('PACKS VOLAT_PACKS %s' % env, flush=True); return env
    pk = os.path.join(WORK, 'packs_E1v3_%s' % D)
    if os.path.exists(pk):
        print('PACKS %s exists (this driver made it): used as it is' % pk, flush=True); return pk
    os.makedirs(pk); n = 0
    for r, back in READERS:
        days = tuple(shift(D, -k) for k in back); sd = os.path.join(src, r)
        for sub in (sorted(os.listdir(sd)) if os.path.isdir(sd) else []):
            if not os.path.isdir(os.path.join(sd, sub)):
                continue
            for f in sorted(os.listdir(os.path.join(sd, sub))):
                if '.tmp' in f or not f.startswith(days):
                    continue
                os.makedirs(os.path.join(pk, r, sub), exist_ok=True)
                os.symlink(os.path.realpath(os.path.join(sd, sub, f)), os.path.join(pk, r, sub, f)); n += 1
    print('PACKS %s: %d links to the packs of %s' % (pk, n, src), flush=True)
    return pk


def main():
    a = sys.argv[1:]; src = SHARED
    if '--src' in a:
        i = a.index('--src'); src = a[i + 1]; a = a[:i] + a[i + 2:]
    if not a or len(a[0]) != 8 or not a[0].isdigit() or len(a) > 2:
        sys.exit('usage: drive_l0b_E1v3_day.py <D> [<t5_recorded>|-] [--src <packs root>]')
    D = a[0]; rec = a[1] if len(a) > 1 and a[1] != '-' else None
    sys.path.insert(0, CODE)
    import prod_E1_v3 as A
    import prove_E1_v2 as PV
    pk = packs_for(D, src)
    t0 = time.time(); out, man = A.day(D, packs=pk, workers=WORKERS); s = round(time.time() - t0, 1)
    mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20; mc = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2 ** 20
    print('DAY %s %s: %d rows, %d names, in %.1f s with %s workers; peak RSS parent %.0f MB, largest worker %.0f MB' % (
        P_NAME, D, sum(len(v) for v in out.values()), len(out), s, WORKERS, mb, mc), flush=True)
    h = PV.digest(out, man)
    print('T5 %s %s: computed %s recorded %s: %s' % (P_NAME, D, h, rec, 'NO_T5' if not rec else ('EQUAL' if h == rec else 'DIFFERENT')), flush=True)
    import l0b_write_v1
    info = l0b_write_v1.write_day_file(D, P_NAME, EDITION, out, seconds=s, t5_hash=h, t5_recorded=rec)
    print(info, flush=True)


if __name__ == '__main__':
    main()
