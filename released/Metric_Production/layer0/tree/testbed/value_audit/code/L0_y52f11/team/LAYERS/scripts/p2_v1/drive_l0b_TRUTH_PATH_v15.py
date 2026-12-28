#!/usr/bin/env python3
# drive_l0b_TRUTH_PATH_v15.py (LAYERS, 11 Oct 2026) = edition 14 faf9aeebfc7fc7ce (ARCH APPROVED 09:22:07Z) made HOME-NEUTRAL, ONE line:
# V13DIR and V13_SHA16 name edition 13's ORIGINAL (work_JUDGE/t5fix, bae897d7be4e388b), not the L0_v1 home's copy, so make_home maps them
# into ANY home (the folder to its copy, the sha16 to the copy's by the fingerprint cascade); nothing else. Edition 14's text:
# drive_l0b_TRUTH_PATH_v14.py (LAYERS for ARCH's P2_SPEC_V1 56c70b5355aa71f0 (b), 11 Oct 2026; PAPER F258). EDITION 14 of TRUTH_PATH's l0b driver =
# edition 13 (work_JUDGE/t5fix/drive_l0b_TRUTH_PATH_v13.py 192257de8dcd3406, imported by name from its folder and checked by its sha16, as v13
# imports v11) with ONE change: on a day with neither a recorded T5 hash (edition 4's REC) nor an edition 2 build (PREV_T5) for D (every day of
# the chain since v13), edition 4's main makes ONE call, on the ruled EXHAUSTION fires: no T5 run on the engine list. THE OWNER, 11 Oct (about
# 10:40 Berlin), to ARCH's question when the checks that recompute a result should run: "Once per code change (Recommended)".
# Why the written file is the same: edition 4 wrote the T5 run's rows of the EXHAUSTION fires (sel) and STOPPED unless the call on those fires
# alone gave THE SAME TEXT (its 'WRITTEN FORM' line, every built day); edition 14 writes that call's rows, through the same l0b() of edition 4
# and every check of edition 4 that reads one call (FID FORM, A FORM, GRID FORM, CLOCK, CHECK PATHS, CHECK ROWS, READBACK); the checks that
# compare the two calls (T5, T5 AGAINST THE EDITION 2 BUILD, INTEGERS, WRITTEN FORM) need the engine-list run and go with it. The manifest's
# t5_hash is '' (verdict NO_T5, as before). Edition 9's keep records the calls made, so its TPKEEP holds the one ruled call: the GN driver
# edition 8 reads it (edition 7 would stop: the three change together).
# On a day WITH REC or PREV_T5 (the proof job's days): edition 13 exactly.
# Usage: as edition 13 (through drive_db2_ruled_v1.py main <this file> <sha16> RULED_FIRES -- <D> <run> <root or -> [<keep folder>])
#        python3 drive_l0b_TRUTH_PATH_v14.py --selftest      (fake modules, a temporary folder)
import hashlib, os, sys, time
V13DIR = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/drivers/work_JUDGE/t5fix'; V13_SHA16 = 'ee8664c5024c86b1'
_SELF = sys.argv[1:2] == ['--selftest']
if not _SELF:
    if hashlib.sha256(open(os.path.join(V13DIR, 'drive_l0b_TRUTH_PATH_v13.py'), 'rb').read()).hexdigest()[:16] != V13_SHA16:
        raise SystemExit('STOP: drive_l0b_TRUTH_PATH_v13.py is not %s' % V13_SHA16)
    sys.path.insert(0, V13DIR)
    import drive_l0b_TRUTH_PATH_v13 as V13
    RULED_FIRES = V13.RULED_FIRES                    # the same dict object: drive_db2_ruled_v1 sets the day's ruled count on it
    D4 = V13.D4


def ruled_only(D4):
    """edition 4's main with ONE call, on the ruled EXHAUSTION fires (no T5 run on the engine list)"""
    D, RUN, ROOT = sys.argv[1], sys.argv[2], sys.argv[3]; ROOT = None if ROOT == '-' else ROOT; rec = D4.REC.get(D); D3 = D4.D3
    import prod_TRUTH_PATH_v1 as TP, prove_TRUTH_PATH_v2 as PV, prod_TRUTH_PATH_v2 as TP2, prod_TRUTH_PATH_v3 as TP3, prod_TRUTH_PATH_v4 as TP4
    from l0b_write_v1 import write_day_file, _row
    flp = os.path.join(D4.WORK, 'packs_%s_fire_list' % RUN)
    pk = {k: [os.path.join(D4.SHARED, d)] + list(PV.PACKS[k]) + [os.path.join(D4.TP1, 'packs_%s' % k), os.path.join(D4.WORK, 'packs_%s_%s' % (RUN, k))] for k, d in (('BT', 'book_ticker_v2'), ('QU', 'quotes_v2'))}
    print('PACKS fire list %s; BT %s; QU %s; producer %s' % (flp, pk['BT'], pk['QU'], os.path.basename(D4.EDITION)), flush=True)
    print('EDITION 14 TRUTH_PATH %s: NO T5 RUN (no REC and no PREV_T5 for the day: the owner 11 Oct, once per code change); one call on the ruled EXHAUSTION fires' % D, flush=True)
    fires = TP.fire_rows('engine', D, packs=flp)
    exh = D3.exh_fids(D, flp); fx = dict(fires, rows=[F for F in fires['rows'] if F['fid'] in exh])
    print('FIRES %s: %d EXHAUSTION fids in the engine pack, %d of them in the engine list, ruled %s' % (D, len(exh), len(fx['rows']), D4.RULED_FIRES.get(D)), flush=True)
    if len(exh) != D4.RULED_FIRES.get(D) or len(fx['rows']) != len(exh):
        sys.exit('STOP: the EXHAUSTION fires are not the ruled count, or a fid is missing from the engine list; nothing written')
    t0 = time.time(); sel, mx = TP.day(D, fx, packs=pk, workers=D4.WORKERS); s2 = round(time.time() - t0, 1)
    print('EXHAUSTION %s: the call on the %d fires %d rows, %d names in %.1f s; its digest %s' % (D, len(fx['rows']), sum(len(v) for v in sel.values()), len(sel), s2, PV.digest(sel)), flush=True)
    res = TP2.l0b(sel, fx['rows'])
    old = D3.expand(TP, sel, fx['rows'])
    same = sorted(old) == sorted(res) and all(len(old[n]) == len(res[n]) and all(a[:6] == b[:6] and a[6] == b[6] + ',fid=' + b[6].split(',')[0][5:] for a, b in zip(res[n], old[n])) for n in old)
    print('FID FORM %s: edition 2\'s l0b() rows are TP1\'s expand() rows with fid=<the FIRE tag\'s fid> after the flags: %s' % (D, 'YES' if same else 'NO'), flush=True)
    del old
    if not same:
        sys.exit('STOP: the fid form')
    r3 = TP3.l0b(sel, fx['rows']); ok3, mv3, n3, why3 = D3.a_form(res, r3)
    print('A FORM %s: edition 3\'s l0b() rows are edition 2\'s with each path point at its known_at_us and AT:<its own as_of_us> after its STEP, every other row the same: %s (%d points moved of %d rows)%s' % (
        D, 'YES' if ok3 else 'NO', mv3, n3, ('; first: %s' % why3) if why3 else ''), flush=True)
    if not ok3:
        sys.exit('STOP: the A form; nothing written')
    r4 = TP4.l0b(sel, fx['rows']); ok4, na4, n4, why4 = D4.grid_form(r3, r4)
    print('GRID FORM %s: edition 4\'s l0b() rows are edition 3\'s with as_of_us = known_at_us = the first 5 s mark at or after it and AT:<it> after the STEP of ENTRY, FILLED and PATH, every other column the same: %s (%d rows given AT of %d rows)%s' % (
        D, 'YES' if ok4 else 'NO', na4, n4, ('; first: %s' % why4) if why4 else ''), flush=True)
    if not ok4:
        sys.exit('STOP: the grid form; nothing written')
    res = r4; r3 = None
    cn, coff, ckn, cnoat, cfar = D4.clock(res)
    print('CLOCK %s: %d rows; off the 5 s grid %d; known_at not as_of %d; without AT %d; ENTRY, FILLED or PATH not at the mark of its AT %d: %s' % (
        D, cn, coff, ckn, cnoat, cfar, 'ONE CLOCK' if not (coff or ckn or cnoat or cfar) else 'FAULT'), flush=True)
    if coff or ckn or cnoat or cfar:
        sys.exit('STOP: the clock; nothing written')
    reasons = {}
    for n in sel:
        for r in sel[n]:
            reasons[(n, r[5] or 'VALUE')] = reasons.get((n, r[5] or 'VALUE'), 0) + 1
    print('SETTINGS', sorted(reasons.items()), flush=True)
    t0 = time.time(); npth, nm, faults = D3.check_paths(TP, sel, fx['rows'])
    print('CHECK PATHS %s: %d valued paths, %d fade and ride pairs, %d faults (%.1f s)' % (D, npth, nm, len(faults), time.time() - t0), flush=True)
    nrow = sum(len(v) for v in res.values())
    print('ROWS %s: %d l0b rows from %d producer rows; per name %s' % (D, nrow, sum(len(v) for v in sel.values()), ', '.join('%s %d' % (n, len(res[n])) for n in sorted(res))), flush=True)
    want = D3.wanted(TP, sel, fx['rows'])
    t0 = time.time()
    n1, p1, f1 = D4.readouts(TP, ((n, t[0], t[1], t[2], t[3], t[6]) for n in res for t in res[n]), want)
    print('CHECK ROWS %s (in memory): %d rows, %d of %d paths read out again, %d faults (%.1f s)' % (D, n1, p1, len(want), len(f1), time.time() - t0), flush=True)
    faults += f1
    th = hashlib.sha256()
    for n in sorted(res):
        for t in res[n]:
            th.update(repr((n,) + tuple(t)).encode())
    print('ROWS HASH %s: %s' % (D, th.hexdigest()[:16]), flush=True)
    if faults:
        for x in faults[:30]:
            print(x)
        sys.exit('STOP: %d faults in the checks; nothing written' % len(faults))
    fm = os.path.join(D4.WORK, 'FIDMAP_TRUTH_PATH_%s_%s.tsv' % (D, RUN))
    with open(fm, 'x') as f:
        f.write('fid\tcoin\te_us\tside\n' + ''.join('%s\t%s\t%s\t%s\n' % (F['fid'], F['coin'], F['e'], F['side']) for F in fx['rows']))
    info = write_day_file(D, D4.P_NAME, D4.EDITION, res, seconds=s2, t5_hash='', t5_recorded=rec, root=ROOT)
    print(info, flush=True)
    t0 = time.time(); n2, p2, f2 = D4.readouts(TP, D3.file_items(info['file']), want)
    ok = not f2 and n2 == info['rows'] == nrow and p2 == len(want)
    print('READBACK %s: %d rows in the file (writer %d, expanded %d), %d of %d paths read out again, %d faults (%.1f s): %s' % (
        D, n2, info['rows'], nrow, p2, len(want), len(f2), time.time() - t0, 'PASS' if ok else 'FAIL'), flush=True)
    for x in f2[:30]:
        print(x)
    print('VERDICT %s %s %s rows %d file_sha16 %s text_sha16 %s' % (D, D4.P_NAME, info['verdict'], info['rows'], info['file_sha16'], info['text_sha16']), flush=True)
    if not ok:
        sys.exit(3)


def install(D4):
    """edition 4's main replaced on the module D4 (edition 5 calls D4.main() by name at call time)"""
    main4 = D4.main

    def main_v14():
        D = sys.argv[1]
        if D4.REC.get(D) or D4.PREV_T5.get(D):
            print('EDITION 14 TRUTH_PATH %s: REC %s, PREV_T5 %s: edition 4 (the T5 run on the engine list)' % (D, D4.REC.get(D), D4.PREV_T5.get(D)), flush=True)
            return main4()
        return ruled_only(D4)
    D4.main = main_v14
    return main4


def main():
    print('EDITION 14 OF THE DRIVER: edition 13 %s; a day with no REC and no PREV_T5: one call on the ruled fires' % V13_SHA16, flush=True)
    return V13.main()


if not _SELF:
    install(D4)


def selftest():
    import tempfile, types, io, contextlib
    t = tempfile.mkdtemp(prefix='tp14_'); ok = []; calls = {'day': [], 'write': [], 'main4': 0}
    eng = {'rows': [{'fid': f, 'coin': 'X', 'e': 1, 'side': 'L'} for f in ('a', 'b', 'c')]}
    TP = types.ModuleType('prod_TRUTH_PATH_v1'); TP.fire_rows = lambda kind, D, packs=None: eng
    TP.day = lambda D, fs, packs=None, workers=1: (calls['day'].append([F['fid'] for F in fs['rows']]) or ({'N': [('X', 1, 2, 3, 0, None, 'f')] * len(fs['rows'])}, 'M'))
    mk = lambda name, **kw: types.SimpleNamespace(**kw)
    l0b = lambda sel, rows: {'N': [('X', 1, 2, 3, 0, None, 'FIRE:a,fid=a')] * len(rows)}
    TP2 = types.ModuleType('prod_TRUTH_PATH_v2'); TP2.l0b = l0b
    TP3 = types.ModuleType('prod_TRUTH_PATH_v3'); TP3.l0b = l0b
    TP4 = types.ModuleType('prod_TRUTH_PATH_v4'); TP4.l0b = l0b
    PV = types.ModuleType('prove_TRUTH_PATH_v2'); PV.PACKS = {'BT': [], 'QU': []}; PV.digest = lambda o: 'DG'
    WR = types.ModuleType('l0b_write_v1'); WR._row = None
    WR.write_day_file = lambda D, P, ed, res, seconds=None, t5_hash=None, t5_recorded=None, root=None: (calls['write'].append((t5_hash, t5_recorded))
                                                                                                         or dict(file=t + '/f', rows=2, verdict='NO_T5', file_sha16='S', text_sha16='T'))
    D3 = types.SimpleNamespace(exh_fids=lambda D, flp: {'a', 'c'}, expand=lambda TP, sel, rows: {'N': [('X', 1, 2, 3, 0, None, 'FIRE:a')] * len(rows)},
                               a_form=lambda res, r3: (True, 0, 2, ''), check_paths=lambda TP, sel, rows: (2, 0, []), wanted=lambda TP, sel, rows: [],
                               file_items=lambda f: [])
    D4m = types.SimpleNamespace(REC={'20260720': 'b3'}, PREV_T5={}, WORK=t, SHARED=t, TP1=t, P_NAME='TRUTH_PATH', EDITION='/x/prod_TRUTH_PATH_v5.py', WORKERS=2,
                                RULED_FIRES={'20260915': 2}, D3=D3, grid_form=lambda r3, r4: (True, 2, 2, ''), clock=lambda res: (2, 0, 0, 0, 0),
                                readouts=lambda TP, items, want: (2, 0, []), main=lambda: calls.__setitem__('main4', calls['main4'] + 1))
    names = ('prod_TRUTH_PATH_v1', 'prod_TRUTH_PATH_v2', 'prod_TRUTH_PATH_v3', 'prod_TRUTH_PATH_v4', 'prove_TRUTH_PATH_v2', 'l0b_write_v1')
    keepm = dict((k, sys.modules.get(k)) for k in names); sys.modules.update(dict(zip(names, (TP, TP2, TP3, TP4, PV, WR))))
    install(D4m); argv0 = sys.argv

    def run(*a):
        sys.argv = ['drive_l0b_TRUTH_PATH_v14.py'] + list(a); buf = io.StringIO(); rc = 0
        try:
            with contextlib.redirect_stdout(buf):
                D4m.main()
        except SystemExit as e:
            rc = e.code if isinstance(e.code, (int, type(None))) else str(e.code)
        finally:
            sys.argv = argv0
        return rc, buf.getvalue()
    try:
        rc, out = run('20260915', 'J1', '-')
        ok.append(('a day with no REC and no PREV_T5: ONE call, on the 2 ruled fires; written with t5_hash \'\'', rc in (0, None) and calls['day'] == [['a', 'c']]
                   and calls['write'] == [('', None)] and 'NO T5 RUN' in out and 'READBACK' in out and calls['main4'] == 0))
        rc, out = run('20260720', 'J2', '-')
        ok.append(('a recorded day (REC): edition 4\'s main (the T5 run)', calls['main4'] == 1 and len(calls['write']) == 1))
        D4m.PREV_T5['20260721'] = 'x'; D4m.RULED_FIRES['20260721'] = 2
        rc, out = run('20260721', 'J3', '-')
        ok.append(('a day with PREV_T5 only: edition 4\'s main', calls['main4'] == 2 and len(calls['write']) == 1))
        D4m.RULED_FIRES['20260915'] = 5
        rc, out = run('20260915', 'J4', '-'); D4m.RULED_FIRES['20260915'] = 2
        ok.append(('a ruled count that is not the pack\'s: STOP, nothing written (planted)', isinstance(rc, str) and 'not the ruled count' in rc and len(calls['write']) == 1))
        D3.a_form = lambda res, r3: (False, 0, 2, 'x')
        rc, out = run('20260915', 'J5', '-')
        ok.append(('the A FORM failing: STOP, nothing written (planted)', isinstance(rc, str) and 'the A form' in rc and len(calls['write']) == 1))
    finally:
        for k, v in keepm.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v
    for n, v in ok:
        print('%s %s' % ('PASS' if v else 'FAIL', n))
    print('UNITS drive_l0b_TRUTH_PATH_v14: %d PASS / %d FAIL' % (sum(1 for _, v in ok if v), sum(1 for _, v in ok if not v)))
    return 0 if all(v for _, v in ok) else 1


if __name__ == '__main__':
    if _SELF:
        sys.exit(selftest())
    main()
