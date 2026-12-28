"""prod_POSX_v1.py (PB2, edition 1, 18 Oct 2026; sandbox team/BED/seats/PB2/addon; placed in layer 0 only by the lead and the JUDGE).
THE POSX PRODUCER (positioning: funding per hour on Binance and Hyperliquid and their gap, funding against its past and across coins, the
instant premium's speed, open interest against volume and price, crowding), to THE CONTRACT addon_contract_v1 (6fe95d01f164365f) and
the cards team/RAWCHECK/notes/BUILD/POSX (CARDS below: path, sha16 of the edition built). Kernels: addon_grid_v3 edit 2 (74cc95a56777a95a); contract edition 3 (e855bb88f6a1848f).
BUILT IN THIS EDITION: S01 (P1), S02 (P2), S03 (P3), S04 (P4), S05 (P5), S06 (P7), S07, S08 (P8), S09, S10 (P9), S11 (P10), S12 (P11);
S13 (P12, on the owner's column ruling of 20:47:25Z), S14 (P13), both on prod_reader_binance_metrics_v1 (PB2, beside this file). P6 is LOW
(not built, no name).
WHAT A PRODUCER READS: only inp (work package section 3): inp['year'][G][S] = dict(value, empty, stale, known_at, reasons, has) [coin x 1,440]
(empty = int codes into reasons, has = the year wrote a row: False is NO_ROW), inp['year_hist'][G][S] the same [days x coin x 1,440] for the
days before D (oldest first, the last is D-1; 'days' optional), inp['packs'][stream][coin] = the reader's own pack dict with 'meta',
inp['fit']['POSX'] = the fit table {label: array} that the day job makes with this module's fit(D, coins, inp) (EDGE1 20:17:38Z). Never a raw file, B, X1, a roster or the WDBLACK.
INTERNAL FORM R = dict(v float64 NaN when empty, r reason word '' when valued, st int8, ka int64), encoded to the contract by encode().
OPEN READINGS (posted to EDGE1, METRIC_AUDIT2, TREE): Q1 the year dict's encoding; Q2 who writes X1/fit; Q3 P8's tail is 60 points
(23:55:00 to 23:59:55: the formula at 00:00:00 reads u - 300 s = 23:55:00 of D-1); Q4 MARKET names (S07, S08) have one coin row MARKET.
"""
import datetime as _dt
import hashlib
import os
import sys
import warnings
from fractions import Fraction

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_K = os.path.normpath(os.path.join(_HERE, '..', '..', 'EDGE1', 'proposals', 'addon'))
_L0 = os.path.normpath(os.path.join(_HERE, '..', '..', '..', '..', '..', 'testbed', 'value_audit', 'code'))
for _p in (_K, _L0):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.append(_p)
import addon_grid_v3 as G                                       # noqa: E402
import addon_contract_v1 as C                                   # noqa: E402
import prod_reader_hl_derivative_ticker_v1 as H                 # noqa: E402  (pack layout only; the producer never opens a file)

GROUP = 'POSX'
EDITION = 3      # ed3 (PB2, 19 Oct 2026, ed2 plus the P7 CARRY of the book with no row in force at 24:00, TREE 03:28:25Z: every
                 # row from the first with max(t, arr) > 24:00 on, in file order, so a later bad row still flags; values unchanged)
                 # ed2 (PB2, 19 Oct 2026, a copy for EDGE1's let-in; frozen 3d371899 stays): value refusals that stopped the
                 # whole group-day become per coin BAD_INPUT or exact big-integer arithmetic (EDGE2 00:06:26Z: a failed group is skipped
                 # on every later day of a run)
_B = 'team/RAWCHECK/notes/BUILD/POSX/'
CARDS = {
    'PRODUCER_POSX': (_B + 'PRODUCER_POSX_V1.yaml', 'b39dac9135fedc52'),
    'P1': (_B + 'P1_V1.yaml', 'd87394ca78949b30'), 'P2': (_B + 'P2_V1.yaml', '6573702d23be933b'),
    'P3': (_B + 'P3_V1.yaml', '7ed79c9e78899b17'), 'P4': (_B + 'P4_V1.yaml', '8e9210700f46147d'),
    'P5': (_B + 'P5_V1.yaml', '5ae18946a0aab687'), 'P6': (_B + 'P6_V1.yaml', '667c717b93454fc1'),
    'P7': (_B + 'P7_V1.yaml', '2bea11f026b2546e'), 'P8': (_B + 'P8_V1.yaml', '6146bcd473bc22fa'),
    'P9': (_B + 'P9_V1.yaml', 'ea8ececfafa83892'), 'P10': (_B + 'P10_V1.yaml', 'c26c386c2e4ddc45'),
    'P11': (_B + 'P11_V1.yaml', '8211ba0b74389d02'), 'P12': (_B + 'P12_V1.yaml', '0c47964f48b89f53'),
    'P13': (_B + 'P13_V1.yaml', '76851be0d3fa920d'),
}
_P1R = ['NO_ROSTER', 'NO_FILE', 'BAD_INPUT', 'NO_VALUE', 'STALE_VALUE', 'NO_INTERVAL', 'NO_ROW']
_P9R = ['NO_HISTORY', 'NO_ROSTER', 'NO_FILE', 'BAD_INPUT', 'NO_VALUE', 'STALE_VALUE', 'TRADES_HOLE', 'THIN_FEED', 'NO_TRADES', 'NO_ROW']
_P8R = ['NO_ROSTER', 'ALL_COINS_EMPTY', 'NO_FILE', 'BOOK_HOLE', 'BAD_INPUT', 'NO_VALUE', 'STALE_VALUE']
_MR = ['NO_ROSTER', 'NO_FILE', 'BAD_INPUT', 'NO_VALUE', 'STALE_VALUE']


def _n(label, grid, reasons, phase, ms, kind='float', flags=(), scope='coin'):
    return dict(label=label, scope=scope, grid=grid, kind=kind, decimals=None, reasons=list(reasons), flag_words=list(flags), phase=phase,
                max_staleness_s=ms)


NAMES = {
    'S01': _n('funding_bn_per_hour', 'minute', _P1R, 'A', 61),
    'S02': _n('funding_hl_per_hour', '5s', ['NO_FILE', 'BAD_INPUT', 'NO_VALUE', 'STALE_VALUE'], 'B', 261.3),
    'S03': _n('funding_bn_robust_z_30d', 'minute', _P1R + ['NO_HISTORY', 'NO_SPREAD'], 'A', 61),
    'S04': _n('funding_bn_rank_xcoin', 'minute', _P1R + ['FEW_VALUES'], 'A', 61),
    'S05': _n('funding_gap_bn_less_hl_per_hour', 'minute', _P1R, 'B', 261.3),
    'S06': _n('bn_instant_premium_bps', '5s', ['NO_ROSTER', 'NO_FILE', 'BOOK_HOLE', 'BAD_INPUT', 'NO_VALUE', 'STALE_VALUE'], 'B', 61,
              flags=['SKIPPED_BAD_ROW']),
    'S07': _n('instant_premium_speed_60s_bps_per_min', '5s', _P8R, 'B', 61, scope='market'),
    'S08': _n('instant_premium_speed_300s_bps_per_min', '5s', _P8R, 'B', 61, scope='market'),
    'S09': _n('oi_change_over_volume_5m', 'minute', _P9R, 'A', 61),
    'S10': _n('oi_change_over_volume_60m', 'minute', _P9R, 'A', 61),
    'S11': _n('bn_oi_price_quadrant_60m', 'minute', [x for x in _P9R if x != 'NO_TRADES'], 'A', 61, kind='word'),
    'S12': _n('oi_usd_over_30d_median', 'minute',
              ['NO_ROSTER', 'NO_FILE', 'BAD_INPUT', 'NO_VALUE', 'STALE_VALUE', 'TRADES_HOLE', 'THIN_FEED', 'NO_HISTORY', 'ZERO_BASE', 'NO_ROW'], 'A', 61),
    'S14': _n('taker_buy_sell_ratio_5m_bn', 'minute', _MR, 'B', 900),
}
NAMES['S13'] = _n('top_trader_pos_ratio_chg_1h', 'minute', _MR, 'B', 900)
NAMES = dict(sorted(NAMES.items()))
PARKED = {}
BUILT = ['S01', 'S02', 'S03', 'S04', 'S05', 'S06', 'S07', 'S08', 'S09', 'S10', 'S11', 'S12', 'S13', 'S14']
NEEDS = dict(readers={'hl_derivative_ticker': ['t', 'arr', 'fr', 'has_fr', 'oi', 'has_oi', 'bad', 'badk'],
                      'derivative_ticker': ['t', 'arr', 'index', 'has_index', 'mark', 'has_mark', 'bad', 'badk'],
                      'book_ticker': ['t', 'arr', 'bid_px', 'ask_px', 'bad', 'why'],
                      'binance_metrics': ['create_time', 'known_at', 'bad', 'sum_toptrader_long_short_ratio', 'sum_taker_long_short_vol_ratio', 'sum_open_interest']},
             year={'E1': ['S01'], 'E2': ['S02', 'S05'], 'C13': ['S01', 'S05'], 'B1': ['S01', 'S02'], 'E3': ['S01']},
             addon={}, files={}, window_days=30, carry=True, chunk=True)

US = 1_000_000
MIN_US = 60 * US
S5_US = 5 * US
N5 = 17_280
HL_CAP_US = 261_300_000                       # P2: the reader's SILENCE_S (261.3 s); an age of exactly 261.3 s is valued
FLOOR = 684                                   # P3, P11: 95 percent of the 720 base hours
BASE_DAYS = 30
YEAR_FIRST = '20250910'                       # the year's first day (P9, P10 NO_HISTORY before it)
P8_TAIL = 60                                  # P7 of D-1 at 23:55:00 to 23:59:55 (Q3)
_W = '<U16'


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def _day_shift(D, k):
    return (_dt.date(int(D[:4]), int(D[4:6]), int(D[6:])) + _dt.timedelta(days=k)).strftime('%Y%m%d')


def _quiet():
    w = warnings.catch_warnings()
    w.__enter__()
    warnings.simplefilter('ignore', RuntimeWarning)
    return w


# ---------------------------------------------------------------- the internal form and the contract
def year_R(d, u):
    """a year dict (inp['year'][G][S] or year_hist) -> R; has False gives NO_ROW with known_at u (never read as 0)"""
    v = np.asarray(d['value'], np.float64)
    e = np.asarray(d['empty']).astype(np.int64)
    words = np.array([''] + list(d['reasons']), dtype=_W)
    if (e < 0).any() or (e >= len(words)).any():
        raise ValueError('a year empty code outside its reasons list')
    r = words[e]
    has = np.asarray(d.get('has', np.ones(v.shape, bool)), bool)
    uu = np.broadcast_to(np.asarray(u, np.int64), v.shape)
    r = np.where(has, r, 'NO_ROW').astype(_W)
    v = np.where(r == '', v, np.nan)
    if (~np.isfinite(v[r == ''])).any():
        raise ValueError('a valued year row with a non-finite value')
    st = np.where(has, np.asarray(d['stale'], np.int8), 0).astype(np.int8)
    ka = np.where(has, np.asarray(d['known_at'], np.int64), uu).astype(np.int64)
    return dict(v=v, r=r, st=st, ka=ka)


def _R(shape, u):
    return dict(v=np.full(shape, np.nan), r=np.full(shape, '', dtype=_W), st=np.zeros(shape, np.int8),
                ka=np.broadcast_to(np.asarray(u, np.int64), shape).copy())


def encode(R, spec):
    """R -> the contract's dict (value, empty, stale, known_at, flags[, value_txt]); a reason not in the name's list is refused"""
    words = list(spec['reasons'])
    uq, inv = np.unique(R['r'], return_inverse=True)
    code = np.zeros(len(uq), np.int8)
    for k, w in enumerate(uq):
        if w == '':
            continue
        if w not in words:
            raise ValueError('reason %s is not among %s' % (w, words))
        code[k] = words.index(w) + 1
    e = code[inv.reshape(-1)].reshape(R['r'].shape)
    out = dict(value=np.where(e > 0, np.nan, R['v']).astype(np.float64), empty=e, stale=np.asarray(R['st'], np.int8).copy(),
               known_at=np.asarray(R['ka'], np.int64).copy(), flags=np.asarray(R.get('fl', np.zeros(e.shape, np.uint16)), np.uint16))
    if spec['kind'] == 'word':
        out['value'] = np.full(e.shape, np.nan)
        out['value_txt'] = np.where(e > 0, '', R['txt']).astype(str)
    return out


def P_over(N, k):
    """N / 10^k for int64 N, the float nearest the exact quotient (one rounding: N exact below 2^53, 10^k exact for k <= 22; else Fraction)"""
    N = np.asarray(N, np.int64)
    out = N.astype(np.float64) / float(10 ** k)
    big = np.abs(N) > 2 ** 53
    if big.any():                                               # Fraction once per distinct value (a value in force repeats over points)
        uq, inv = np.unique(N[big], return_inverse=True)
        out[big] = np.array([float(Fraction(int(x), 10 ** k)) for x in uq], np.float64)[inv.reshape(-1)]
    return out


def dec_int_mask(v, k=15):
    """ed2: dec_int without the stop: (N, notdec) where notdec marks the finite values that are not a decimal of at most k places
    (or too large for 2^53); N is 0 there (the caller writes BAD_INPUT, never a guessed value)"""
    v = np.asarray(v, np.float64)
    ok = np.isfinite(v)
    N = np.zeros(v.shape, np.int64)
    big = ok & (np.abs(v) * 10.0 ** k > 2.0 ** 53)
    ok2 = ok & ~big
    N[ok2] = np.rint(v[ok2] * 10.0 ** k).astype(np.int64)
    bad = big.copy()
    if ok2.any():
        bad[ok2] = P_over(N[ok2], k) != v[ok2]
    N[bad] = 0
    return N, bad


def dec_int(v, k=15):
    """the integer N with float(N / 10^k) == v for the year's decimal values (E1 S01 is a decimal of at most 10 places); refused when
    a value is not such a decimal (never guessed)"""
    v = np.asarray(v, np.float64)
    ok = np.isfinite(v)
    N = np.zeros(v.shape, np.int64)
    N[ok] = np.rint(v[ok] * 10.0 ** k).astype(np.int64)
    if (np.abs(N[ok]) > 2 ** 53).any() or (P_over(N[ok], k) != v[ok]).any():
        raise ValueError('a value that is not a decimal of at most %d places: not exact' % k)
    return N


# ---------------------------------------------------------------- P1 (S01)
def p1(e1):
    """P1 = E1 S01 / 8 (exact scaling by a power of two); reasons, stale and known_at of E1 S01 pass through"""
    return dict(v=np.where(e1['r'] == '', e1['v'] / 8.0, np.nan), r=e1['r'].copy(), st=e1['st'].copy(), ka=e1['ka'].copy())


# ---------------------------------------------------------------- P3 (S03) and its fit
def _hist_u(D, n):
    return np.stack([C.grid(_day_shift(D, k - n), 'minute') for k in range(n)])[:, None, :]


def _need(inp, a, g, s):
    try:
        return inp[a][g][s]
    except KeyError:
        raise KeyError('inp[%r][%r][%r] is needed (NEEDS)' % (a, g, s))


def p3_base(hp1):
    """P1 at the clock-hour minute ends of the base days, valued only -> (base [coin x days*24] NaN where empty, latest known_at)"""
    idx = np.arange(0, 1440, 60)
    v = hp1['v'][:, :, idx]
    ok = hp1['r'][:, :, idx] == ''
    nd, nc, _ = v.shape
    base = np.where(ok, v, np.nan).transpose(1, 0, 2).reshape(nc, nd * 24)
    ka = np.where(ok, hp1['ka'][:, :, idx], -1).transpose(1, 0, 2).reshape(nc, nd * 24)
    return base, (ka.max(axis=1) if ka.size else np.full(nc, -1, np.int64))


def p3_fit(base, base_ka, floor):
    w = _quiet()
    med, mad = G.med_mad(base, axis=1)
    w.__exit__(None, None, None)
    return dict(med=np.asarray(med, np.float64), mad=np.asarray(mad, np.float64), n=np.isfinite(base).sum(axis=1), ka=np.asarray(base_ka, np.int64))


def p3(p1r, fit, floor):
    """P3 = (P1 - med) / (1.4826 MAD); P1's reason first, then NO_HISTORY (n < floor), then NO_SPREAD (MAD = 0)"""
    z, _ = G.robust_z(p1r['v'], fit['med'][:, None], G.spread_mad(fit['mad'])[:, None])
    r = p1r['r'].copy()
    ok = r == ''
    nh = ok & (fit['n'][:, None] < floor)
    r[nh] = 'NO_HISTORY'
    ns = ok & ~nh & (fit['mad'][:, None] == 0)
    r[ns] = 'NO_SPREAD'
    return dict(v=np.where(r == '', z, np.nan), r=r, st=p1r['st'].copy(), ka=np.maximum(p1r['ka'], fit['ka'][:, None]))


def p11_fit(b, base_ka, floor):
    w = _quiet()
    base = np.nanmedian(b, axis=1)
    w.__exit__(None, None, None)
    return dict(base=np.asarray(base, np.float64), n=np.isfinite(b).sum(axis=1), ka=np.asarray(base_ka, np.int64))


def fit(D, coins, inp):
    """THE FIT TABLE of D (P3's med, MAD, n; P11's base, n; each with the latest known_at of its base rows, all before D), from the
    clock hours of the year_hist days (D-30 to D-1) only"""
    hh = year_R(_need(inp, 'year_hist', 'E1', 'S01'), _hist_u(D, BASE_DAYS))
    b3, k3 = p3_base(p1(hh))
    f3 = p3_fit(b3, k3, FLOOR)
    c13h0 = year_R(_need(inp, 'year_hist', 'C13', 'S01'), _hist_u(D, BASE_DAYS))
    c13h = c13h0
    e2h = year_R(_need(inp, 'year_hist', 'E2', 'S02'), _hist_u(D, BASE_DAYS))
    idx = np.arange(0, 1440, 60)
    ok = (e2h['r'][:, :, idx] == '') & (c13h['r'][:, :, idx] == '')
    nd, nc, _ = ok.shape
    usd = np.where(ok, e2h['v'][:, :, idx] * c13h['v'][:, :, idx], np.nan).transpose(1, 0, 2).reshape(nc, nd * 24)
    kab = np.where(ok, np.maximum(e2h['ka'][:, :, idx], c13h['ka'][:, :, idx]), -1).transpose(1, 0, 2).reshape(nc, nd * 24)
    f11 = p11_fit(usd, kab.max(axis=1), FLOOR)
    return {'P3.med': f3['med'], 'P3.mad': f3['mad'], 'P3.n': f3['n'], 'P3.known_at': f3['ka'],
            'P11.base': f11['base'], 'P11.n': f11['n'], 'P11.known_at': f11['ka']}


def fit_parts(f):
    """the fit table {label: array} (EDGE1 ruling 20:17:38Z) -> (P3's dict, P11's dict) for p3 and p11"""
    return (dict(med=np.asarray(f['P3.med'], np.float64), mad=np.asarray(f['P3.mad'], np.float64), n=np.asarray(f['P3.n']),
                 ka=np.asarray(f['P3.known_at'], np.int64)),
            dict(base=np.asarray(f['P11.base'], np.float64), n=np.asarray(f['P11.n']), ka=np.asarray(f['P11.known_at'], np.int64)))


# ---------------------------------------------------------------- P4 (S04)
def p4(p1r):
    """average rank of P1 among the coins valued at u, (r - 1) / (n - 1); n < 2 FEW_VALUES; empty coins keep P1's reason"""
    v = p1r['v']
    ok = p1r['r'] == ''
    rk = G.rank_coins(np.where(ok, v, np.nan), 'average')
    n = ok.sum(axis=0)[None, :].astype(np.float64)
    w = _quiet()
    pv = (rk - 1) / (n - 1)
    w.__exit__(None, None, None)
    r = p1r['r'].copy()
    r[ok & (n < 2)] = 'FEW_VALUES'
    kmax = np.where(ok, p1r['ka'], -1).max(axis=0)[None, :]
    ka = np.where(r == '', np.broadcast_to(kmax, v.shape), p1r['ka'])
    return dict(v=np.where(r == '', pv, np.nan), r=r, st=p1r['st'].copy(), ka=ka)


# ---------------------------------------------------------------- P2 (S02), Hyperliquid funding at every 5 s point
def _pts5(D):
    """the points of D phase A computes for the 5 s names: 00:00:00 (from D's own file, for a row at exactly 00:00:00.000000) to 24:00:00"""
    return C.day0_us(D) + np.arange(N5 + 1, dtype=np.int64) * S5_US


def p2_phase_a(packs_hl, coins, D):
    """per coin, from D's pack only (days in parallel): the row in force at every point 00:00:00 to 24:00:00, by addon_grid_v3.in_force
    (t = arr on Hyperliquid; the good mask is a good row carrying fr; the bad mask the reader's bad; a stampless row is filled at the row
    before's arrival, P2's 'a bad row with no arrival of its own is received when the row before it was').
    ed2: a funding not held exactly (scale over 18, or past 10^-18 in int64) makes the coin's FUNDING BAD_INPUT (fr_broken) and keeps its
    open interest; an open interest scale over 22 makes the OI read 'not held' (oi_broken: raw check b reports it, not refuses)"""
    pts = _pts5(D)
    P_ = len(pts)
    out = []
    for c in coins:
        pk = packs_hl[c]
        st = pk['meta']['status']
        part = dict(status=st)
        if st in ('OK', 'EMPTY'):
            n = len(pk['t'])
            z = np.zeros(P_, bool)
            part.update(has=z, F18=np.zeros(P_, np.int64), ka=np.full(P_, -1), age=np.full(P_, -1), skipped=z,
                        oi_has=z, oiv=np.full(P_, np.nan), oi_age=np.full(P_, -1), oi_skipped=z, fr_broken=False, oi_broken=False)
            if n:
                s = int(pk['meta']['scales']['fr'])
                so = int(pk['meta']['scales'].get('oi', 0))
                fr_ok, oi_ok = s <= 18, so <= 22
                r_fr = r_oi = -1
                if fr_ok:
                    good = pk['has_fr'] & ~pk['bad']
                    f = G.in_force(pk['t'], pk['arr'], np.ones(n), good, pts, HL_CAP_US, bad=pk['bad'], no_stamp='fill')
                    row, has = f['row'], f['has']
                    F18 = np.where(has, pk['fr'][np.maximum(row, 0)], 0).astype(np.int64)
                    if np.abs(F18).max(initial=0) >= 2 ** 63 // 10 ** (18 - s):
                        fr_ok = False
                    else:
                        part.update(has=has, F18=F18 * 10 ** (18 - s), ka=np.where(has, f['known_at'], -1),
                                    age=np.where(has, f['age_us'], -1), skipped=f['skipped_bad'])
                        r_fr = int(row[-1])
                if oi_ok:
                    goodo = pk['has_oi'] & ~pk['bad']
                    fo = G.in_force(pk['t'], pk['arr'], np.ones(n), goodo, pts, HL_CAP_US, bad=pk['bad'], no_stamp='fill')
                    oiv = np.where(fo['has'], P_over(pk['oi'][np.maximum(fo['row'], 0)], so), np.nan)
                    part.update(oi_has=fo['has'], oiv=oiv, oi_age=np.where(fo['has'], fo['age_us'], -1), oi_skipped=fo['skipped_bad'])
                    r_oi = int(fo['row'][-1])
                part['fr_broken'], part['oi_broken'] = not fr_ok, not oi_ok
                part['rows'] = _hl_rows(pk, s, so, r_fr, r_oi, pts[-1], fr_ok, oi_ok)
                if part['rows'] is None:                                  # a carried funding past 10^-18: funding BAD_INPUT too
                    part['fr_broken'] = True
                    part['rows'] = _hl_rows(pk, s, so, r_fr, r_oi, pts[-1], False, oi_ok)
        out.append(part)
    return out


_HR = ('arr', 'gfr', 'goi', 'bad', 'F18', 'oiv')


def _hl_rows(pk, s, so, r_fr, r_oi, p24, fr_ok=True, oi_ok=True):
    """D's Hyperliquid rows that D+1's read can still touch (TREE T1 FINDING P2 21:47:15Z, CARD_E1_V9 rule 3): from the first of the two
    rows in force at 24:00 (funding, open interest) on, the rows in force, every bad row and every row received after 24:00, in file
    order; stampless rows filled from the row before (P2's rule); F18 = funding x 10^18, oiv = open interest exact to the float"""
    n = len(pk['t'])
    arr = G.fill_no_stamp(np.asarray(pk['arr']), np.asarray(pk['arr']))[1]
    bad = np.asarray(pk['bad'], bool)
    starts = [r for r in (r_fr, r_oi) if r >= 0]
    if not starts:
        sel = np.zeros(0, np.int64)
    else:
        idx = np.arange(min(starts), n)
        keep = (idx == r_fr) | (idx == r_oi) | bad[idx] | (arr[idx] > p24)
        sel = idx[keep]
    hf = np.asarray(pk['has_fr'], bool)[sel] & bool(fr_ok)          # ed2: a funding not held carries no good funding row
    ho = np.asarray(pk['has_oi'], bool)[sel] & bool(oi_ok)
    fr = np.where(hf, np.asarray(pk['fr'])[sel], 0).astype(np.int64)
    if fr_ok and np.abs(fr).max(initial=0) >= 2 ** 63 // 10 ** (18 - s):
        return None                                                    # ed2: the caller marks the funding BAD_INPUT
    oi = np.asarray(pk['oi'])[sel]
    oiv = np.where(ho, P_over(np.where(ho, oi, 0), so), np.nan) if (len(sel) and oi_ok) else np.full(len(sel), np.nan)
    F18 = fr * 10 ** (18 - s) if fr_ok else np.zeros(len(sel), np.int64)
    return dict(arr=arr[sel].astype(np.int64), gfr=hf & ~bad[sel], goi=ho & ~bad[sel], bad=bad[sel], F18=F18,
                oiv=np.asarray(oiv, np.float64))


def _hl_carry_rows(hc, k):
    """D-1's rows for coin k of the CARRY (a hand-built CARRY without rows: its one row in force)"""
    if 'r_off' in hc:
        a, b = int(hc['r_off'][k]), int(hc['r_off'][k + 1])
        return {f: np.asarray(hc['r_' + f][a:b]) for f in _HR}
    if not hc['has_row'][k]:
        return dict(arr=np.zeros(0, np.int64), gfr=np.zeros(0, bool), goi=np.zeros(0, bool), bad=np.zeros(0, bool),
                    F18=np.zeros(0, np.int64), oiv=np.zeros(0))
    ov = float(hc['oiv'][k])
    return dict(arr=np.array([hc['arr'][k]], np.int64), gfr=np.array([True]), goi=np.array([np.isfinite(ov)]), bad=np.array([False]),
                F18=np.array([hc['F18'][k]], np.int64), oiv=np.array([ov]))


def _hl_read_carry(cr, good, pts):
    """the read at pts over D-1's carried rows alone (D has no row in force there): the last good row received by u; a bad row received
    after it flags (skipped)"""
    m = len(cr['arr'])
    return G.in_force(cr['arr'], cr['arr'], np.ones(m), good, pts, HL_CAP_US, bad=cr['bad'])


def _carry_status(carry, c):
    if carry is None or 'hl' not in carry:
        return None
    hc = carry['hl']
    k = np.flatnonzero(hc['coins'] == c)
    return None if len(k) == 0 else int(k[0])


def hl_carry_hand(coins, status, arr, fr18, p_v, p_r, p_st, p_ka, p_fr18, oiv=None):
    """a CARRY of D-1 for P2 built by hand (tests): per coin the file status of D-1, its row in force at 24:00 (arr, fr x 10^18) and the
    24:00:00 point of S02 (D's 00:00:00 row)"""
    n = len(coins)
    return {'hl': dict(coins=np.array(coins), status=np.array(status, dtype=_W), has_row=np.array(arr) >= 0, arr=np.array(arr, np.int64),
                       F18=np.array(fr18, np.int64), oiv=np.array(oiv if oiv is not None else [np.nan] * n, np.float64),
                       p_v=np.array(p_v, np.float64), p_r=np.array(p_r, dtype=_W), p_st=np.array(p_st, np.int8),
                       p_ka=np.array(p_ka, np.int64), p_F18=np.array(p_fr18, np.int64))}


def p2_phase_b(parts, coins, D, carry):
    """S02 at the 17,280 points of D (00:00:00 = D-1's 24:00:00 point from the CARRY, unless D's file has a row in force there) and the
    CARRY of D for D+1; reasons in CARD_E1_V9 rule 6's order: NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE"""
    pts = _pts5(D)
    nc = len(coins)
    P = len(pts)
    out = dict(v=np.full((nc, N5), np.nan), r=np.full((nc, N5), '', dtype=_W), st=np.zeros((nc, N5), np.int8),
               ka=np.broadcast_to(pts[:N5], (nc, N5)).copy(), F18=np.zeros((nc, N5), np.int64))
    co = dict(coins=np.array(coins), status=np.full(nc, 'NO_FILE', dtype=_W), has_row=np.zeros(nc, bool), arr=np.full(nc, -1, np.int64),
              F18=np.zeros(nc, np.int64), oiv=np.full(nc, np.nan), p_v=np.full(nc, np.nan), p_r=np.full(nc, '', dtype=_W),
              p_st=np.zeros(nc, np.int8), p_ka=np.full(nc, pts[-1], np.int64), p_F18=np.zeros(nc, np.int64))
    rl = []
    for c, part in enumerate(parts):
        st = part['status']
        rows_c = None
        r = np.full(P, '', dtype=_W)
        F18 = np.zeros(P, np.int64)
        ka = pts.copy()
        age = np.full(P, -1, np.int64)
        if st == 'NO_FILE':
            r[:] = 'NO_FILE'
        elif st == 'BROKEN':
            r[:] = 'BAD_INPUT'
        else:
            has = part['has']
            F18 = part['F18'].copy()
            ka = np.where(has, part['ka'], pts)
            age = part['age'].copy()
            cst = _carry_status(carry, coins[c])
            nd = ~has
            hc = carry['hl'] if cst is not None else None
            cfile = 'NO_FILE' if cst is None else hc['status'][cst]
            if cfile == 'NO_FILE':
                r[nd] = 'NO_FILE'
            elif cfile == 'BROKEN':
                r[nd] = 'BAD_INPUT'
            else:
                cr = _hl_carry_rows(hc, cst)
                ix = np.flatnonzero(nd)
                f2 = _hl_read_carry(cr, cr['gfr'], pts[ix])
                h2 = f2['has']
                F18[ix] = np.where(h2, cr['F18'][np.maximum(f2['row'], 0)] if len(cr['arr']) else 0, 0)
                ka[ix] = np.where(h2, f2['known_at'], pts[ix])
                age[ix] = np.where(h2, f2['age_us'], -1)
                r[ix[~h2]] = 'NO_VALUE'                              # no row read: NO_VALUE even when a bad row was received (reading 5)
                skp = part['skipped'][ix] | f2['skipped_bad']
                r[ix[h2 & skp]] = 'BAD_INPUT'
            r[has & part['skipped']] = 'BAD_INPUT'
            if part.get('fr_broken', False):                         # ed2: the coin's funding is not held exactly
                r[:] = 'BAD_INPUT'
            stale = age > HL_CAP_US
            r[(r == '') & stale] = 'STALE_VALUE'
            if not has[0]:                                            # 00:00:00 is D-1's 24:00:00 point (the CARRY)
                if cst is None:
                    r[0], F18[0], ka[0] = 'NO_FILE', 0, pts[0]
                else:
                    r[0], F18[0], ka[0] = hc['p_r'][cst], hc['p_F18'][cst], hc['p_ka'][cst]
                    if r[0] == '' and part['skipped'][0]:
                        r[0] = 'BAD_INPUT'
            if part.get('fr_broken', False):
                r[0] = 'BAD_INPUT'
            co['has_row'][c] = bool(has[-1])
            if has[-1]:
                co['arr'][c] = part['ka'][-1]
                co['F18'][c] = part['F18'][-1]
                co['oiv'][c] = part['oiv'][-1]
            rows_c = part.get('rows')
        empty = r != ''
        F18 = np.where(empty, 0, F18)
        v = P_over(F18, 18)
        v = np.where(empty, np.nan, v)
        ka = np.where(empty, pts, ka)
        sv = (r == 'STALE_VALUE').astype(np.int8)
        out['v'][c], out['r'][c], out['st'][c], out['ka'][c], out['F18'][c] = v[:N5], r[:N5], sv[:N5], ka[:N5], F18[:N5]
        if st in ('NO_FILE', 'BROKEN'):
            rows_c = None
        rl.append(rows_c if rows_c is not None else _hl_carry_rows(dict(has_row=np.zeros(1, bool)), 0))
        co['status'][c] = st
        co['p_v'][c], co['p_r'][c], co['p_st'][c], co['p_ka'][c], co['p_F18'][c] = v[-1], r[-1], sv[-1], ka[-1], F18[-1]
    co['r_off'] = np.cumsum([0] + [len(x['arr']) for x in rl]).astype(np.int64)
    for f in _HR:
        dt = {'arr': np.int64, 'F18': np.int64, 'oiv': np.float64}.get(f, bool)
        co['r_' + f] = np.concatenate([np.asarray(x[f], dt) for x in rl]) if rl else np.zeros(0, dt)
    return out, {'hl': co}


def at_minutes(R5):
    """the minute-end rows of a 5 s grid (every 12th point, 00:00:00 first)"""
    return {k: v[:, ::12].copy() for k, v in R5.items()}


def raw_check_b(parts, coins, D, e2s05, carry):
    """PRODUCER_POSX raw check (b): the reader's open_interest at every minute end (row in force per field, CARD_E2_V1 rules 1 to 6, the
    261.3 s level) against the year's E2 S05, from P2's phase A parts (no second read); returns the differing coin-minutes
    [('b', coin, as_of_us, ours, year)]; never empties P2. Vectorised over the minute ends of each coin."""
    um = C.grid(D, 'minute')
    diffs = []
    for c, part in enumerate(parts):
        stb = part['status']
        if part.get('oi_broken', False):                                # ed2: not compared, reported (a note, no refusal)
            diffs.append(('bnote', coins[c], int(um[0]), ('OI_NOT_HELD', float('nan')), ('NOT_COMPARED', float('nan'))))
            continue
        r = np.full(len(um), '', dtype=_W)
        v = np.full(len(um), np.nan)
        if stb == 'NO_FILE':
            r[:] = 'NO_FILE'
        elif stb == 'BROKEN':
            r[:] = 'BAD_INPUT'
        else:
            i = 12 * np.arange(len(um))
            oh, osk, oage, ov = part['oi_has'][i], part['oi_skipped'][i], part['oi_age'][i], part['oiv'][i]
            cst = _carry_status(carry, coins[c])
            hc = carry['hl'] if cst is not None else None
            cfile = 'NO_FILE' if cst is None else str(hc['status'][cst])
            nd = ~oh
            if cfile == 'NO_FILE':
                r[nd] = 'NO_FILE'
            elif cfile == 'BROKEN':
                r[nd] = 'BAD_INPUT'
            else:
                cr = _hl_carry_rows(hc, cst)
                ix = np.flatnonzero(nd)
                f2 = _hl_read_carry(cr, cr['goi'], um[ix])
                h2 = f2['has']
                oage = oage.copy(); ov = ov.copy(); osk = osk.copy()
                oage[ix] = np.where(h2, f2['age_us'], -1)
                ov[ix] = np.where(h2, cr['oiv'][np.maximum(f2['row'], 0)] if len(cr['arr']) else np.nan, np.nan)
                r[ix[~h2]] = 'NO_VALUE'
                osk[ix] = osk[ix] | f2['skipped_bad']
            free = r == ''
            r[free & osk] = 'BAD_INPUT'
            r[(r == '') & (oage > HL_CAP_US)] = 'STALE_VALUE'
            v = np.where(r == '', ov, np.nan)
        yr, yv = e2s05['r'][c], e2s05['v'][c]
        diff = ~((r == yr) & ((r != '') | (v == yv)))
        for j in np.flatnonzero(diff):
            diffs.append(('b', coins[c], int(um[j]), (str(r[j]), float(v[j])), (str(yr[j]), float(yv[j]))))
    return diffs


# ---------------------------------------------------------------- P5 (S05)
def p5(p1r, p2r):
    """P5 = P1 - P2 exactly (E1 S01's decimal / 8 and Hyperliquid's integer at the common scale 10^-18), one rounding; P1's reason first"""
    e1 = p1r['r'] != ''
    e2 = p2r['r'] != ''
    ok = ~e1 & ~e2
    N15, notdec = dec_int_mask(np.where(ok, p1r['v'] * 8.0, 0.0))
    ok = ok & ~notdec
    A = N15 * 125
    F2 = np.where(ok, p2r['F18'], 0)
    diff = A - F2
    v = P_over(diff, 18)
    r = np.where(e1, p1r['r'], np.where(e2, p2r['r'], np.where(notdec, 'BAD_INPUT', '')))
    return dict(v=np.where(ok, v, np.nan), r=r.astype(_W), st=(r == 'STALE_VALUE').astype(np.int8), ka=np.maximum(p1r['ka'], p2r['ka']))


# ---------------------------------------------------------------- P8 (S07, S08) over a P7 grid
def p8(s06, tail, D):
    """lag_diff_median: per 5 s point u, the median over the coins counted of (P7(u) - P7(u - W)) x 60 s / W, W = 12 and 60 steps;
    tail = P7 of D-1 at the 60 points 23:55:00 to 23:59:55 (Q3); a coin counts when both reads are valued, else the read at u's reason
    first; no coin counted: the common reason, else ALL_COINS_EMPTY (stale 1 when every reason is BOOK_HOLE or STALE_VALUE)"""
    nc = s06['v'].shape[0]
    u = C.grid(D, '5s')
    full = {k: np.concatenate([tail[k], s06[k]], axis=1) for k in ('v', 'r', 'st', 'ka')}
    T = P8_TAIL
    outs = {}
    for W, nm in ((12, 7), (60, 8)):
        cur, cur_r = full['v'][:, T:], full['r'][:, T:]
        lag, lag_r = full['v'][:, T - W:T - W + N5], full['r'][:, T - W:T - W + N5]
        ok = (cur_r == '') & (lag_r == '')
        v = (cur - lag) * 60.0 / (W * 5)
        w = _quiet()
        med = np.nanmedian(np.where(ok, v, np.nan), axis=0)
        w.__exit__(None, None, None)
        cnt = ok.sum(axis=0)
        cr = np.where(cur_r != '', cur_r, lag_r)
        same = (cr == cr[:1]).all(axis=0) if nc else np.zeros(N5, bool)
        stl = np.isin(cr, ('BOOK_HOLE', 'STALE_VALUE')).all(axis=0) if nc else np.zeros(N5, bool)
        r = np.where(cnt > 0, '', np.where(same, cr[0] if nc else 'NO_ROSTER', 'ALL_COINS_EMPTY')).astype(_W)
        if nc == 0:
            r[:] = 'NO_ROSTER'
        kmax = np.where(ok, full['ka'][:, T:], -1).max(axis=0) if nc else np.full(N5, -1)
        R = dict(v=np.where(cnt > 0, med, np.nan)[None, :], r=r[None, :], st=((cnt == 0) & stl).astype(np.int8)[None, :],
                 ka=np.where(cnt > 0, kmax, u)[None, :])
        outs[nm] = R
    return outs[7], outs[8]


# ---------------------------------------------------------------- P7 (S06), the instant premium at every 5 s point
BOOK_CAP_US = 30 * US                         # CARD_C13_V4 rule 11: stamped more than 30 s before u is BOOK_HOLE (exactly 30 s valued)
IDX_CAP_US = 61 * US                          # CARD_E3_V1 rule 5: older than 61.0 s is STALE_VALUE (exactly 61.0 s valued)
_POW10 = np.array([10 ** k for k in range(19)], dtype=np.int64)
_BK = ('t', 'arr', 'bid_px', 'ask_px', 'bad')
_TK = ('t', 'arr', 'index', 'has_index', 'mark', 'has_mark', 'bad')


BOOK_CHUNK = 8_000_000                         # rows per piece of the book read: bounds the temporaries (BTC 35 M rows a day)


def _last_by_point(eff, idx, pts):
    """for each point u_j: the largest idx among the rows with eff <= u_j (-1 when none): each row goes to the first point at or after its
    eff (searchsorted), the largest idx per point by maximum.at, then a running maximum over the points"""
    P_ = len(pts)
    step = int(pts[1] - pts[0]) if P_ > 1 else 0
    if P_ > 1 and step > 0 and int(pts[-1] - pts[0]) == step * (P_ - 1) and (np.diff(pts) == step).all():
        p = np.clip(-((int(pts[0]) - eff) // step), 0, P_)       # a uniform grid: the first j with pts[0] + j step >= eff, in integers
    else:
        p = np.searchsorted(pts, eff, 'left')                    # any other points (phase B's few points): a search
    last = np.full(P_ + 1, -1, np.int64)
    np.maximum.at(last, p, idx)
    return np.maximum.accumulate(last[:-1])


def _book_force(t, arr, bad, pts, chunk=None):
    """the mid's row in force (CARD_C13_V4 rules 9 to 12) at the points pts: the last good row in FILE ORDER with max(t, arr) <= u; a bad row
    never stands, and a bad row later in file order with max(t, arr) <= u flags SKIPPED_BAD_ROW; a row with no stamp (-1) is passed over,
    never standing and never flagging (ruling R1 'drop'; prod_C13_v3 line 142). The same answer as addon_grid_v3.in_force(t, arr, 1, ~bad,
    u, 30 s, bad=bad, no_stamp='drop') (the tests' twin, 20 planted files), computed without its sorts: the file in pieces of BOOK_CHUNK
    rows, each row to its first point by searchsorted, the last row per point by maximum.at (bench J147305: in_force was 20 of 27 s)"""
    chunk = chunk or BOOK_CHUNK
    t, arr, bad = np.asarray(t, np.int64), np.asarray(arr, np.int64), np.asarray(bad, bool)
    nost = (t == -1) | (arr == -1)
    P_ = len(pts)
    row = np.full(P_, -1, np.int64)
    lastbad = np.full(P_, -1, np.int64)
    for lo in range(0, len(t), chunk):
        hi = min(len(t), lo + chunk)
        tt, aa, bb, ns = t[lo:hi], arr[lo:hi], bad[lo:hi], nost[lo:hi]
        eff = np.maximum(tt, aa)
        idx = np.arange(lo, hi, dtype=np.int64)
        stand = ~bb & ~ns
        row = np.maximum(row, _last_by_point(eff[stand], idx[stand], pts))
        flagged = bb & ~ns
        lastbad = np.maximum(lastbad, _last_by_point(eff[flagged], idx[flagged], pts))
    has = row >= 0
    r = np.maximum(row, 0)
    age = np.where(has, pts - (t[r] if len(t) else 0), -1)
    return dict(row=row, has=has, age_us=age, fresh_stamp=has & (age <= BOOK_CAP_US), known_at=np.where(has, arr[r] if len(t) else -1, -1),
                skipped_bad=lastbad > row)


def _idx_force(arr, has_index, has_mark, bad, pts):
    """the index read (CARD_E3_V1 rules 1 to 3): the last good row received by u carrying mark and index; a bad row with no arrival is
    received with the row before it (prod_E3_v1 b6a42e76 line 76: no_stamp='fill'); a good row lacking a field is not bad"""
    n = len(arr)
    return G.in_force(arr, arr, np.ones(n), has_index & has_mark & ~bad, pts, IDX_CAP_US, bad=bad, no_stamp='fill')


def p7_phase_a(packs_bt, packs_dt, coins, D):
    """phase A of P7, per coin from D's packs only (the day job may call it one coin at a time: NEEDS['chunk']): the book row and the index
    row in force at every point 00:00:00 to 24:00:00 by D's rows alone, the mid's and the index's integers there, and D's rows that D+1's
    CARRY needs. Returns a flat dict of numpy arrays: 'p7.*' [chunk coins x ...], and 'coin.<COIN>.p7b.*', 'coin.<COIN>.p7t.*' (a coin's
    own rows: the book row in force at 24:00 and every row after it in file order; the ticker row in force at 24:00 and the bad rows
    after it)"""
    pts = _pts5(D)
    P_ = len(pts)
    n = len(coins)
    o = {'p7.bst': np.full(n, 'NO_FILE', dtype=_W), 'p7.dst': np.full(n, 'NO_FILE', dtype=_W), 'p7.pp': np.zeros(n, np.int64),
         'p7.si': np.zeros(n, np.int64), 'p7.sm': np.zeros(n, np.int64),
         'p7.b_has': np.zeros((n, P_), bool), 'p7.b_fresh': np.zeros((n, P_), bool), 'p7.b_ka': np.full((n, P_), -1, np.int64),
         'p7.b_skip': np.zeros((n, P_), bool), 'p7.b_mid2': np.zeros((n, P_), np.int64),
         'p7.k_has': np.zeros((n, P_), bool), 'p7.k_age': np.full((n, P_), -1, np.int64), 'p7.k_ka': np.full((n, P_), -1, np.int64),
         'p7.k_skip': np.zeros((n, P_), bool), 'p7.k_I': np.zeros((n, P_), np.int64), 'p7.k_M': np.zeros((n, P_), np.int64)}
    for c, coin in enumerate(coins):
        bk, tk = packs_bt[coin], packs_dt[coin]
        bst, dst = bk['meta']['status'], tk['meta']['status']
        o['p7.bst'][c], o['p7.dst'][c] = bst, dst
        o['p7.pp'][c] = int(bk['meta'].get('pp', 0))
        sc = tk['meta'].get('scales') or {}
        o['p7.si'][c], o['p7.sm'][c] = int(sc.get('index', 0)), int(sc.get('mark', 0))
        brows = {k: np.zeros(0, bool if k == 'bad' else np.int64) for k in _BK}
        if bst != 'NO_FILE':
            fb = _book_force(bk['t'], bk['arr'], bk['bad'], pts)
            row, has = fb['row'], fb['has']
            o['p7.b_has'][c], o['p7.b_fresh'][c], o['p7.b_ka'][c], o['p7.b_skip'][c] = has, fb['fresh_stamp'], fb['known_at'], fb['skipped_bad']
            if len(bk['t']):
                r = np.maximum(row, 0)
                o['p7.b_mid2'][c] = np.where(has, np.asarray(bk['bid_px'])[r] + np.asarray(bk['ask_px'])[r], 0)
                r24 = int(row[-1])
                if r24 >= 0:
                    sel = np.arange(r24, len(bk['t']))
                else:
                    late = np.flatnonzero(np.maximum(np.asarray(bk['t']), np.asarray(bk['arr'])) > pts[-1])   # ed3: from the first late row
                    sel = np.arange(int(late[0]), len(bk['t'])) if len(late) else late                        # on, as the r24 branch
                brows = {k: np.asarray(bk[k])[sel] for k in _BK}
        for k in _BK:
            o['coin.%s.p7b.%s' % (coin, k)] = brows[k]
        trows = {k: np.zeros(0, np.int64 if k in ('t', 'arr', 'index', 'mark') else bool) for k in _TK}
        if dst in ('OK', 'EMPTY'):
            ft = _idx_force(tk['arr'], tk['has_index'], tk['has_mark'], tk['bad'], pts)
            row, has = ft['row'], ft['has']
            o['p7.k_has'][c], o['p7.k_age'][c], o['p7.k_ka'][c], o['p7.k_skip'][c] = has, ft['age_us'], ft['known_at'], ft['skipped_bad']
            if len(tk['arr']):
                r = np.maximum(row, 0)
                o['p7.k_I'][c] = np.where(has, np.asarray(tk['index'])[r], 0)
                o['p7.k_M'][c] = np.where(has, np.asarray(tk['mark'])[r], 0)
                filled = G.fill_no_stamp(np.asarray(tk['arr']), np.asarray(tk['arr']))[1]
                r24 = int(row[-1])
                if r24 >= 0:
                    after = np.arange(r24, len(tk['arr']))
                    keep = np.r_[True, np.asarray(tk['bad'])[after[1:]]]
                    sel = after[keep]
                else:
                    sel = np.flatnonzero(np.asarray(tk['bad']))
                trows = {k: np.asarray(tk[k])[sel] for k in _TK}
                trows['arr'] = filled[sel]
                trows['t'] = filled[sel].copy()
        for k in _TK:
            o['coin.%s.p7t.%s' % (coin, k)] = trows[k]
    return o


def _carry_coin(carry, key, c):
    if carry is None or key not in carry:
        return None
    k = np.flatnonzero(carry[key]['coins'] == c)
    return None if len(k) == 0 else int(k[0])


def _cut(flat, off, i):
    return {k: v[off[i]:off[i + 1]] for k, v in flat.items()}


def p7_phase_b(part, coins, D, carry):
    """S06 at the 17,280 points of D from phase A's arrays (no pack is read here): where no row of D stands (00:00:00, D's first points, or
    the whole day after an EMPTY file) the stream is read over the CARRY's rows of D-1 (its row in force at 24:00 and the rows after it),
    and a bad row of D received by u still flags (book) or makes BAD_INPUT (index) after it, as one read over D-1's rows then D's (addon_grid_v3
    G8 d); D's file missing gives NO_FILE at every point (X3a). Reasons: P7 line 45's order. Also the CARRY of D, P7's 60-point tail for
    P8, the mid at every point (raw check d) and the mark premium at the minute ends (raw check a)"""
    pts = _pts5(D)
    P_ = len(pts)
    nc = len(coins)
    out = dict(v=np.full((nc, N5), np.nan), r=np.full((nc, N5), '', dtype=_W), st=np.zeros((nc, N5), np.int8),
               ka=np.broadcast_to(pts[:N5], (nc, N5)).copy(), fl=np.zeros((nc, N5), np.uint16))
    mid_out = dict(v=np.full((nc, N5), np.nan), r=np.full((nc, N5), '', dtype=_W), st=np.zeros((nc, N5), np.int8))
    a_out = dict(v=np.full((nc, 1440), np.nan), r=np.full((nc, 1440), '', dtype=_W))
    co = dict(coins=np.array(coins), bst=np.asarray(part['p7.bst'], dtype=_W).copy(), dst=np.asarray(part['p7.dst'], dtype=_W).copy(),
              pp=np.asarray(part['p7.pp'], np.int64).copy(), si=np.asarray(part['p7.si'], np.int64).copy(), sm=np.asarray(part['p7.sm'], np.int64).copy())
    p24 = dict(v=np.full(nc, np.nan), r=np.full(nc, '', dtype=_W), st=np.zeros(nc, np.int8), ka=np.full(nc, pts[-1], np.int64),
               fl=np.zeros(nc, np.uint16))
    bfl, boff, tfl, toff = [], [0], [], [0]
    mi = 12 * np.arange(1440)
    for c, coin in enumerate(coins):
        cb = _carry_coin(carry, 'p7', coin)
        cc = carry['p7'] if cb is not None else None
        # ---- the book
        bst = str(part['p7.bst'][c])
        mid_r = np.full(P_, '', dtype=_W)
        mid2 = np.zeros(P_, np.int64)
        ppv = np.full(P_, int(part['p7.pp'][c]), np.int64)
        bka = np.full(P_, -1, np.int64)
        flag = np.zeros(P_, bool)
        if bst == 'NO_FILE':
            mid_r[:] = 'NO_FILE'
        else:
            has, fresh = part['p7.b_has'][c].copy(), part['p7.b_fresh'][c].copy()
            ka, skp, mid2 = part['p7.b_ka'][c].copy(), part['p7.b_skip'][c].copy(), part['p7.b_mid2'][c].copy()
            nd = np.flatnonzero(~has)
            if len(nd):
                if cc is None or cc['bst'][cb] == 'NO_FILE':
                    mid_r[nd] = 'NO_FILE'
                else:
                    crow = _cut({k: cc['b_' + k] for k in _BK}, cc['b_off'], cb)
                    f2 = _book_force(crow['t'], crow['arr'], crow['bad'], pts[nd])
                    h2 = f2['has']
                    r2 = np.maximum(f2['row'], 0)
                    has[nd], fresh[nd], ka[nd] = h2, f2['fresh_stamp'], f2['known_at']
                    skp[nd] = skp[nd] | f2['skipped_bad']
                    if len(crow['t']):
                        mid2[nd] = np.where(h2, crow['bid_px'][r2] + crow['ask_px'][r2], 0)
                    ppv[nd] = int(cc['pp'][cb])
            hole = (mid_r == '') & (~has | ~fresh)
            mid_r[hole] = 'BOOK_HOLE'
            okb = mid_r == ''
            bka = np.where(okb, ka, -1)
            flag = okb & skp
        # ---- the index
        dst = str(part['p7.dst'][c])
        idx_r = np.full(P_, '', dtype=_W)
        I = np.zeros(P_, np.int64)
        M = np.zeros(P_, np.int64)
        siv = np.full(P_, int(part['p7.si'][c]), np.int64)
        smv = np.full(P_, int(part['p7.sm'][c]), np.int64)
        kka = np.full(P_, -1, np.int64)
        if dst == 'NO_FILE':
            idx_r[:] = 'NO_FILE'
        elif dst == 'BROKEN':
            idx_r[:] = 'BAD_INPUT'
        else:
            has, age, ka = part['p7.k_has'][c].copy(), part['p7.k_age'][c].copy(), part['p7.k_ka'][c].copy()
            skp, I, M = part['p7.k_skip'][c].copy(), part['p7.k_I'][c].copy(), part['p7.k_M'][c].copy()
            nd = np.flatnonzero(~has)
            if len(nd):
                st_ = None if cc is None else str(cc['dst'][cb])
                if st_ is None or st_ == 'NO_FILE':
                    idx_r[nd] = 'NO_FILE'
                elif st_ == 'BROKEN':
                    idx_r[nd] = 'BAD_INPUT'
                else:
                    trow = _cut({k: cc['t_' + k] for k in _TK}, cc['t_off'], cb)
                    f2 = _idx_force(trow['arr'], trow['has_index'].astype(bool), trow['has_mark'].astype(bool), trow['bad'].astype(bool), pts[nd])
                    h2 = f2['has']
                    r2 = np.maximum(f2['row'], 0)
                    has[nd], age[nd], ka[nd] = h2, f2['age_us'], f2['known_at']
                    skp[nd] = skp[nd] | f2['skipped_bad']
                    if len(trow['arr']):
                        I[nd] = np.where(h2, trow['index'][r2], 0)
                        M[nd] = np.where(h2, trow['mark'][r2], 0)
                    siv[nd], smv[nd] = int(cc['si'][cb]), int(cc['sm'][cb])
            free = idx_r == ''
            idx_r[free & ~has] = 'NO_VALUE'
            idx_r[free & has & skp] = 'BAD_INPUT'
            idx_r[(idx_r == '') & has & (age > IDX_CAP_US)] = 'STALE_VALUE'
            kka = np.where((idx_r == '') & has, ka, -1)
        # ---- the premium, exact: 10,000 x (mid - index) / index on the readers' integers, one division
        r = np.where(mid_r != '', mid_r, idx_r).astype(_W)        # P7 line 45's order: the mid's (NO_FILE, BOOK_HOLE), then the index
        # read's (NO_FILE, BAD_INPUT, NO_VALUE, STALE_VALUE) (METRIC_AUDIT2, the drafter, 20:34:14Z; TREE 20:29:37Z)
        ok = r == ''
        val = np.full(P_, np.nan)
        if ok.any():
            m2, ix = mid2[ok], I[ok]
            ps, ss = _POW10[siv[ok]], _POW10[ppv[ok]]
            if ((np.abs(m2).astype(np.float64) * ps >= 2.0 ** 62).any() or (2.0 * ix * ss >= 2.0 ** 62).any()
                    or (np.abs(m2.astype(np.float64) * ps - 2.0 * ix * ss) * 10000 >= 2.0 ** 61).any()):
                # ed2: past int64: the same formula on Python integers, one exact division per point (was a stop)
                si_o, pp_o = siv[ok], ppv[ok]
                val[ok] = [float(Fraction(10000 * (int(a) * 10 ** int(b) - 2 * int(c_) * 10 ** int(d)), 2 * int(c_) * 10 ** int(d)))
                           for a, b, c_, d in zip(m2, si_o, ix, pp_o)]
                m2 = None
        if ok.any() and m2 is not None:
            m2, ix = mid2[ok], I[ok]
            ps, ss = _POW10[siv[ok]], _POW10[ppv[ok]]
            diff = m2 * ps - 2 * ix * ss
            num = diff * 10000
            den = 2 * ix * ss
            vv = num.astype(np.float64) / den.astype(np.float64)
            big = (np.abs(num) > 2 ** 53) | (den > 2 ** 53)
            for j in np.flatnonzero(big):
                vv[j] = float(Fraction(int(num[j]), int(den[j])))
            val[ok] = vv
        ka = np.where(ok, np.maximum(bka, kka), pts)
        st = np.isin(r, ('BOOK_HOLE', 'STALE_VALUE')).astype(np.int8)
        fl = np.where(ok & flag, 1, 0).astype(np.uint16)
        out['v'][c], out['r'][c], out['st'][c], out['ka'][c], out['fl'][c] = val[:N5], r[:N5], st[:N5], ka[:N5], fl[:N5]
        mv = np.where(mid_r == '', mid2 / (2.0 * _POW10[ppv].astype(np.float64)), np.nan)      # the mid for raw check (d): exact / 10^pp
        mid_out['v'][c], mid_out['r'][c], mid_out['st'][c] = mv[:N5], mid_r[:N5], (mid_r == 'BOOK_HOLE')[:N5].astype(np.int8)
        # raw check (a): the mark premium of the same index read at the minute ends, CARD_E3_V1 rule 7's rounding
        ar = idx_r[mi]
        a_out['r'][c] = ar
        oka = ar == ''
        if oka.any():
            p10 = np.array([10 ** int(x) for x in range(25)], dtype=object)
            Mi, Ii = M[mi][oka].astype(object), I[mi][oka].astype(object)
            si_, sm_ = siv[mi][oka], smv[mi][oka]
            a_out['v'][c, oka] = _rnd4_bp(10000 * (Mi * p10[si_] - Ii * p10[sm_]), Ii * p10[sm_])
        p24['v'][c], p24['r'][c], p24['st'][c], p24['ka'][c], p24['fl'][c] = val[-1], r[-1], st[-1], ka[-1], fl[-1]
        bfl.append({k: np.asarray(part['coin.%s.p7b.%s' % (coin, k)]) for k in _BK})
        boff.append(boff[-1] + len(bfl[-1]['t']))
        tfl.append({k: np.asarray(part['coin.%s.p7t.%s' % (coin, k)]) for k in _TK})
        toff.append(toff[-1] + len(tfl[-1]['arr']))
    co.update({('b_' + k): np.concatenate([x[k] for x in bfl]) if bfl else np.zeros(0) for k in _BK})
    co.update({('t_' + k): np.concatenate([x[k] for x in tfl]) if tfl else np.zeros(0) for k in _TK})
    co['b_off'] = np.array(boff, np.int64)
    co['t_off'] = np.array(toff, np.int64)
    co.update({'p24_' + k: v for k, v in p24.items()})
    tail = {k: out[k][:, N5 - P8_TAIL:].copy() for k in ('v', 'r', 'st', 'ka')}
    out['mid'] = mid_out
    out['a'] = a_out
    return out, {'p7': co, 'p7_tail': dict(coins=np.array(coins), **tail)}


def p7_tail_for(carry, coins):
    """P7 of D-1 at 23:55:00 to 23:59:55 for D's coins (NO_FILE where the CARRY has none: no D-1 file, the first year day)"""
    R = dict(v=np.full((len(coins), P8_TAIL), np.nan), r=np.full((len(coins), P8_TAIL), 'NO_FILE', dtype=_W),
             st=np.zeros((len(coins), P8_TAIL), np.int8), ka=np.zeros((len(coins), P8_TAIL), np.int64))
    if carry is None or 'p7_tail' not in carry:
        return R
    t = carry['p7_tail']
    for c, coin in enumerate(coins):
        k = np.flatnonzero(t['coins'] == coin)
        if len(k):
            for f in ('v', 'r', 'st', 'ka'):
                R[f][c] = t[f][k[0]]
    return R


def raw_check_d(s06m, mid_m, c13s05, coins, D):
    """PRODUCER_POSX raw check (d): P7's mid at every minute end (value, reason, stale) against the year's C13 S05; the differing
    coin-minutes [('d', coin, as_of_us, ours, year)]; never empties P7"""
    um = C.grid(D, 'minute')
    diffs = []
    same = (mid_m['r'] == c13s05['r']) & ((mid_m['r'] != '') | (mid_m['v'] == c13s05['v'])) & (mid_m['st'] == c13s05['st'])
    for c, j in zip(*np.nonzero(~same)):
        diffs.append(('d', coins[c], int(um[j]), (str(mid_m['r'][c, j]), float(mid_m['v'][c, j])), (str(c13s05['r'][c, j]), float(c13s05['v'][c, j]))))
    return diffs



def _rnd4_bp(num, den):
    """CARD_E3_V1 rule 7 as prod_E3_v1 b6a42e76 line 50 does it: q = num / den bp, rounded once to 4 decimals, half away from zero (Python
    integers in object arrays: the raw check's exact product can pass 2^63)"""
    num = np.asarray(num, dtype=object)
    den = np.asarray(den, dtype=object)
    a = np.abs(num) * 20000 + den
    k = (a // (2 * den)).astype(np.int64)                     # |premium| x 10^4 rounded, far below 2^53
    sgn = np.where(num < 0, -1, 1).astype(np.int64)
    return (sgn * k).astype(np.float64) / 10000.0              # one division of two exact floats: the float nearest k / 10^4


def raw_check_a(a_m, coins, D, e3s01):
    """PRODUCER_POSX raw check (a): the mark premium of P7's index read at every minute end (CARD_E3_V1 rules 1 to 7: the same row read, the
    61.0 s level, the premium rounded once to 4 decimals half away from zero) against the year's E3 S01; [('a', coin, as_of, ours, year)]"""
    um = C.grid(D, 'minute')
    diffs = []
    for c, coin in enumerate(coins):
        rr, val = a_m['r'][c], a_m['v'][c]
        yr, yv = e3s01['r'][c], e3s01['v'][c]
        diff = ~((rr == yr) & ((rr != '') | (val == yv)))
        for j in np.flatnonzero(diff):
            diffs.append(('a', coin, int(um[j]), (str(rr[j]), float(val[j])), (str(yr[j]), float(yv[j]))))
    return diffs


RAW_HEADER = ['check', 'coin', 'as_of_us', 'ours_reason', 'ours_value', 'year_reason', 'year_value']


def raw_checks(D, coins, partials, carry_in, inp):
    """the raw checks (a) to (d) of PRODUCER_POSX on D -> dict(header, rows, refuse) (EDGE1 ruling 20:33:15Z; the day job writes
    RAWCHECK_X1_<D>_POSX.tsv): every differing coin-minute with both values and the check's letter; (c) one row per coin under 98 percent
    (ours_value = the share, year_value = the marks), refusing nothing; (c) refuses the day when RAWC_BAD_HOURS or more UTC hours sit under
    RAWC_HOUR_LINE of their marks POOLED over the coins (ed4, TREE MEAN2-TREE; the pooled day share is a row 'ALL', refusing nothing); (a), (b), (d) refuse on any row; no value is ever emptied"""
    carry_in = _nest(carry_in) if (carry_in is not None and any('.' in k for k in carry_in)) else carry_in
    rows = []
    cl = []
    notes = []
    hours = None                                                    # ed4: raw check (c)'s marks per UTC hour
    for r in _raw_lines(D, coins, partials, carry_in, inp):
        if r[0] == 'chours':
            hours = (r[1], r[2])
        elif r[0] == 'c':
            cl.append(r)
        elif r[0] == 'bnote':
            notes.append(['b', r[1], int(r[2]), r[3][0], float(r[3][1]), r[4][0], float(r[4][1])])
        else:
            rows.append([r[0], r[1], int(r[2]), r[3][0], float(r[3][1]), r[4][0], float(r[4][1])])
    refuse = bool(rows)                                             # (a), (b), (d): any differing coin-minute refuses
    crow, cref = _raw_c_rows(cl, D, hours)
    return dict(header=list(RAW_HEADER), rows=rows + notes + crow, refuse=refuse or cref)


def _raw_lines(D, coins, partials, carry_in, inp):
    um = C.grid(D, 'minute')
    out = []
    if 'E3' in inp.get('year', {}) and 'S01' in inp['year']['E3']:
        out += raw_check_a(partials['_S06']['a'], coins, D, year_R(inp['year']['E3']['S01'], um))
    if 'E2' in inp.get('year', {}) and 'S05' in inp['year']['E2']:
        out += raw_check_b(_hl_parts(partials, coins), coins, D, year_R(inp['year']['E2']['S05'], um), carry_in)
    if 'E2' in inp.get('year', {}) and 'S02' in inp['year']['E2']:
        mp, e2 = _met_packs(partials, coins), year_R(inp['year']['E2']['S02'], um)
        out += raw_check_c(mp, coins, D, e2)
        out.append(('chours',) + raw_check_c_hours(mp, coins, D, e2))           # ed4: the same marks per UTC hour
    if 'C13' in inp.get('year', {}) and 'S05' in inp['year']['C13']:
        mid = partials['_S06']['mid']
        out += raw_check_d(None, {k: v[:, ::12] for k, v in mid.items()}, year_R(inp['year']['C13']['S05'], um), coins, D)
    return out



# ---------------------------------------------------------------- P12 (S13), P13 (S14): Binance metrics rows known at create_time + 600 s
MET_CAP_US = 900 * US                         # P12, P13: known more than 900 s before the read is STALE_VALUE (exactly 900 s valued)
POSITIONS_COL = 'sum_toptrader_long_short_ratio'   # P12: the owner's ruling via EDGE1 2026-10-18T20:47:25Z (count_ = accounts), not proven by data
TAKER_COL = 'sum_taker_long_short_vol_ratio'  # P13
_MK = ('create_time', 'known_at', 'bad', 'count_toptrader_long_short_ratio', 'has_count_toptrader_long_short_ratio',
       'sum_toptrader_long_short_ratio', 'has_sum_toptrader_long_short_ratio', 'sum_taker_long_short_vol_ratio',
       'has_sum_taker_long_short_vol_ratio', 'sum_open_interest', 'has_sum_open_interest')


def _met_pts(D):
    return C.day0_us(D) + np.arange(1441, dtype=np.int64) * MIN_US


def met_read(rows, field, pts, nprev, prev_status):
    """one coin's read of a metrics field at the moments pts (CARD P12, P13): the latest row with known_at <= t stands, whatever its fields
    (bad_ends: a row with the field empty or not a number gives NO_VALUE, not the row before); rows = the CARRY's rows of D-1 (the first
    nprev) then D's, in file order; NO_FILE / BAD_INPUT when the read must touch D-1's file and it is missing / broken; STALE_VALUE when
    the row became known more than 900 s before t"""
    kn = np.asarray(rows['known_at'], np.int64)
    good = np.asarray(rows['has_' + field], bool) & ~np.asarray(rows['bad'], bool)
    n = len(kn)
    f = G.in_force(kn, kn, np.ones(n), good, pts, MET_CAP_US, bad_ends=True, bad=~good, no_stamp='drop')
    row = f['row']
    r = np.full(len(pts), '', dtype=_W)
    none = row < 0
    r[none] = 'NO_FILE' if prev_status in (None, 'NO_FILE') else ('BAD_INPUT' if prev_status == 'BROKEN' else 'NO_VALUE')
    r[~none & ~f['has']] = 'NO_VALUE'
    r[(r == '') & (f['age_us'] > MET_CAP_US)] = 'STALE_VALUE'
    vals = np.asarray(rows[field], np.float64)
    v = np.where(r == '', vals[np.maximum(row, 0)] if n else np.nan, np.nan)
    ka = np.where(r == '', f['known_at'], pts)
    return dict(v=v, r=r, st=(r == 'STALE_VALUE').astype(np.int8), ka=ka, row=row)


def p12_p13_phase_b(packs_m, coins, D, carry):
    """S13 (when POSITIONS_COL is ruled) and S14 at the 1,440 minute ends of D, and the metrics CARRY of D"""
    pts = _met_pts(D)
    nc = len(coins)
    s13 = _R((nc, 1440), pts[:1440])
    s14 = _R((nc, 1440), pts[:1440])
    flat, off = [], [0]
    tails = dict(v=np.full((nc, 60), np.nan), r=np.full((nc, 60), '', dtype=_W), st=np.zeros((nc, 60), np.int8), ka=np.zeros((nc, 60), np.int64))
    status = np.full(nc, 'NO_FILE', dtype=_W)
    mc = carry.get('met') if carry else None
    for c, coin in enumerate(coins):
        pk = packs_m[coin]
        st = pk['meta']['status']
        status[c] = st
        k = None if mc is None else np.flatnonzero(mc['coins'] == coin)
        k = None if (k is None or len(k) == 0) else int(k[0])
        pst = None if k is None else str(mc['status'][k])
        prow = ({f: mc['r_' + f][mc['off'][k]:mc['off'][k + 1]] for f in _MK} if k is not None
                else {f: np.zeros(0, np.asarray(pk[f]).dtype) for f in _MK})
        reads = {}
        for field in [x for x in (POSITIONS_COL, TAKER_COL) if x]:
            if st == 'NO_FILE':
                R = dict(v=np.full(1441, np.nan), r=np.full(1441, 'NO_FILE', dtype=_W), st=np.zeros(1441, np.int8), ka=pts.copy())
            elif st == 'BROKEN':
                R = dict(v=np.full(1441, np.nan), r=np.full(1441, 'BAD_INPUT', dtype=_W), st=np.zeros(1441, np.int8), ka=pts.copy())
            else:
                rows = {f: np.concatenate([prow[f], np.asarray(pk[f])]) for f in _MK}
                R = met_read(rows, field, pts, len(prow['known_at']), pst)
            reads[field] = R
        R14 = reads[TAKER_COL]
        for f in ('v', 'r', 'st', 'ka'):
            s14[f][c] = R14[f][:1440]
        if POSITIONS_COL:
            R = reads[POSITIONS_COL]
            lag = {f: np.concatenate([(mc['tail_' + f][k] if k is not None else
                                       (np.full(60, np.nan) if f == 'v' else np.full(60, 'NO_FILE', dtype=_W) if f == 'r' else
                                        np.zeros(60, np.int8) if f == 'st' else pts[:60] - 3600 * US)),
                                      R[f][:1380]]) for f in ('v', 'r', 'st', 'ka')}
            if st in ('NO_FILE', 'BROKEN'):
                lag['r'][:] = R['r'][0]
            e1, e2 = R['r'][:1440] != '', lag['r'] != ''
            rr = np.where(e1, R['r'][:1440], np.where(e2, lag['r'], '')).astype(_W)
            ok = rr == ''
            s13['v'][c] = np.where(ok, R['v'][:1440] - lag['v'], np.nan)
            s13['r'][c] = rr
            s13['st'][c] = (rr == 'STALE_VALUE').astype(np.int8)
            s13['ka'][c] = np.where(ok, np.maximum(R['ka'][:1440], lag['ka']), pts[:1440])
            for f in ('v', 'r', 'st', 'ka'):
                tails[f][c] = R[f][1380:1440]
        # the CARRY: D's last row known by 24:00 (any row) and every row known after 24:00
        if st in ('OK', 'EMPTY') and len(pk['known_at']):
            kn = np.asarray(pk['known_at'])
            known = np.flatnonzero((kn >= 0) & (kn <= pts[-1]))
            keep = np.zeros(len(kn), bool)
            if len(known):
                keep[known.max()] = True
            keep |= kn > pts[-1]
            flat.append({f: np.asarray(pk[f])[keep] for f in _MK})
        else:
            flat.append({f: np.zeros(0, np.asarray(pk[f]).dtype) for f in _MK})
        off.append(off[-1] + len(flat[-1]['known_at']))
    co = dict(coins=np.array(coins), status=status, off=np.array(off, np.int64))
    co.update({'r_' + f: np.concatenate([x[f] for x in flat]) for f in _MK})
    co.update({'tail_' + f: tails[f] for f in tails})
    return s13, s14, {'met': co}


def raw_check_c(packs_m, coins, D, e2s02):
    """PRODUCER_POSX raw check (c): sum_open_interest of the row created T against the year's E2 S02 at T + 300 s, within 1 percent at
    98 percent of the marks or more per coin (MEANING_E2_V2 line 146); a coin under it gives one line ('c', coin, D, share, marks)"""
    d0 = C.day0_us(D)
    out = []
    for c, coin in enumerate(coins):
        pk = packs_m[coin]
        if pk['meta']['status'] != 'OK':
            continue
        ct = np.asarray(pk['create_time'])
        j = (ct + 300 * US - d0) // MIN_US
        sel = (ct >= d0) & (j >= 0) & (j < 1440) & np.asarray(pk['has_sum_open_interest'])
        if not sel.any():
            continue
        jj = j[sel].astype(np.int64)
        ours = np.asarray(pk['sum_open_interest'])[sel]
        yv, yr_ = e2s02['v'][c, jj], e2s02['r'][c, jj]
        both = yr_ == ''
        n = int(both.sum())
        if n == 0:
            continue
        near = np.abs(ours[both] - yv[both]) <= 0.01 * np.abs(yv[both])
        out.append(('c', coin, D, float(near.mean()), n, int(near.sum())))     # every coin with marks: the day is judged pooled
    return out


RAWC_LINE = 0.98                              # raw check (c): 98 percent of the day's marks POOLED over its coins (EDGE1 22:26:11Z)


RAWC_HOUR_LINE = 0.90                         # ed4 (TREE, MEAN2-TREE): an hour is BAD when under 90 percent of its marks, pooled over the coins, are near
RAWC_BAD_HOURS = 4                            # ed4: the day is refused at 4 or more BAD hours (181 RUN6 days: at most 3, the crash day 10 Oct 2025;
                                              # J17686, J17700 to J17702; EDGE1's threshold)


def raw_check_c_hours(packs_m, coins, D, e2s02):
    """ed4: raw check (c)'s marks pooled over the coins per UTC hour of the row's create time (0 to 23) -> (marks[24], near[24]); the same
    marks and the same 1 percent band as raw_check_c"""
    d0 = C.day0_us(D)
    hm = np.zeros(24, np.int64)
    hn = np.zeros(24, np.int64)
    for c, coin in enumerate(coins):
        pk = packs_m[coin]
        if pk['meta']['status'] != 'OK':
            continue
        ct = np.asarray(pk['create_time'])
        j = (ct + 300 * US - d0) // MIN_US
        sel = (ct >= d0) & (j >= 0) & (j < 1440) & np.asarray(pk['has_sum_open_interest'])
        if not sel.any():
            continue
        jj = j[sel].astype(np.int64)
        hh = ((ct[sel] - d0) // (3600 * US)).astype(np.int64)
        ours = np.asarray(pk['sum_open_interest'])[sel]
        yv, yr_ = e2s02['v'][c, jj], e2s02['r'][c, jj]
        both = yr_ == ''
        nr = np.abs(ours[both] - yv[both]) <= 0.01 * np.abs(yv[both])
        np.add.at(hm, hh[both], 1)
        np.add.at(hn, hh[both], nr.astype(np.int64))
    return hm, hn


def _raw_c_rows(lines, D, hours=None):
    """raw check (c)'s rows and refusal, ed4 (TREE MEAN2-TREE, from EDGE1's ruling 2026-10-18T22:26:11Z): the day is refused when
    RAWC_BAD_HOURS or more UTC hours have under RAWC_HOUR_LINE of their marks, pooled over the coins, within 1 percent (a unit, coin or
    alignment error hits every hour; a crash a few: 10 Oct 2025 3 hours, J17686); a coin under 98 percent stays a row ('SHARE', 'MARKS');
    a day pooled under 98 percent gives the row ('c', 'ALL', 'POOLED_SHARE', 'MARKS') and any BAD hour the row ('c', 'ALL', 'BAD_HOURS',
    'HOURS'), both refusing nothing by themselves; without hours nothing refuses"""
    d0 = int(C.day0_us(D))
    rows = [['c', r[1], d0, 'SHARE', round(float(r[3]), 6), 'MARKS', float(r[4])] for r in lines if r[3] < RAWC_LINE]
    marks = sum(int(r[4]) for r in lines)
    near = sum(int(r[5]) for r in lines)
    if marks > 0 and near < RAWC_LINE * marks:
        rows.append(['c', 'ALL', d0, 'POOLED_SHARE', round(near / marks, 6), 'MARKS', float(marks)])
    bad = 0
    if hours is not None:
        hm, hn = hours
        bad = int(sum(1 for m, n in zip(hm, hn) if m > 0 and n < RAWC_HOUR_LINE * m))
        if bad:
            rows.append(['c', 'ALL', d0, 'BAD_HOURS', float(bad), 'HOURS', float(sum(1 for m in hm if m > 0))])
    return rows, bad >= RAWC_BAD_HOURS


# ---------------------------------------------------------------- P9 (S09, S10), P10 (S11), P11 (S12)
def cat_days(Ra, Rb):
    """D-1's minute grid then D's: [coin x 2,880]"""
    return {k: np.concatenate([Ra[k], Rb[k]], axis=1) for k in Ra}


def _no_hist_R(nc, u):
    R = _R((nc, len(u)), u)
    R['r'][:] = 'NO_HISTORY'
    return R


def _first_hole(hole):
    """nxt[j] = the first index >= j holding a hole (len when none), by a reverse running minimum"""
    T = hole.shape[1]
    idx = np.where(hole, np.arange(T), T)
    return np.minimum.accumulate(idx[:, ::-1], axis=1)[:, ::-1]


def p9(oi, buy, sell, close, first_day, um):
    """(OI(u) - OI(u - W)) / V_W, V_W = the sum over the W minute ends of (B1 S01 + B1 S02) / C13 S01; inputs [coin x 2,880] (D-1, D);
    reasons: NO_HISTORY; E2 S02 at u; at u - W; the first minute of the window with a hole (B1 S01, B1 S02, C13 S01 in that order);
    NO_TRADES when V_W = 0"""
    nc = oi['v'].shape[0]
    i = np.arange(1440, 2880)
    hole = (buy['r'] != '') | (sell['r'] != '') | (close['r'] != '')
    full = ~hole
    q = np.where(full, (buy['v'] + sell['v']) / close['v'], 0.0)
    hr = np.where(buy['r'] != '', buy['r'], np.where(sell['r'] != '', sell['r'], close['r']))
    hs = np.where(buy['r'] != '', buy['st'], np.where(sell['r'] != '', sell['st'], close['st']))
    nxt = _first_hole(hole)
    kin = np.maximum(np.maximum(buy['ka'], sell['ka']), close['ka']).astype(np.float64)
    out = []
    for W in (5, 60):
        li = i - W
        V = G.roll_points(q, W, 'sum', min_count=W)
        KW = G.roll_points(kin, W, 'max', min_count=W)
        val = (oi['v'][:, i] - oi['v'][:, li]) / V[:, i]
        fh = nxt[:, li + 1]
        hh = fh <= i[None, :]
        fhc = np.minimum(fh, 2879)
        r = np.full((nc, 1440), '', dtype=_W)
        st = np.zeros((nc, 1440), np.int8)
        conds = [(np.broadcast_to((li < 1440)[None, :] & first_day, (nc, 1440)), 'NO_HISTORY', 0),
                 (oi['r'][:, i] != '', oi['r'][:, i], oi['st'][:, i]),
                 (oi['r'][:, li] != '', oi['r'][:, li], oi['st'][:, li]),
                 (hh, np.take_along_axis(hr, fhc, axis=1), np.take_along_axis(hs, fhc, axis=1))]
        done = np.zeros((nc, 1440), bool)
        for m, rr, ss in conds:
            sel = m & ~done
            r = np.where(sel, rr, r)
            st = np.where(sel, ss, st).astype(np.int8)
            done |= sel
        nt = ~done & (V[:, i] == 0)
        r = np.where(nt, 'NO_TRADES', r).astype(_W)
        done |= nt
        ka = np.maximum(np.maximum(oi['ka'][:, i], oi['ka'][:, li]), KW[:, i].astype(np.int64))
        out.append(dict(v=np.where(done, np.nan, val), r=r, st=np.where(done, st, 0).astype(np.int8),
                        ka=np.where(done, um[None, :], ka).astype(np.int64)))
    return out[0], out[1]


_WORDS = np.array(['NEW_LONGS', 'NEW_SHORTS', 'SHORT_COVERING', 'LONG_EXIT'])


def p10(oi, close, first_day, um):
    """the word of the signs of dOI and dP over 60 minutes (exact float comparisons, FLAT at an exact 0); reasons: NO_HISTORY; E2 S02 at
    u; at u - 60; C13 S01 at u; at u - 60"""
    nc = oi['v'].shape[0]
    i = np.arange(1440, 2880)
    li = i - 60
    dO = oi['v'][:, i] - oi['v'][:, li]
    dP = close['v'][:, i] - close['v'][:, li]
    word = np.select([(dO > 0) & (dP > 0), (dO > 0) & (dP < 0), (dO < 0) & (dP > 0), (dO < 0) & (dP < 0)], list(_WORDS), 'FLAT')
    r = np.full((nc, 1440), '', dtype=_W)
    st = np.zeros((nc, 1440), np.int8)
    done = np.zeros((nc, 1440), bool)
    for m, rr, ss in [(np.broadcast_to((li < 1440)[None, :] & first_day, (nc, 1440)), 'NO_HISTORY', 0),
                      (oi['r'][:, i] != '', oi['r'][:, i], oi['st'][:, i]), (oi['r'][:, li] != '', oi['r'][:, li], oi['st'][:, li]),
                      (close['r'][:, i] != '', close['r'][:, i], close['st'][:, i]),
                      (close['r'][:, li] != '', close['r'][:, li], close['st'][:, li])]:
        sel = m & ~done
        r = np.where(sel, rr, r).astype(_W)
        st = np.where(sel, ss, st).astype(np.int8)
        done |= sel
    ka = np.maximum.reduce([oi['ka'][:, i], oi['ka'][:, li], close['ka'][:, i], close['ka'][:, li]])
    return dict(v=np.full((nc, 1440), np.nan), r=r, st=st, ka=np.where(done, um[None, :], ka).astype(np.int64),
                txt=np.where(done, '', word).astype(_W))


def p11(e2, c13, fit, floor):
    """OIusd(u) / base(D); E2 S02's reason at u first, then C13 S01's, NO_HISTORY (n < floor), ZERO_BASE"""
    usd = e2['v'] * c13['v']
    r = np.where(e2['r'] != '', e2['r'], c13['r']).astype(_W)
    st = np.where(e2['r'] != '', e2['st'], c13['st']).astype(np.int8)
    ok = r == ''
    few = ok & (fit['n'][:, None] < floor)
    zb = ok & ~few & (fit['base'][:, None] == 0)
    r[few] = 'NO_HISTORY'
    r[zb] = 'ZERO_BASE'
    with np.errstate(all='ignore'):
        v = usd / fit['base'][:, None]
    ok = r == ''
    kin = np.maximum(e2['ka'], c13['ka'])
    ka = np.where(ok, np.maximum(kin, fit['ka'][:, None]), kin)
    return dict(v=np.where(ok, v, np.nan), r=r, st=np.where(ok, 0, st).astype(np.int8), ka=ka)


# ---------------------------------------------------------------- the day: phase A and phase B
def _d1_R(inp, g, s, D, nc):
    """D-1's rows of a year name from year_hist (its last day), or NO_HISTORY before the year's first day"""
    u1 = C.grid(_day_shift(D, -1), 'minute')
    if _day_shift(D, -1) < YEAR_FIRST:
        return _no_hist_R(nc, u1)
    h = _need(inp, 'year_hist', g, s)
    last = {k: (np.asarray(h[k])[-1] if k != 'reasons' else h[k]) for k in h if k != 'days'}
    days = h.get('days')
    if days is not None and days[-1] != _day_shift(D, -1):
        raise ValueError('year_hist %s %s ends %s, not D-1' % (g, s, days[-1]))
    return year_R(last, u1)


_HL_F = (('has', bool, False), ('F18', np.int64, 0), ('ka', np.int64, -1), ('age', np.int64, -1), ('skipped', bool, False),
         ('oi_has', bool, False), ('oiv', np.float64, np.nan), ('oi_age', np.int64, -1), ('oi_skipped', bool, False))


def _hl_flat(parts, D, coins):
    """P2's phase A parts (one dict per coin) -> flat arrays: 'hl.status' [n], 'hl.<f>' [n x 17,281] (defaults where the file has none)"""
    P_ = len(_pts5(D))
    n = len(parts)
    o = {'hl.status': np.array([str(p['status']) for p in parts], dtype=_W).reshape(n)}
    for f, dt, dv in _HL_F:
        a = np.full((n, P_), dv, dtype=dt)
        for c, p in enumerate(parts):
            if f in p:
                a[c] = p[f]
        o['hl.' + f] = a
    o['hl.fr_broken'] = np.array([bool(p.get('fr_broken', False)) for p in parts], bool).reshape(n)
    o['hl.oi_broken'] = np.array([bool(p.get('oi_broken', False)) for p in parts], bool).reshape(n)
    for coin, p in zip(coins, parts):
        rw = p.get('rows') or _hl_carry_rows(dict(has_row=np.zeros(1, bool)), 0)
        for f in _HR:
            o['coin.%s.hlr.%s' % (coin, f)] = np.asarray(rw[f])
    return o


def _hl_parts(part, coins):
    """the flat 'hl.*' arrays -> P2's per-coin parts (p2_phase_b, raw check b)"""
    out = []
    for c in range(len(coins)):
        d = {f: np.asarray(part['hl.' + f][c]) for f, _, _ in _HL_F}
        d['status'] = str(part['hl.status'][c])
        d['fr_broken'] = bool(part['hl.fr_broken'][c]) if 'hl.fr_broken' in part else False
        d['oi_broken'] = bool(part['hl.oi_broken'][c]) if 'hl.oi_broken' in part else False
        d['rows'] = {f: np.asarray(part['coin.%s.hlr.%s' % (coins[c], f)]) for f in _HR}
        out.append(d)
    return out


def met_phase_a(packs_m, coins):
    """the metrics rows of D per coin, as they are (P12, P13 and raw check c read them in phase B): 'met.status' [n] and
    'coin.<COIN>.met.<field>'"""
    o = {'met.status': np.array([str(packs_m[c]['meta']['status']) for c in coins], dtype=_W).reshape(len(coins))}
    for coin in coins:
        pk = packs_m[coin]
        for f in _MK:
            dz = np.int64 if f in ('create_time', 'known_at') else (bool if (f == 'bad' or f.startswith('has_')) else np.float64)
            o['coin.%s.met.%s' % (coin, f)] = np.asarray(pk[f]) if f in pk else np.zeros(0, dz)
    return o


def _met_packs(part, coins):
    """the flat metrics partials -> pack-like dicts {coin: {meta: {status}, field: rows}} (p12_p13_phase_b, raw check c)"""
    return {coin: dict(meta=dict(status=str(part['met.status'][c])), **{f: np.asarray(part['coin.%s.met.%s' % (coin, f)]) for f in _MK})
            for c, coin in enumerate(coins)}


_A_NAMES = ('S01', 'S09', 'S10', 'S11')


def phase_a(D, coins, inp):
    """phase A per chunk of coins (NEEDS['chunk'] = True; contract edition 7): everything a coin needs from D's packs and its own year
    rows, as a flat dict of numpy arrays: 'S01.v' style for S01, S09, S10, S11 [chunk coins x 1,440], 'hl.*' and 'p7.*' [chunk coins x
    ...], 'met.status', and a coin's own rows 'coin.<COIN>.p7b.*', 'coin.<COIN>.p7t.*', 'coin.<COIN>.met.*'. Cross-coin names (S04) and
    the fit's (S03, S12) are made in phase B"""
    nc = len(coins)
    um = C.grid(D, 'minute')
    Y = {(g, s): year_R(_need(inp, 'year', g, s), um) for g, s in (('E1', 'S01'), ('E2', 'S02'), ('C13', 'S01'), ('B1', 'S01'), ('B1', 'S02'))}
    for (g, s), y in Y.items():
        if y['v'].shape[0] != nc:
            raise ValueError('inp year %s %s has %d rows for %d coins' % (g, s, y['v'].shape[0], nc))
    s01 = p1(Y[('E1', 'S01')])
    first = D == YEAR_FIRST
    two = {}
    for g, s in (('E2', 'S02'), ('B1', 'S01'), ('B1', 'S02'), ('C13', 'S01')):
        two[(g, s)] = cat_days(_d1_R(inp, g, s, D, nc), Y[(g, s)])
    s09, s10 = p9(two[('E2', 'S02')], two[('B1', 'S01')], two[('B1', 'S02')], two[('C13', 'S01')], first, um)
    s11 = p10(two[('E2', 'S02')], two[('C13', 'S01')], first, um)
    part = {}
    for nm, R in zip(_A_NAMES, (s01, s09, s10, s11)):
        for k, v in R.items():
            part['%s.%s' % (nm, k)] = np.asarray(v)
    part.update(_hl_flat(p2_phase_a(inp['packs']['hl_derivative_ticker'], coins, D), D, coins))
    part.update(p7_phase_a(inp['packs']['book_ticker'], inp['packs']['derivative_ticker'], coins, D))
    part.update(met_phase_a(inp['packs']['binance_metrics'], coins))
    return part


def _a_R(part, nm):
    pre = nm + '.'
    return {k[len(pre):]: np.asarray(v) for k, v in part.items() if k.startswith(pre)}


def _flat(nested):
    """the CARRY as the contract keeps it: one flat dict of numpy arrays, keys '<part>.<array>' (check_carry; np.savez round trip)"""
    return {'%s.%s' % (k, kk): np.asarray(v) for k, d in nested.items() for kk, v in d.items()}


def _nest(flat):
    if flat is None:
        return None
    out = {}
    for k, v in flat.items():
        a, _, b = k.partition('.')
        out.setdefault(a, {})[b] = np.asarray(v)
    return out


def phase_b(D, coins, partials, carry_in, inp):
    """the cross-coin name (S04), the fit's names (S03, S12: the fit is read only here, contract ed5), the 00:00 points from the CARRY,
    the windows into D-1, the final arrays and the flat CARRY of D; reads no pack (inp in phase B has none): P2's, P7's, P12's and P13's
    rows come from the partials"""
    carry_in = _nest(carry_in)
    um = C.grid(D, 'minute')
    ft = (inp.get('fit') or {}).get('POSX') or fit(D, coins, inp)
    f3, f11 = fit_parts(ft)
    R = {nm: _a_R(partials, nm) for nm in _A_NAMES}
    R['S04'] = p4(R['S01'])
    R['S03'] = p3(R['S01'], f3, FLOOR)
    R['S12'] = p11(year_R(_need(inp, 'year', 'E2', 'S02'), um), year_R(_need(inp, 'year', 'C13', 'S01'), um), f11, FLOOR)
    s02, co = p2_phase_b(_hl_parts(partials, coins), coins, D, carry_in)
    s05 = p5(R['S01'], at_minutes(s02))
    s06, co7 = p7_phase_b(partials, coins, D, carry_in)
    s07, s08 = p8(s06, p7_tail_for(carry_in, coins), D)
    R['S02'], R['S05'], R['S06'], R['S07'], R['S08'] = s02, s05, s06, s07, s08
    partials['_S06'] = s06                                          # for raw_checks (the day job calls it after phase_b, same dict)
    s13, s14, com = p12_p13_phase_b(_met_packs(partials, coins), coins, D, carry_in)
    R['S13'], R['S14'] = s13, s14
    names = {n: encode(R[n], NAMES[n]) for n in BUILT}
    co.update(co7)
    co.update(com)
    partials['_carry_in'] = carry_in
    return names, _flat(co)
