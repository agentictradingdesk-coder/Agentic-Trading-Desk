#!/usr/bin/env python3
# drive_fid_TRUTH_GN_v9.py (LAYERS, 11 Oct 2026) = edition 8 52b529215a3939bf (ARCH APPROVED 09:22:07Z) made HOME-NEUTRAL, ONE line:
# V7DIR and V7_SHA16 name edition 7's ORIGINAL (work_JUDGE/t5fix, 62ddce01cfbbd987), not the L0_v1 home's copy, so make_home maps them
# into ANY home (the folder to its copy, the sha16 to the copy's by the fingerprint cascade); nothing else. Edition 8's text:
# drive_fid_TRUTH_GN_v8.py (LAYERS for ARCH's P2_SPEC_V1 56c70b5355aa71f0 (a), 11 Oct 2026; PAPER F258) = drive_fid_TRUTH_GN_v7.py (03a0005ecdb6e133,
# imported by name from its folder and checked by its sha16, as v7 imports v5) with ONE change: on a day whose T5 hash is NOT recorded (EDS'
# REC has no entry for D: every day of the chain since v7), no run on the engine list. THE OWNER, 11 Oct (about 10:40 Berlin), to ARCH's
# question when the checks that recompute a result should run: "Once per code change (Recommended)". So such a day runs edition 5's steps
# on the ruled EXHAUSTION fires only: the engine fire list read (the fire rows), the EXHAUSTION fids of the pack, the ruled count checked,
# TRUTH_PATH's rows of those fires (the keep's ruled call with --keep, else the day() call), G.day() on them, T4, the FIDMAP, l0b() and the
# write, with t5_hash '' (no T5 run: the manifest's verdict NO_T5 as before). Edition 5 already wrote the rows of THIS call (w = G.l0b(ox, fx)),
# never the T5 run's, so the written rows are the same; what goes is the T5 run (365 s for TRUTH_NET on 8 Oct) and its selection check.
# On a day WITH a recorded hash (the proof job's days): edition 7 exactly (the T5 run, its compare, the selection check).
# Usage: as edition 7 (through drive_db2_ruled_v1.py main <this file> <sha16> RULED -- <P> <D> --run <id> [--keep <dir>] [--root <dir>])
#        python3 drive_fid_TRUTH_GN_v8.py --selftest      (fake modules, a temporary folder)
import hashlib, os, sys, time
V7DIR = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_JUDGE/t5fix'; V7_SHA16 = '0ed959df209f07cb'
_SELF = sys.argv[1:2] == ['--selftest']
if not _SELF:
    if hashlib.sha256(open(os.path.join(V7DIR, 'drive_fid_TRUTH_GN_v7.py'), 'rb').read()).hexdigest()[:16] != V7_SHA16:
        raise SystemExit('STOP: drive_fid_TRUTH_GN_v7.py is not %s' % V7_SHA16)
    sys.path.insert(0, V7DIR)
    import drive_fid_TRUTH_GN_v7 as V7
    M = V7.M                                                                         # edition 5's module (EDS, RULED, WORK, main)
    RULED = V7.RULED                                                                 # the same dict object: drive_db2_ruled_v1 sets D's ruled count on it


def ruled_only(M, P_NAME, D, RUN, root, keep):
    """edition 5's steps on the ruled EXHAUSTION fires only (no T5 run on the engine list): -> the write's info"""
    import resource
    import edition_loader_v1 as EL
    TP = EL.load('TRUTH_PATH'); import prove_TRUTH_PATH_v5 as PV
    mod, prover, REC = M.EDS[P_NAME]
    G = EL.load('TRUTH_GRADE') if mod == 'TRUTH_GRADE' else EL.load('TRUTH_NET')
    import ab2_common_v1 as AC
    from l0b_write_v1 import write_day_file, sha16
    EDITION = os.path.abspath(G.__file__)
    flp = os.path.join(M.WORK, 'packs_%s_fire_list' % RUN)
    pk = {k: [os.path.join(M.SHARED, d)] + list(PV.PACKS[k]) + [os.path.join(M.TP1, 'packs_%s' % k), os.path.join(M.WORK, 'packs_%s_%s' % (RUN, k))] for k, d in (('BT', 'book_ticker_v2'), ('QU', 'quotes_v2'))}
    print('EDITION 8 %s %s: NO T5 RUN (no recorded hash for the day: the owner 11 Oct, once per code change); edition %s@%s, TRUTH_PATH %s@%s; root %s' % (
        P_NAME, D, os.path.basename(EDITION), sha16(EDITION), os.path.basename(TP.__file__), sha16(TP.__file__), root or 'the l0b root'), flush=True)
    K = []
    if keep:
        import gzip, pickle
        kp = os.path.join(keep, 'TPKEEP_%s_%s.pkl.gz' % (D, sha16(TP.__file__)))
        if not os.path.exists(kp):
            sys.exit('STOP: TPKEEP %s: no keep %s (the TRUTH_PATH member of this build keeps it; rebuild TRUTH_PATH in the same build, or run without --keep)' % (D, kp))
        with gzip.open(kp, 'rb') as fh:
            kd = pickle.load(fh)
        K = kd['calls'] if kd.get('D') == D and kd.get('tp4_sha16') == sha16(TP.__file__) else []
        print('TPKEEP %s: %s sha16 %s, %d calls, edition %s' % (D, kp, sha16(kp), len(K), kd.get('tp4_sha16')), flush=True)
    t0 = time.time(); fires = TP.fire_rows('engine', D, packs=flp)
    exh = AC.exh_fids(D, flp); fx = dict(fires, rows=[F for F in fires['rows'] if F['fid'] in exh])
    if len(fx['rows']) != M.RULED.get(D) or len(fx['rows']) != len(exh):
        sys.exit('STOP: %d EXHAUSTION fires, %d in the pack, ruled %s' % (len(fx['rows']), len(exh), M.RULED.get(D)))
    ids = [F['fid'] for F in fx['rows']]; px = None
    for c in K:
        if c['fids'] == ids:
            if PV.digest(c['out']) == c['digest']:
                print('TPKEEP USED: %d fires, digest %s' % (len(ids), c['digest']), flush=True); px, pmx = c['out'], c['man']
            else:
                print('TPKEEP NOT USED: %d fires, the rows loaded do not give the keep\'s digest %s' % (len(ids), c['digest']), flush=True)
            break
    if px is None:
        if keep:
            sys.exit('STOP: TPKEEP %s: no usable keep for %d fires (ids or digest): nothing written' % (D, len(ids)))
        px, pmx = TP.day(D, fx, packs=pk, workers=M.WORKERS)
    ox, mx = G.day(D, fx, inputs={'TRUTH_PATH': {D: (px, pmx)}}); s2 = round(time.time() - t0, 1)
    print('EXHAUSTION %s %s: %d fires, %d rows, %d names in %.1f s (no T5 run, no selection check)' % (P_NAME, D, len(fx['rows']), sum(len(v) for v in ox.values()), len(ox), s2), flush=True)
    ent = {F['fid']: F['e'] for F in fx['rows']}; ns = nr = 0
    for n in sorted(ox):
        try:
            ns += len(G.stamp_rows(n, ox[n], mx, D, entries=ent))
        except ValueError as e:
            nr += 1; print('T4 REFUSED %s: %s' % (n, e), flush=True)
    print('T4 %s %s: %d values stamped, %d names refused' % (P_NAME, D, ns, nr), flush=True)
    if nr:
        sys.exit('STOP: T4')
    AC.write_fidmap(os.path.join(M.WORK, 'FIDMAP_%s_%s_%s.tsv' % (P_NAME, D, RUN)), fx['rows'])
    w = G.l0b(ox, fx)
    k = 2 ** 20 if sys.platform == 'darwin' else 2 ** 10
    print('PEAK %s %s: this process %d MB, largest worker %d MB' % (P_NAME, D, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // k, resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // k), flush=True)
    info = write_day_file(D, P_NAME, EDITION, w, seconds=s2, t5_hash='', t5_recorded=None, root=root)
    print(info, flush=True)
    print('TEXT %s %s: text_sha16 %s, rows %s, file %s' % (P_NAME, D, info['text_sha16'], info['rows'], info['file']), flush=True)
    return info


def main():
    P_NAME, D = sys.argv[1], sys.argv[2]
    if M.EDS[P_NAME][2].get(D):                                                       # a recorded day: edition 7 exactly (the proof job's days)
        print('EDITION 8 %s %s: a recorded T5 hash: edition 7 (the T5 run on the engine list, its compare)' % (P_NAME, D), flush=True)
        return V7.main()
    RUN = sys.argv[sys.argv.index('--run') + 1]
    root = sys.argv[sys.argv.index('--root') + 1] if '--root' in sys.argv else None
    keep = sys.argv[sys.argv.index('--keep') + 1] if '--keep' in sys.argv else None
    return ruled_only(M, P_NAME, D, RUN, root, keep)


def selftest():
    import tempfile, types, io, contextlib, gzip, pickle
    global M, V7
    t = tempfile.mkdtemp(prefix='gn8_'); ok = []; calls = {'tp': [], 'g': [], 'write': [], 'v7': 0}
    M = types.SimpleNamespace(EDS={'TRUTH_NET': ('TRUTH_NET', 'prove_TRUTH_NET_v3', {'20260917': ('h', 'hp')})}, RULED={'20260915': 2}, WORK=t, SHARED=t + '/s', TP1=t + '/tp1', WORKERS=8)
    V7 = types.SimpleNamespace(main=lambda: calls.__setitem__('v7', calls['v7'] + 1))
    eng = {'rows': [{'fid': f, 'coin': 'X', 'e': 1, 'side': 'L'} for f in ('a', 'b', 'c', 'd', 'e')]}
    TP = types.ModuleType('TP'); TP.__file__ = t + '/prod_TRUTH_PATH_v5.py'; open(TP.__file__, 'w').write('tp')
    TP.fire_rows = lambda kind, D, packs=None: eng
    TP.day = lambda D, fs, packs=None, workers=1: (calls['tp'].append([F['fid'] for F in fs['rows']]) or ({'P': [1] * len(fs['rows'])}, 'MAN'))
    G = types.ModuleType('G'); G.__file__ = t + '/prod_TRUTH_NET_v3.py'; open(G.__file__, 'w').write('g')
    G.day = lambda D, fs, inputs=None: (calls['g'].append([F['fid'] for F in fs['rows']]) or ({'N': [1] * len(fs['rows'])}, 'GM'))
    G.stamp_rows = lambda n, rows, m, D, entries=None: rows; G.l0b = lambda o, fx: ['w'] * len(fx['rows'])
    EL = types.ModuleType('edition_loader_v1'); EL.load = lambda P: TP if P == 'TRUTH_PATH' else G
    PV = types.ModuleType('prove_TRUTH_PATH_v5'); PV.PACKS = {'BT': [], 'QU': []}; PV.digest = lambda o: 'DG%d' % len(o['P'])
    AC = types.ModuleType('ab2_common_v1'); AC.exh_fids = lambda D, flp: {'b', 'd'}; AC.write_fidmap = lambda p, rows: open(p, 'w').write('%d' % len(rows))
    WR = types.ModuleType('l0b_write_v1'); WR.sha16 = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
    WR.write_day_file = lambda D, P, ed, w, seconds=None, t5_hash=None, t5_recorded=None, root=None: (calls['write'].append((len(w), t5_hash, t5_recorded)) or dict(text_sha16='T', rows=len(w), file='/x', verdict='NO_T5'))
    names = ('edition_loader_v1', 'prove_TRUTH_PATH_v5', 'ab2_common_v1', 'l0b_write_v1')
    keepm = dict((k, sys.modules.get(k)) for k in names); sys.modules.update(dict(zip(names, (EL, PV, AC, WR))))
    argv0 = sys.argv

    def run(*a):
        sys.argv = ['drive_fid_TRUTH_GN_v8.py'] + list(a); buf = io.StringIO(); rc = 0
        try:
            with contextlib.redirect_stdout(buf):
                main()
        except SystemExit as e:
            rc = e.code if isinstance(e.code, int) else str(e.code)
        finally:
            sys.argv = argv0
        return rc, buf.getvalue()
    try:
        rc, out = run('TRUTH_NET', '20260915', '--run', 'J1')
        ok.append(('an unrecorded day: TRUTH_PATH and G.day() on the 2 ruled fires only (no engine-list run), written with t5_hash \'\'', rc == 0
                   and calls['tp'] == [['b', 'd']] and calls['g'] == [['b', 'd']] and calls['write'] == [(2, '', None)] and 'NO T5 RUN' in out))
        rc, out = run('TRUTH_NET', '20260917', '--run', 'J2')
        ok.append(('a recorded day: edition 7 exactly', rc == 0 and calls['v7'] == 1 and len(calls['write']) == 1))
        M.RULED['20260915'] = 3
        rc, out = run('TRUTH_NET', '20260915', '--run', 'J3'); M.RULED['20260915'] = 2
        ok.append(('a ruled count that is not the pack\'s: STOP, nothing written (planted)', isinstance(rc, str) and 'ruled 3' in rc and len(calls['write']) == 1))
        kd = t + '/keep'; os.makedirs(kd)
        with gzip.open(os.path.join(kd, 'TPKEEP_20260915_%s.pkl.gz' % WR.sha16(TP.__file__)), 'wb') as fh:
            pickle.dump(dict(D='20260915', tp4_sha16=WR.sha16(TP.__file__), calls=[dict(fids=['b', 'd'], out={'P': [7, 7]}, man='KM', digest='DG2')]), fh)
        n0 = len(calls['tp']); rc, out = run('TRUTH_NET', '20260915', '--run', 'J4', '--keep', kd)
        ok.append(('--keep with the ruled call: TRUTH_PATH taken from the keep, no day() call', rc == 0 and len(calls['tp']) == n0 and 'TPKEEP USED: 2 fires' in out and len(calls['write']) == 2))
        kd2 = t + '/keep2'; os.makedirs(kd2)
        with gzip.open(os.path.join(kd2, 'TPKEEP_20260915_%s.pkl.gz' % WR.sha16(TP.__file__)), 'wb') as fh:
            pickle.dump(dict(D='20260915', tp4_sha16=WR.sha16(TP.__file__), calls=[dict(fids=['a', 'b', 'c', 'd', 'e'], out={'P': [7] * 5}, man='KM', digest='DG5')]), fh)
        rc, out = run('TRUTH_NET', '20260915', '--run', 'J5', '--keep', kd2)
        ok.append(('--keep holding only the engine-list call (an edition 13 TRUTH_PATH): STOP, nothing written (planted: the three change together)', isinstance(rc, str)
                   and 'no usable keep' in rc and len(calls['write']) == 2))
    finally:
        for k, v in keepm.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v
    for n, v in ok:
        print('%s %s' % ('PASS' if v else 'FAIL', n))
    print('UNITS drive_fid_TRUTH_GN_v8: %d PASS / %d FAIL' % (sum(1 for _, v in ok if v), sum(1 for _, v in ok if not v)))
    return 0 if all(v for _, v in ok) else 1


if __name__ == '__main__':
    if _SELF:
        sys.exit(selftest())
    main()
