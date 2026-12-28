#!/usr/bin/env python3
# why: team/RESEARCH/plans/PLAN_CONTEXT_PRODUCER_20261101.md
"""ctxp_build_v1.py (CTXPROD, 1 Nov 2026): the Context producer X1.CTXP. Reads lab_days through the one reader, computes every registered metric at all 1,440
minute ends of each asked day, writes through the one writer lab3.write.
No date in this file: the caller names the days; who may READ a month is the readers' business (the brief's guards).

  ctxp_build_v1.py build --lab-days ROOT --lab3-code DIR --out-root ROOT --first YYYYMMDD --last YYYYMMDD [--metric CODE_OR_LABEL ...]
exit 0 done, 2 refused before any output, 3 a day failed. DAY_LOG.tsv under --log-dir: seconds by phase and EMPTY counts per name (never a value)."""
import argparse, datetime, hashlib, json, os, resource, struct, sys, time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ctxp_kernels_v1 as K
import ctxp_registry_v1 as REG
import ctxp_market_v1 as MR
import ctxp_windows_v1 as WN
import ctxp_curves_v1 as CV
import ctxp_metrics13_v1 as M13
import ctxp_xcurves_v1 as XC
import ctxp_coin_v1 as CN

M = K.M
US = 1_000_000
A1_ALL, A1_USDC = ('A1.S08', 'A1.S09'), ('A1.S10', 'A1.S11')


class Refusal(ValueError):
    """refused by name before any output"""


def day_add(d, n):
    return int((datetime.datetime.strptime(str(d), '%Y%m%d') + datetime.timedelta(days=n)).strftime('%Y%m%d'))


def day_range(a, b):
    out = [int(a)]
    while out[-1] < int(b):
        out.append(day_add(out[-1], 1))
    return out


def valid_day(d):
    try:
        datetime.datetime.strptime(str(d), '%Y%m%d')
    except ValueError:
        raise Refusal('INVALID_DATE %s' % d)
    return int(d)


class Source:
    """one day's inputs, each read once and kept while a look-back needs it. rd: lab3.days.Days(root, 'build'); not_built: its NotBuilt"""
    def __init__(self, rd, not_built, ref_first=None):
        self.rd, self.not_built, self.ref_first = rd, not_built, ref_first
        self.cache = {}
        self.parts_read = {}
        self.carry = {}; self.carry_day = None; self.carry_json = None   # first-known values belong to one run
        self.live_day = None; self.live_k = None

    def _read(self, code, field, d, rows):
        return np.asarray(self.rd.read(code, field, [str(d)], rows)[0])

    def _used(self, code, d):
        """name the input part in this day's sources, read now or kept from an earlier day: a stored day must not depend on where its run began"""
        try:
            pt = self.rd.part_of(code, str(d))
        except self.not_built:
            return
        self.parts_read[(pt, d)] = self.rd.index(str(d), pt).get('_sha16')

    def roster(self, d):
        """the coins of the part holding the mid, MARKET excluded, in the part's order; None when that day holds no mid"""
        k = ('roster', d)
        if k not in self.cache:
            try:
                pt = self.rd.part_of('C13.S05', str(d))
                self.cache[k] = [c for c in self.rd.index(str(d), pt)['coins'] if c != 'MARKET']
            except self.not_built:
                self.cache[k] = None
        return self.cache[k]

    def coin(self, code, d, field='v'):
        """(coins of the day, 1440) float64, NaN absent; None when not built. Integer fields: their minimum is NaN (FORMAT.json)"""
        k = (code, d, field)
        self._used(code, d)
        if k not in self.cache:
            coins = self.roster(d)
            if coins is None:
                self.cache[k] = None
            else:
                try:
                    x = self._read(code, field, d, coins)
                except self.not_built:
                    self.cache[k] = None
                else:
                    if x.shape[0] != len(coins) or x.shape[1] % M:
                        raise Refusal('%s %s: shape %s, not %d coins x a whole number of minutes' % (code, d, x.shape, len(coins)))
                    x = x[:, ::x.shape[1] // M]
                    if x.dtype.kind == 'i':
                        y = x.astype(np.float64); y[x == np.iinfo(x.dtype).min] = np.nan; x = y
                    self.cache[k] = x
        return self.cache[k]

    def nofile(self, code, d):
        """(coins, 1440) bool: the reason at that minute says NO_FILE, read from that minute's cell alone"""
        e = self.coin(code, d, 'e')
        if e is None:
            return None
        words = self.rd.reasons(code, str(d))
        ids = [i for i, w in enumerate(words) if w.split(';')[0] == 'NO_FILE']
        return np.isin(e, ids)

    def row(self, code, row, d, use_known):
        """(1440,) of one row; use_known: a value with a reason id is empty (mkt_v1's reading); else v as stored (liq5_v1's)"""
        k = (code, row, d, use_known)
        self._used(code, d)
        if k not in self.cache:
            try:
                v = np.asarray(self._read(code, 'v', d, [row])[0], float)
                if v.shape[0] % M:
                    raise Refusal('%s %s: %d columns' % (code, d, v.shape[0]))
                v = v[::v.shape[0] // M]
                if use_known:
                    e = self._read(code, 'e', d, [row])[0]; e = e[::e.shape[0] // M]
                    v = np.where(e == 0, v, np.nan)
                self.cache[k] = v
            except self.not_built:
                self.cache[k] = None
        return self.cache[k]

    def roll(self, d):
        """(std, known count) of day d's all-moves spread; computed once a day, a day with no C1.S18 and none the day before gives NaN and 0"""
        k = ('roll', d)
        if k not in self.cache:
            x = np.full(2 * M, np.nan)
            for i, dd in enumerate((day_add(d, -1), d)):
                v = self.row('C1.S18', 'BTC', dd, True)
                if v is not None:
                    x[i * M:(i + 1) * M] = v
            self.cache[k] = K.roll_all(x)
        return self.cache[k]

    def holes(self, d):
        """(1440,) True where the recorder's data is not whole on any coin: row ALL of day=<D>/HOLES/MASK.tsv (LAYERS); None when the day has no HOLES part: not checked, never whole"""
        k = ('holes', d)
        if k not in self.cache:
            self.cache[k] = None
            p = os.path.join(self.rd.root, 'day=%d' % d, 'HOLES', 'MASK.tsv')
            if os.path.isfile(p):
                with open(p) as f:
                    row = [x.rstrip('\n').split('\t')[1] for x in f if x.startswith('ALL\t')]
                if len(row) != 1 or len(row[0]) != M or set(row[0]) - {'0', '1'}:
                    raise Refusal('HOLES %d: row ALL is not 1,440 marks' % d)
                self.cache[k] = np.frombuffer(row[0].encode(), 'S1') == b'0'
        if self.cache[k] is not None:
            self.parts_read[('HOLES', d)] = self.rd.index(str(d), 'HOLES').get('_sha16')
        return self.cache[k]

    cache_first = None
    carry = {}
    carry_day = None
    carry_json = None
    out_days = None
    building = None

    def forget_before(self, d):
        """after day d is written: coin arrays are read back at most 7 days, BTC rows and the all-moves spread 31; the next day needs nothing older"""
        coin_days, btc_days = day_add(d, -7), day_add(d, -31)
        for k in list(self.cache):
            if k[0] in ('w_res', 'm_res', 'x_res', 'n_full') or (k[0] == 'n_min' and self._day_of(k) < d) or self._day_of(k) < (day_add(d, -WN.HISTORY_DAYS) if k[0] == 'w_day' else day_add(d, -CV.DAYS) if k[0] in ('c_fig', 'x_fig', 'n_day') else btc_days if (k[0] in ('roll', 'mr_hist') or (len(k) == 4 and k[1] == 'BTC')) else coin_days):
                self.cache.pop(k)

    @staticmethod
    def _day_of(k):
        return next(x for x in k if isinstance(x, int))


def line(src, code, row, days, use_known):
    """(1440 x len(days),) of one row over consecutive days, NaN where a day lacks it, and the day flags"""
    out = np.full(len(days) * M, np.nan); built = np.zeros(len(days), bool)
    for i, d in enumerate(days):
        v = src.row(code, row, d, use_known)
        if v is not None:
            out[i * M:(i + 1) * M] = v; built[i] = True
    return out, built


def block(src, code, days, axis, pos, field='v'):
    """(coins of axis, 1440 x len(days)) of a coin code; the second value says which days hold it"""
    out = np.full((len(axis), len(days) * M), np.nan); built = np.zeros(len(days), bool)
    for i, d in enumerate(days):
        x = src.coin(code, d, field)
        if x is None:
            continue
        idx = [pos[c] for c in src.roster(d)]
        out[idx, i * M:(i + 1) * M] = x; built[i] = True
    return out, built


def axis_of(src, days):
    coins = sorted({c for d in days for c in (src.roster(d) or [])})
    return coins, {c: i for i, c in enumerate(coins)}


def rost_of(src, days, pos):
    R = np.zeros((len(days), len(pos)), bool)
    for i, d in enumerate(days):
        r = src.roster(d)
        if r:
            R[i, [pos[c] for c in r]] = True
    return R


def empties(values, *rules):
    """the reason word per minute for the NaN cells: the first (mask, word) that holds, in order; the last rule's mask may be None (always)"""
    out = np.full(M, '', dtype=object); left = ~np.isfinite(values)
    for mask, word in rules:
        hit = left if mask is None else (left & mask)
        out[hit] = word; left = left & ~hit
    return out


def blank():
    return np.full(M, '', dtype=object)


class CoinWindow:
    """the coin axis, rosters and answer minutes of day d and the two days before it"""
    def __init__(self, src, d):
        self.days = day_range(day_add(d, -2), d); self.coins, self.pos = axis_of(src, self.days)
        self.rost = rost_of(src, self.days, self.pos); self.j = 2 * M + np.arange(M)


def fam_roster(src, d):
    """how many coins the day stands on"""
    return {'roster_n': (np.full(M, float(len(src.roster(d)))), blank())}


def fam_trend(src, d):
    """seven days back (trend_v1)"""
    out = {}
    days = day_range(day_add(d, -7), d); coins, pos = axis_of(src, days)
    mid, have = block(src, 'C13.S05', days, coins, pos); rost = rost_of(src, days, pos)
    bi = coins.index('BTC') if 'BTC' in coins else None; j = 7 * M + np.arange(M)
    no_in = np.full(M, not have[-1])
    for h, H, T in K.TREND:
        r = K.trend(mid, rost, have, bi, j, H, T)
        none_before = ~have[(j - H) // M]
        for key, lab in (('n', 'n_coins_'), ('btc', 'btc_'), ('med', 'med_'), ('down', 'down_share_'), ('up', 'up_share_'), ('below0', 'below0_')):
            word = 'NO_BTC_MID' if key == 'btc' else 'NO_COINS'
            out[lab + h] = (r[key], empties(r[key], (no_in, 'NO_INPUT'), (none_before, 'NO_HISTORY'), (None, word)))
    return out


def fam_btcvol(src, d):
    """BTC volatility and the 7 day compound (mkt_v1_1): read with the shared known rule"""
    days = day_range(day_add(d, -31), d); j = 31 * M + np.arange(M)
    hourly, bh = line(src, 'C1.S18', 'BTC', days, True); daily, bd = line(src, 'C1.S14', 'BTC', days, True)
    num, den, cnt = K.vol_parts(hourly, j); reg = K.div0(num, den); c7 = K.btc_7d_compound(daily, j)
    hist24 = ~bh[(j - 1380) // M]; hist7 = ~bd[(j - 6 * M) // M]; zero = np.isfinite(den) & (den == 0)
    return {'btc_vol_num': (num, empties(num, (hist24, 'NO_HISTORY'), (None, 'NO_VALUE'))),
            'btc_vol_den': (den, empties(den, (None, 'NO_HISTORY'))),
            'days_btc_vol_den': (cnt, blank()),
            'btc_vol_regime': (reg, empties(reg, (zero, 'ZERO_BASE'), (~np.isfinite(den), 'NO_HISTORY'), (hist24, 'NO_HISTORY'), (None, 'NO_VALUE'))),
            'btc_7d_compound': (c7, empties(c7, (hist7, 'NO_HISTORY'), (None, 'NO_VALUE')))}


def fam_btcroll(src, d):
    """the all-moves spread, R1 and R3 of bgvol_replay_v1 (STRATEGY 11:15:59Z): every 60 minute move of the last 1,440 minutes, no sampling minute"""
    rnum, rn = src.roll(d); past = np.column_stack([src.roll(day_add(d, -k))[0] for k in range(1, 31)])
    rden, rdays = K.den_past(past); rreg = K.div0(rnum, rden)
    rday = np.full(M, rden[0]); rregd = K.div0(rnum, rday)
    thin = rn < K.ROLL_MIN
    return {'n_btc_moves_all': (rn, blank()),
            'btc_vol_num_all': (rnum, empties(rnum, (None, 'THIN_HISTORY'))),
            'btc_vol_den_all': (rden, empties(rden, (None, 'NO_HISTORY'))),
            'days_btc_vol_den_all': (rdays, blank()),
            'btc_vol_regime_all': (rreg, empties(rreg, (thin, 'THIN_HISTORY'), (~np.isfinite(rden), 'NO_HISTORY'), (None, 'ZERO_BASE'))),
            'btc_vol_den_all_day': (rday, empties(rday, (None, 'NO_HISTORY'))),
            'btc_vol_regime_all_day': (rregd, empties(rregd, (thin, 'THIN_HISTORY'), (~np.isfinite(rday), 'NO_HISTORY'), (None, 'ZERO_BASE')))}


def all_contracts(src, w):
    """(long, short, days holding both) (coins, N), all contracts, v as stored; a day missing either side is empty on both (liq5_v1)"""
    AL, b1 = block(src, A1_ALL[0], w.days, w.coins, w.pos); AS, b2 = block(src, A1_ALL[1], w.days, w.coins, w.pos)
    have_liq = b1 & b2
    for i in range(len(w.days)):
        if not have_liq[i]:
            AL[:, i * M:(i + 1) * M] = np.nan; AS[:, i * M:(i + 1) * M] = np.nan
    return AL, AS, have_liq


def stale_cells5(src, w, j):
    """coin-minutes of the 5 with a finite long or short liquidation value that carries a reason (stale-marked): the values are kept as stored (STRATEGY ruling, CTXPROD-2); this says how many"""
    n = np.zeros(len(w.days) * M)
    for i, dd in enumerate(w.days):
        for code in A1_ALL:
            v = src.coin(code, dd); e = src.coin(code, dd, 'e')
            if v is not None and e is not None:
                n[i * M:(i + 1) * M] += (np.isfinite(v) & (e != 0)).sum(0)
    return K.sum5(n, j)[0]


def fam_liq5(src, d):
    """the 5 minute liquidations, all contracts (liq5_v1)"""
    w = CoinWindow(src, d); j = w.j
    AL, AS, have_liq = all_contracts(src, w)
    finL, finS = np.isfinite(AL), np.isfinite(AS)
    L1 = np.where(finL.sum(0) > 0, np.where(finL, AL, 0.0).sum(0), np.nan); S1 = np.where(finS.sum(0) > 0, np.where(finS, AS, 0.0).sum(0), np.nan)
    liqL, nl = K.sum5(L1, j); liqS, _ = K.sum5(S1, j)
    nc_now = np.where(have_liq[-1], finL[:, j].sum(0).astype(float), np.nan)
    stale = stale_cells5(src, w, j)
    return {'n_stale_liq_cells_5m': (stale, blank()), 'liqL_5m': (liqL, empties(liqL, (None, 'NO_DATA'))), 'liqS_5m': (liqS, empties(liqS, (None, 'NO_DATA'))),
            'n_coins_liq_now': (nc_now, empties(nc_now, (None, 'NO_INPUT'))), 'n_liq_min_all': (nl.astype(float), blank())}


def fam_book5(src, d):
    """spread and depth over their last day (liq5_v1): v as stored"""
    days = day_range(day_add(d, -2), d); j = 2 * M + np.arange(M); out = {}
    for lab, code in (('spread', 'D2.S04'), ('depth', 'D3.S16')):
        x, bx = line(src, code, 'MARKET', days, False)
        m5, n5 = K.med5(x, j); h, nh = K.hist_med(x, j); r = K.ratio_floor(m5, h, nh)
        thin = nh < K.HFLOOR; none = ~bx[(j - K.HMIN) // M]
        out[lab + '_5m'] = (m5, empties(m5, (None, 'NO_VALUE')))
        out['n_%s_min' % lab] = (n5.astype(float), blank())
        out['n_%s_hist' % lab] = (nh.astype(float), blank())
        out[lab + '_ratio_24h'] = (r, empties(r, (~np.isfinite(m5), 'NO_VALUE'), (thin & none, 'NO_HISTORY'), (thin, 'THIN_HISTORY'), (None, 'ZERO_BASE')))
    return out


def usdt_side(src, w, A_, U_code, have_liq):
    """one side over the window: (the market's USDT sum per minute, valued mask per coin)"""
    arr = np.full(len(w.days) * M, np.nan); val = np.zeros(A_.shape, bool)
    for i, dd in enumerate(w.days):
        if not have_liq[i]:
            continue
        sl = slice(i * M, (i + 1) * M); idx = [w.pos[c] for c in src.roster(dd)]
        A = A_[idx][:, sl]
        U = src.coin(U_code, dd)
        if U is None:
            U = np.full(A.shape, np.nan); nf = np.ones(A.shape, bool)
        else:
            nf = src.nofile(U_code, dd)
        arr[sl], v = K.usdt_market(A, U, K.usdc_holes(A, U, nf))
        val[idx, sl.start:sl.stop] = v
    return arr, val


def fam_coinage(src, d):
    """per coin, the larger of its OI age and its close age at each minute end; empty when the coin is not counted"""
    w = CoinWindow(src, d); OI, _ = block(src, 'E2.S02', w.days, w.coins, w.pos); OIA, _ = block(src, 'E2.S02', w.days, w.coins, w.pos, 'a'); PX, _ = block(src, 'C13.S01', w.days, w.coins, w.pos)
    OIA = np.where(np.isfinite(OI) & ~np.isfinite(OIA), 0.0, OIA); KM = K.market_oi(OI, OIA, PX, np.repeat(w.rost, M, axis=0).T); age = np.maximum(KM['AGE'], KM['CLOSE'])[:, w.j]
    coins = coin_list(src, d); v = age[[w.pos[c] for c in coins]]
    return {'coin_oi_close_age_s': (v, np.where(np.isfinite(v), '', 'NOT_COUNTED'))}


def fam_oiage(src, d):
    """the worst age behind the OI dollars at each minute end: over the counted coins, the larger of the OI age and the close age"""
    w = CoinWindow(src, d); OI, _ = block(src, 'E2.S02', w.days, w.coins, w.pos); OIA, _ = block(src, 'E2.S02', w.days, w.coins, w.pos, 'a'); PX, _ = block(src, 'C13.S01', w.days, w.coins, w.pos)
    OIA = np.where(np.isfinite(OI) & ~np.isfinite(OIA), 0.0, OIA); KM = K.market_oi(OI, OIA, PX, np.repeat(w.rost, M, axis=0).T); v = KM['AGC'][w.j]
    return {'oi_close_age_s': (v, empties(v, (None, 'NO_COINS')))}


def fam_oi(src, d):
    """open interest and the USDT liquidations against it (oi_v1, oi_v2)"""
    w = CoinWindow(src, d); j = w.j; rost = w.rost; out = {}
    OI, boi = block(src, 'E2.S02', w.days, w.coins, w.pos)
    OIA, _ = block(src, 'E2.S02', w.days, w.coins, w.pos, 'a')
    PX, _ = block(src, 'C13.S01', w.days, w.coins, w.pos)
    OIA = np.where(np.isfinite(OI) & ~np.isfinite(OIA), 0.0, OIA)      # a value with no age counts as age 0 (oi_v1), counted in the census
    ROS = np.repeat(rost, M, axis=0).T
    KM = K.market_oi(OI, OIA, PX, ROS)
    AL, AS, have_liq = all_contracts(src, w)
    LU, VL = usdt_side(src, w, AL, A1_USDC[0], have_liq); SU, VS = usdt_side(src, w, AS, A1_USDC[1], have_liq)
    uL, nu = K.sum5(LU, j); uS, _ = K.sum5(SU, j)
    w0 = K.take(KM['MO'], j - K.W5)
    mo, nc, ag = KM['MO'][j], KM['NC'][j], KM['AG'][j]
    out['mkt_oi_usd'] = (mo, empties(mo, (None, 'NO_COINS')))
    out['n_coins_oi'] = (nc, blank())
    out['oi_age_s'] = (ag, empties(ag, (None, 'NO_COINS')))
    out['mkt_oi_usd_w0'] = (w0, empties(w0, (None, 'NO_COINS')))
    out['liqL_usdt_5m'] = (uL, empties(uL, (None, 'NO_DATA'))); out['liqS_usdt_5m'] = (uS, empties(uS, (None, 'NO_DATA')))
    for lab, u in (('liqL_oi_bp_5m', uL), ('liqS_oi_bp_5m', uS)):
        b = K.bp(u, w0)
        out[lab] = (b, empties(b, (~np.isfinite(u), 'NO_DATA'), (~np.isfinite(w0), 'NO_BASE'), (None, 'ZERO_BASE')))
    for tag, lag in (('1h', 60), ('24h', 1440)):
        c, q, n = K.oi_change(KM, j, lag)
        earlier = ~boi[(j - lag) // M]
        out['mkt_oi_chg_' + tag] = (c, empties(c, (earlier, 'NO_HISTORY'), (None, 'NO_COINS')))
        out['mkt_oi_qchg_' + tag] = (q, empties(q, (earlier, 'NO_HISTORY'), (None, 'NO_COINS')))
        out['n_chg_' + tag] = (n, blank())
    ncl = np.minimum(K.coins_any5(VL, np.arange(VL.shape[1])), K.coins_any5(VS, np.arange(VS.shape[1])))[j]
    out['n_coins_liq'] = (ncl, blank())
    out['n_liq_min_usdt'] = (nu.astype(float), blank())
    return out


def fam_b15(src, d):
    """the 15 minute basket against the one that ended 15 minutes earlier (mc_v16, chg), on the shared known rule"""
    days = day_range(day_add(d, -2), d); j = 2 * M + np.arange(M)
    b15, bb = line(src, 'C2.S02', 'MARKET', days, True); nb, _ = line(src, 'C2.S02.coverage', 'MARKET', days, True)
    now, prior = b15[j], b15[j - 15]; chg = now - prior
    prior_gone = ~bb[(j - 15) // M]; np15 = nb[j - 15]
    rs = np.array([float(len(src.roster(x) or [])) if src.roster(x) else np.nan for x in days]); rp = rs[(j - 15) // M]
    return {'b15_prior15': (prior, empties(prior, (prior_gone, 'NO_HISTORY'), (None, 'NO_VALUE'))),
            'b15_chg_15m': (chg, empties(chg, (prior_gone, 'NO_HISTORY'), (None, 'NO_VALUE'))),
            'n_b15_prior15': (np15, empties(np15, (prior_gone, 'NO_HISTORY'), (None, 'NO_VALUE'))),
            'roster_n_prior15': (rp, empties(rp, (None, 'NO_HISTORY')))}


def fam_holes(src, d):
    """recorder hole minutes in each look-back window (LAYERS review item 1, ruling 27). No value elsewhere is dropped or changed: a reader skips by window. A window touching a day with no HOLES part is empty NOT_CHECKED, never 0"""
    days = day_range(day_add(d, -7), d); j = 7 * M + np.arange(M); out = {}
    marks = [src.holes(x) for x in days]
    hole = np.concatenate([x if x is not None else np.zeros(M, bool) for x in marks]); unchecked = np.concatenate([np.full(M, x is None) for x in marks])
    for tag, W in (('5m', 5), ('1h', 60), ('24h', 1440), ('7d', 10080)):
        v = K.count_window(hole, j, W); v[K.count_window(unchecked, j, W) > 0] = np.nan
        out['hole_min_' + tag] = (v, empties(v, (None, 'NOT_CHECKED')))
    return out


def stale_days(lab, store, days):
    """every group's stale days, merged"""
    out = {}
    for part in REG.PARTS:
        for d, why in stale_days_of(lab, store, days, part).items():
            out[d] = sorted(set(out.get(d, []) + why))
    return out


def stale_days_of(lab, store, days, part):
    """the built days whose inputs changed since they were written: a named input part's index sha16 differs, or a HOLES part now exists in the 7 days behind it that the day was not built with. {day: [why]}. Sources name every look-back day, so a rebuilt input flags up to the 31 days after it"""
    out = {}
    for d in days:
        try:
            ix = store.index(str(d), part)
        except Exception:
            continue
        src = ix.get('sources') or {}; why = []
        for name, sha in sorted(src.items()):
            pt, dd = name.split('@')
            try:
                now = lab.index(dd, pt).get('_sha16')
            except Exception:
                now = None
            if now != sha:
                why.append(name)
        for dd in day_range(day_add(d, -7), d):
            if 'HOLES@%d' % dd not in src and os.path.isfile(os.path.join(lab.root, 'day=%d' % dd, 'HOLES', 'index.json')):
                why.append('HOLES@%d new' % dd)
        if why:
            out[d] = why
    return out


def known_block(src, code, days, members, pos):
    """(members, 1440 x len(days)) of the known cells (finite, reason 0), NaN elsewhere; a coin off that day's roster stays empty there"""
    out = np.full((len(members), len(days) * M), np.nan)
    for i, d in enumerate(days):
        v, e = src.coin(code, d), src.coin(code, d, 'e')
        r = src.roster(d)
        if v is None or e is None or not r:
            continue
        for ci, c in enumerate(r):
            if c in pos:
                out[pos[c], i * M:(i + 1) * M] = np.where(np.isfinite(v[ci]) & (e[ci] == 0), v[ci], np.nan)
    return out


def market_arrays(src, d):
    """the V1 readings' inputs over D-2, D-1, D, on D's roster sorted by name"""
    coins = sorted(src.roster(d)); pos = {c: i for i, c in enumerate(coins)}; days = day_range(day_add(d, -2), d); W = {}
    for k, code in (('MID', 'C13.S05'), ('R1H', 'C1.S13'), ('COST', 'X1.COST.S01'), ('TOP', 'D3.S01'), ('OI', 'E2.S02'), ('PX', 'C13.S01')):
        W[k] = known_block(src, code, days, coins, pos)
    ROS = np.zeros(W['MID'].shape, bool); A = np.full(W['OI'].shape, np.nan); L = {c: known_block(src, c, days, coins, pos) for c in A1_ALL + A1_USDC}
    W['LU'], W['SU'] = np.full(W['OI'].shape, np.nan), np.full(W['OI'].shape, np.nan); seen = np.zeros(len(days), bool)
    for i, dd in enumerate(days):
        r = src.roster(dd); sl = slice(i * M, (i + 1) * M)
        if r:
            ROS[[pos[c] for c in r if c in pos], sl] = True
        a = src.coin('E2.S02', dd, 'a')
        if a is not None and r:
            for ci, c in enumerate(r):
                if c in pos:
                    A[pos[c], sl] = a[ci]
        if all(src.coin(c, dd) is not None for c in A1_ALL + A1_USDC):
            lu, su = MR.usdt_parts(L[A1_ALL[0]][:, sl], L[A1_ALL[1]][:, sl], L[A1_USDC[0]][:, sl], L[A1_USDC[1]][:, sl])
            W['LU'][:, sl], W['SU'][:, sl] = lu, su; seen[i] = True
    A = np.where(A >= 0, A, np.nan); A = np.where(np.isfinite(W['OI']) & ~np.isfinite(A), 0.0, A)
    KM = K.market_oi(W['OI'], A, W['PX'], ROS); W['Q'], W['P'], W['V'] = KM['Q'], KM['P'], KM['V']
    fund = known_block(src, 'E1.S01', [d], coins, pos)
    return coins, W, fund


def market_day(src, d):
    """(numbers, words, forced bp) of one day, without references; kept for the V1.2 figures of the same day"""
    k = ('m_res', d)
    if k not in src.cache:
        coins, W, fund = market_arrays(src, d); src.cache[k] = MR.day_readings(W, coins, fund)
    return src.cache[k]


def market_hist(src, d):
    """the 15 minute marks of day d's readings; None for a day not built"""
    k = ('mr_hist', d)
    if k not in src.cache:
        if src.roster(d) is None:
            src.cache[k] = None
        else:
            out, _, bps = market_day(src, d); src.cache[k] = MR.sampled(out, bps)
    return src.cache[k]


def fam_market(src, d):
    """STRATEGY's V1 market readings (ctxp_market_v1): numbers and coin names; references on the 15 minute marks of the 30 days before"""
    out, words, bps = market_day(src, d); src.cache[('mr_hist', d)] = MR.sampled(out, bps)
    def epoch(x):
        return int(datetime.datetime.strptime(str(x), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp())
    days = [x for x in day_range(day_add(d, -31), day_add(d, -1)) if market_hist(src, x) is not None]
    MR.with_references(out, bps, epoch(d), [epoch(x) for x in days], [market_hist(src, x) for x in days] + [src.cache[('mr_hist', d)]], src.ref_first)
    res = {}
    for n in REG.NAMES:
        if n['family'] != 'market':
            continue
        lab = n['label']
        if n['kind'] == 'word':
            w = np.array(words[lab], dtype=object); res[lab] = (w, np.where(w == '', 'UNDER_20', ''))
        else:
            v = out[lab]; res[lab] = (v, np.array(['' if x == x else market_word(lab, out, k) for k, x in enumerate(v)], dtype=object))
    return res


def forced_of(src, d):
    """the forced windows of one day, what only the windows family reads"""
    coins, W, fund = market_arrays(src, d); j = np.arange(2 * M, 3 * M); used = np.isfinite(W['V']); NC = used.sum(0); MO = np.where(used.any(0), np.where(used, W['V'], 0.0).sum(0), np.nan); bp = {}
    for s, key in (('forced_l', 'LU'), ('forced_s', 'SU')):
        fin = np.isfinite(W[key]); one = np.where(fin.sum(0) > 0, np.where(fin, W[key], 0.0).sum(0), np.nan); bp[s] = {}
        for w in WN.FORCED_W:
            bp[s][w] = WN.forced_day(W[key], one, MO, NC, w, j)
    return bp


class WDay(dict):
    """a day's arrays; 'forced' made when first read"""
    def __missing__(self, key):
        if key != 'forced':
            raise KeyError(key)
        self[key] = forced_of(self.src, self.d)
        return self[key]


def w_day(src, d):
    """what the V1.1 windows read from one day, on that day's own roster (a coin off it has nothing that day); kept while a window reaches back"""
    k = ('w_day', d)
    if k not in src.cache:
        if src.roster(d) is None:
            src.cache[k] = None
        else:
            coins, W, fund = market_arrays(src, d); j = np.arange(2 * M, 3 * M); pos = {c: i for i, c in enumerate(coins)}
            src.cache[k] = WDay({'pos': pos, 'MID': W['MID'][:, j], 'Q': W['Q'][:, j], 'V': W['V'][:, j], 'TOP': W['TOP'][:, j], 'COST': W['COST'][:, j], 'FUND': fund, 'LU': W['LU'][:, j], 'SU': W['SU'][:, j]}); src.cache[k].src, src.cache[k].d = src, d
            for name, code in (('BUY', 'B1.S01'), ('SELL', 'B1.S02'), ('IMB', 'D3.S03'), ('PREM', 'E3.S01')):
                src.cache[k][name] = known_block(src, code, [d], coins, pos)
    return src.cache[k]


def w_line(src, name, coins, days):
    """(coins, len(days) x 1440) of one stored array, each coin from each day's own roster, NaN elsewhere"""
    out = np.full((len(coins), len(days) * M), np.nan); at = {c: i for i, c in enumerate(coins)}
    for i, d in enumerate(days):
        D = w_day(src, d)
        if D is None:
            continue
        hit = [(at[c], p) for c, p in D['pos'].items() if c in at]
        if hit:
            out[[h[0] for h in hit], i * M:(i + 1) * M] = D[name][[h[1] for h in hit]]
    return out


def fam_windows(src, d):
    """STRATEGY's V1.1 readings; kept for the V1.2 figures of the same day"""
    k = ('w_res', d)
    if k not in src.cache:
        src.cache[k] = windows_day(src, d)
    return src.cache[k]


def windows_day(src, d):
    """STRATEGY's V1.1 readings (ctxp_windows_v1): the signed windows, numbers and coin names"""
    coins = sorted(src.roster(d)); days = day_range(day_add(d, -WN.HISTORY_DAYS), d); nd = len(days); j0 = (nd - 1) * M; ends = j0 + np.arange(M); out = {}; words = {}
    mid = w_line(src, 'MID', coins, days); ok = np.where(mid > 0, mid, np.nan); bi = coins.index('BTC') if 'BTC' in coins else None
    for w in WN.MOVE_W:
        p1, p0 = mid[:, ends], mid[:, ends - w]
        with np.errstate(invalid='ignore', divide='ignore'):
            good = np.isfinite(p1) & np.isfinite(p0) & (p1 > 0) & (p0 > 0); x = np.where(good, np.round(100.0 * (p1 / np.where(good, p0, 1.0) - 1.0), 6), np.nan)
        WN.summarize('move', w, x, coins, 6, out, words)
        if w in WN.BTC_W:
            out['w_btc_%s' % WN.WORD[w]] = x[bi].copy() if bi is not None else np.full(M, np.nan)
    Q, V = w_line(src, 'Q', coins, days), w_line(src, 'V', coins, days)
    for w in WN.OI_W:
        q1, q0, v1, v0 = Q[:, ends], Q[:, ends - w], V[:, ends], V[:, ends - w]; x = np.full((len(coins), M), np.nan)
        with np.errstate(invalid='ignore'):
            g = np.isfinite(v1) & np.isfinite(v0) & (v0 > 0) & (q0 > 0)
        x[g] = 100.0 * (q1[g] / q0[g] - 1.0); WN.summarize('oi', w, x, coins, 6, out, words)
    cut = w_start(src, days); F = w_line(src, 'FUND', coins, days)[:, cut:]; ends_c = ends - cut; j0c = j0 - cut      # a window reaching before the first built day is empty, however little of it
    for w in WN.FUND_W:
        WN.summarize('fund', w, WN.known_mean(F, ends_c, w), coins, 10, out, words)
    rng = MR.range_series(ok[:, cut:]); every = np.arange(rng.shape[1]); RS = {w: WN.known_mean(rng, every, w) for w in WN.VOL_W}
    for w in WN.VOL_W:
        table = WN.usual_table(RS[1440] if w == 10080 else RS[w], j0c, w); R, K = WN.ratios(RS[w][:, ends_c], table, w, True); w_stats(out, words, 'vol', w, R, K, RS[w][:, ends_c], coins)
    top = w_line(src, 'TOP', coins, days)[:, cut:]; DS = {60: WN.sampled_median(top, every, 60, 1), 1440: WN.sampled_median(top, every, 96, WN.GRID)}
    for w in WN.DEPTH_W:
        R, K = WN.ratios(DS[w][:, ends_c], WN.usual_table(DS[w], j0c, w), w, False); w_stats(out, words, 'depth', w, R, K, DS[w][:, ends_c], coins)
    t0 = int(datetime.datetime.strptime(str(d), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()); first = t0 - (nd - 1) * 86400; ts = first + 60 * np.arange(nd * M, dtype=np.int64); keep = np.ones(len(ts), bool) if src.ref_first is None else ts >= src.ref_first
    for s in ('forced_l', 'forced_s'):
        for w in WN.FORCED_W:
            D = w_day(src, d)['forced'][s][w]; out[WN.label(s, w, 'n_eligible')], out[WN.label(s, w, 'n_hit')], out[WN.label(s, w, 'hit')], out[WN.label(s, w, 'n_oi_w0')] = D[0], D[1], D[2], D[3]
            hist = np.concatenate([w_day(src, x)['forced'][s][w][4] if w_day(src, x) is not None else np.full(M, np.nan) for x in days]); hist = np.array([MR.six(v) if v == v else np.nan for v in hist]); res = {c: np.full(M, np.nan) for c in MR.MAG_FIELDS}
            for k in range(M):
                x = hist[j0 + k]; r = WN.one_disjoint(x, int(t0 + 60 * k), w * 60, ts[keep], hist[keep], WN.MIN_POS[w])
                for c in MR.MAG_FIELDS:
                    res[c][k] = r[c]
            for c in MR.MAG_FIELDS:
                out[WN.label(s, w, c)] = res[c]
    return windows_res(out, words)


def windows_res(out, words):
    res = {}
    for n in REG.NAMES:
        if n['family'] != 'windows':
            continue
        lab = n['label']
        if n['kind'] == 'word':
            x = np.array(words[lab], dtype=object); res[lab] = (x, np.where(x == '', 'UNDER_20', ''))
        else:
            v = out[lab]; why = 'NO_REFERENCE' if lab.endswith(('_magnitude', '_ref_median', '_earliest', '_latest', '_zero_share', '_below', '_equal', '_above')) else 'NO_VALUE' if lab.endswith('_bp') or lab.startswith('w_btc') else 'UNDER_20'
            res[lab] = (v, np.where(np.isfinite(v), '', why))
    return res


def w_start(src, days):
    """the first column of the first built day of the lab inside these days"""
    if src.cache_first is None:
        src.cache_first = {}
    if 'w_first' not in src.cache_first:
        src.cache_first['w_first'] = next(int(x) for x in sorted(src.rd.days()) if src.roster(int(x)) is not None)   # a folder can exist with nothing built in it
    return sum(d < src.cache_first['w_first'] for d in days) * M


def c_fig(src, d):
    """the V1.2 figures of one day, with their n; the readings behind them dropped unless the day is the one being built"""
    k = ('c_fig', d)
    if k not in src.cache:
        if src.roster(d) is None:
            src.cache[k] = None
        else:
            coins = src.roster(d); m = market_day(src, d)[0]; w = fam_windows(src, d)
            def get(lab):
                return m[lab] if lab in m else w[lab][0]
            src.cache[k] = {f: CV.figure(f, get, w_btc24(src, d)) for f in CV.FIGURES}
            if d != src.building:
                src.cache.pop(('w_res', d), None); src.cache.pop(('m_res', d), None)
    return src.cache[k]


def w_btc24(src, d):
    return market_day(src, d)[0]['mr_btc_24h']


def fam_curves(src, d, minutes=None):
    """STRATEGY's V1.2 (ctxp_curves_v1): 9 changes against the lag, 10 rolling cuts. minutes: only those, today's figures on a sheet"""
    ks = None if minutes is None else minutes_asked(minutes); at = np.arange(M) if ks is None else np.array(ks); pick = (lambda x: x) if ks is None else (lambda x: None if x is None else x[at])
    today = c_fig(src, d) if ks is None else c_fig_at(src, d, ks); yest = c_fig(src, day_add(d, -1)); res = {}; none = np.full(M, np.nan)
    for c, (f, lag) in CV.CURVES.items():
        now, n = today[f]; p0, q0 = (yest[f] if yest else (none, None if n is None else none))
        D, p, q = CV.change(pick(now), pick(n), np.concatenate((p0, now)), None if n is None else np.concatenate((q0 if q0 is not None else none, n)), lag, minutes=ks)
        if src.ref_first is not None:                                                    # only to compare with a grid that began there
            old = int(datetime.datetime.strptime(str(d), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) + 60 * at - lag * 60 < src.ref_first
            D, p = np.where(old, np.nan, D), np.where(old, np.nan, p); q = None if q is None else np.where(old, np.nan, q)
        lab = 'c_%s_' % c; res[lab + 'd'] = (D, np.where(np.isfinite(D), '', 'NO_VALUE'))
        res[lab + 'prev'] = (p, np.where(np.isfinite(p), '', 'NO_VALUE'))
        if n is not None:
            res[lab + 'n_prev'] = (q, np.where(np.isfinite(q), '', 'NO_VALUE'))
    t0 = int(datetime.datetime.strptime(str(d), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()); days = day_range(day_add(d, -CV.DAYS), d); marks = 60 * np.arange(0, M, 15, dtype=np.int64); figs = [(int(datetime.datetime.strptime(str(x), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()), x, today if x == d else c_fig(src, x)) for x in days]
    for p, (f, w, dec) in CV.ROLLS.items():
        ts, vs = [], []
        for x0, x_, g in figs:
            if g is not None:
                v = held_clean(src, x_, d, ks, f, dec, g[f][0], g[f][1]); ts.append(x0 + marks); vs.append(v)
        kt = np.concatenate(ts); kx = np.concatenate(vs); k = np.isfinite(kx) & (kt <= t0 + 86400)
        if src.ref_first is not None:
            k &= kt >= src.ref_first
        cur = CV.clean(pick(today[f][0]), pick(today[f][1]), dec); o, why = CV.rolling(cur, t0, kt[k], kx[k], w, minutes=ks); w_ = np.array(why, dtype=object)
        for c, kind in CV.ROLL_FIELDS:
            lab = 'r_%s_%s' % (p, c)
            if c == 'reason':
                res[lab] = (w_, np.where(w_ == '', 'NO_REASON', ''))
            else:
                res[lab] = (o[c], np.where(np.isfinite(o[c]), '', np.where(w_ == '', 'NO_VALUE', w_)))
    return res


def coin_list(src, d):
    """the day's coins that hold a mid: from 5 Oct 2026 the list names 82 to 86 coins, values exist on about 50 (LAYERS 2 Nov); only coins with data get rows"""
    D = w_day(src, d)
    return sorted(c for c, i in D['pos'].items() if np.isfinite(D['MID'][i]).any())


def coin_day(src, d):
    """the coin level of one day without references. Kept: the values at the marks while a reference reaches back; every minute for the day and the one after it, for the changes"""
    k = ('n_day', d)
    if k not in src.cache:
        if src.roster(d) is None:
            src.cache[k] = None
        else:
            coins = coin_list(src, d); days = day_range(day_add(d, -2), d); a = {x: w_line(src, x, coins, days) for x in ('MID', 'COST', 'TOP', 'BUY', 'SELL', 'PREM', 'FUND', 'Q', 'V', 'LU', 'SU')}; a['names'] = coins; a['MID'] = np.where(a['MID'] > 0, a['MID'], np.nan); pos = {c: i for i, c in enumerate(coins)}
            for name, code in (('R60', 'X1.RETX.S04'), ('R15', 'X1.RETX.S03'), ('BETA', 'X1.RETX.S01')):
                a[name] = np.concatenate([known_block(src, code, [x], coins, pos) for x in days], axis=1)
            full = CN.level_day(a, 2 * M); src.cache[k] = {'pos': pos, 'v': {p: f['value'][:, ::15].copy() for p, f in full.items()}}; src.cache[('n_min', d)] = {'pos': pos, 'v': {p: f['value'] for p, f in full.items()}}
            if d == src.building:
                src.cache[('n_full', d)] = full
    return src.cache[k]


def coin_marks(src, days, coin, part):
    """one coin's values of a part over days, at the marks, NaN where absent"""
    out = np.full(len(days) * 96, np.nan)
    for i, x in enumerate(days):
        D = coin_day(src, x)
        if D is not None and coin in D['pos']:
            out[i * 96:(i + 1) * 96] = D['v'][part][D['pos'][coin]]
    return out


def coin_carry(src, d):
    """{(kind, reading, w, coin): the second of its first known value, ever}, as of the day before d: it says WARMUP from THIN and can lie outside the days kept. Held through a run; else read from the store's own field of the day before; else walked from the first built day"""
    prev = day_add(d, -1)
    if src.carry_day == prev or d <= w_first_built(src):
        return src.carry
    if src.carry_json:                                                 # a parallel chunk: first known values up to its start, from the file named
        src.carry = {tuple(k.split('|')[:1] + [k.split('|')[1], int(k.split('|')[2]), k.split('|')[3]]): v for k, v in json.load(open(src.carry_json)).items()}; src.carry_day = prev
        return src.carry
    src.carry = {}; n0 = REG.BY_LABEL[CN.part_name('cl', 'own_move', 15) + '_first_known']
    if src.out_days is not None and os.path.isdir(os.path.join(src.out_days.root, 'day=%d' % prev, n0['part'])):
        coins = sorted(src.roster(prev) or [])
        for kind, parts in (('cl', [p for p in CN.LEVELS if p[0] != 'c_beta']), ('cc', CN.CURVES)):
            for r, w in parts:
                n = REG.BY_LABEL[CN.part_name(kind, r, w) + '_first_known']; v = src.out_days.read(n['code'], 'v', [prev], coins)[0]
                for i, c in enumerate(coins):
                    if v[i, -1] == v[i, -1]:
                        src.carry[(kind, r, w, c)] = float(v[i, -1])
        src.carry_day = prev
        return src.carry
    x = w_first_built(src)
    while x < d:
        if src.roster(x) is not None:
            fam_coin(src, x, building=False)
        src.carry_day = x; src.forget_before(x); x = day_add(x, 1)
    return src.carry


def forget_day(src, d, keep=()):
    """drop what a Source keeps of day d: the inputs and every figure read from them"""
    for k in [k for k in src.cache if isinstance(k, tuple) and d in k and k[0] not in keep]:
        del src.cache[k]


def minutes_asked(minutes):
    """the minutes as a list, rising, each once: any other order is refused, since answers come back in rising order"""
    ks = [int(k) for k in minutes]
    if not ks or ks != sorted(set(ks)) or ks[0] < 0 or ks[-1] >= M:
        raise ValueError('minutes must rise, each once, 0 to 1439: %s' % ks[:8])
    return ks


KEEP_TODAY = ('s_sheet', 's_line', 's_clean', 's_run', 'n_sheet', 'n_past')


def family_at(src, d, family, minutes):
    """a market family at the minutes named on a held Source, same answers, each array that long. Today is read again when a later minute is asked; past days are held; yesterday, served this way while it grew, is read whole once"""
    if src.live_day != d:
        if src.live_day is not None:
            forget_day(src, src.live_day)
        src.live_day = d; src.live_k = None
    ks = minutes_asked(minutes)
    if src.live_k != ks[-1]:
        forget_day(src, d, keep=KEEP_TODAY); src.live_k = ks[-1]
    fast = {'windows': windows_at, 'curves': fam_curves, 'metrics13': metrics13_at, 'xcurves': fam_xcurves}
    if family in fast:
        return fast[family](src, d, ks) if family != 'curves' and family != 'xcurves' else fast[family](src, d, minutes=ks)
    at = np.array(ks)
    return {lab: (v[at], why[at]) for lab, (v, why) in FAMILIES[family](src, d).items()}


def held_line(src, d, name, coins, days):
    """w_line over days ending in d: the days before held, today's columns read again"""
    k = ('s_line', d, name, len(days))
    if k not in src.cache:
        src.cache[k] = w_line(src, name, coins, days)
    else:
        src.cache[k][:, (len(days) - 1) * M:] = w_line(src, name, coins, [d])
    return src.cache[k]


def held_clean(src, x, d, ks, key, dec, v, n):
    """CV.clean at the marks; a past day's held while a one-minute run lasts"""
    if ks is None or x == d:
        return CV.clean(v[::15], None if n is None else n[::15], dec)
    h = src.cache.setdefault(('s_clean', d), {}); k = (x, key, dec)
    if k not in h:
        h[k] = CV.clean(v[::15], None if n is None else n[::15], dec)
    return h[k]


def sheet(src, d, name, ks, compute):
    """{label: (1440,)} of today, filled at the minutes asked and kept: a minute already worked out does not change"""
    sh = src.cache.setdefault(('s_sheet', d, name), {'v': {}, 'done': set()}); miss = sorted(set(ks) - sh['done'])
    if miss:
        at = np.array(miss)
        for lab, x in compute(miss).items():
            sh['v'].setdefault(lab, np.full(M, np.nan))[at] = x
        sh['done'] |= set(miss)
    return sh['v']


def wanted(ks, lags):
    return sorted({k for k in range(0, ks[-1] + 1, 15)} | set(ks) | {k - lag for k in ks for lag in lags if k >= lag})


def market_sheet(src, d, ks):
    def compute(miss):
        coins, W, fund = market_arrays(src, d); return MR.day_readings(W, coins, fund, minutes=miss)[0]
    return sheet(src, d, 'market', ks, compute)


def windows_sheet(src, d, ks):
    def compute(miss):
        return {lab: x for lab, (x, _) in windows_at(src, d, miss).items() if REG.BY_LABEL[lab]['kind'] != 'word'}
    return sheet(src, d, 'windows', ks, compute)


def c_fig_at(src, d, ks):
    """the V1.2 figures of today on a sheet"""
    need = wanted(ks, sorted({lag for _, lag in CV.CURVES.values() if lag < M})); m = market_sheet(src, d, need); w = windows_sheet(src, d, need)
    def get(lab):
        return m[lab] if lab in m else w[lab]
    return {f: CV.figure(f, get, m['mr_btc_24h']) for f in CV.FIGURES}


def metrics13_at(src, d, ks):
    coins = sorted(src.roster(d)); days = day_range(day_add(d, -M13.BACK_DAYS), d); j0 = (len(days) - 1) * M
    a = {x: held_line(src, d, y, coins, days) for x, y in (('mid', 'MID'), ('cost', 'COST'), ('top', 'TOP'), ('buy', 'BUY'), ('sell', 'SELL'), ('imb', 'IMB'), ('prem', 'PREM'), ('fund', 'FUND'), ('q', 'Q'), ('v', 'V'), ('lu', 'LU'), ('su', 'SU'))}
    a['mid'] = np.where(a['mid'] > 0, a['mid'], np.nan); a['btc'] = coins.index('BTC') if 'BTC' in coins else None
    return metrics13_res(M13.day(a, coins, j0, minutes=ks))


def x_fig_at(src, d, ks):
    """the V1.5 figures of today on a sheet"""
    need = wanted(ks, sorted({XC.lag_min(w) for _, _, w in XC.CURVES if XC.lag_min(w) < M}))
    def compute(miss):
        return {lab: x for lab, (x, _) in metrics13_at(src, d, miss).items()}
    r = sheet(src, d, 'metrics13', need, compute); want = {(m, p, w) for m, p, w in XC.CURVES} | {(m, 'size', w) for m, w in XC.ROLLS}
    return {XC.tag(m, p, w): XC.figure(m, p, w, lambda lab: r[lab]) for m, p, w in want}


def running(src, d, key, x, j0c):
    """(sum, count) of x as known_mean makes them, a first column of zeros: held to the start of today, today's run on from there"""
    k = ('s_run', d, key); C = x.shape[0]
    if k not in src.cache:
        c = np.concatenate((np.zeros((C, 1)), np.nancumsum(x, axis=1)), axis=1); n = np.concatenate((np.zeros((C, 1), int), np.cumsum(np.isfinite(x), axis=1)), axis=1); src.cache[k] = (c, n)
    else:
        c, n = src.cache[k]; t = x[:, j0c:]; c[:, j0c + 1:] = np.cumsum(np.concatenate((c[:, j0c:j0c + 1], np.where(np.isfinite(t), t, 0.0)), axis=1), axis=1)[:, 1:]; n[:, j0c + 1:] = n[:, j0c:j0c + 1] + np.cumsum(np.isfinite(t), axis=1)
    return src.cache[k]


def windows_at(src, d, ks):
    """windows_day at the minutes ks, each step the same arithmetic on the columns those minutes read"""
    coins = sorted(src.roster(d)); days = day_range(day_add(d, -WN.HISTORY_DAYS), d); nd = len(days); j0 = (nd - 1) * M; at = np.array(ks); ends = j0 + at; out = {}; words = {}; C = len(coins); N = len(ks)
    mid = held_line(src, d, 'MID', coins, days); bi = coins.index('BTC') if 'BTC' in coins else None
    for w in WN.MOVE_W:
        p1, p0 = mid[:, ends], mid[:, ends - w]
        with np.errstate(invalid='ignore', divide='ignore'):
            good = np.isfinite(p1) & np.isfinite(p0) & (p1 > 0) & (p0 > 0); x = np.where(good, np.round(100.0 * (p1 / np.where(good, p0, 1.0) - 1.0), 6), np.nan)
        WN.summarize('move', w, x, coins, 6, out, words)
        if w in WN.BTC_W:
            out['w_btc_%s' % WN.WORD[w]] = x[bi].copy() if bi is not None else np.full(N, np.nan)
    Q, V = held_line(src, d, 'Q', coins, days), held_line(src, d, 'V', coins, days)
    for w in WN.OI_W:
        q1, q0, v1, v0 = Q[:, ends], Q[:, ends - w], V[:, ends], V[:, ends - w]; x = np.full((C, N), np.nan)
        with np.errstate(invalid='ignore'):
            g = np.isfinite(v1) & np.isfinite(v0) & (v0 > 0) & (q0 > 0)
        x[g] = 100.0 * (q1[g] / q0[g] - 1.0); WN.summarize('oi', w, x, coins, 6, out, words)
    cut = w_start(src, days); j0c = j0 - cut; ends_c = ends - cut; F = held_line(src, d, 'FUND', coins, days)[:, cut:]; cf, nf = running(src, d, 'fund', F, j0c)
    for w in WN.FUND_W:
        WN.summarize('fund', w, WN.mean_of(cf, nf, ends_c, w), coins, 10, out, words)
    rk = ('s_run', d, 'rng_full')
    if rk not in src.cache:
        src.cache[rk] = MR.range_series(np.where(mid[:, cut:] > 0, mid[:, cut:], np.nan))
    rng = src.cache[rk]; lo = max(j0c - 15, 0); tail = mid[:, cut + lo:]; rng[:, j0c:] = MR.range_series(np.where(tail > 0, tail, np.nan))[:, j0c - lo:]; cr, nr = running(src, d, 'rng', rng, j0c)
    def usual(c_, n_, w_, w_s):
        idx = ends_c[:, None] - WN.USUAL_MIN[w_]; ok = idx >= 0; v = WN.mean_of(c_, n_, np.where(ok, idx, 0).ravel(), w_s).reshape(C, N, -1); v = np.where(ok, v, np.nan); s = np.sort(v, axis=2); return [(s[r], np.isfinite(s[r]).sum(1)) for r in range(C)]
    for w in WN.VOL_W:
        now = WN.mean_of(cr, nr, ends_c, w); table = usual(cr, nr, w, 1440 if w == 10080 else w); R, K = WN.ratios(now, table, w, True); w_stats(out, words, 'vol', w, R, K, now, coins)
    top = held_line(src, d, 'TOP', coins, days)[:, cut:]
    def depth_stat(cols, w):
        return WN.sampled_median(top, cols, 60, 1) if w == 60 else WN.sampled_median(top, cols, 96, WN.GRID)
    for w in WN.DEPTH_W:
        idx = ends_c[:, None] - WN.USUAL_MIN[w]; ok = idx >= 0; v = depth_stat(np.where(ok, idx, 0).ravel(), w).reshape(C, N, -1); s = np.sort(np.where(ok, v, np.nan), axis=2); now = depth_stat(ends_c, w); R, K = WN.ratios(now, [(s[r], np.isfinite(s[r]).sum(1)) for r in range(C)], w, False); w_stats(out, words, 'depth', w, R, K, now, coins)
    t0 = int(datetime.datetime.strptime(str(d), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()); first = t0 - (nd - 1) * 86400; ts = first + 60 * np.arange(nd * M, dtype=np.int64); keep = np.ones(len(ts), bool) if src.ref_first is None else ts >= src.ref_first
    forced = None
    for s_ in ('forced_l', 'forced_s'):
        for w in WN.FORCED_W:
            hk = ('s_run', d, 'forced', s_, w)
            if hk not in src.cache:
                src.cache[hk] = {'past': np.concatenate([np.array([MR.six(v) if v == v else np.nan for v in w_day(src, x)['forced'][s_][w][4]]) if w_day(src, x) is not None else np.full(M, np.nan) for x in days[:-1]]), 'today': np.full(M, np.nan), 'done': set()}
            H_ = src.cache[hk]; want = sorted({k - n_ * w for k in ks for n_ in range(0, k // w + 1)} - H_['done'] | set(ks)); forced = forced or forced_arrays(src, d); key = 'LU' if s_ == 'forced_l' else 'SU'; pos_ = {k: i for i, k in enumerate(want)}; R_ = WN.forced_day(forced['W'][key], forced['one'][key], forced['MO'], forced['NC'], w, 2 * M + np.array(want))
            for k in want:
                b = R_[4][pos_[k]]; H_['today'][k] = MR.six(b) if b == b else np.nan
            H_['done'] |= set(want); pick = [pos_[k] for k in ks]; out[WN.label(s_, w, 'n_eligible')], out[WN.label(s_, w, 'n_hit')], out[WN.label(s_, w, 'hit')], out[WN.label(s_, w, 'n_oi_w0')] = R_[0][pick], R_[1][pick], R_[2][pick], R_[3][pick]; hist = np.concatenate((H_['past'], H_['today'])); res = {c: np.full(N, np.nan) for c in MR.MAG_FIELDS}
            for q, k in enumerate(ks):
                x = hist[j0 + k]; r = WN.one_disjoint(x, int(t0 + 60 * k), w * 60, ts[keep], hist[keep], WN.MIN_POS[w])
                for c in MR.MAG_FIELDS:
                    res[c][q] = r[c]
            for c in MR.MAG_FIELDS:
                out[WN.label(s_, w, c)] = res[c]
    return windows_res(out, words)


def forced_arrays(src, d):
    coins, W, fund = market_arrays(src, d); used = np.isfinite(W['V']); one = {}
    for key in ('LU', 'SU'):
        fin = np.isfinite(W[key]); one[key] = np.where(fin.sum(0) > 0, np.where(fin, W[key], 0.0).sum(0), np.nan)
    return {'W': W, 'one': one, 'NC': used.sum(0), 'MO': np.where(used.any(0), np.where(used, W['V'], 0.0).sum(0), np.nan)}


def coin_minutes(src, d, ks):
    """today's level at the minutes ks, and today's value of each part on a (coins, 1440) sheet holding every minute already asked, every mark up to the last of ks and each lag behind ks: enough for today's references and starts, nothing later is read"""
    forget_day(src, d, keep=('n_sheet', 'n_past'))                              # today grows: every call reads it again; a minute already on the sheet stays, it cannot change
    coins = coin_list(src, d); days = day_range(day_add(d, -2), d); a = {x: w_line(src, x, coins, days) for x in ('MID', 'COST', 'TOP', 'BUY', 'SELL', 'PREM', 'FUND', 'Q', 'V', 'LU', 'SU')}; a['names'] = coins; a['MID'] = np.where(a['MID'] > 0, a['MID'], np.nan); pos = {c: i for i, c in enumerate(coins)}
    for name, code in (('R60', 'X1.RETX.S04'), ('R15', 'X1.RETX.S03'), ('BETA', 'X1.RETX.S01')):
        a[name] = np.concatenate([known_block(src, code, [x], coins, pos) for x in days], axis=1)
    sk = ('n_sheet', d); sh = src.cache.setdefault(sk, {'pos': pos, 'done': set(), 'v': {p: np.full((len(coins), M), np.nan) for p in CN.LEVELS}}); ks = sorted(int(k) for k in ks); full = CN.level_day(a, 2 * M, minutes=ks)
    if sh['pos'] != pos:
        raise ValueError('coin_minutes %d: the coin list changed inside the day' % d)
    want = {k for k in range(0, ks[-1] + 1, 15)} | {k - lag for k in ks for lag in (15, 60, 240) if k >= lag}; rest = sorted(want - sh['done'] - set(ks))
    earlier = CN.level_day(a, 2 * M, minutes=rest) if rest else None
    for p in CN.LEVELS:
        sh['v'][p][:, ks] = full[p]['value']
        if rest:
            sh['v'][p][:, rest] = earlier[p]['value']
    sh['done'] |= set(ks) | set(rest); src.cache[('n_day', d)] = {'pos': pos, 'v': {p: x[:, ::15] for p, x in sh['v'].items()}}
    return full, sh['v']


def fam_coin(src, d, building=True, minutes=None):
    """STRATEGY's coin level (ctxp_coin_v1): every coin at every minute, what no table holds. minutes: only those of the day, same answers, each array that long; the days before are read as a whole-day run reads them"""
    if minutes is not None:
        return coin_at(src, d, minutes_asked(minutes))
    def epoch(x):
        return int(datetime.datetime.strptime(str(x), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp())
    carry = coin_carry(src, d); src.building = d
    if ('n_full', d) not in src.cache:
        src.cache.pop(('n_day', d), None)
    coin_day(src, d); full = src.cache.pop(('n_full', d)); coins = coin_list(src, d); C = len(coins); days = day_range(day_add(d, -CV.DAYS), d); t0 = epoch(d); nd = len(days); tt = np.concatenate([epoch(x) + 900 * np.arange(96, dtype=np.int64) for x in days]); res = {}; first_t = max(src.ref_first or 0, epoch(w_first_built(src))); keep = tt >= first_t; tm = t0 + 60 * np.arange(M, dtype=np.int64); tm_ = tm
    coin_day(src, day_add(d, -1)); yest = src.cache.get(('n_min', day_add(d, -1)))
    for (r, w), f in full.items():
        dc = CN.dec_of(r); p = CN.part_name('cl', r, w); shape = (C, M); val = f['value'] if r in CN.LIQ or r == 'c_beta' else CN.decide_array(f['value'], dc); o = {x: np.full(shape, np.nan) for x in ('n_ref', 'first_u', 'last_u', 'p10', 'p90', 'position', 'first_known')}; why = np.full(shape, '', dtype=object)
        if r != 'c_beta':
            for i, c in enumerate(coins):
                h = coin_marks(src, days, c, (r, w)); h = CN.decide_array(h, dc); h[~keep] = np.nan; v = val[i]
                if r in CN.LIQ:
                    h = np.where(h > 0, h, np.nan); v = np.where(v > 0, CN.decide_array(v, dc), np.nan)
                k = np.isfinite(h); fk = min(carry.get(('cl', r, w, c), np.inf), float(tt[k][0]) if k.any() else np.inf); carry[('cl', r, w, c)] = fk; o['first_known'][i] = np.where(tm_ >= fk, fk, np.nan)
                rr, wy = CN.rolling_day(t0, v, tt[k], h[k], max(w * 60, 900), fk if fk < np.inf else None)
                for x in rr:
                    o[x][i] = rr[x]
                why[i] = wy
                if r in CN.LIQ:
                    why[i][f['value'][i] == 0] = ''
        table = dict(o, value=val, known=f['known'], den=f['den'], ends=f['ends'], physical=f['physical'], rank=f['rank'], rank_den=f['rank_den'], reason=why)
        for x, kind in CN.fields(r, w):
            res['%s_%s' % (p, x)] = coin_cell(table[x], kind, why)
    for r, w in CN.CURVES:
        dc = CN.dec_of(r); lag = CN.lag_of(w); step = lag // 15; p = CN.part_name('cc', r, w); o = {x: np.full((C, M), np.nan) for x, k_ in CN.CURVE_FIELDS if k_ != 'word'}; why = np.full((C, M), '', dtype=object); now = full[(r, w)]['value']; R_now = now if r in CN.LIQ else CN.decide_array(now, dc)
        for i, c in enumerate(coins):
            before = np.full(M, np.nan)
            if yest is not None and c in yest['pos']:
                before = yest['v'][(r, w)][yest['pos'][c]]
            line = np.concatenate((before if r in CN.LIQ else CN.decide_array(before, dc), R_now[i])); D = line[M:] - line[M - lag:2 * M - lag]; old = tm - lag * 60 < first_t; D = np.where(old, np.nan, D); D = CN.decide_array(D, dc)
            h = coin_marks(src, days, c, (r, w)); h = h if r in CN.LIQ else CN.decide_array(h, dc); DD = np.full(len(h), np.nan); DD[step:] = h[step:] - h[:-step]; DD = CN.decide_array(DD, dc); DD[(~keep) | np.r_[np.zeros(step, bool), ~keep[:-step]]] = np.nan
            k = np.isfinite(DD); fk = min(carry.get(('cc', r, w, c), np.inf), float(tt[k][0]) if k.any() else np.inf); carry[('cc', r, w, c)] = fk; o['first_known'][i] = np.where(tm_ >= fk, fk, np.nan); rr, wy = CN.rolling_day(t0, D, tt[k], DD[k], max(CN.foot(w) * 60, 900), fk if fk < np.inf else None); o['d'][i] = D
            for x in rr:
                o[x][i] = rr[x]
            why[i] = wy
        o['rank'], o['rank_den'] = CN.ranks_matrix(o['d'], dc)
        for x, kind in CN.CURVE_FIELDS:
            res['%s_%s' % (p, x)] = coin_cell(why if x == 'reason' else o[x], kind, why)
    src.carry_day = d
    return res


def coin_at(src, d, ks):
    """fam_coin at the minutes ks: the same steps; first-known values stay in the run's carry"""
    def epoch(x):
        return int(datetime.datetime.strptime(str(x), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp())
    prev = day_add(d, -1)
    if ('n_sheet', prev) in src.cache:                                 # the day before was served by minutes while it grew: now read it whole
        forget_day(src, prev)
    carry = src.carry if src.carry_day == d else coin_carry(src, d); src.carry_day = d; full, sheet = coin_minutes(src, d, ks); coins = coin_list(src, d); C = len(coins); N = len(ks); kn = np.array(ks); days = day_range(day_add(d, -CV.DAYS), d); t0 = epoch(d); tt = np.concatenate([epoch(x) + 900 * np.arange(96, dtype=np.int64) for x in days]); res = {}; first_t = max(src.ref_first or 0, epoch(w_first_built(src))); keep = tt >= first_t; tm = t0 + 60 * kn; tm_ = tm
    coin_day(src, prev); yest = src.cache.get(('n_min', prev)); mark = int(kn[-1]) // 15; past = src.cache.setdefault(('n_past', d), {})
    def held(key, make):                                               # a coin and part's past stands until a new mark passes: kt, kx, first known, the cuts already made
        e = past.get(key)
        if e is None or e[0] != mark:
            e = past[key] = (mark,) + make() + ({},)
        return e
    for (r, w), f in full.items():
        dc = CN.dec_of(r); p = CN.part_name('cl', r, w); val = f['value'] if r in CN.LIQ or r == 'c_beta' else CN.decide_array(f['value'], dc); o = {x: np.full((C, N), np.nan) for x in ('n_ref', 'first_u', 'last_u', 'p10', 'p90', 'position', 'first_known')}; why = np.full((C, N), '', dtype=object)
        if r != 'c_beta':
            for i, c in enumerate(coins):
                def make_l():
                    h = coin_marks(src, days, c, (r, w)); h = CN.decide_array(h, dc); h[~keep] = np.nan
                    if r in CN.LIQ:
                        h = np.where(h > 0, h, np.nan)
                    k = np.isfinite(h); fk = min(carry.get(('cl', r, w, c), np.inf), float(tt[k][0]) if k.any() else np.inf); carry[('cl', r, w, c)] = fk
                    return tt[k], h[k], fk
                _, kt, kx, fk, memo = held(('cl', r, w, c), make_l); v = val[i]
                if r in CN.LIQ:
                    v = np.where(v > 0, CN.decide_array(v, dc), np.nan)
                o['first_known'][i] = np.where(tm_ >= fk, fk, np.nan)
                rr, wy = CN.rolling_day(t0, v, kt, kx, max(w * 60, 900), fk if fk < np.inf else None, minutes=ks, memo=memo)
                for x in rr:
                    o[x][i] = rr[x]
                why[i] = wy
                if r in CN.LIQ:
                    why[i][f['value'][i] == 0] = ''
        table = dict(o, value=val, known=f['known'], den=f['den'], ends=f['ends'], physical=f['physical'], rank=f['rank'], rank_den=f['rank_den'], reason=why)
        for x, kind in CN.fields(r, w):
            res['%s_%s' % (p, x)] = coin_cell(table[x], kind, why)
    for r, w in CN.CURVES:
        dc = CN.dec_of(r); lag = CN.lag_of(w); step = lag // 15; p = CN.part_name('cc', r, w); o = {x: np.full((C, N), np.nan) for x, k_ in CN.CURVE_FIELDS if k_ != 'word'}; why = np.full((C, N), '', dtype=object); now = sheet[(r, w)]; R_now = now if r in CN.LIQ else CN.decide_array(now, dc)
        for i, c in enumerate(coins):
            before = np.full(M, np.nan)
            if yest is not None and c in yest['pos']:
                before = yest['v'][(r, w)][yest['pos'][c]]
            line = np.concatenate((before if r in CN.LIQ else CN.decide_array(before, dc), R_now[i])); D = line[M + kn] - line[M + kn - lag]; old = tm - lag * 60 < first_t; D = np.where(old, np.nan, D); D = CN.decide_array(D, dc)
            def make_c():
                h = coin_marks(src, days, c, (r, w)); h = h if r in CN.LIQ else CN.decide_array(h, dc); DD = np.full(len(h), np.nan); DD[step:] = h[step:] - h[:-step]; DD = CN.decide_array(DD, dc); DD[(~keep) | np.r_[np.zeros(step, bool), ~keep[:-step]]] = np.nan
                k = np.isfinite(DD); fk = min(carry.get(('cc', r, w, c), np.inf), float(tt[k][0]) if k.any() else np.inf); carry[('cc', r, w, c)] = fk
                return tt[k], DD[k], fk
            _, kt, kx, fk, memo = held(('cc', r, w, c), make_c); o['first_known'][i] = np.where(tm_ >= fk, fk, np.nan); rr, wy = CN.rolling_day(t0, D, kt, kx, max(CN.foot(w) * 60, 900), fk if fk < np.inf else None, minutes=ks, memo=memo); o['d'][i] = D
            for x in rr:
                o[x][i] = rr[x]
            why[i] = wy
        o['rank'], o['rank_den'] = CN.ranks_matrix(o['d'], dc)
        for x, kind in CN.CURVE_FIELDS:
            res['%s_%s' % (p, x)] = coin_cell(why if x == 'reason' else o[x], kind, why)
    return res


def coin_cell(val, kind, why):
    """(values (coins, 96), reasons): a word cell is itself, its empty words NO_WORD; a number's empty word the reference reason, or NO_VALUE"""
    if kind == 'word':
        return val, np.where(val == '', 'NO_WORD', '')
    return val, np.where(np.isfinite(val), '', np.where(why == '', 'NO_VALUE', why))


def w_first_built(src):
    w_start(src, [])
    return src.cache_first['w_first']


def fam_xcurves(src, d, minutes=None):
    """STRATEGY's V1.5 (ctxp_xcurves_v1): the signed changes and rolling cuts of the V1.3 metrics. minutes: only those, today's figures on a sheet"""
    ks = None if minutes is None else minutes_asked(minutes); at = np.arange(M) if ks is None else np.array(ks); pick = (lambda x: x) if ks is None else (lambda x: x[at])
    today = x_fig(src, d) if ks is None else x_fig_at(src, d, ks); yest = x_fig(src, day_add(d, -1)); res = {}; none = np.full(M, np.nan)
    for m, p, w in XC.CURVES:
        t = XC.tag(m, p, w); now, n = today[t]; p0, q0 = yest[t] if yest else (none, none)
        D, pv, q = CV.change(pick(now), pick(n), np.concatenate((p0, now)), np.concatenate((q0, n)), XC.lag_min(w), minutes=ks)
        if src.ref_first is not None:
            old = int(datetime.datetime.strptime(str(d), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) + 60 * at - XC.lag_min(w) * 60 < src.ref_first
            D, pv, q = np.where(old, np.nan, D), np.where(old, np.nan, pv), np.where(old, np.nan, q)
        for c, v in (('d', D), ('prev', pv), ('n_prev', q)):
            res['xc_%s_%s' % (t, c)] = (v, np.where(np.isfinite(v), '', 'NO_VALUE'))
    t0 = int(datetime.datetime.strptime(str(d), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()); days = day_range(day_add(d, -CV.DAYS), d); marks = 60 * np.arange(0, M, 15, dtype=np.int64); figs = [(int(datetime.datetime.strptime(str(x), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()), x, today if x == d else x_fig(src, x)) for x in days]
    for m, w in XC.ROLLS:
        t = '%s_%s' % (m, M13.TAG[w]); key = XC.tag(m, 'size', w); dc = XC.dec(m); ts, vs = [], []
        for x0, x_, g in figs:
            if g is not None:
                ts.append(x0 + marks); vs.append(held_clean(src, x_, d, ks, key, dc, g[key][0], g[key][1]))
        kt = np.concatenate(ts); kx = np.concatenate(vs); k = np.isfinite(kx) & (kt <= t0 + 86400)
        if src.ref_first is not None:
            k &= kt >= src.ref_first
        cur = CV.clean(pick(today[key][0]), pick(today[key][1]), dc); o, why = CV.rolling(cur, t0, kt[k], kx[k], w, minutes=ks); w_ = np.array(why, dtype=object)
        for c, kind in XC.ROLL_FIELDS:
            lab = 'xr_%s_%s' % (t, c)
            res[lab] = (w_, np.where(w_ == '', 'NO_REASON', '')) if c == 'reason' else (o[c], np.where(np.isfinite(o[c]), '', np.where(w_ == '', 'NO_VALUE', w_)))
    return res


def x_fig(src, d):
    """the V1.5 figures of one day, every (metric, part, window) they read"""
    k = ('x_fig', d)
    if k not in src.cache:
        if src.roster(d) is None:
            src.cache[k] = None
        else:
            r = fam_metrics13(src, d); get = lambda lab: r[lab][0]; want = {(m, p, w) for m, p, w in XC.CURVES} | {(m, 'size', w) for m, w in XC.ROLLS}
            src.cache[k] = {XC.tag(m, p, w): XC.figure(m, p, w, get) for m, p, w in want}
            if d != src.building:
                src.cache.pop(('x_res', d), None)
    return src.cache[k]


def fam_metrics13(src, d):
    """STRATEGY's V1.3 and V1.4 readings, kept for the V1.5 figures of the same day"""
    k = ('x_res', d)
    if k not in src.cache:
        src.cache[k] = metrics13_day(src, d)
    return src.cache[k]


def metrics13_day(src, d):
    """STRATEGY's V1.3 and V1.4 metrics (ctxp_metrics13_v1): numbers and counts at every minute"""
    coins = sorted(src.roster(d)); days = day_range(day_add(d, -M13.BACK_DAYS), d); j0 = (len(days) - 1) * M
    a = {x: w_line(src, y, coins, days) for x, y in (('mid', 'MID'), ('cost', 'COST'), ('top', 'TOP'), ('buy', 'BUY'), ('sell', 'SELL'), ('imb', 'IMB'), ('prem', 'PREM'), ('fund', 'FUND'), ('q', 'Q'), ('v', 'V'), ('lu', 'LU'), ('su', 'SU'))}
    a['mid'] = np.where(a['mid'] > 0, a['mid'], np.nan); a['btc'] = coins.index('BTC') if 'BTC' in coins else None; return metrics13_res(M13.day(a, coins, j0))


def metrics13_res(out):
    res = {}
    for n in REG.NAMES:
        if n['family'] == 'metrics13':
            v = out[n['label']]; res[n['label']] = (v, np.where(np.isfinite(v), '', 'UNDER_20' if n['label'].endswith('_value') else 'NO_VALUE'))
    return res


def w_stats(out, words, prefix, w, R, K, raw, coins):
    """one volatility or depth window: the summary of the ratio, the count, the raw trimmed size"""
    WN.summarize(prefix, w, R, coins, 6, out, words)
    out[WN.label(prefix, w, 'n_cond')] = (K == 1).sum(0).astype(float); out[WN.label(prefix, w, 'n_cond_elig')] = (K >= 0).sum(0).astype(float)
    tmp, tw = {}, {}; WN.summarize('raw', w, raw, coins, 6, tmp, tw); out[WN.label(prefix, w, 'raw_trim')] = tmp[WN.label('raw', w, 'trim3_mean')]


def market_word(lab, out, k):
    """why this cell is empty, in the order: no value to read, too few coins, no reference yet"""
    if lab == 'mr_spread_wider_median':
        return 'NO_WIDER_COIN'
    if lab.endswith('_magnitude'):
        b = out[lab[:-len('magnitude')] + 'bp'][k]
        return 'NO_VALUE' if b != b else 'ZERO_RECORDED' if b == 0 else 'NO_REFERENCE'
    if lab.endswith(('_ref_median', '_earliest', '_latest', '_zero_share')) or lab.startswith('mr_prior_') and lab.endswith('_median'):
        return 'NO_REFERENCE'
    if lab.startswith('mr_prior_') or lab == 'mr_btc_24h' or lab.endswith(('_bp', '_below', '_equal', '_above')):
        return 'NO_VALUE'
    return 'UNDER_20'


# a new metric family: one function here, its rows in ctxp_registry_v1, its cards. Nothing else changes.
FAMILIES = {'roster': fam_roster, 'trend': fam_trend, 'btcvol': fam_btcvol, 'btcroll': fam_btcroll, 'liq5': fam_liq5, 'book5': fam_book5, 'oi': fam_oi, 'oiage': fam_oiage, 'coinage': fam_coinage, 'b15': fam_b15, 'holes': fam_holes, 'market': fam_market, 'windows': fam_windows, 'curves': fam_curves, 'metrics13': fam_metrics13, 'xcurves': fam_xcurves, 'coin': fam_coin,}


def compute_day(src, d, families=None):
    """{label: (values (1440,), reasons (1440,) of words, '' on a value)} for day d, the named families or all; None when the day holds no roster (a day not built)"""
    if src.roster(d) is None:
        return None
    out = {}; src.building = d
    for name in (families or FAMILIES):
        out.update(FAMILIES[name](src, d))
    return out


_DAY_LISTS = {}


def day_lists(day, d0, n, step):
    """the columns every row of a day shares, one list each: at 1,440 minutes a code a coin, copies would cost gigabytes"""
    k = (int(day), n)
    if k not in _DAY_LISTS:
        _DAY_LISTS.clear(); _DAY_LISTS[k] = ([d0 + i * step * US for i in range(n)], [int(day)] * n, [None] * n, [0] * n)
    return _DAY_LISTS[k]


def rows_of(values, reasons, kind, day, step=60):
    """the writer's ROWS of one MARKET code: 1,440 rows, as_of = known_at = the minute end (an empty row too)"""
    d0 = int(datetime.datetime.strptime(str(day), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US
    n = M * 60 // step; t, days_, nulls, zeros = day_lists(day, d0, n, step)
    if kind == 'word':
        have = [v != '' for v in values]
        return {'day': days_, 'as_of_us': t, 'known_at_us': t, 'value_kind': [3 if h else 0 for h in have], 'value_bits': nulls,
                'value_txt': [str(v) if h else None for v, h in zip(values, have)], 'empty_reason': [None if h else str(r) for r, h in zip(reasons, have)], 'stale': zeros}
    vk = 2 if kind == 'whole' else 1
    fin = np.isfinite(values)
    bits = [struct.unpack('<Q', struct.pack('<d', float(v)))[0] if f else None for v, f in zip(values, fin)]
    return {'day': days_, 'as_of_us': t, 'known_at_us': t, 'value_kind': [vk if f else 0 for f in fin], 'value_bits': bits,
            'value_txt': nulls, 'empty_reason': [None if f else str(r) for r, f in zip(reasons, fin)], 'stale': zeros}


def code_sha16():
    h = hashlib.sha256()
    for m in (K, REG, MR, WN, CV, M13, XC, CN, sys.modules[__name__]):
        with open(os.path.abspath(m.__file__), 'rb') as f:
            h.update(f.read())
    return h.hexdigest()[:16]


def write_day(W, root, day, res, names, parts_read, sha, coin_names=None):
    missing = [n['label'] for n in names if n['label'] not in res]
    if missing:
        raise Refusal('computed no value for %s' % ', '.join(missing))
    sources = {'%s@%s' % (p, dd): s for (p, dd), s in sorted(parts_read.items()) if isinstance(s, str) and len(s) == 16}
    for part in sorted({n['part'] for n in names}):
        these = [n for n in names if n['part'] == part]
        if these[0]['family'] in ('coin', 'coinage'):
            coins = coin_names
            codes = {n['code']: {'step': 60, 'kind': 'WORD' if n['kind'] == 'word' else 'NUMBER', 'rows': {c: rows_of(res[n['label']][0][i], res[n['label']][1][i], n['kind'], day) for i, c in enumerate(coins)}} for n in these}
        else:
            coins = ['MARKET']
            codes = {n['code']: {'step': 60, 'kind': 'WORD' if n['kind'] == 'word' else 'NUMBER', 'rows': {'MARKET': rows_of(res[n['label']][0], res[n['label']][1], n['kind'], day)}} for n in these}
        W.write_part(root, int(day), part, codes, coins, catalog=REG.catalog(), sources=sources,
                     seal=json.dumps({'producer': REG.PRODUCERS[part], 'code_sha16': sha, 'names': [n['code'] for n in these]}, sort_keys=True))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0]); s = p.add_subparsers(dest='cmd', required=True)
    b = s.add_parser('build')
    b.add_argument('--lab-days', required=True); b.add_argument('--lab3-code', required=True); b.add_argument('--out-root', required=True)
    b.add_argument('--first', required=True); b.add_argument('--last', required=True); b.add_argument('--metric', nargs='*', default=[]); b.add_argument('--log-dir', default=None)
    b.add_argument('--ref-first', type=int, default=None, help='read no market reference before this second: only to compare with a run whose grid began there; never for a store others read')
    b.add_argument('--carry-json', default=None, help='coin: first known values before --first, for a parallel chunk')
    b.add_argument('--redo-stale', action='store_true', help='only days whose inputs changed; the writer moves the old part aside, never deletes')
    t = s.add_parser('stale'); t.add_argument('--lab-days', required=True); t.add_argument('--lab3-code', required=True); t.add_argument('--store', required=True); t.add_argument('--first', required=True); t.add_argument('--last', required=True)
    a = p.parse_args(argv)
    if a.cmd == 'stale':
        sys.path.append(a.lab3_code)
        from lab3 import days as LD
        got = stale_days(LD.Days(a.lab_days, 'build'), LD.Days(a.store, 'build'), day_range(valid_day(a.first), valid_day(a.last)))
        for d, why in sorted(got.items()):
            print('STALE %d %d inputs: %s' % (d, len(why), ', '.join(why[:6])))
        print('STALE DAYS %d' % len(got))
        return 0
    try:
        first, last = valid_day(a.first), valid_day(a.last)
        if first > last:
            raise Refusal('INVALID_RANGE %d after %d' % (first, last))
        try:
            names = REG.select(a.metric)
        except ValueError as ex:
            raise Refusal(str(ex))
        if os.path.realpath(a.out_root).startswith(os.path.realpath(a.lab_days) + os.sep) or os.path.realpath(a.out_root) == os.path.realpath(a.lab_days):
            raise Refusal('OUT_INSIDE_INPUT %s' % a.out_root)
        for d in day_range(first, last):
            for part in sorted({n['part'] for n in names}):
                if not a.redo_stale and os.path.isdir(os.path.join(a.out_root, 'day=%d' % d, part)):
                    raise Refusal('OUTPUT_EXISTS %s day=%d %s' % (a.out_root, d, part))
        if not os.path.isdir(a.lab_days):
            raise Refusal('NO_INPUT_ROOT %s' % a.lab_days)
    except Refusal as ex:
        print('REFUSED %s' % ex); return 2
    sys.path.append(a.lab3_code)
    from lab3 import days as LD, write as W
    src = Source(LD.Days(a.lab_days, 'build'), LD.NotBuilt, a.ref_first); src.carry_json = a.carry_json; sha = code_sha16(); src.out_days = LD.Days(a.out_root, 'build') if os.path.isdir(a.out_root) else None
    log_dir = a.log_dir or a.out_root; os.makedirs(log_dir, exist_ok=True)
    log = open(os.path.join(log_dir, 'DAY_LOG.tsv'), 'x')
    log.write('day\tstatus\tread_compute_s\twrite_s\trss_mb\tempty_counts\n')
    not_built = []; rc = 0; n_built = 0; families = sorted({n['family'] for n in names})
    todo = day_range(first, last)
    if a.redo_stale:
        got = stale_days(src.rd, LD.Days(a.out_root, 'build'), todo); todo = sorted(got)
        print('REDO %d stale days: %s' % (len(todo), ','.join(map(str, todo))))
    for d in todo:
        t0 = time.time(); src.parts_read = {}; src.building = d
        try:
            res = compute_day(src, d, families)
            t1 = time.time()
            if res is None:
                not_built.append(d); log.write('%d\tNOT_BUILT\t\t\t\t\n' % d); log.flush(); continue
            write_day(W, a.out_root, d, res, names, src.parts_read, sha, coin_list(src, d) if any(n['family'] in ('coin', 'coinage') for n in names) else None)
        except Exception as ex:
            print('FAILED %d %s: %s' % (d, type(ex).__name__, ex)); log.write('%d\tFAILED\t\t\t\t%s\n' % (d, type(ex).__name__)); rc = 3; break
        t2 = time.time(); n_built += 1
        cnt = {}
        for n in names:
            w, c = np.unique(np.asarray(res[n['label']][1]).astype(str), return_counts=True)
            for ww, cc in zip(w, c):
                if ww:
                    cnt['%s:%s' % (n['label'], ww)] = int(cc)
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
        log.write('%d\tOK\t%.3f\t%.3f\t%.0f\t%s\n' % (d, t1 - t0, t2 - t1, rss, json.dumps(cnt, sort_keys=True))); log.flush()
        src.forget_before(d)
        if n_built % 15 == 0:                                             # lab3.days keeps every index it opens; a long run starts a fresh reader, values unchanged
            src.rd = LD.Days(a.lab_days, 'build')
    log.close()
    print('CTXP DONE rc %d | days %d..%d | names %d | not built: %s | code %s' % (rc, first, last, len(names), ','.join(map(str, not_built)) or 'none', sha))
    return rc


if __name__ == '__main__':
    sys.exit(main())
