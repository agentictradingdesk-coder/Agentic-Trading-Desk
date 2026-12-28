# drive_l0b_TRUTH_MINUTE_v5_day.py (the JUDGE, 7 Oct 2026 19:5xZ, PAPER F258) = work_CLK/drivers/drive_l0b_TRUTH_MINUTE_v4_day.py 4f63aaf28ff39430 with ONLY the edition prod_TRUTH_MINUTE_v4 -> prod_TRUTH_MINUTE_v5 (fb86f95308d824c9: rule 17c, one mark one row; EDITION and the import).
# drive_l0b_TRUTH_MINUTE_v4_day.py (CLK, 7 Oct 2026 06:5xZ; FOR CLK 06:41:09Z) = drive_l0b_TRUTH_MINUTE_v3c_day.py f6a3fd08bbcfe223 with ONLY the edition prod_TRUTH_MINUTE_v3 -> prod_TRUTH_MINUTE_v4 (cee47992d4dc6104: rule 17b, a shifted row never on a minute end; EDITION and the import).
# drive_l0b_TRUTH_MINUTE_v3c_day.py (CLK, 6 Oct 2026 23:0xZ; FOR CLK 22:53:30Z) = drive_l0b_TRUTH_MINUTE_v3b_day.py 3fd3b6e315916130 with ONLY prove_TRUTH_PATH_v2 -> prove_TRUTH_PATH_v5 (HCK2's loader edition ba1d9393e0d39520; v2 imports prod_TRUTH_PATH_v1: the guard); PV.PACKS the same folders.
# drive_l0b_TRUTH_MINUTE_v3b_day.py (CLK, 6 Oct 2026 22:2xZ) = drive_l0b_TRUTH_MINUTE_v3_day.py 13b2a8297948954f (never run) with ONLY TP.day_of -> TM.day_of (TRUTH_PATH edition 4 exports no day_of; the same day of a moment in TRUTH_MINUTE).
# drive_l0b_TRUTH_MINUTE_v3_day.py (CLK for the JUDGE, 6 Oct 2026 22:1xZ, board cf; FOR CLK 21:41:50Z (4) and 21:44:51Z (b)) = work_B20/drive_l0b_TRUTH_MINUTE_day.py c586137395cf7198 with ONLY: the edition prod_TRUTH_MINUTE_v3 (EDITION and the import); TRUTH_PATH and TRUTH_GRADE through code/edition_loader_v1.py (EL.load, their newest passed editions); its links and packs folders in this driver's own folder (work_CLK/drivers), b20_common_v1 read from work_B20 as before. PAPER F258.
# drive_l0b_TRUTH_MINUTE_day.py (B20, the JUDGE lane, 5 Oct 2026). PAPER F258. One l0b day <D> of TRUTH_MINUTE (prod_TRUTH_MINUTE_v2.py
# 513ca37b0ff486d8), any day: the same edition and the same call as its 17 Sep driver work_AB2/drive_l0b_TRUTH_MINUTE_v2.py (job 5182, as
# its T5 job 5125: work_TM/t3_recompute_TM_v3.py 5f398fc498a28a8b), the day an argument: fires = TM.fire_rows(D) (the engine's CUSUM
# EXHAUSTION list of D-1 and D, ruling 1); for d in (D-1, D): the fires of d (of D-1 only those at or after D's start less 60 s): pout, pman
# = TP.day(d, fd, packs=pk, workers=4); inputs['TRUTH_GRADE'][d] = TG.day(d, fd, inputs={'TRUTH_PATH': {d: (pout, pman)}})
# ({'S19': [], 'S38': []}, 'no fires' when d has none); out, man = TM.day(D, fires=fires, inputs=inputs); hashed
# sha256(repr(sorted(out.items())))[:16] (the T5's own way; 17 Sep 6da091515d30022f). S12 to S15 stay empty NOT_DEFINED (ruling 6: the
# edition gives them so). KEYS: the producer's row is (key 'LONG@HH:MM' or 'SHORT@HH:MM', as_of_us = the minute end, value, known_at_us,
# stale, empty_reason, flags); written as name '<S>:LONG' or '<S>:SHORT', coin MARKET, the rest unchanged.
# PACKS (the 20 Jul way of TRUTH_PATH, work_TP1 job 5987, for every day): the fire list in work_B20/packs_<run>_fire_list (new); book_ticker
# and quotes from the shared packs_l0b, the T5's folders (prove_TRUTH_PATH_v2.PACKS), work_TP1/packs_BT and packs_QU (read only), then
# work_B20/packs_<run>_BT, packs_<run>_QU last (a pack missing everywhere is built there only).
# Usage: drive_l0b_TRUTH_MINUTE_day.py <D> --run <job id> [--root <dir>] [--expect <text_sha16> --mark <new file>] [--twice]
import os, sys, time, hashlib
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
WORK = '${DATA_DRIVE}/volat_year_20250910/work/work_JUDGE/tm5'   # L0_v1: the data stays on the WDBLACK (this was the file's own folder)
TMW = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_TM'
SHARED = '${DATA_DRIVE}/volat_year_20250910/packs'; TP1 = '${DATA_DRIVE}/volat_year_20250910/work/work_TP1'
sys.path.insert(0, CODE); sys.path.insert(1, '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_B20'); sys.path.insert(2, TMW)
P_NAME = 'TRUTH_MINUTE'; EDITION = CODE + '/prod_TRUTH_MINUTE_v5.py'; W = 4
REC = {'20260917': '6da091515d30022f'}


def main():
    import b20_common_v1 as BC
    D, root, expect, mark, twice = BC.args(sys.argv)
    if '--run' not in sys.argv:
        sys.exit('--run <job id> is needed')
    RUN = sys.argv[sys.argv.index('--run') + 1]; rec = REC.get(D)
    import prod_TRUTH_MINUTE_v5 as TM, prove_TRUTH_PATH_v5 as PV
    import edition_loader_v1 as EL
    TP = EL.load('TRUTH_PATH'); TG = EL.load('TRUTH_GRADE')
    import t3_recompute_TM_v3 as RC
    from l0b_write_v1 import write_day_file, sha16
    flp = os.path.join(WORK, 'packs_%s_fire_list' % RUN); US = 1000000
    pk = {k: [os.path.join(SHARED, d)] + list(PV.PACKS[k]) + [os.path.join(TP1, 'packs_%s' % k), os.path.join(WORK, 'packs_%s_%s' % (RUN, k))] for k, d in (('BT', 'book_ticker_v2'), ('QU', 'quotes_v2'))}
    print('edition %s@%s, TRUTH_GRADE %s@%s, TRUTH_PATH %s@%s, recompute %s@%s; day %s; root %s; PACKS fire list %s; BT %s; QU %s' % (os.path.basename(TM.__file__),
          sha16(TM.__file__), os.path.basename(TG.__file__), sha16(TG.__file__), os.path.basename(TP.__file__), sha16(TP.__file__),
          os.path.basename(RC.__file__), sha16(RC.__file__), D, root or 'the l0b root', flp, pk['BT'], pk['QU']), flush=True)
    t0 = time.time(); fires = TM.fire_rows(D, packs=flp)
    print('FIRES %s: %d engine EXHAUSTION fires of D-1 and D, days %s' % (D, len(fires['rows']), fires['days']), flush=True)
    inputs = {'TRUTH_GRADE': {}}
    for d in (RC.prev(D), D):
        sub = [f for f in fires['rows'] if TM.day_of(f['e']) == d and (d == D or f['e'] >= RC.d0(D) - 60 * US)]
        fd = dict(fires, rows=sub)
        if not sub:
            inputs['TRUTH_GRADE'][d] = ({'S19': [], 'S38': []}, 'no fires'); print('TRUTH_GRADE %s: no fires' % d); continue
        pout, pman = TP.day(d, fd, packs=pk, workers=W)
        inputs['TRUTH_GRADE'][d] = TG.day(d, fd, inputs={'TRUTH_PATH': {d: (pout, pman)}})
        print('TRUTH_PATH + TRUTH_GRADE %s: %d fires' % (d, len(sub)), flush=True)
    a = time.time(); out, man = TM.day(D, fires=fires, inputs=inputs); tday = time.time() - a; s = round(time.time() - t0, 1)
    h = hashlib.sha256(repr(sorted(out.items())).encode()).hexdigest()[:16]
    print('DAY %s %s: %d rows, %d names; day() %.2f s, with its inputs %.1f s' % (P_NAME, D, sum(len(v) for v in out.values()), len(out), tday, s), flush=True)
    print('T5 %s %s: computed %s recorded %s: %s' % (P_NAME, D, h, rec, 'NO_T5' if not rec else ('EQUAL' if h == rec else 'DIFFERENT')), flush=True)
    w = {}
    for n, rows in out.items():
        for r in rows:
            k = str(r[0]); side = k.split('@')[0]
            if len(r) != 7 or side not in ('LONG', 'SHORT'):
                sys.exit('STOP: a row of %s is not keyed LONG@ or SHORT@: %r' % (n, r[:2]))
            w.setdefault('%s:%s' % (n, side), []).append(('MARKET',) + tuple(r[1:]))
    nd = {n: sum(1 for r in w.get(n, []) if r[5] == 'NOT_DEFINED' and r[2] is None) for n in ('S12:LONG', 'S12:SHORT', 'S13:LONG', 'S13:SHORT', 'S14:LONG', 'S14:SHORT', 'S15:LONG', 'S15:SHORT')}
    print('KEYS %s: %d names written (%s); S12 to S15 empty NOT_DEFINED: %s' % (P_NAME, len(w), ' '.join(sorted(w)[:6]), ' '.join('%s %d/%d' % (n, nd[n], len(w.get(n, []))) for n in sorted(nd))), flush=True)
    mb, mc = BC.peak_mb()
    print('PEAK %s %s: this process %d MB, largest worker %d MB, workers %d' % (P_NAME, D, mb, mc, W), flush=True)
    info = write_day_file(D, P_NAME, EDITION, w, seconds=s, t5_hash=h, t5_recorded=rec, root=root)
    BC.finish(P_NAME, D, info, expect, mark, twice)


if __name__ == '__main__':
    main()
