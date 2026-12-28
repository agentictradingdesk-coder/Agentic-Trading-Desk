"""test_labmaker_read_v1.py (LAB3, 6.18 T1; tests first, planted rows only, seconds). read_rows_cells (lab_days cells through LAB2's
staged lab3.write / lab3.days, API frozen LAB1 07:39:35Z) == tv2/derived_v2.read_rows (the old l0bin Parquet) on the same planted rows,
and derived_v2.check_facts refuses the same planted break (a row known 0.4 s after its as_of) on both.
USE: python3 -B test_labmaker_read_v1.py <dir with labmaker_read_v1.py> <lab3 code dir (holds lab3/)> <tables_v2 dir (holds tv2/)> <scratch>"""
import os, sys, struct, tempfile, traceback
HERE_MOD, LAB3_CODE, TV2_DIR, SCR = sys.argv[1:5]
sys.path[:0] = [HERE_MOD, LAB3_CODE, TV2_DIR]
import numpy as np, polars as pl, pyarrow as pa, pyarrow.parquet as pq
from lab3 import write as W, days as DY
from tv2 import derived_v2 as DV
import labmaker_read_v1 as M

US = 1_000_000; D, P = '20251201', '20251130'
COINS = ['AAA', 'BBB', 'CCC']                    # no MARKET: these 4 codes are scope coin (METRICS; lab_v3 A1.S08 holds 52 coins, no MARKET, J26761)
CODES = {'A1.S04': 30, 'A1.S08': 60, 'A1.S09': 60, 'B1.S01': 60}
bits = lambda x: struct.unpack('<Q', struct.pack('<d', x))[0]

def plant():
    """rows[(code, coin, day)] = list of (as_of, known_at, kind, value, reason)"""
    rows = {}
    for day in (P, D):
        d0 = M.day_start_us(day)
        for code, st in CODES.items():
            for c in COINS:
                if c == 'CCC' and day == D:
                    continue                                                         # a coin of D-1 only
                r = []
                for j, m in enumerate((0, 7, 300, 1439)):
                    a = d0 + m * 60 * US + (st * US if code == 'A1.S04' and j == 2 else 0)
                    kn = a - (2 * US if j == 1 else 0)
                    val = float(100 + j) if code in ('A1.S08', 'A1.S09') else 1.25 * (j + 1) + (0.5 if c == 'BBB' else 0)
                    r.append((a, kn, 1, val, None))
                r.append((d0 + 600 * 60 * US, d0 + 600 * 60 * US, 0, None, 'NO_TRADES'))            # an empty row
                rows[(code, c, day)] = r
    return rows

def old_root(rows, root, stale=()):
    for day in (P, D):
        for part in ('A1', 'B1'):
            recs = [dict(name=code.split('.')[1], coin=c, as_of_us=a, known_at_us=k, value_kind=kd, value_f64=(np.nan if v is None else v),
                         value_txt=None) for (code, c, dd), rr in rows.items() if dd == day and code.startswith(part + '.') for a, k, kd, v, why in rr]
            os.makedirs(os.path.join(root, 'day=%s' % day), exist_ok=True)
            pq.write_table(pa.Table.from_pylist(recs), os.path.join(root, 'day=%s' % day, '%s.parquet' % part))

def new_root(rows, root, exact_k=True, stale=()):
    cat = {c: {'kind': 'CLOCK', 'clock': st, 'exact_k': exact_k, 'scope': 'coin'} for c, st in CODES.items()}
    for day in (P, D):
        codes = {}
        for code, st in CODES.items():
            per = {}
            for c in COINS:
                cols = {k: [] for k in ('day', 'as_of_us', 'known_at_us', 'value_kind', 'value_bits', 'value_txt', 'empty_reason', 'stale')}
                for dd in ((P, day) if day == D else (day,)):                          # D's part gets D-1's rows too (C1's first hour)
                    for a, k, kd, v, why in rows.get((code, c, dd), []):
                        cols['day'].append(int(dd)); cols['as_of_us'].append(a); cols['known_at_us'].append(k); cols['value_kind'].append(kd)
                        cols['value_bits'].append(None if v is None else bits(v)); cols['value_txt'].append(None)
                        cols['empty_reason'].append(why or ''); cols['stale'].append(1 if (code, c, dd, a) in stale else 0)
                per[c] = cols
            codes[code] = {'step': st, 'kind': 'NUMBER', 'rows': per}
        W.write_part(root, int(day), 'BIN', codes, COINS, catalog=cat)

def norm(f):
    return f.select('name', 'coin', 'as_of_us', 'known_at_us', 'x', 'day').sort('name', 'coin', 'day', 'as_of_us')

RES = []
def T(name, ok, info=''):
    RES.append((name, bool(ok))); print('%s %s %s' % ('PASS' if ok else 'FAIL', name, info))

def run():
    base = tempfile.mkdtemp(prefix='m618_', dir=SCR)
    try:
        rows = plant(); ro, rn = os.path.join(base, 'old'), os.path.join(base, 'new')
        old_root(rows, ro); new_root(rows, rn)
        dy = DY.Days(rn, 'build')
        for part, names, kw in (('A1', ['S04'], dict(coins=['AAA', 'BBB', 'CCC'])), ('B1', ['S01'], dict(coins=['AAA', 'BBB', 'CCC'])),
                                ('A1', ['S08', 'S09'], dict(not_coins=('MARKET',)))):
            a = norm(DV.read_rows(ro, [P, D], part, names, **kw)); b = norm(M.read_rows_cells(dy, part, names, [P, D], **kw))
            T('T1 rows %s %s %s' % (part, ','.join(names), kw), a.equals(b, null_equal=True), '%d old, %d new' % (a.height, b.height))
        old_any = {d: set(pq.read_table(os.path.join(ro, 'day=%s' % d, 'A1.parquet')).to_pandas().query("name in ['S08','S09']").coin) for d in (P, D)}
        new_any = {d: M.any_rows_cells(dy, 'A1.S08', [d])[d] | M.any_rows_cells(dy, 'A1.S09', [d])[d] for d in (P, D)}
        T('T1b any_rows (seam 2) = coins_with_rows', old_any == new_any, '%s %s' % (old_any, new_any))
        # the F1 break: a row known 0.4 s after its as_of
        r2 = {k: list(v) for k, v in rows.items()}; d0 = M.day_start_us(D); a = d0 + 900 * 60 * US
        r2[('B1.S01', 'BBB', D)].append((a, a + 400_000, 1, 9.75, None))
        ro2, rn2 = os.path.join(base, 'old2'), os.path.join(base, 'new2'); old_root(r2, ro2); new_root(r2, rn2)
        fo = DV.read_rows(ro2, [P, D], 'B1', ['S01'], coins=['BBB']); fn = M.read_rows_cells(DY.Days(rn2, 'build'), 'B1', ['S01'], [P, D], coins=['BBB'])
        def refuses(f):
            try:
                DV.check_facts(f, 'B1', 60 * US); return False
            except DV.Refused:
                return True
        T('T1c F1 break refused on both (0.4 s late row)', refuses(fo) and refuses(fn), 'old %s new %s' % (refuses(fo), refuses(fn)))
        T('T1d same rows with the break', norm(fo).equals(norm(fn), null_equal=True))
        # T1f (LAB4 item 2): a STALE valued row keeps its value (x = v, e != 0)
        d0 = M.day_start_us(D); a7 = d0 + 7 * 60 * US
        st = {('B1.S01', 'AAA', D, a7)}
        rn4 = os.path.join(base, 'new4'); new_root(rows, rn4, stale=st)
        f4 = norm(M.read_rows_cells(DY.Days(rn4, 'build'), 'B1', ['S01'], [P, D], coins=['AAA']))
        f4o = norm(DV.read_rows(ro, [P, D], 'B1', ['S01'], coins=['AAA']))
        T('T1f a stale valued row keeps x', f4.equals(f4o, null_equal=True) and f4.filter(pl.col('as_of_us') == a7)['x'].null_count() == 0)
        # T1g (TREE item 1): two rows inside one 60 s step, both off the step: the writer keeps the newest; F3 refuses on both paths
        r5 = {k: list(v) for k, v in rows.items()}; b = d0 + 800 * 60 * US
        r5[('B1.S01', 'AAA', D)] += [(b + 10 * US, b + 10 * US, 1, 3.0, None), (b + 40 * US, b + 40 * US, 1, 4.0, None)]
        ro5, rn5 = os.path.join(base, 'old5'), os.path.join(base, 'new5'); old_root(r5, ro5); new_root(r5, rn5)
        g5o = DV.read_rows(ro5, [P, D], 'B1', ['S01'], coins=['AAA']); g5n = M.read_rows_cells(DY.Days(rn5, 'build'), 'B1', ['S01'], [P, D], coins=['AAA'])
        def refuses3(f):
            try:
                DV.check_facts(f, 'B1', 60 * US); return False
            except DV.Refused as ex:
                return str(ex).startswith('F3')
        T('T1g two off-step rows in one step: F3 refuses on both', refuses3(g5o) and refuses3(g5n), '%d old rows, %d new rows' % (g5o.height, g5n.height))
        # T1h (TREE item 1, NAMED GAP): two rows at ONE as_of: old F2 refuses; the writer keeps one, so the cells give one row and
        # F2 cannot fire. Not a silent loss in practice: P0 counts such rows per code and day (0 for A1, B1, E2 on 83 of 83 days).
        r6 = {k: list(v) for k, v in rows.items()}; c6 = d0 + 801 * 60 * US
        r6[('B1.S01', 'AAA', D)] += [(c6, c6, 1, 5.0, None), (c6, c6, 1, 6.0, None)]
        ro6, rn6 = os.path.join(base, 'old6'), os.path.join(base, 'new6'); old_root(r6, ro6); new_root(r6, rn6)
        g6o = DV.read_rows(ro6, [P, D], 'B1', ['S01'], coins=['AAA']); g6n = M.read_rows_cells(DY.Days(rn6, 'build'), 'B1', ['S01'], [P, D], coins=['AAA'])
        def refuses2(f):
            try:
                DV.check_facts(f, 'B1', 60 * US); return False
            except DV.Refused as ex:
                return str(ex).startswith('F2')
        T('T1h NAMED: one as_of twice: old F2 refuses, cells keep one row (P0 measures it)', refuses2(g6o) and not refuses2(g6n) and g6n.filter(pl.col('as_of_us') == c6).height == 1)
        rn3 = os.path.join(base, 'new3'); new_root(rows, rn3, exact_k=False)
        try:
            M.read_rows_cells(DY.Days(rn3, 'build'), 'B1', ['S01'], [D], coins=['AAA']); T('T1e no exact k: refused by name', False)
        except M.Refused:
            T('T1e no exact k: refused by name', True)
    except Exception:
        traceback.print_exc(); T('no exception', False)
    n = sum(ok for _, ok in RES); print('RESULT %d of %d PASS' % (n, len(RES)))
    return 0 if n == len(RES) else 1

sys.exit(run())
