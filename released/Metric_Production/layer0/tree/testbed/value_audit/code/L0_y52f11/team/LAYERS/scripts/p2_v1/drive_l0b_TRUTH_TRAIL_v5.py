# drive_l0b_TRUTH_TRAIL_v5.py (LAYERS, 11 Oct 2026) = edition 4 d1b4b88bca647b37 (ARCH APPROVED 09:22:07Z) made HOME-NEUTRAL, TWO lines, both
# back to the original work_HCK2/drivers/drive_l0b_TRUTH_TRAIL_v3.py 3d635bac0962bfd5 in meaning: CODE names the Mac code folder (any home
# maps it to its own), and WORK names the WDBLACK data folder by its parts (no home maps a data folder; as a whole string a home would map it
# to the copied drivers' folder). Nothing else. Edition 4's text:
# drive_l0b_TRUTH_TRAIL_v4.py (LAYERS for ARCH's P2_SPEC_V1 56c70b5355aa71f0 (c), 11 Oct 2026; PAPER F258). IMPORT ONLY. = the L0_v1 home's
# copy of work_HCK2/drivers/drive_l0b_TRUTH_TRAIL_v3.py (688066c022f67290 = the original 3d635bac0962bfd5 with the home's CODE and WORK lines;
# ARCH's review N2) line for line with ONE change: --t3 is OPTIONAL. THE OWNER, 11 Oct (about 10:40 Berlin), to
# ARCH's question when the checks that recompute a result should run: "Once per code change (Recommended)". So in the daily build no T3 job
# runs (TRUTH_TRAIL_T3's register row OUT) and this driver runs WITHOUT --t3: the fires and the TRUTH_PATH file as edition 3 reads them,
# day() ONCE (2 workers), then edition 3's own checks unchanged: T4, HEALTH H1 to H4, ALIGNMENT in memory, the write by l0b_write_v2, the
# ALIGNMENT of the written file read back; the manifest's t5_hash is the built rows' digest as before, its t5_recorded '' (no T3 job), so its
# verdict is NO_T5 (l0b_write_v2 line 87), which the pool accepts (day_build_v58 line 679: NO_T5 or EQUAL). WITH --t3 it is edition 3 exactly
# (the T3 result checked, the T5 compare, EQUAL): the proof job, once per code change. The data file's text does not name the job or the T3
# result (l0b_write_v2's banner), so the rows written with or without --t3 are the same text: the proof of 15 Sep and 8 Oct.
# Usage: drive_l0b_TRUTH_TRAIL_v4.py <D> --run <job id> [--t3 <T3 result file>] [--root <l0b root>] [--workers 2]
#        python3 drive_l0b_TRUTH_TRAIL_v4.py --selftest      (fake modules: no data read, no file written outside a temporary folder)
# Edition 3's header follows.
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
WORK = os.path.join('${DATA_DRIVE}/volat_year_20250910/work', 'work_HCK2', 'drivers')   # the data stays on the WDBLACK (the original's own folder), by parts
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
    if not RUN:                                                                   # edition 4: --t3 optional
        sys.exit('usage: drive_l0b_TRUTH_TRAIL_v4.py <D> --run <job id> [--t3 <T3 result file>] [--root <l0b root>] [--workers 2]')
    sh = lambda p: '%s@%s' % (os.path.basename(p), G.ST.sha16(p))
    R = None
    if t3p:                                                                       # edition 3's T3 path, unchanged
        t3p = t3p.replace('{D}', D); R = PR.read_result(t3p)
    print('driver %s; edition %s; prover %s; writer %s; day %s; root %s; T3 result %s' % (sh(os.path.abspath(__file__)), sh(G.__file__),
          sh(PR.__file__), sh(W2.__file__), D, root or 'the writer root', ('%s (%s, job %s)' % (t3p, G.ST.sha16(t3p), R.get('job'))) if R is not None
          else 'NONE: no T3 job in the daily build (the owner 11 Oct: once per code change); day() once, verdict NO_T5'), flush=True)
    if R is not None:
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
          R['fires'] if R else '-', fsha, R['fids_sha16'] if R else '-', PR.ruled_row(D), tpf, os.path.realpath(tpf), tp_sha, R['truth_path_sha16'] if R else '-'), flush=True)
    if R is not None and (str(len(fx['rows'])) != R['fires'] or fsha != R['fids_sha16'] or tp_sha != R['truth_path_sha16']):
        sys.exit('STOP: the fires or the TRUTH_PATH file differ from the day T3 job: nothing written')
    out, man = G.day(D, fx, packs=pk, workers=workers); s1 = round(time.time() - t0, 1)
    built = G.on_grid(out); dd, gd = PR.digest(out), PR.digest(built); msha = hashlib.sha256(man.encode()).hexdigest()[:16]
    if R is not None:
        same = (dd, gd, msha) == (R['day_digest'], R['grid_digest'], R['manifest_sha16'])
        print('T5 TRUTH_TRAIL %s: %d fires, %d rows, %d names in %.1f s: day() %s (T3 %s), built %s (T3 %s), manifest %s (T3 %s): %s' % (D, len(fx['rows']),
              sum(len(v) for v in out.values()), len(out), s1, dd, R['day_digest'], gd, R['grid_digest'], msha, R['manifest_sha16'], 'EQUAL' if same else 'DIFFERENT'), flush=True)
        if not same:
            sys.exit('STOP: T5 differs from the day T3 job: nothing written')
    else:
        print('T5 TRUTH_TRAIL %s: %d fires, %d rows, %d names in %.1f s: day() %s, built %s, manifest %s: NO_T5 (no T3 job: once per code change)' % (
              D, len(fx['rows']), sum(len(v) for v in out.values()), len(out), s1, dd, gd, msha), flush=True)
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
        W2.configure(job=RUN, driver=os.path.abspath(__file__), command='drive_l0b_TRUTH_TRAIL_v4.py %s --run %s%s' % (D, RUN, (' --t3 %s' % t3p) if R is not None else ''), settings=G.SETTINGS)
    info = W2.write_day_file(D, 'TRUTH_TRAIL', G.__file__, b, seconds=s1, t5_hash=gd, t5_recorded=R['grid_digest'] if R is not None else '', root=root); del b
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


def selftest():
    """fake modules in sys.modules: G (the producer), PR (the prover), OT, W2 (the writer); main() run with and without --t3"""
    import tempfile, types, io, contextlib
    t = tempfile.mkdtemp(prefix='trt4_'); ok = []; global WORK
    WORK = t + '/work'; calls = {'day': 0, 'write': []}
    st = types.SimpleNamespace(sha16=lambda p: 'abc')
    G = types.ModuleType('G'); G.__file__ = '/x/prod_TRUTH_TRAIL_v3.py'; G.SETTINGS = '/x/S.tsv'; G.ST = st
    def day(D, fx, packs=None, workers=1):
        calls['day'] += 1; return {'N1': [1, 2]}, 'MAN'
    G.day = day; G.on_grid = lambda out: out; G.l0b = lambda out, fx: ['row1', 'row2']
    PR = types.ModuleType('prove_TRUTH_TRAIL_v3'); PR.__file__ = '/x/prove.py'; PR.L0B = t + '/l0b'
    PR.read_result = lambda p: dict(job='J9', day='20260915', verdict='PASS', t5='PASS', producer='prod_TRUTH_TRAIL_v3.py@abc', producer_v1='prod_TRUTH_TRAIL_v3.py@abc',
                                    prover='prove.py@abc', reading='oracle.py@abc', settings='S.tsv@abc', fires='2', fids_sha16='F', truth_path_sha16='abc',
                                    day_digest='DG', grid_digest='DG', manifest_sha16=__import__('hashlib').sha256(b'MAN').hexdigest()[:16])
    PR.packs_for = lambda rd: rd; PR.exh_fires = lambda D, p: {'rows': [{'fid': 'a'}, {'fid': 'b'}]}; PR.fids_sha16 = lambda fx: 'F'
    PR.ruled_row = lambda D: 'RULED 2'; PR.digest = lambda x: 'DG'; PR.t4 = lambda out, man, D, fx: (2, 0, 0, [])
    PR.tp_read = lambda p: ([], []); PR.health = lambda D, fx, b, tp, f: ([], {'H1': 2}); PR.align_rows = lambda b, fx: (2, 0)
    PR.alignment = lambda f, fx: (2, 1, 0, 0, [])
    OT = types.ModuleType('oracle_TRUTH_TRAIL_v2'); OT.__file__ = '/x/oracle.py'
    W2 = types.ModuleType('l0b_write_v2'); W2.__file__ = '/x/l0b_write_v2.py'; W2.CONF = {'job': None}; W2.root_dir = lambda r: r or t + '/root'
    W2.configure = lambda **kw: W2.CONF.update(job=kw['job'], command=kw['command'])
    def wdf(D, P, ed, b, seconds=None, t5_hash=None, t5_recorded=None, root=None):
        calls['write'].append((t5_hash, t5_recorded)); return dict(file='/x/f', rows=2, text_sha16='T', verdict='NO_T5' if not t5_recorded else ('EQUAL' if t5_hash == t5_recorded else 'DIFFERENT'))
    W2.write_day_file = wdf
    EL = types.ModuleType('edition_loader_v1'); EL.load = lambda P: G
    keep = dict((k, sys.modules.get(k)) for k in ('edition_loader_v1', 'prove_TRUTH_TRAIL_v3', 'oracle_TRUTH_TRAIL_v2', 'l0b_write_v2'))
    sys.modules.update({'edition_loader_v1': EL, 'prove_TRUTH_TRAIL_v3': PR, 'oracle_TRUTH_TRAIL_v2': OT, 'l0b_write_v2': W2})
    os.makedirs(t + '/root/20260915'); open(t + '/root/20260915/TRUTH_PATH.tsv.gz', 'w').write('tp')
    argv0 = sys.argv

    def run(*a):
        sys.argv = ['drive_l0b_TRUTH_TRAIL_v4.py'] + list(a); buf = io.StringIO(); rc = 0
        try:
            with contextlib.redirect_stdout(buf):
                main()
        except SystemExit as e:
            rc = e.code if isinstance(e.code, int) else str(e.code)
        finally:
            sys.argv = argv0
        return rc, buf.getvalue()
    try:
        rc, out = run('20260915', '--run', 'J1')
        ok.append(('without --t3: day() once, the write with t5_recorded \'\' (NO_T5), the command names no T3', rc == 0 and calls['day'] == 1
                   and calls['write'][-1] == ('DG', '') and 'NO_T5 (no T3 job' in out and '--t3' not in W2.CONF['command']))
        W2.CONF['job'] = None
        rc, out = run('20260915', '--run', 'J2', '--t3', t + '/T3_{D}.tsv')
        ok.append(('with --t3: edition 3 exactly: the T3 result checked, T5 EQUAL, written with the T3 job\'s digest', rc == 0 and calls['day'] == 2
                   and calls['write'][-1] == ('DG', 'DG') and 'EQUAL' in out and ' --t3 ' in W2.CONF['command']))
        W2.CONF['job'] = None; rr = PR.read_result; PR.read_result = lambda p: dict(rr(p), fires='3')
        rc, out = run('20260915', '--run', 'J3', '--t3', t + '/T3.tsv'); PR.read_result = rr
        ok.append(('with --t3 and other fires than the T3 job\'s: STOP, nothing written (planted)', isinstance(rc, str) and 'differ from the day T3 job' in rc and len(calls['write']) == 2))
        W2.CONF['job'] = None; rd = PR.read_result; PR.read_result = lambda p: dict(rd(p), day_digest='XX')
        rc, out = run('20260915', '--run', 'J4', '--t3', t + '/T3.tsv'); PR.read_result = rd
        ok.append(('with --t3 and another day() digest: STOP, nothing written (planted)', isinstance(rc, str) and 'T5 differs' in rc and len(calls['write']) == 2))
        W2.CONF['job'] = None; h0 = PR.health; PR.health = lambda D, fx, b, tp, f: (['H2 FAIL x'], {})
        rc, out = run('20260915', '--run', 'J5'); PR.health = h0
        ok.append(('without --t3 the checks stay: a health failure STOPS, nothing written (planted)', isinstance(rc, str) and 'health check failed' in rc and len(calls['write']) == 2))
        rc, out = run('20260915')
        ok.append(('no --run: the usage, nothing run', isinstance(rc, str) and rc.startswith('usage') and calls['day'] == 4))
    finally:
        for k, v in keep.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v
    for n, v in ok:
        print('%s %s' % ('PASS' if v else 'FAIL', n))
    print('UNITS drive_l0b_TRUTH_TRAIL_v4: %d PASS / %d FAIL' % (sum(1 for _, v in ok if v), sum(1 for _, v in ok if not v)))
    return 0 if all(v for _, v in ok) else 1


if __name__ == '__main__':
    if sys.argv[1:2] == ['--selftest']:
        sys.exit(selftest())
    main()
