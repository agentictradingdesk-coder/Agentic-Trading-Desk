"""test_labmaker_pct_v2.py (LAB3): the fifths of a lean row (fixtures, seconds). Run: python3 -B test_labmaker_pct_v2.py <dir of labmaker_pct_v2.py>
F1 continuous: f_k = c_20k; F2 empty cuts: f_k = the last non-empty cut in its fifth (A4.S01-like); F3 an UNSIGNED side row: NaN, its
pooled row computed; F4 word codes NaN; F5 POOLED_FALLBACK side computed; F6 a row holding f1 left as it is; F7 load_part restores."""
import math, sys
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'code'))
import labmaker_pct_v2 as MP
RES = []
def T(n, ok, info=''):
    RES.append(bool(ok)); print('PASS' if ok else 'FAIL', n, '' if ok else info)
nan = float('nan')
CUTS = ['c_0_1', 'c_1', 'c_5', 'c_10', 'c_15', 'c_20', 'c_25', 'c_30', 'c_35', 'c_40', 'c_45', 'c_50', 'c_55', 'c_60', 'c_65', 'c_70', 'c_75', 'c_80', 'c_85', 'c_90', 'c_95', 'c_99', 'c_99_9']
def row(code='CUTS', side='pooled', vals=None):
    r = dict(metric='A1.S01', owner='BTC', window=14, side=side, code=code, empty='', n=100)
    for i, c in enumerate(CUTS):
        r[c] = (vals or {}).get(c, float(i + 1))
    return r
same = lambda a, b: (a != a and b != b) or a == b
f = MP.fifths_of(row())
T('F1 continuous: f = c_20, c_40, c_60, c_80', f == (6.0, 10.0, 14.0, 18.0), f)
v = {c: nan for c in CUTS}; v.update(c_25=1.0, c_55=2.0, c_75=3.0, c_85=4.0)
f = MP.fifths_of(row(vals=v))
T('F2 empty cuts: last non-empty in its fifth', all(same(a, b) for a, b in zip(f, (nan, 1.0, 2.0, 3.0))), f)
T('F3 UNSIGNED side NaN, pooled computed', all(x != x for x in MP.fifths_of(row('UNSIGNED', 'minus'))) and MP.fifths_of(row('CUTS', 'pooled'))[0] == 6.0)
T('F4 word codes NaN', all(all(x != x for x in MP.fifths_of(row(c))) for c in ('NOT_FILLED', 'FEW_VALUES', 'ONE_VALUE')))
T('F5 POOLED_FALLBACK side computed', MP.fifths_of(row('POOLED_FALLBACK', 'plus')) == (6.0, 10.0, 14.0, 18.0))
r = dict(row(), f1=99.0, f2=98.0, f3=97.0, f4=96.0)
T('F6 a row holding f1 left as it is', MP.restore(dict(r))['f1'] == 99.0)
class TB:
    @staticmethod
    def read_table(rd, t, d):
        class X:
            column_names = list(row().keys())
            @staticmethod
            def to_pylist():
                return [row(), row('UNSIGNED', 'minus'), dict(row(), window=30)]
        return X()
import types; sys.modules['lab3'] = types.SimpleNamespace(tb=TB); sys.modules['lab3.tb'] = TB
out = MP.load_part(None, 20260310, ['A1'])
T('F7 load_part restores f1..f4 (window 14 only)', out[('BTC', 'A1.S01')]['pooled']['f1'] == 6.0 and out[('BTC', 'A1.S01')]['minus']['f1'] != out[('BTC', 'A1.S01')]['minus']['f1'] and len(out) == 1)
print('RESULT %d of %d PASS' % (sum(RES), len(RES))); sys.exit(0 if all(RES) else 1)
