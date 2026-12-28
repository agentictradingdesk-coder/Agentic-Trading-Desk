# drive_fid_TRUTH_GN_v5.py (ARC for the JUDGE, 7 Oct 2026; SPEED spA) = drive_fid_TRUTH_GN_v4.py 4e3a859f96edfbab with ONLY: given --keep, a call
# whose fire ids the keep has not, or whose rows do not give the keep's digest, or no keep at all, STOPS (rc 1, nothing written) in
# place of the day() run on the raw packs: the row counts this member at its keep cost (about 0.3 GB, 1 core), so it must never fall back
# to the 20 to 25 GB of the packs inside the build's live share. Without --keep: v3 as before. EDITION 4 FOLLOWS.
# drive_fid_TRUTH_GN_v4.py (ARC for the JUDGE, 7 Oct 2026; FOR ARC 11:05:18Z SPEED S1, FOR ALL 11:18:54Z: caching; PAPER F258) =
# work_HCK2/drivers/drive_fid_TRUTH_GN_v3.py 7e88b217dd71b53e line for line with ONLY: --keep <folder> (the day build's {PKL}): when
# TPKEEP_<D>_<sha16 of the TRUTH_PATH edition in force>.pkl.gz is there (made by drive_l0b_TRUTH_PATH_v6, the TRUTH_PATH member of the
# same build), TRUTH_PATH's day() rows of the engine fires and of the EXHAUSTION fires are taken from it in place of two day() runs on
# the raw packs, each only when its fire ids are this run's and prove_TRUTH_PATH_v5.digest of the rows loaded equals the keep's; else
# (no keep, another edition, other fires, another digest) the day() run as v3. Every check, row and file after it as v3. This file
# lives in work_ARC/speed (its fire list and FIDMAP files here). Edition 3's header follows.
# drive_fid_TRUTH_GN_v3.py (HCK2 for the JUDGE, 6 Oct 2026, board gH; PAPER F258). IMPORT ONLY (FOR ALL 21:41:50Z; FOR HCK2 21:52:59Z) =
# work_FID/drive_fid_TRUTH_GN_v2.py (b812b5b65aa9950c) line for line with these changes only: the producer (TRUTH_GRADE or TRUTH_NET) and
# TRUTH_PATH are the editions in force, loaded through code/edition_loader_v1.py (EL.load), never by file name; the provers are the
# import-only prove_TRUTH_PATH_v5, prove_TRUTH_GRADE_v2 and prove_TRUTH_NET_v3, imported by name (no dynamic load); work_B20 named from the
# scratch root (this file lives in work_HCK2/drivers). Edition 2's header follows.
# drive_fid_TRUTH_GN_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. One l0b day <D> of TRUTH_GRADE or TRUTH_NET in its edition 2
# (prod_TRUTH_GRADE_v2.py, prod_TRUTH_NET_v2.py: edition 1 imported whole, plus the fire id form, rule 14 and rule 11). The call of B20's
# proven day drivers work_B20/drive_l0b_TRUTH_<P>_day.py (31bf17917704cc34, 9719a7321ee65030), unchanged but three things: (1) the edition 2
# module; (2) the rows written through edition 2's l0b(out, fires) (the fire's coin, ..., flags with 'fid=<fid>' after them) in place of
# ab2_common_v1.by_coin (the same rows, the fid kept); (3) T4: every value of the written fires through edition 2's stamp_rows (0 refused).
# The T5 call on the engine list's CUSUM fires (prove digest; 17 Sep recorded), then the same call on the CUSUM EXHAUSTION fires only
# (ruling 1, 213 and 115), its rows a selection of the T5 run's or the job stops; FIDMAP_<P>_<D>_<run>.tsv (fid, coin, e_us, side; new).
# Usage: drive_fid_TRUTH_GN_v1.py <P> <D> --run <job id> [--root <scratch root>]   (no --root: the l0b root, the rebuild)
import os, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
if not os.path.isdir(CODE):
    CODE = os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')
WORK = '${DATA_DRIVE}/volat_year_20250910/work/work_ARC/speed'   # L0_v1: the data stays on the WDBLACK (this was the file's own folder)
SHARED = '${DATA_DRIVE}/volat_year_20250910/packs'; TP1 = '${DATA_DRIVE}/volat_year_20250910/work/work_TP1'
B20 = os.path.join(os.environ['L0_HOME'], 'drivers', 'work_B20')   # L0_v3: the code folder in the home (L0_HOME from the home's ENV.tsv; L0_v1 and L0_v2 wrote L0_v1's path here)
sys.path.insert(0, CODE); sys.path.insert(1, os.path.join(os.environ['L0_HOME'], 'drivers', 'work_ARC', 'speed')); sys.path.insert(2, B20)   # L0_v3: this file's own code folder in the home (L0_HOME)
WORKERS = 8
EDS = {'TRUTH_GRADE': ('TRUTH_GRADE', 'prove_TRUTH_GRADE_v2', {'20260917': ('517f12decce37e6e', '4f6094264f374dc1')}),
       'TRUTH_NET': ('TRUTH_NET', 'prove_TRUTH_NET_v3', {'20260917': ('1f0fc793ff162ae5', '4f6094264f374dc1')})}
RULED = {'20260917': 213, '20260720': 115}


def main():
    import importlib, resource
    P_NAME, D = sys.argv[1], sys.argv[2]; RUN = sys.argv[sys.argv.index('--run') + 1]
    root = sys.argv[sys.argv.index('--root') + 1] if '--root' in sys.argv else None
    keep = sys.argv[sys.argv.index('--keep') + 1] if '--keep' in sys.argv else None                 # edition 4: the TRUTH_PATH keep
    mod, prover, REC = EDS[P_NAME]; rec, rec_path = REC.get(D, (None, None))
    import edition_loader_v1 as EL
    TP = EL.load('TRUTH_PATH'); import prove_TRUTH_PATH_v5 as PV                 # the in-force TRUTH_PATH
    G = EL.load('TRUTH_GRADE') if mod == 'TRUTH_GRADE' else EL.load('TRUTH_NET')    # the in-force edition of the producer (named, no dynamic load)
    if prover == 'prove_TRUTH_GRADE_v2':
        import prove_TRUTH_GRADE_v2 as PG
    else:
        import prove_TRUTH_NET_v3 as PG
    import ab2_common_v1 as AC
    from l0b_write_v1 import write_day_file, sha16
    EDITION = os.path.abspath(G.__file__)
    flp = os.path.join(WORK, 'packs_%s_fire_list' % RUN)
    pk = {k: [os.path.join(SHARED, d)] + list(PV.PACKS[k]) + [os.path.join(TP1, 'packs_%s' % k), os.path.join(WORK, 'packs_%s_%s' % (RUN, k))] for k, d in (('BT', 'book_ticker_v2'), ('QU', 'quotes_v2'))}
    print('edition %s@%s (wraps %s@%s), form %s@%s, prover %s@%s, TRUTH_PATH %s@%s; day %s; root %s' % (os.path.basename(EDITION), sha16(EDITION),
          os.path.basename(getattr(G, 'E1', G).__file__), sha16(getattr(G, 'E1', G).__file__), os.path.basename(G.FF.THIS), sha16(G.FF.THIS), os.path.basename(PG.__file__), sha16(PG.__file__),
          os.path.basename(TP.__file__), sha16(TP.__file__), D, root or 'the l0b root'), flush=True)
    K = []
    if keep:
        import gzip, pickle
        kp = os.path.join(keep, 'TPKEEP_%s_%s.pkl.gz' % (D, sha16(TP.__file__)))
        if os.path.exists(kp):
            with gzip.open(kp, 'rb') as fh:
                kd = pickle.load(fh)
            K = kd['calls'] if kd.get('D') == D and kd.get('tp4_sha16') == sha16(TP.__file__) else []
            print('TPKEEP %s: %s sha16 %s, %d calls, edition %s' % (D, kp, sha16(kp), len(K), kd.get('tp4_sha16')), flush=True)
        else:
            sys.exit('STOP: TPKEEP %s: no keep %s (the TRUTH_PATH member of this build keeps it; rebuild TRUTH_PATH in the same build, or run without --keep)' % (D, kp))

    def tpday(fs):
        ids = [F['fid'] for F in fs['rows']]
        for c in K:
            if c['fids'] == ids:
                if PV.digest(c['out']) == c['digest']:
                    print('TPKEEP USED: %d fires, digest %s' % (len(ids), c['digest']), flush=True)
                    return c['out'], c['man']
                print('TPKEEP NOT USED: %d fires, the rows loaded do not give the keep\'s digest %s' % (len(ids), c['digest']), flush=True)
        if keep:
            sys.exit('STOP: TPKEEP %s: no usable keep for %d fires (ids or digest): nothing written' % (D, len(ids)))
        return TP.day(D, fs, packs=pk, workers=WORKERS)
    t0 = time.time(); fires = TP.fire_rows('engine', D, packs=flp)
    pout, pman = tpday(fires)
    out, man = G.day(D, fires, inputs={'TRUTH_PATH': {D: (pout, pman)}}); s1 = time.time() - t0
    hp, h = PV.digest(pout), PG.digest(out)
    print('T5 RUN %s %s engine list: %d fires, %d rows, %d names in %.1f s' % (P_NAME, D, len(fires['rows']), sum(len(v) for v in out.values()), len(out), s1), flush=True)
    print('T5 TRUTH_PATH %s (the input): computed %s recorded %s: %s' % (D, hp, rec_path, 'NO_T5' if not rec_path else ('EQUAL' if hp == rec_path else 'DIFFERENT')), flush=True)
    print('T5 %s %s: computed %s recorded %s: %s' % (P_NAME, D, h, rec, 'NO_T5' if not rec else ('EQUAL' if h == rec else 'DIFFERENT')), flush=True)
    if rec and h != rec:
        sys.exit('STOP: T5 differs from the recorded hash')
    exh = AC.exh_fids(D, flp); fx = dict(fires, rows=[F for F in fires['rows'] if F['fid'] in exh])
    if len(fx['rows']) != RULED.get(D) or len(fx['rows']) != len(exh):
        sys.exit('STOP: %d EXHAUSTION fires, %d in the pack, ruled %s' % (len(fx['rows']), len(exh), RULED.get(D)))
    t0 = time.time(); px, pmx = tpday(fx)
    ox, mx = G.day(D, fx, inputs={'TRUTH_PATH': {D: (px, pmx)}}); s2 = round(time.time() - t0, 1)
    ix = {F['fid']: i for i, F in enumerate(fires['rows'])}
    sel = {n: [out[n][ix[F['fid']]] for F in fx['rows']] for n in out}
    same = sel == ox
    print('EXHAUSTION %s %s: %d fires, %d rows, %d names in %.1f s; a selection of the T5 run: %s' % (P_NAME, D, len(fx['rows']), sum(len(v) for v in ox.values()), len(ox), s2, 'YES' if same else 'NO'), flush=True)
    if not same:
        sys.exit('STOP: the EXHAUSTION rows are not a selection of the T5 run')
    ent = {F['fid']: F['e'] for F in fx['rows']}; ns = nr = 0
    for n in sorted(ox):
        try:
            ns += len(G.stamp_rows(n, ox[n], mx, D, entries=ent))
        except ValueError as e:
            nr += 1; print('T4 REFUSED %s: %s' % (n, e), flush=True)
    print('T4 %s %s: %d values stamped, %d names refused' % (P_NAME, D, ns, nr), flush=True)
    if nr:
        sys.exit('STOP: T4')
    AC.write_fidmap(os.path.join(WORK, 'FIDMAP_%s_%s_%s.tsv' % (P_NAME, D, RUN)), fx['rows'])
    w = G.l0b(ox, fx)
    k = 2 ** 20 if sys.platform == 'darwin' else 2 ** 10
    print('PEAK %s %s: this process %d MB, largest worker %d MB' % (P_NAME, D, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // k, resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // k), flush=True)
    info = write_day_file(D, P_NAME, EDITION, w, seconds=s2, t5_hash=h, t5_recorded=rec, root=root)
    print(info, flush=True)
    print('TEXT %s %s: text_sha16 %s, rows %s, file %s' % (P_NAME, D, info['text_sha16'], info['rows'], info['file']), flush=True)


if __name__ == '__main__':
    main()
