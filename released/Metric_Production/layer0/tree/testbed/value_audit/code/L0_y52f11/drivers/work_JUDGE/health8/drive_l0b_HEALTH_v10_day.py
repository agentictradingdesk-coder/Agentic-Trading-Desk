# drive_l0b_HEALTH_v10_day.py (the JUDGE, 8 Oct 2026, PAPER F258) = drive_l0b_HEALTH_v9_day.py 0c90d16a1b2ded36 with ONLY: the edition
# prod_HEALTH_v9.py (HEALTH edition 9: edition 8's rule 5b, rule 10c with the slack 15, rule 11b the flag MISSING_<n>); the settings
# registers/SETTINGS_HEALTH_V6.tsv as before. Every step kept. EDITION 9 OF THE DRIVER FOLLOWS.
# drive_l0b_HEALTH_v9_day.py (the JUDGE, 8 Oct 2026, PAPER F258) = drive_l0b_HEALTH_v8_day.py 1fcbdd77e78fca0a with ONLY: the edition
# prod_HEALTH_v8.py (HEALTH edition 8, card rule 5b: a quiet reason of the setting, the input card's reason for nothing happening, never
# counts in stale_or_empty; rule 10a: no value all day is STOPPED only with a minute end stale or empty for a reason that is not quiet)
# and its default settings registers/SETTINGS_HEALTH_V6.tsv (the quiet column). Every step kept. EDITION 8 OF THE DRIVER FOLLOWS.
# drive_l0b_HEALTH_v8_day.py (ARC for the JUDGE, 7 Oct 2026; FOR JUDGE (AC)) = drive_l0b_HEALTH_v7_day.py bcb13318cc3e0df1 with ONLY the edition:
# prod_HEALTH_v7.py (HEALTH edition 7, card rule 1b: an input row off the minute end is not read; job 8774 PASS). EDITION 7 OF THE DRIVER FOLLOWS.
# drive_l0b_HEALTH_v7_day.py (ARC for the JUDGE, 7 Oct 2026; E1R's FOR JUDGE (AB) 08:06:01Z) = drive_l0b_HEALTH_v6_day.py 05c6f3ed4347d8aa with ONLY:
# --l0b-root=<root> (the row's argv gives {ROOT}, the builder's write root: volat_l0b in place, volat_l0b/_r2roots/<D>_<tag> in a version)
# makes <root> the ONE l0b root every input part of D and LEVELS is read from (<root>/<D>/<P>.tsv.gz; a missing day folder stops);
# without it the v6 roots as before. Edition prod_HEALTH_v6.py unchanged, every step kept. EDITION 6 FOLLOWS.
# drive_l0b_HEALTH_v6_day.py (ARC for the JUDGE, 6 Oct 2026, board im; FOR ARC 20:08:44Z (2) (3), 21:01:05Z (2)) = work_H1/tools/drive_l0b_HEALTH_v5c.py
# 2aaa1b86988b468e with ONLY: the edition prod_HEALTH_v6.py (HEALTH v5 with its producer imports through code/edition_loader_v1.py) and the
# prover lines it calls copied in (below), so no prover with old pins is loaded. Every step kept. EDITION 5c FOLLOWS.
# drive_l0b_HEALTH_v5c.py (H1 for the JUDGE lane, 5 Oct 2026; v5b with --settings= and --e5= for a dry run; v5b: LEVELS read once, then filtered per producer as load_levels). PAPER F258. One l0b day of HEALTH edition 5 (prod_HEALTH_v5.py, H2's, with
# the merged settings registers/SETTINGS_HEALTH_V5.tsv and the E5 file registers/HEALTH_E5_V1.tsv), every input producer of the settings
# file (V3's A1, C13, B2, E1 and the 29 of parts P1 to P5). The call, per input producer P, is the call of its T3 and T5 test
# (prove_HEALTH_v5.py --real <D> --producer P --l0b [--levels-l0b]): rowsP, manP = P's built rows of D from the l0b store
# (prove_HEALTH_v5.load_l0b, the names of P's settings); LEVELS's rows of D from the l0b store where its file is (load_levels: the .n,
# .n_zero, .n_empty names of P's settings and its rule 22 witnesses), else the 14 days not known; out, man = H.day(D, inputs={P: {D:
# (rowsP, manP)}, 'LEVELS': ...}, settings=[P's settings]); hashed prove_HEALTH_v5.digest(out). The outputs of the producers merged (a
# name in two stops the job), written once through l0b_write_v1.write_day_file with t5_hash '<P>:<h>|...' in the settings file's
# producer order and t5_recorded the same string assembled from the test logs (argument 2: a file of lines '<P> <D> <hash>'), so the
# verdict is EQUAL only when every producer's hash equals its test's; a producer with no recorded hash for D makes it NO_T5.
#   drive_l0b_HEALTH_v5c.py <D> <recorded file> [--root=<dir>] [--settings=<file>] [--e5=<file>]
#   v7: drive_l0b_HEALTH_v7_day.py <D> <recorded file> [--root=<dir>] [--settings=<file>] [--e5=<file>] [--l0b-root=<root>]
import os, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
sys.path.insert(0, CODE)
P_NAME = 'HEALTH'; EDITION = CODE + '/prod_HEALTH_v9.py'
SETTINGS = os.path.join(CODE, '..', 'registers', 'SETTINGS_HEALTH_V6.tsv'); E5 = os.path.join(CODE, '..', 'registers', 'HEALTH_E5_V1.tsv')


# ---- the lines of prove_HEALTH_v5.py 4618dd66c8b23d2e the driver uses, copied verbatim (that prover imports prod_HEALTH_v5, whose pins the import
# guard stops): STALE_R, SFILE, L0B, EFILE, use(), digest(), mine(), l0b_value(), load_l0b() ----
import gzip, hashlib, re
from decimal import Decimal
H = None                                                                                # prod_HEALTH_v6, set by main()
STALE_R = {}
SFILE = [None]                                                                          # edition 4: the settings file of the run
L0B = ['${DATA_DRIVE}/volat_year_20250910/l0b', os.path.expanduser('~/mnt/WDBLACK/volat_l0b')]
EFILE = [None]                                                                          # edition 5: the E5 file of the run


def use(path, e5=None):
    """edition 4: HEALTH pointed at the settings file of the run (None: registers/SETTINGS_HEALTH_V5.tsv; missing: refused), and its
    stale reasons read (the words before the first colon of stale_rule); edition 5: and at the E5 file"""
    SFILE[0] = H.use(path, e5); EFILE[0] = H.E5
    STALE_R.clear()
    for _r in H.SET:
        STALE_R.setdefault(_r['producer'], tuple(x for x in _r['stale_rule'].split(':', 1)[0].split(';') if x))
    return SFILE[0]


def digest(out):
    h = hashlib.sha256()
    for name in sorted(out):
        for r in out[name]:
            h.update(repr((name,) + tuple(r)).encode())
    return h.hexdigest()[:16]


def mine(P):
    return [s for s in H.SET if s['producer'] == P]


def l0b_value(x):
    """edition 4: a value of the l0b writer's form back (code/l0b_write_v1.py): '' empty; an integer as written; a float (its repr) read
    exact as a Decimal; anything else a word (a word is never 0, card rule 18)"""
    if x == '':
        return None
    if re.match(r'^-?\d+$', x):
        return int(x)
    try:
        return Decimal(x)
    except ArithmeticError:
        return x


def load_l0b(D, P, names):
    """edition 4: P's built rows of D from the l0b store (<root>/<D>/<P>.tsv.gz), the names of P's settings only, never day(): ((rows, the
    manifest text: the file and its sha16), the folder)"""
    p = next((os.path.join(r, D, '%s.tsv.gz' % P) for r in L0B if os.path.exists(os.path.join(r, D, '%s.tsv.gz' % P))), None)
    if p is None:
        raise SystemExit('no l0b file of %s %s' % (P, D))
    t = time.time(); out = {}; h = hashlib.sha256()
    with open(p, 'rb') as fb:
        for chunk in iter(lambda: fb.read(1 << 20), b''):
            h.update(chunk)
    with gzip.open(p, 'rt', encoding='utf-8') as f:
        banner = f.readline().rstrip('\n'); head = f.readline().rstrip('\n').split('\t')
        if head != ['name', 'coin', 'as_of_us', 'value', 'known_at_us', 'stale', 'empty_reason', 'flags']:
            raise SystemExit('%s: not the l0b writer form: %s' % (p, head))
        for line in f:
            nm, coin, asof, val, ka, st, rs, fl = line.rstrip('\n').split('\t')
            if nm not in names:
                continue
            if not asof:
                raise SystemExit('%s: a row of %s %s without as_of: refused' % (p, nm, coin))
            out.setdefault(nm, []).append((coin, int(asof), l0b_value(val), int(ka) if ka else None, st == '1', rs or None, fl))
    print('LOADED %s (%.1f s, sha16 %s): %s; %d names, %d rows' % (p, time.time() - t, h.hexdigest()[:16], banner, len(out), sum(len(v) for v in out.values())), flush=True)
    return (out, '%s\t%s\n' % (p, h.hexdigest()[:16])), os.path.dirname(p)
# ---- end of the copied lines ----


def main():
    D, recf = sys.argv[1], sys.argv[2]
    root = next((x[7:] for x in sys.argv[3:] if x.startswith('--root=')), None)
    st = next((x[11:] for x in sys.argv[3:] if x.startswith('--settings=')), SETTINGS)
    e5 = next((x[5:] for x in sys.argv[3:] if x.startswith('--e5=')), E5)
    lr = next((x[11:] for x in sys.argv[3:] if x.startswith('--l0b-root=')), None)    # edition 7: the build's l0b root ({ROOT})
    global H, L0B
    if lr:
        if not os.path.isdir(os.path.join(lr, D)):
            sys.exit('STOP: no day folder %s under the l0b root %s' % (D, lr))
        L0B = [lr]
    print('L0B ROOTS %s' % L0B, flush=True)
    import prod_HEALTH_v9 as H
    PH = sys.modules[__name__]                                                             # the copied prover lines above
    PH.use(st, e5)
    print('SETTINGS %s (%d settings, producers %d); E5 %s' % (st, len(H.SET), len(H.PRODUCERS), e5), flush=True)
    rec = {}
    for line in open(recf):
        f = line.split()
        if len(f) == 3 and f[1] == D:
            rec[f[0]] = f[2]
    prods = []
    for s in H.SET:
        if s['producer'] not in prods:
            prods.append(s['producer'])
    allout = {}; hs = []; rs = []; t_all = 0.0
    names = set()                                                     # LEVELS read once: every setting's and witness's .n, .n_zero, .n_empty
    for s in H.SET + [w for ws in H.WITNESS.values() for w in ws]:
        names |= {s['levels_input'] + x for x in ('.n', '.n_zero', '.n_empty')}
    if any(os.path.exists(os.path.join(r, D, 'LEVELS.tsv.gz')) for r in PH.L0B):
        LV = PH.load_l0b(D, 'LEVELS', names)[0][0]
    else:
        LV = None; print('LEVELS %s: no l0b file of LEVELS: the 14 days not known' % D, flush=True)
    for P in prods:
        sids = [s['setting'] for s in PH.mine(P)]
        t0 = time.time(); (rowsP, manP), _ = PH.load_l0b(D, P, {s['input'] for s in PH.mine(P)})
        if LV is None:
            lv = None
        else:                                                         # exactly load_levels(D, P): the names of P's settings and witnesses
            nP = set()
            for s in PH.mine(P) + list(H.WITNESS.get(P, [])):
                nP |= {s['levels_input'] + x for x in ('.n', '.n_zero', '.n_empty')}
            lv = {k: v for k, v in LV.items() if k in nP}
        inputs = {P: {D: (rowsP, manP)}, 'LEVELS': {D: (lv, '')} if lv is not None else {}}
        t1 = time.time(); out, man = H.day(D, inputs=inputs, settings=sids); dt = time.time() - t1; t_all += dt
        h = PH.digest(out); r = rec.get(P)
        print('T5 HEALTH.%s %s: computed %s recorded %s: %s (day() %.2f s, %d names, %d rows; LEVELS %s; load %.1f s)' % (
            P, D, h, r, 'NO_T5' if not r else ('EQUAL' if h == r else 'DIFFERENT'), dt, len(out), sum(len(v) for v in out.values()),
            'given' if lv is not None else 'not known', t1 - t0), flush=True)
        both = set(out) & set(allout)
        if both:
            sys.exit('STOP: names in two inputs: %s' % sorted(both)[:5])
        allout.update(out); hs.append('%s:%s' % (P, h)); rs.append('%s:%s' % (P, r) if r else None)
        del rowsP, out, lv, inputs
    recorded = '|'.join(rs) if all(rs) else None
    print('PRODUCERS %d; recorded for %d of them' % (len(prods), sum(1 for x in rs if x)), flush=True)
    from l0b_write_v1 import write_day_file
    info = write_day_file(D, P_NAME, EDITION, allout, seconds=round(t_all, 1), t5_hash='|'.join(hs), t5_recorded=recorded, root=root)
    print(info, flush=True)


if __name__ == '__main__':
    main()
