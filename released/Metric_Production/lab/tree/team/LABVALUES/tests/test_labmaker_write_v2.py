"""test_labmaker_write_v2.py (v2 = v1 1fbd62d9 + the writer since 6.12b v5c (LAB2 09:18Z): an empty or null WORD cell has NO word (w -1, read as None), never the word ''; the test no longer indexes w -1 as a word) test_labmaker_write_v1.py (LAB3, 6.18 T2 + T3; tests first, planted answers only, seconds; scratch kept, never deleted: rule 0.7).
A word cell's text is C1's value text (lab3/asof.value_text): a null text and an empty cell both read '' (the format's rule, as lab_v3).
T2: build_derived-shaped answers {name: (vals, why)} -> parts LAB, LABTOP through LAB2's staged lab3.write -> read back by lab3.days:
every cell v (bits), w (text), e (reason text), a = 0, o = 0 (a point at every minute end) equals the planted answer.
T3: LABTOP = lab3.lab_readings.split_top of the text readings; a top text not '<COIN> <whole dollars>' is REFUSED (ValueError).
USE: python3 -B test_labmaker_write_v1.py <dir with labmaker_write_v1.py> <lab3 code dir (holds lab3/)> <scratch>"""
import os, sys, struct, tempfile, traceback
HERE_MOD, LAB3_CODE, SCR = sys.argv[1:4]
sys.path[:0] = [HERE_MOD, LAB3_CODE]
import numpy as np
from lab3 import write as W, days as DY, lab_readings as LR
import labmaker_write_v1 as M

D = '20251201'; COINS = ['AAA', 'BBB']
KINDS = {'net_60m': 'NUMBER', 'tag_word': 'WORD', 'other_coins_long_top': 'WORD'}

def plant():
    n = len(COINS) * 1440; rng = np.random.default_rng(7)
    v = rng.normal(0, 1e6, n); why_v = [''] * n
    for i in (0, 5, 1439, 1440, 2879): why_v[i] = 'NO_ROW_KNOWN'
    v[10] = np.nan; v[11] = -0.0; v[12] = 5e-324                                           # NaN value (no reason), -0.0, a subnormal
    w = [('UP', 'DOWN', '', None)[i % 4] for i in range(n)]; why_w = ['NO_TRADES' if i % 97 == 0 else '' for i in range(n)]
    t = ['%s %d' % (('BTC', 'ETH', 'PEPE')[i % 3], (i * 7919) % 10**7) for i in range(n)]; why_t = [''] * n
    t[3] = None; why_t[4] = 'NO_ROW_KNOWN'
    return {'net_60m': (v, why_v), 'tag_word': (w, why_w), 'other_coins_long_top': (t, why_t)}

def cat(codes):
    return {c: {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'} for c in codes}

RES = []
def T(name, ok, info=''):
    RES.append((name, bool(ok))); print('%s %s %s' % ('PASS' if ok else 'FAIL', name, info))

def bits(x):
    return struct.unpack('<Q', struct.pack('<d', x))[0]

def run():
    base = tempfile.mkdtemp(prefix='m618w_', dir=SCR)
    try:
        der = plant(); root = os.path.join(base, 'root')
        g = M.codes_for(D, COINS, der, KINDS, LR.split_top)
        allc = list(g['LAB']) + list(g['LABTOP'])
        M.write_lab_parts(root, D, COINS, der, KINDS, W.write_part, LR.split_top, catalog=cat(allc))
        dy = DY.Days(root, 'build')
        for name, (vals, why) in der.items():
            code = 'LAB.' + name
            R = dy.reasons(code, D); e = dy.read(code, 'e', [D], COINS)[0].reshape(-1)
            rt = [R[i] if 0 <= i < len(R) else None for i in e]
            want_e = [x if x not in (None, '') else '' for x in why]
            ok_e = all(a == b for a, b in zip(rt, want_e))
            a = dy.read(code, 'a', [D], COINS)[0].reshape(-1); o = dy.read(code, 'o', [D], COINS)[0].reshape(-1)
            if KINDS[name] == 'NUMBER':
                v = dy.read(code, 'v', [D], COINS)[0].reshape(-1)
                ok_v = all((bits(float(x)) == bits(float(y))) or (np.isnan(x) and np.isnan(y)) for x, y, w_ in zip(v, vals, why) if w_ in (None, ''))
                ok_nan = all(np.isnan(x) for x, w_ in zip(v, why) if w_ not in (None, ''))
                T('T2 %s v bits' % code, ok_v and ok_nan)
            else:
                Wd = dy.words(code, D); wi = dy.read(code, 'w', [D], COINS)[0].reshape(-1)
                got = [Wd[i] if i >= 0 else None for i in wi]
                ok_w = all((g_ == (None if x in (None, '') else x)) for g_, x, w_ in zip(got, vals, why) if w_ in (None, ''))
                ok_w &= all(g_ is None for g_, w_ in zip(got, why) if w_ not in (None, ''))
                T('T2 %s w text' % code, ok_w)
            T('T2 %s e reason text' % code, ok_e)
            T('T2 %s a = 0, o = 0 (a point each minute end)' % code, bool((a == 0).all() and (o == 0).all()), '%s %s' % (set(a.tolist()), set(o.tolist())))
        tv, tw = der['other_coins_long_top']
        cc = dy.words('LAB.other_coins_long_top_coin', D); ci = dy.read('LAB.other_coins_long_top_coin', 'w', [D], COINS)[0].reshape(-1)
        uv = dy.read('LAB.other_coins_long_top_usd', 'v', [D], COINS)[0].reshape(-1)
        ok = True
        for i, (x, w_) in enumerate(zip(tv, tw)):
            if w_ not in (None, '') or x is None:
                ok &= (ci[i] < 0) and np.isnan(uv[i]); continue
            c_, u_ = LR.split_top(x); ok &= (ci[i] >= 0) and (cc[ci[i]] == c_) and (uv[i] == u_)
        T('T3 LABTOP coin and usd = split_top', ok)
        bad = plant(); bad['other_coins_long_top'][0][7] = 'BTC 12.5'
        try:
            M.codes_for(D, COINS, bad, KINDS, LR.split_top); T('T3b a top text not <COIN> <whole dollars> refused', False)
        except ValueError:
            T('T3b a top text not <COIN> <whole dollars> refused', True)
    except Exception:
        traceback.print_exc(); T('no exception', False)
    n = sum(ok for _, ok in RES); print('RESULT %d of %d PASS' % (n, len(RES)))
    return 0 if n == len(RES) else 1

sys.exit(run())
