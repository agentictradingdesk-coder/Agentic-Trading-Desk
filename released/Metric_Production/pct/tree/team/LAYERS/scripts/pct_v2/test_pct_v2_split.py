"""test_pct_v2_split.py (LAYERS, 21 Oct 2026; LAB1 19:21:01Z (4b): 'a planted split day in the tests'): pct_maker_v2 and pct_day_v2 on
a PLANTED SPLIT DAY. Root A holds part BASE every day (groups C13 and Z9); root B holds the SAME values, as BASE before the split and as
BASE.C13 + BASE.Z9 from it. The meaning check: the split changes WHERE codes live, never a row, a cut or a band:
  S1 PCT24 rows of C13 on D: v2 on B == v2 on A == the year builder's oracle (levels_bin_v4.rows_for on the planted values), not empty
  S2 the inputs named on B: D/BASE.C13 (and BASE.C13 on split window days, BASE before), never D/BASE on a split day
  S3 v1 on B gives no rows (the gap v2 closes: v1 reads part BASE only)
  S4 pct24_range on B == pct24_rows each day (rows and inputs)
  S5 make_day v2 on B: PCT24 table == A's; BAND.BASE.C13 and BAND.BASE.Z9 written; read_band of C13.S01 on B == A's (BAND.BASE)
  S6 a day holding BASE and BASE.C13 both: refused (ValueError), never a guess
  (temp roots under $TMPDIR are left there: nothing is deleted)
  S7 on A (no split) v2 writes the same bytes as v1 (make_day: PCT and BAND.BASE files)
Plants: each v2 change undone must fail a check. Run (analyst venv; PYTHONPATH as the PCT jobs, plus team/PCTMAKER/tests):
  python3 -B test_pct_v2_split.py   -> 'N of N OK, P of P plants caught', rc 0"""
import os, sys, tempfile
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'PCTMAKER', 'tests'))
CODE = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'PCTMAKER', 'code'))
sys.path.insert(0, TESTS)
import test_pct_maker_v1 as TP  # noqa: E402
import test_pct24_b_v1 as TB4  # noqa: E402
import test_pct_day_v1 as TPD  # noqa: E402  (files)
from lab3 import write as W, days as DY, tb as TBL  # noqa: E402
PB = 'C13'; Z = 'Z9'; SPLIT = TP.shift(TP.D, -3)        # split from D-3: the window holds both kinds of day
NONEV = {('C13.S01', ''): Decimal('0'), ('C13.S02', ''): None, ('Z9.S01', ''): None}


class NoX:
    rule = {}

    def table_names(self, g):
        return []


def plant(split):
    root = tempfile.mkdtemp(prefix='ps_'); specs = {}
    cat = {'%s.%s' % (PB, n): {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'} for n in ('S01', 'S02')}
    cat['Z9.S01'] = {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'}
    for i, day in enumerate(TP.DAYS):
        sp_ = TP.spec_day(day, 500 + i); specs[day] = sp_; sz = TP.spec_day(day, 800 + i)
        c13 = {'%s.%s' % (PB, n): {'step': 60, 'kind': 'NUMBER', 'rows': {c: TP.rows_of(sp_[(n, c)], day) for c in TP.COINS}} for n in ('S01', 'S02')}
        z9 = {'Z9.S01': {'step': 60, 'kind': 'NUMBER', 'rows': {c: TP.rows_of(sz[('S01', c)], day) for c in TP.COINS}}}
        if split and day >= SPLIT:
            W.write_part(root, day, 'BASE.C13', c13, TP.COINS, catalog={k: cat[k] for k in c13})
            W.write_part(root, day, 'BASE.Z9', z9, TP.COINS, catalog={'Z9.S01': cat['Z9.S01']})
        else:
            W.write_part(root, day, 'BASE', dict(c13, **z9), TP.COINS, catalog=cat)
    return root, specs


def load_pair(pm_src=None, pd_src=None):
    """pct_maker_v2 and pct_day_v2, from this folder or (a plant) from patched sources in a temp folder"""
    if pm_src is None and pd_src is None:
        os.environ['PCT_HOME'] = CODE
        PM = TP.load(os.path.join(HERE, 'pct_maker_v2.py'), 'pct_maker_v2_t'); sys.modules.pop('pct_maker_v2', None)
        PD = TP.load(os.path.join(HERE, 'pct_day_v2.py'), 'pct_day_v2_t'); return PM, PD
    t = tempfile.mkdtemp(prefix='pv2_')
    open(os.path.join(t, 'pct_maker_v2.py'), 'w').write(pm_src or open(os.path.join(HERE, 'pct_maker_v2.py')).read())
    open(os.path.join(t, 'pct_day_v2.py'), 'w').write(pd_src or open(os.path.join(HERE, 'pct_day_v2.py')).read())
    os.environ['PCT_HOME'] = CODE
    for m in ('pct_maker_v2', 'pct_maker_v2_p', 'pct_day_v2_p'):
        sys.modules.pop(m, None)
    PM = TP.load(os.path.join(t, 'pct_maker_v2.py'), 'pct_maker_v2_p'); PD = TP.load(os.path.join(t, 'pct_day_v2.py'), 'pct_day_v2_p')
    return PM, PD


def checks(PM, PD):
    out = []; rules = TB4.RulesB(); D = TP.D
    rA, specs = plant(False); rB, _ = plant(True)
    try:
        uA, uB = [], []
        a = PM.pct24_rows(DY.Days(rA, 'build'), PB, D, rules, used=uA); b = PM.pct24_rows(DY.Days(rB, 'build'), PB, D, rules, used=uB)
        want = TB4.oracle(specs, D, rules)
        out.append(('S1 rows not empty', len(want) > 0 and len(b) > 0))
        out.append(('S1 split rows == unsplit rows', TP.canon(b) == TP.canon(a)))
        out.append(('S1 split rows == the year builder', TP.canon(b) == TP.canon(want)))
        sB = set(uB)
        out.append(('S2 D/BASE.C13 named', (D, 'BASE.C13') in sB and (D, 'BASE') not in sB))
        out.append(('S2 split window days BASE.C13, earlier BASE', (TP.shift(D, -1), 'BASE.C13') in sB and (TP.shift(SPLIT, -1), 'BASE') in sB
                    and not any(p == 'BASE' and d >= SPLIT for d, p in sB)))
        out.append(('S3 v1 on a split day: no rows (the gap)', TP.PM.pct24_rows(DY.Days(rB, 'build'), PB, D, rules) == []))
        days = [TP.shift(D, -1), D]; rng = PM.pct24_range(DY.Days(rB, 'build'), PB, days, rules); ok = True
        for d in days:
            u2 = []; r2 = PM.pct24_rows(DY.Days(rB, 'build'), PB, d, rules, used=u2)
            ok = ok and TP.canon(rng[d][0]) == TP.canon(r2) and sorted(set(rng[d][1])) == sorted(set(u2))
        out.append(('S4 range == rows each day (rows, inputs)', ok))
        kw = dict(rules=NoX(), none_values=NONEV, reason_grades={}, expect=[], b_rules=rules, b_prods=(PB,))
        ra = PD.make_day(rA, D, **kw); rb = PD.make_day(rB, D, **kw)
        out.append(('S5 make_day rc 0 both', ra['rc'] == 0 and rb['rc'] == 0))
        out.append(('S5 bands written per base part', rb['band'] == {'BASE.C13': 'WROTE', 'BASE.Z9': 'WROTE'} and ra['band'] == {'BASE': 'WROTE'}))
        tA = TBL.read_table(DY.Days(rA, 'build'), 'PCT24', D).to_pylist(); tB = TBL.read_table(DY.Days(rB, 'build'), 'PCT24', D).to_pylist()
        out.append(('S5 PCT24 table split == unsplit', len(tA) > 0 and TP.canon(tA) == TP.canon(tB)))
        ixB = DY.Days(rB, 'build').index(str(D), 'PCT')
        out.append(('S5 PCT inputs name D/BASE.C13', '%d/BASE.C13' % D in ixB['inputs'] and '%d/BASE' % D not in ixB['inputs']))
        pA = TBL.read_band(DY.Days(rA, 'build'), 'C13.S01', [D], TP.COINS); pB = TBL.read_band(DY.Days(rB, 'build'), 'C13.S01', [D], TP.COINS)
        out.append(('S5 read_band C13.S01 split == unsplit', pA.tolist() == pB.tolist() and (pA != -128).any()))
        bix = DY.Days(rB, 'build').index(str(D), 'BAND.BASE.C13')
        out.append(('S5 BAND.BASE.C13 inputs', sorted(bix['inputs']) == sorted(['%d/BASE.C13' % D, '%d/PCT' % D])))
        rC, _ = plant(True)
        c13 = {'C13.S01': {'step': 60, 'kind': 'NUMBER', 'rows': {c: TP.rows_of([(0, 1.0)], D) for c in TP.COINS}}}
        try:
            W.write_part(rC, D, 'BASE', c13, TP.COINS, catalog={'C13.S01': {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'}})
            wrote = True
        except Exception:
            wrote = False                                   # the writer itself refuses BASE beside BASE.<G>: refused too
        if wrote:
            try:
                PM.pct24_rows(DY.Days(rC, 'build'), PB, D, rules); out.append(('S6 BASE and BASE.C13 both: refused', False))
            except ValueError:
                out.append(('S6 BASE and BASE.C13 both: refused (reader)', True))
        else:
            out.append(('S6 BASE and BASE.C13 both: refused (writer)', True))
        r1, _ = plant(False); r2, _ = plant(False)
        PD1 = TP.load(os.path.join(CODE, 'pct_day.py'), 'pct_day_v1_t')
        PD1.make_day(r1, D, **kw); PD.make_day(r2, D, **kw)
        out.append(('S7 no split: v2 bytes == v1 bytes', TPD.files(r1, D) == TPD.files(r2, D) and len(TPD.files(r1, D)) > 0))
    except Exception as e:
        out.append(('RAISED %s: %s' % (type(e).__name__, str(e)[:200]), False))
    return out


PLANTS_PM = [('summary reads BASE', "part = bpart(rd, G, d) if base else P", "part = 'BASE' if base else P"),
             ('rows name D/BASE', "used.append((int(D), bpart(rd, P, D)))", "used.append((int(D), 'BASE'))"),
             ('range built on BASE', "built = {d: DY_is_part(rd, d, bp[d]) for d in span}", "built = {d: DY_is_part(rd, d, 'BASE') for d in span}"),
             ('range names BASE', "out[D] = ([], ([(D, bp[D])] + [(x, bp[x]) for x in back if built[x]]) if built[D] else [])",
              "out[D] = ([], ([(D, 'BASE')] + [(x, 'BASE') for x in back if built[x]]) if built[D] else [])")]
PLANTS_PD = [('b_on BASE only', "b_on = bool(b_rules is not None and b_prods and base_parts(parts))", "b_on = bool(b_rules is not None and b_prods and 'BASE' in parts)"),
             ('bands on BASE only', "(base_parts(parts) if want24 else [])", "(['BASE'] if want24 else [])"),
             ('table PCTX for BASE.<G>', "table='PCT24' if _isbase(part) else 'PCTX')", "table='PCT24' if part == 'BASE' else 'PCTX')")]


if __name__ == '__main__':
    res = checks(*load_pair())
    for k, ok in res:
        print(('OK   ' if ok else 'FAIL ') + k, flush=True)
    bad = [k for k, ok in res if not ok]; caught = 0
    pm = open(os.path.join(HERE, 'pct_maker_v2.py')).read(); pd = open(os.path.join(HERE, 'pct_day_v2.py')).read()
    plants = [(n, o, w, 'pm') for n, o, w in PLANTS_PM] + [(n, o, w, 'pd') for n, o, w in PLANTS_PD]
    for name, old, new, which in plants:
        src = pm if which == 'pm' else pd
        assert src.count(old) == 1, name
        P1, P2 = load_pair(pm_src=src.replace(old, new) if which == 'pm' else None, pd_src=src.replace(old, new) if which == 'pd' else None)
        hit = any(not ok for _, ok in checks(P1, P2)); caught += hit
        print(('CAUGHT ' if hit else 'MISSED ') + name, flush=True)
    print('%d of %d OK, %d of %d plants caught' % (len(res) - len(bad), len(res), caught, len(plants)), flush=True)
    sys.exit(0 if not bad and caught == len(plants) else 1)
