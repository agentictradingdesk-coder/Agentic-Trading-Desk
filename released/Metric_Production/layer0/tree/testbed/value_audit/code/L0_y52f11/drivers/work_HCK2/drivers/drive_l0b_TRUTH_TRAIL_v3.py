# drive_l0b_TRUTH_TRAIL_v3.py (HCK2 for the JUDGE, 6 Oct 2026, board gH; PAPER F258). IMPORT ONLY (FOR ALL 21:41:50Z; FOR HCK2 21:52:59Z) =
# work_TRT/drive_l0b_TRUTH_TRAIL_v2.py (aafdb78943bb4d8a) line for line with these changes only: TRUTH_TRAIL is the edition in force, loaded
# through code/edition_loader_v1.py (EL.load('TRUTH_TRAIL')), never by file name; the prover is prove_TRUTH_TRAIL_v3 (its T3 result is the
# one this driver checks); producer_v1 is the producer itself when the edition is one file (v3). Edition 2's header follows.
# drive_l0b_TRUTH_TRAIL_v2.py (TRT, the JUDGE lane, 6 Oct 2026, board t2). PAPER F258. One l0b day <D> of TRUTH_TRAIL edition 2
# (code/prod_TRUTH_TRAIL_v2.py; card registers/CARD_TRUTH_TRAIL_V3.md), with NO FIXED NUMBER: the fire count, the fids and the digests are
# the day's own T3 job's (--t3 <its T3_RESULT_TRUTH_TRAIL_<D>.tsv>, written by prove_TRUTH_TRAIL_v2.py --t3 --t5 on this day; '{D}' in the
# path is the day). It stops, writing nothing, unless: that result is of D with verdict PASS and T5 PASS, made by the same producer, prover,
# reading and settings; the fires read now (the engine's CUSUM EXHAUSTION triggers of D, every one of the pack) are its fires (count and fids);
# the TRUTH_PATH file its H3 reads (the writer's root when it holds D's, else volat_l0b/<D>) is the one that job read; day() (2 workers)
# gives its day() digest, its built-rows digest and its manifest; T4 (every row stamped at its built time, 0 refused, 0 faults); H1 to H4
# (H1 with TRUTH_PATH's fids, H2 at grid(e + W)); ALIGNMENT of the built rows in memory (0 off their mark). Then the rows are written by
# l0b_write_v2 in the fire id form on the grid (t5 = the built rows' digest, recorded = the T3 job's: EQUAL), and the written file is read
# back (ALIGNMENT, 0 off). Packs: DB2_PACKS_ROOT when the builder sets it, then packs_l0b, the value_audit packs, this run's own folder.
# Usage: drive_l0b_TRUTH_TRAIL_v2.py <D> --run <job id> --t3 <T3 result file> [--root <l0b root>] [--workers 2]
#   (no --root: the writer's own root, the build; a test root: --root <folder>)
import os, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
if not os.path.isdir(CODE):
    CODE = os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')
WORK = '${DATA_DRIVE}/judge_scratch/work_HCK2/drivers'   # L0_v1: the data stays on the WDBLACK (this was the file's own folder)
sys.path.insert(0, CODE)


def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def main():
    import hashlib, resource
    import edition_loader_v1 as EL
    G = EL.load('TRUTH_TRAIL')                                                    # the in-force edition of TRUTH_TRAIL
    import prove_TRUTH_TRAIL_v3 as PR
    import oracle_TRUTH_TRAIL_v2 as OT
    import l0b_write_v2 as W2
    D = sys.argv[1]; RUN = arg('--run'); root = arg('--root'); workers = int(arg('--workers', '2')); t3p = arg('--t3')
    if not RUN or not t3p:
        sys.exit('usage: drive_l0b_TRUTH_TRAIL_v3.py <D> --run <job id> --t3 <T3 result file> [--root <l0b root>] [--workers 2]')
    t3p = t3p.replace('{D}', D); R = PR.read_result(t3p); sh = lambda p: '%s@%s' % (os.path.basename(p), G.ST.sha16(p))
    print('driver %s; edition %s; prover %s; writer %s; day %s; root %s; T3 result %s (%s, job %s)' % (sh(os.path.abspath(__file__)), sh(G.__file__),
          sh(PR.__file__), sh(W2.__file__), D, root or 'the writer root', t3p, G.ST.sha16(t3p), R.get('job')), flush=True)
    want = [('day', D), ('verdict', 'PASS'), ('t5', 'PASS'), ('producer', sh(G.__file__)), ('producer_v1', sh(getattr(G, 'V1', G).__file__)), ('prover', sh(PR.__file__)),
            ('reading', sh(OT.__file__)), ('settings', sh(G.SETTINGS))]
    bad = ['%s: the T3 job %r, here %r' % (k, R.get(k), v) for k, v in want if R.get(k) != v]
    if bad:
        sys.exit('STOP: the T3 result does not hold for this day: %s' % '; '.join(bad))
    rd = os.path.join(WORK, 'run_%s_%s' % (D, RUN)); os.makedirs(rd, exist_ok=False)
    pk = PR.packs_for(rd); t0 = time.time(); fx = PR.exh_fires(D, os.path.join(rd, 'packs_fire_list')); fsha = PR.fids_sha16(fx)
    wr = W2.root_dir(root); tpf = os.path.join(wr, D, 'TRUTH_PATH.tsv.gz')
    if not os.path.exists(tpf):
        tpf = os.path.join(PR.L0B, D, 'TRUTH_PATH.tsv.gz')
    tp_sha = G.ST.sha16(tpf)
    print('FIRES TRUTH_TRAIL %s: %d (the T3 job %s), fids %s (%s); RULED_FIRES beside: %s; TRUTH_PATH %s (%s) %s (the T3 job %s)' % (D, len(fx['rows']),
          R['fires'], fsha, R['fids_sha16'], PR.ruled_row(D), tpf, os.path.realpath(tpf), tp_sha, R['truth_path_sha16']), flush=True)
    if str(len(fx['rows'])) != R['fires'] or fsha != R['fids_sha16'] or tp_sha != R['truth_path_sha16']:
        sys.exit('STOP: the fires or the TRUTH_PATH file differ from the day T3 job: nothing written')
    out, man = G.day(D, fx, packs=pk, workers=workers); s1 = round(time.time() - t0, 1)
    built = G.on_grid(out); dd, gd = PR.digest(out), PR.digest(built); msha = hashlib.sha256(man.encode()).hexdigest()[:16]
    same = (dd, gd, msha) == (R['day_digest'], R['grid_digest'], R['manifest_sha16'])
    print('T5 TRUTH_TRAIL %s: %d fires, %d rows, %d names in %.1f s: day() %s (T3 %s), built %s (T3 %s), manifest %s (T3 %s): %s' % (D, len(fx['rows']),
          sum(len(v) for v in out.values()), len(out), s1, dd, R['day_digest'], gd, R['grid_digest'], msha, R['manifest_sha16'], 'EQUAL' if same else 'DIFFERENT'), flush=True)
    if not same:
        sys.exit('STOP: T5 differs from the day T3 job: nothing written')
    nv, ne, bad4, ref = PR.t4(out, man, D, fx)
    for x in ref[:20]:
        print('T4 REFUSED %s' % x)
    print('T4 TRUTH_TRAIL %s: %d values and %d empties stamped at their built time, %d faults, %d names refused' % (D, nv, ne, bad4, len(ref)), flush=True)
    if bad4 or ref:
        sys.exit('STOP: T4: nothing written')
    tp, tp_fids = PR.tp_read(tpf); hf, hc = PR.health(D, fx, built, tp, tp_fids); del built, tp
    for x in hf[:100]:
        print(x)
    print('HEALTH TRUTH_TRAIL %s (TRUTH_PATH %s): H1 to H4 %s; %s' % (D, tp_sha, 'PASS' if not hf else 'FAIL (%d)' % len(hf), sorted(hc.items())), flush=True)
    if hf:
        sys.exit('STOP: a health check failed: nothing written')
    b = G.l0b(out, fx); na, nb = PR.align_rows(b, fx)
    print('ALIGNMENT TRUTH_TRAIL %s (the built rows in memory): %d rows, %d off their mark' % (D, na, nb), flush=True)
    if nb:
        sys.exit('STOP: ALIGNMENT: nothing written')
    if not W2.CONF['job']:
        W2.configure(job=RUN, driver=os.path.abspath(__file__), command='drive_l0b_TRUTH_TRAIL_v3.py %s --run %s --t3 %s' % (D, RUN, t3p), settings=G.SETTINGS)
    info = W2.write_day_file(D, 'TRUTH_TRAIL', G.__file__, b, seconds=s1, t5_hash=gd, t5_recorded=R['grid_digest'], root=root); del b
    n, nn, off, wrong, badl = PR.alignment(info['file'], fx)
    for x in badl:
        print('ALIGNMENT %s' % x)
    print('ALIGNMENT TRUTH_TRAIL %s (the written file read back): %d rows, %d names, %d off the grid, %d off their mark: %s' % (D, n, nn, off, wrong,
          'PASS' if not off and not wrong and n == na else 'FAIL'), flush=True)
    k = 2 ** 20 if sys.platform == 'darwin' else 2 ** 10
    print('PEAK TRUTH_TRAIL %s: this process %d MB, largest worker %d MB' % (D, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // k, resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // k), flush=True)
    print(info, flush=True)
    print('TEXT TRUTH_TRAIL %s: text_sha16 %s, rows %s, file %s, verdict %s' % (D, info['text_sha16'], info['rows'], info['file'], info['verdict']), flush=True)
    if off or wrong or n != na:
        sys.exit('STOP: the written file fails ALIGNMENT: do not seal it')


if __name__ == '__main__':
    main()
