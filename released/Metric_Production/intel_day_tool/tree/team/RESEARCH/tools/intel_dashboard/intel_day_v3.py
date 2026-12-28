#!/usr/bin/env python3
"""intel_day V3 (QUANT 2026-10-28; INTEL_V4_REVIEW_AND_DESIGN.md, ARCHITECTURE_INTEL_DAY_V3.md): intel_day V2's readings (imported, never
re-made) plus what the V4 market and coin pages need: price, day range, hourly closes, move vs BTC, OI in dollars and the OI/price
quadrant, funding annualised (Binance and Hyperliquid) and its state against the base rate, activity against the last 14 days, cost flag
by an absolute level, news of the day per coin and market (news_class live store), the calendar ahead, and a verdict line per market
and per coin. Every rule, threshold and word lives in the settings. Only reads and the named arithmetic of the settings.
  python3 -B intel_day_v3.py run --day D --settings settings/intel_day_v3.json [--out-dir X] [--rebuild]"""
import argparse, copy, datetime, glob, hashlib, html, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import intel_day_v2 as V2  # noqa: E402

Refused = V2.Refused
MISSING = V2.MISSING


# ---------- pure parts ----------
def hour_closes(a, hours=24):
    """the last present value of each UTC hour (steps split evenly); an hour with none -> None"""
    if a.size % hours:
        raise Refused('%d steps do not split into %d hours' % (a.size, hours))
    out = []
    for h in a.reshape(hours, -1):
        idx = np.flatnonzero(~np.isnan(h))
        out.append(float(h[idx[-1]]) if idx.size else None)
    return out


def hour_candles(a, hours=24):
    """hourly open, high, low, close from a row of minute prices (steps split evenly): [[o, h, l, c] or None] per UTC hour; the
    open is the first present price of the hour, the close the last (as hour_closes), an hour with no price -> None"""
    if a.size % hours:
        raise Refused('%d steps do not split into %d hours' % (a.size, hours))
    out = []
    for h in a.reshape(hours, -1):
        idx = np.flatnonzero(~np.isnan(h))
        out.append([float(h[idx[0]]), float(np.nanmax(h)), float(np.nanmin(h)), float(h[idx[-1]])] if idx.size else None)
    return out


def window_sum(a, step_s, window_s):
    """the day's total of a reading that holds the last window_s seconds at every step_s point (t_k = D 00:00 + step x k): only the
    points k = w, 2w, ... (w = window / step) so no second is counted twice; k = 0 (the window before midnight) is left out.
    All points empty -> None, never 0."""
    if window_s % step_s:
        raise Refused('window %s s is not a whole number of %s s steps' % (window_s, step_s))
    w = int(window_s // step_s)
    v = a[w::w]
    return None if v.size == 0 or np.all(np.isnan(v)) else float(np.nansum(v))


def first_present(a):
    idx = np.flatnonzero(~np.isnan(a))
    return (None, None) if idx.size == 0 else (float(a[idx[0]]), int(idx[0]))


def extreme(a, how, step_min=1):
    """(value, minute) of the day's max or min; ties: the first; all empty -> (None, None)"""
    if np.all(np.isnan(a)):
        return None, None
    k = int(np.nanargmax(a) if how == 'max' else np.nanargmin(a))
    return float(a[k]), int(k * step_min)


def vwap_minutes(px, usd):
    """dollar-weighted average of the minute prices (an approximation of VWAP from minute data: sum(p x $) / sum($))"""
    ok = ~np.isnan(px) & ~np.isnan(usd) & (usd > 0)
    return None if not ok.any() else float(np.sum(px[ok] * usd[ok]) / np.sum(usd[ok]))


def session_returns(day_open, closes, sessions):
    """{session: return} from the hourly closes; a session from hour a to hour b runs from the close of hour a-1 (the day open for a
    = 0) to the close of hour b-1; a missing end -> None"""
    out = {}
    for sname, a, b in sessions:
        start = day_open if a == 0 else (closes[a - 1] if closes else None)
        end = closes[b - 1] if closes else None
        out[sname] = None if start is None or end is None or start == 0 else float(end / start - 1)
    return out


def funding_paid(rate_h, oi_h, px_h):
    """estimated $ paid by longs to shorts over the day (minus: shorts paid): sum over hours of rate per hour x OI coins x price at
    the hour's close; None when no hour has all three"""
    if not rate_h or not oi_h or not px_h:
        return None
    xs = [r * o * p for r, o, p in zip(rate_h, oi_h, px_h) if r is not None and o is not None and p is not None]
    return float(sum(xs)) if xs else None


def _median(xs):
    return V2._median(xs)


def _share(x, y):
    return None if x is None or y is None or x + y <= 0 else float(x / (x + y))


def quadrant(ret, oi, Q):
    """who drives the move: price change sign x OI change sign, with dead bands from settings"""
    if ret is None or oi is None:
        return None
    if abs(ret) < Q['ret_dead'] or abs(oi) < Q['oi_dead']:
        return Q['words']['FLAT']
    if ret > 0:
        return Q['words']['UP_OI_UP'] if oi > 0 else Q['words']['UP_OI_DOWN']
    return Q['words']['DOWN_OI_UP'] if oi > 0 else Q['words']['DOWN_OI_DOWN']


def fund_state(per_hour, F):
    if per_hour is None:
        return None
    if per_hour > F['base_per_hour'] + F['tol_per_hour']:
        return F['words']['ABOVE']
    if per_hour < F['base_per_hour'] - F['tol_per_hour']:
        return F['words']['BELOW']
    return F['words']['BASE']


def activity_ratio(today, history, min_days):
    xs = sorted(x for x in history if x is not None and x > 0)
    if today is None or len(xs) < min_days:
        return None
    n = len(xs); med = xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2
    return float(today / med)


def range_pos(dist_high_pct, dist_low_pct):
    """0 = closed at the day's low, 1 = at the day's high (C11 S01 under the high, S02 above the low)"""
    if dist_high_pct is None or dist_low_pct is None:
        return None
    h, l = abs(dist_high_pct), abs(dist_low_pct)                       # the sign convention of C11 is not trusted: distances only
    return None if h + l <= 0 else float(l / (h + l))


def pick_news(rows, coin, N, levels=None, exclude=None, panel=None):
    """the day's items of one coin (or MARKET), most important first: level (P1 first), then trust (A first), then more sources,
    then the newest; a url seen twice is kept once; sources in exclude_sources are left out; titles unescaped (&#8211; -> en dash).
    panel (market panels): {coins, levels, streams, sources (allow list), use_trust}: only those streams and sources; trust not used
    when use_trust is false (on the market feed trust A = exchange notices, not the story of the day)"""
    if panel:
        coin, levels, exclude = panel['coins'], panel['levels'], []
    lv = levels or N['levels']
    rank = {x: i for i, x in enumerate(lv)}; trank = {x: i for i, x in enumerate(N['trust_order'])}
    bad = set(N.get('exclude_sources', []) if exclude is None else exclude)
    want = {coin} if isinstance(coin, str) else set(coin)
    xs = [r for r in rows if r.get('coin') in want and r.get('level') in rank and r.get('source') not in bad]
    if panel:
        xs = [r for r in xs if r.get('stream') in panel['streams'] and r.get('source') in panel['sources']]
    ut = not panel or panel.get('use_trust', True)
    seen = set(); out = []
    key = lambda r: (rank[r['level']], trank.get(r.get('trust'), len(trank)) if ut else 0, -int(r.get('n_sources') or 1),
                     -int(r.get('known_at_utc') or 0), r.get('url') or '')
    for r in sorted(xs, key=key):
        cid = r.get('cluster_id') or r.get('url') or r.get('title')
        if cid in seen:
            continue
        seen.add(cid)
        it = {k: r.get(k) for k in ('coin', 'level', 'source', 'trust', 'url', 'known_at_utc', 'n_sources', 'stream')}
        it['title'] = html.unescape(r.get('title') or '')
        out.append(it)
    return {'count': len(out), 'items': out[:N['top']]}


def _v(cell):
    return None if cell is None else cell.get('value')


def _pct(x, signed=True):
    if x is None:
        return 'no data'
    if signed and abs(x) < 0.0005:                                      # never "-0.0%"
        return '0.0%'
    return ('%+.1f%%' if signed else '%.0f%%') % (100 * x)


def _usd(x):
    if x is None:
        return 'no data'
    if abs(x) >= 1e9:
        return '$%.2fB' % (x / 1e9)
    return '$%.1fM' % (x / 1e6) if abs(x) >= 1e6 else '$%.0fk' % (x / 1e3)


def band_tail(word):
    """a band word read as low / normal / high (top or bottom 10 percent of its own 14 days, settings-free by construction)"""
    if not word:
        return None
    w = word.split(',')[0].strip()
    if w.startswith('top') or w in ('90 to 95%', '95 to 99%', '99 to 99.9%'):
        return 'high'
    if w.startswith('bottom') or w in ('0.1 to 1%', '1 to 5%', '5 to 10%'):
        return 'low'
    return 'normal'


def band_text(name, word):
    """'<name> <band> of its 14 days'; a ', minus' band (a negative value ranked among the coin's own negative values by size,
    pct_rule_v2) reads '<name> <band> of its negative values (14 days)'"""
    w = (word or '').split(',')[0].strip()
    if ', minus' in (word or ''):
        return '%s %s of its negative values (14 days)' % (name, w)
    return '%s %s of its 14 days' % (name, w)


# ---------- the source: lab_days, with live parts first (the HL live edition) ----------
class LiveOverlaySource:
    """V2's LabSource (lab_days through the ONE reader) with one change: a reading whose code starts with a prefix in
    S['v3']['live_overlay']['part_prefixes'] is read from the LIVE store (S['v3']['live_overlay']['root'], hl_live_day_v1) when that
    store holds the part for that day; else from lab_days as before. Same interface: coins, read, band, input_shas, rd."""

    def __init__(self, S, base=None, Days=None):
        self.S = S; self.base = base if base is not None else V2.LabSource(S); self.rd = self.base.rd
        O = S.get('v3', {}).get('live_overlay') or {}
        self.root = O.get('root'); self.prefixes = tuple(O.get('part_prefixes') or ())
        self.live = None; self.from_live = {}
        if self.root and self.prefixes and os.path.isdir(self.root):
            self.live = (Days or V2.DY.Days)(self.root, S.get('purpose', 'live'))

    def coins(self, day):
        return self.base.coins(day)

    def band(self, code, day, coins):
        return self.base.band(code, day, coins)

    def live_part(self, code, day):
        if self.live is None or not code.startswith(self.prefixes):
            return None
        part = '.'.join(code.split('.')[:2])
        return part if os.path.isfile(os.path.join(self.root, 'day=%s' % day, part, 'index.json')) else None

    def read(self, code, day, coins):
        part = self.live_part(code, day)
        if part is None:
            return self.base.read(code, day, coins)
        a = self.live.read(code, 'v', [str(day)], coins)[0]
        self.from_live.setdefault(str(day), {})[code] = part
        return a

    def input_shas(self, day):
        out = dict(self.base.input_shas(day))
        for code, part in sorted(self.from_live.get(str(day), {}).items()):
            out['live:' + part] = V2._file_sha16(os.path.join(self.root, 'day=%s' % day, part, 'index.json'))
        return out


# ---------- enrich one built day ----------
def enrich(base, S, history, news_rows, calendar, hours_by_coin, day_end_us):
    """base: intel_day V2's body; history: {coin: [TRADES of previous days]}; news_rows: the day's news items; calendar: {'macro':[],
    'crypto':[]}; hours_by_coin: {reading: {coin: [24]}}. Returns the V3 body (base kept, new keys added)."""
    X = S['v3']; body = copy.deepcopy(base); coins = body['coins']
    btc_ret = _v(coins.get('BTC', {}).get('RET'))
    for name, per in hours_by_coin.items():
        for c in coins:
            hs = per.get(c)
            coins[c][name] = {'value': hs, 'unit': S['v3']['hour_readings'][name]['unit'],
                              'reason': None if hs and any(x is not None for x in hs) else 'NO_VALUE'}
            if coins[c][name]['reason']:
                coins[c][name]['value'] = None
    for c, r in coins.items():
        ret, oi, price = _v(r.get('RET')), _v(r.get('OI_CHG')), _v(r.get('PRICE'))
        d = {}
        d['VS_BTC'] = None if ret is None or btc_ret is None or c == 'BTC' else ret - btc_ret
        oil = _v(r.get('OI_LAST'))
        d['OI_USD'] = None if oil is None or price is None else oil * price
        d['QUADRANT'] = quadrant(ret, oi, X['quadrant'])
        fb, fh = _v(r.get('FUND_BN')), _v(r.get('FUND_HL'))
        d['FUND_ANN_BN'] = None if fb is None else fb * 24 * 365
        d['FUND_ANN_HL'] = None if fh is None else fh * 24 * 365
        d['FUND_STATE'] = fund_state(fb, X['funding'])
        d['ACTIVITY'] = activity_ratio(_v(r.get(X['activity_reading'])), history.get(c, []), X['activity_min_days'])
        cost = _v(r.get(X['cost_reading']))
        d['COST_FLAG'] = None if cost is None else ('HIGH' if cost > X['cost_flag_bps'] else 'OK')
        d['RANGE_POS'] = range_pos(_v(r.get('DIST_HIGH')), _v(r.get('DIST_LOW')))
        closes = _v(r.get('PRICE_H'))
        first = next((x for x in closes or [] if x is not None), None)
        d['PATH'] = None if not closes or not first else [None if x is None else x / first - 1 for x in closes]
        F = X.get('flow')
        if F:
            b_, s_ = _v(r.get(F['buy'])), _v(r.get(F['sell']))
            d['NET_TAKER'] = None if b_ is None or s_ is None else b_ - s_
            d['NET_TAKER_SHARE'] = None if d['NET_TAKER'] is None or b_ + s_ <= 0 else d['NET_TAKER'] / (b_ + s_)
            bh, sh = _v(r.get(F['buy_h'])), _v(r.get(F['sell_h']))
            if bh and sh:
                nh = [None if x is None or y is None else x - y for x, y in zip(bh, sh)]
                run, cv = 0.0, []
                for x in nh:
                    run = run + x if x is not None else run
                    cv.append(None if x is None else run)
                d['NET_TAKER_H'], d['CVD_H'] = nh, cv
            else:
                d['NET_TAKER_H'] = d['CVD_H'] = None
        LD = X.get('ladder')
        if LD:
            down = [_v(r.get(k)) for k in LD['down']]; up = [_v(r.get(k)) for k in LD['up']]
            oiu = d.get('OI_USD')
            d['LADDER'] = {'pct': LD['pct'], 'down_usd': down, 'up_usd': up,
                           'down_share_oi': [None if x is None or not oiu else x / oiu for x in down],
                           'up_share_oi': [None if x is None or not oiu else x / oiu for x in up]}
            hd = [_v(r.get(k)) for k in LD.get('down_h', [])]; hu = [_v(r.get(k)) for k in LD.get('up_h', [])]
            d['LADDER_H'] = {'pct': LD['pct'], 'down': hd, 'up': hu} if any(hd) or any(hu) else None
        fg = _v(r.get('FUND_GAP'))
        d['FUND_GAP_ANN'] = None if fg is None else fg * 24 * 365
        un = []
        for name in sorted(r):
            cell = r[name]
            if isinstance(cell, dict) and cell.get('band_word') and band_tail(cell['band_word']) != 'normal':
                if name == X['cost_reading'] and d['COST_FLAG'] == 'OK':
                    continue                                            # a cheap cost in its own top band is not news to a trader
                un.append({'reading': name, 'band_word': cell['band_word'], 'tail': band_tail(cell['band_word'])})
        d['UNUSUAL'] = un
        r['derived'] = d
        N = X['news']; ns = N['notice_sources']
        r['news'] = pick_news(news_rows, c, N, exclude=list(N.get('exclude_sources', [])) + ns)
        r['notices'] = pick_news([x for x in news_rows if x.get('source') in ns], c, N)   # exchange notices (maintenance, deposits, listings) apart
        r['verdict'] = verdict_coin(c, r, X)
    # market
    m = body['market']
    rets = {c: _v(coins[c].get('RET')) for c in coins}
    valid = [(c, x) for c, x in rets.items() if x is not None]
    L = X['lists_n']
    m['TOP_UP'] = [c for c, _ in sorted(valid, key=lambda t: (-t[1], t[0]))[:L]]
    m['TOP_DOWN'] = [c for c, _ in sorted(valid, key=lambda t: (t[1], t[0]))[:L]]
    vb = [(c, coins[c]['derived']['VS_BTC']) for c in coins if coins[c]['derived']['VS_BTC'] is not None]
    m['VS_BTC_BEST'] = [c for c, _ in sorted(vb, key=lambda t: (-t[1], t[0]))[:L]]
    m['VS_BTC_WORST'] = [c for c, _ in sorted(vb, key=lambda t: (t[1], t[0]))[:L]]
    lev = [(c, abs(_v(coins[c].get('OI_CHG')) or 0)) for c in coins if coins[c]['derived']['QUADRANT'] in
           (X['quadrant']['words']['UP_OI_UP'], X['quadrant']['words']['DOWN_OI_UP'])]
    m['LEVERAGE_BUILDING'] = [c for c, _ in sorted(lev, key=lambda t: (-t[1], t[0]))[:L]]
    liq = [(c, (_v(coins[c].get('LIQ_LONG')) or 0) + (_v(coins[c].get('LIQ_SHORT')) or 0)) for c in coins]
    m['MOST_LIQUIDATED'] = [c for c, s in sorted(liq, key=lambda t: (-t[1], t[0]))[:L] if s > 0]
    nw = [(c, coins[c]['news']['count']) for c in coins if coins[c]['news']['count']]
    m['MOST_NEWS'] = [c for c, _ in sorted(nw, key=lambda t: (-t[1], t[0]))[:L]]
    qc = {}
    for c in coins:
        q = coins[c]['derived']['QUADRANT']
        if q:
            qc[q] = qc.get(q, 0) + 1
    m['QUADRANT_COUNTS'] = dict(sorted(qc.items()))
    fs = {}
    for c in coins:
        f = coins[c]['derived']['FUND_STATE']
        if f:
            fs[f] = fs.get(f, 0) + 1
    m['FUND_STATE_COUNTS'] = dict(sorted(fs.items()))
    paths = [coins[c]['derived']['PATH'] for c in coins if coins[c]['derived']['PATH']]
    m['PATH_MEDIAN'] = [V2._median(p[h] for p in paths) for h in range(24)] if paths else None
    for k in ('BTC', 'ETH'):
        m['PRICE_' + k] = _v(coins.get(k, {}).get('PRICE')); m['RET_' + k] = _v(coins.get(k, {}).get('RET'))
    vols = [band_tail(coins[c].get('VOL', {}).get('band_word')) for c in coins]
    m['VOL_HIGH_COINS'] = sum(1 for v in vols if v == 'high'); m['VOL_LOW_COINS'] = sum(1 for v in vols if v == 'low')
    NM = X['news']
    body['news_market'] = pick_news(news_rows, None, NM, panel=NM['market_panel'])
    body['news_macro'] = pick_news(news_rows, None, NM, panel=NM['macro_panel'])
    lt = []
    for h in range(24):
        xs = []
        for c in coins:
            a = (_v(coins[c].get('LIQ_LONG_H')) or [None] * 24)[h]; b = (_v(coins[c].get('LIQ_SHORT_H')) or [None] * 24)[h]
            if (a or 0) + (b or 0) > 0:
                xs.append((c, (a or 0) + (b or 0)))
        lt.append([{'coin': c, 'usd': u} for c, u in sorted(xs, key=lambda t: (-t[1], t[0]))[:X['liq_top_per_hour']]])
    m['LIQ_TOP_H'] = lt
    hz = day_end_us + int(X['calendar_horizon_days'] * 86400 * 1e6)
    ahead = [e for k in ('macro', 'crypto') for e in (calendar or {}).get(k, []) if day_end_us <= int(e.get('time_utc') or 0) < hz]
    body['calendar'] = [{k: e.get(k) for k in ('name', 'time_utc', 'impact', 'coin', 'source', 'trust', 'status')}
                        for e in sorted(ahead, key=lambda e: (int(e['time_utc']), e.get('name') or ''))[:X['calendar_n']]]
    if X.get('flow'):
        xs = [coins[c]['derived'].get('NET_TAKER') for c in coins]
        xs = [x for x in xs if x is not None]
        m['NET_TAKER'] = {'value': float(sum(xs)) if xs else None, 'how': 'sum of coins (taker bought minus sold, Binance)'}
        hs = [coins[c]['derived'].get('NET_TAKER_H') for c in coins if coins[c]['derived'].get('NET_TAKER_H')]
        nh = [None if all(h[i] is None for h in hs) else float(sum(h[i] for h in hs if h[i] is not None)) for i in range(24)] if hs else None
        m['NET_TAKER_H'] = nh
        if nh:
            run, cv = 0.0, []
            for x in nh:
                run = run + x if x is not None else run
                cv.append(None if x is None else run)
            m['CVD_H'] = cv
        else:
            m['CVD_H'] = None
        sh = [(c, coins[c]['derived'].get('NET_TAKER_SHARE')) for c in coins if coins[c]['derived'].get('NET_TAKER_SHARE') is not None]
        m['TAKERS_BUYING'] = [c for c, v in sorted(sh, key=lambda t: (-t[1], t[0]))[:L] if v > 0]
        m['TAKERS_SELLING'] = [c for c, v in sorted(sh, key=lambda t: (t[1], t[0]))[:L] if v < 0]
    if X.get('ladder'):
        k = len(X['ladder']['pct'])
        dn = [[(coins[c]['derived'].get('LADDER') or {}).get('down_usd', [None] * k)[i] for c in coins] for i in range(k)]
        upl = [[(coins[c]['derived'].get('LADDER') or {}).get('up_usd', [None] * k)[i] for c in coins] for i in range(k)]
        sm = lambda xs: (float(sum(x for x in xs if x is not None)) if any(x is not None for x in xs) else None)
        m['LADDER'] = {'pct': X['ladder']['pct'], 'down_usd': [sm(x) for x in dn], 'up_usd': [sm(x) for x in upl]}
        last = len(X['ladder']['pct']) - 1
        rd = [(c, (coins[c]['derived'].get('LADDER') or {}).get('down_share_oi', [None] * k)[last]) for c in coins]
        ru = [(c, (coins[c]['derived'].get('LADDER') or {}).get('up_share_oi', [None] * k)[last]) for c in coins]
        m['MOST_AT_RISK_DOWN'] = [c for c, v in sorted([t for t in rd if t[1] is not None], key=lambda t: (-t[1], t[0]))[:L]]
        m['MOST_AT_RISK_UP'] = [c for c, v in sorted([t for t in ru if t[1] is not None], key=lambda t: (-t[1], t[0]))[:L]]
    if X.get('premium'):
        pr = [(c, _v(coins[c].get(X['premium']))) for c in coins]
        pr = [t for t in pr if t[1] is not None]
        m['PREMIUM'] = {'value': V2._median(v for _, v in pr), 'how': 'median of coins (bp, perp over spot index)'}
        m['PREMIUM_HIGH'] = [c for c, _ in sorted(pr, key=lambda t: (-t[1], t[0]))[:L]]
        m['PREMIUM_LOW'] = [c for c, _ in sorted(pr, key=lambda t: (t[1], t[0]))[:L]]
    if X.get('hl'):
        hl_enrich(body, X)
    body['verdict'] = verdict_market(body, X)
    body['version'] = 'intel_day_v3'
    body['day_end_utc_us'] = day_end_us
    return body


def hl_enrich(body, X):
    """Hyperliquid: per coin shares and nets from its cells, market sums, medians and short lists (settings X['hl'])"""
    H = X['hl']; coins = body['coins']; m = body['market']; L = X['lists_n']
    for c, r in coins.items():
        g = lambda k: _v(r.get(k))
        d = r.setdefault('derived', {})
        d['HL_ACCTS_LONG_SHARE'] = _share(g('HL_LONG_ACCTS'), g('HL_SHORT_ACCTS'))
        ol, os_ = g('HL_OPEN_LONG'), g('HL_OPEN_SHORT')
        d['HL_NET_OPENED'] = None if ol is None or os_ is None else ol - os_
        tl = g('HL_TOP100_LONG'); al = d['HL_ACCTS_LONG_SHARE']
        d['HL_WHALES_VS_CROWD'] = None if tl is None or al is None else tl - al
    for name in H['sum_of']:
        xs = [_v(coins[c].get(name)) for c in coins]
        xs = [x for x in xs if x is not None]
        m[name] = {'value': float(sum(xs)) if xs else None, 'how': 'sum of coins'}
    for name in H['median_of']:
        m[name] = {'value': V2._median(coins[c]['derived'].get(name) for c in coins), 'how': 'median of coins'}
    def top(key, rev, src='derived'):
        xs = [(c, (coins[c]['derived'].get(key) if src == 'derived' else _v(coins[c].get(key)))) for c in coins]
        xs = [(c, x) for c, x in xs if x is not None]
        return [c for c, _ in sorted(xs, key=lambda t: ((-t[1] if rev else t[1]), t[0]))[:L]]
    m['HL_CROWD_LONG'] = top('HL_ACCTS_LONG_SHARE', True); m['HL_CROWD_SHORT'] = top('HL_ACCTS_LONG_SHARE', False)
    m['HL_WHALES_LONG'] = top('HL_TOP100_LONG', True, 'cell'); m['HL_WHALES_SHORT'] = top('HL_TOP100_LONG', False, 'cell')
    m['HL_WHALES_BUYING'] = top('HL_WHALE_NET', True, 'cell'); m['HL_WHALES_SELLING'] = top('HL_WHALE_NET', False, 'cell')
    m['HL_WHALES_BUYING'] = [c for c in m['HL_WHALES_BUYING'] if (_v(coins[c].get('HL_WHALE_NET')) or 0) > 0]
    m['HL_WHALES_SELLING'] = [c for c in m['HL_WHALES_SELLING'] if (_v(coins[c].get('HL_WHALE_NET')) or 0) < 0]
    for c, r in coins.items():
        r['verdict'] = verdict_coin(c, r, X)


def verdict_market(body, X):
    m = body['market']; W = X['verdict']
    ret, up = _v(m.get('RET')), _v(m.get('UP'))
    if ret is None:
        return 'No market reading for this day.'
    tone = W['up'] if ret > W['flat_abs'] else W['down'] if ret < -W['flat_abs'] else W['flat']
    breadth = W['broad'] if up is not None and (up >= W['broad_share'] or up <= 1 - W['broad_share']) else W['narrow']
    q = m.get('QUADRANT_COUNTS', {}); qw = X['quadrant']['words']
    flat = X['quadrant']['words']['FLAT']
    lead = ([k for k in sorted(q, key=lambda k: (-q[k], k)) if k != flat] or [None])[0] if q else None
    parts = ['%s day, %s: median coin %s, %s of coins up' % (tone, breadth, _pct(ret), _pct(up, False))]
    vh, vl = m.get('VOL_HIGH_COINS', 0), m.get('VOL_LOW_COINS', 0)
    if vh and vl:
        parts.append('volatility high on %d coins, low on %d' % (vh, vl))
    elif vh or vl:
        parts.append('volatility %s on %d coins' % ('high' if vh else 'low', vh or vl))
    else:
        parts.append('volatility normal on every coin')
    if lead:
        parts.append('%d of %d coins had no clear driver; among the rest, most: %s (%d)' % (q.get(flat, 0), sum(q.values()),
                                                                                          lead.lower().replace('_', ' '), q[lead]))
    secs = m.get('SECTORS') or []
    if len(secs) >= 2 and secs[0].get('ret_median') is not None and secs[-1].get('ret_median') is not None:
        parts.append('best sector %s (%s), worst %s (%s)' % (secs[0]['sector'], _pct(secs[0]['ret_median']), secs[-1]['sector'],
                                                             _pct(secs[-1]['ret_median'])))
    nt = _v(m.get('NET_TAKER'))
    if nt is not None:
        parts.append('takers %s %s more than they %s' % ('bought' if nt >= 0 else 'sold', _usd(abs(nt)), 'sold' if nt >= 0 else 'bought'))
    ll, ls = _v(m.get('LIQ_LONG')), _v(m.get('LIQ_SHORT'))
    if ll is not None and ls is not None:
        parts.append('%s were forced out most on Binance, sampled (%s vs %s)' % ('longs' if ll >= ls else 'shorts', _usd(max(ll, ls)), _usd(min(ll, ls))))
    if body.get('calendar'):
        e = body['calendar'][0]
        t = datetime.datetime.fromtimestamp(int(e['time_utc']) / 1e6, datetime.timezone.utc).strftime('%d %b %H:%M UTC')
        parts.append('next: %s, %s' % (e['name'], t))
    return '; '.join(parts) + '.'


def verdict_coin(c, r, X):
    W = X['verdict']; d = r['derived']; ret = _v(r.get('RET'))
    if ret is None:
        return '%s: no price reading for this day.' % c
    parts = ['%s %s' % (c, _pct(ret))]
    if d.get('VS_BTC') is not None:
        parts.append('%s vs BTC' % _pct(d['VS_BTC']))
    if d.get('QUADRANT'):
        parts.append(d['QUADRANT'].lower().replace('_', ' '))
    if d.get('NET_TAKER') is not None:
        parts.append('takers net %s %s' % ('buyers' if d['NET_TAKER'] >= 0 else 'sellers', _usd(abs(d['NET_TAKER']))))
    if d.get('MOVE_VS_USUAL') is not None and d['MOVE_VS_USUAL'] >= W.get('big_move', 9e9):
        parts.append('%.1fx its usual daily move' % d['MOVE_VS_USUAL'])
    if d.get('PRIOR_DAY') and d['PRIOR_DAY'] != X.get('context', {}).get('words', {}).get('INSIDE'):
        parts.append(d['PRIOR_DAY'].lower().replace('_', ' ').replace('yesterdays', "yesterday's"))
    if d.get('FUND_STATE') and d['FUND_STATE'] != X['funding']['words']['BASE']:
        t = 'funding at the close %s (%s a year)' % (d['FUND_STATE'].lower().replace('_', ' '), _pct(d['FUND_ANN_BN']))
        fp = d.get('FUNDING_PAID')
        if fp is not None and d.get('FUND_ANN_BN') is not None and abs(fp) >= 1000 and (fp > 0) != (d['FUND_ANN_BN'] > 0):
            t += ', but over the day %s paid %s %s' % ('longs' if fp > 0 else 'shorts', 'shorts' if fp > 0 else 'longs', _usd(abs(fp)))
        parts.append(t)
    vt = band_tail(r.get('VOL', {}).get('band_word'))
    if vt and vt != 'normal':
        parts.append('volatility %s for it' % vt)
    if d.get('ACTIVITY') is not None and (d['ACTIVITY'] >= W['activity_hot'] or d['ACTIVITY'] <= W['activity_cold']):
        parts.append('trading %.1fx its usual' % d['ACTIVITY'])
    al, tl = d.get('HL_ACCTS_LONG_SHARE'), _v(r.get('HL_TOP100_LONG'))
    if al is not None and tl is not None:
        parts.append('on Hyperliquid %s of accounts long, the 100 largest %s long' % (_pct(al, False), _pct(tl, False)))
    if r['news']['count']:
        parts.append('%d news item%s' % (r['news']['count'], '' if r['news']['count'] == 1 else 's'))
    return ', '.join(parts) + '.'


# ---------- readers of the two non-lab stores (news_class live day files, calendar state) ----------
def news_rows(root, day):
    rows = []
    for f in sorted(glob.glob(os.path.join(root, 'live', 'day=%d' % int(day), '*.jsonl'))):
        with open(f) as fh:
            for line in fh:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
    return rows


def history_sums(src, day, S, coins):
    """the day sums of the activity reading on each of the previous activity_days days, read from the lab (never recomputed, never
    from our own outputs); a locked day or a day whose part is not built is skipped"""
    X = S['v3']; code = S['readings'][X['activity_reading']]['code']
    d0 = datetime.date(int(str(day)[:4]), int(str(day)[4:6]), int(str(day)[6:]))
    hist = {c: [] for c in coins}; used = []
    for k in range(X['activity_days'], 0, -1):
        dd = int((d0 - datetime.timedelta(days=k)).strftime('%Y%m%d'))
        if V2._locked(dd, S):
            continue
        try:
            arr = src.read(code, dd, coins)
        except MISSING:
            continue
        used.append(dd)
        for i, c in enumerate(coins):
            hist[c].append(V2.day_sum(arr[i]))
    return hist, used


def day_end_us(day):
    d = datetime.datetime(int(str(day)[:4]), int(str(day)[4:6]), int(str(day)[6:]), tzinfo=datetime.timezone.utc)
    return int((d.timestamp() + 86400) * 1e6)


def build_day(src, day, S, news, calendar, steps=None, prev=None):
    """V2's build for the plain readings, then the hourly readings, the activity history and enrich"""
    body = V2.build_day(src, day, copy.deepcopy(S), steps=steps)
    hours = {}
    for name, r in S['v3']['hour_readings'].items():
        try:
            arr = src.read(r['code'], day, list(body['coins']))
            hours[name] = {c: hour_closes(arr[i]) for i, c in enumerate(body['coins'])}
        except MISSING:
            hours[name] = {}
    body['optional_missing'] = []
    for name, r in S['v3'].get('window_sums', {}).items():
        try:
            arr = src.read(r['code'], day, list(body['coins']))
            for i, c in enumerate(body['coins']):
                v = window_sum(arr[i], r['step_s'], r['window_s'])
                body['coins'][c][name] = {'value': v, 'unit': r['unit'], 'minute': None, 'reason': None if v is not None else 'NO_VALUE'}
        except MISSING:
            _missing(body, name, r, S)
    for name, r in S['v3'].get('optional_last', {}).items():
        try:
            arr = src.read(r['code'], day, list(body['coins']))
            n = arr.shape[1]
            for i, c in enumerate(body['coins']):
                v, mi = V2.last_present(arr[i], n)
                cell = {'value': None, 'unit': r['unit'], 'minute': mi, 'reason': None}
                if v is None:
                    cell['reason'] = 'NO_VALUE'
                elif 1440 - mi > max(S['max_age_min'], 1440 / n):
                    cell['reason'] = 'STALE'
                else:
                    cell['value'] = v
                body['coins'][c][name] = cell
        except MISSING:
            _missing(body, name, r, S)
    history, used = history_sums(src, day, S, list(body['coins']))
    body['activity_days_used'] = used
    ctx = context_gather(src, day, S, list(body['coins'])) if S['v3'].get('context') else None
    body = enrich(body, S, history, news, calendar, hours, day_end_us(day))
    if ctx is not None:
        context_enrich(body, ctx, S['v3'])
    if S['v3'].get('changes'):
        report_changes(body, prev, S['v3'])
    if S['v3'].get('watch'):
        worth_watching(body, S['v3'])
    return body


def context_gather(src, day, S, coins):
    """the raw inputs of the context panels (reads only): open, high, low, VWAP, worst liquidation minute, 30 days back"""
    C = S['v3']['context']; out = {c: {} for c in coins}; mk = {}
    def rd(code, d=day):
        try:
            return src.read(code, d, coins)
        except MISSING:
            return None
    px, hi, lo = rd(C['price']), rd(C['high']), rd(C['low'])
    bu, se = rd(C['buy']), rd(C['sell'])
    ll, ls = rd(C['liq_long_min']), rd(C['liq_short_min'])
    for i, c in enumerate(coins):
        o = out[c]
        o['open'] = first_present(px[i])[0] if px is not None else None
        o['high'], o['high_min'] = extreme(hi[i], 'max') if hi is not None else (None, None)
        o['low'], o['low_min'] = extreme(lo[i], 'min') if lo is not None else (None, None)
        o['vwap'] = vwap_minutes(px[i], bu[i] + se[i]) if px is not None and bu is not None and se is not None else None
        o['candles_h'] = hour_candles(px[i]) if px is not None else None
        if ll is not None and ls is not None:
            tot = np.where(np.isnan(ll[i]) & np.isnan(ls[i]), np.nan, np.nan_to_num(ll[i]) + np.nan_to_num(ls[i]))
            v, m = extreme(tot, 'max')
            o['worst_liq'] = None if v is None or v <= 0 else {'usd': v, 'minute': m, 'long': float(np.nan_to_num(ll[i][m])),
                                                                 'short': float(np.nan_to_num(ls[i][m]))}
        else:
            o['worst_liq'] = None
    if ll is not None and ls is not None:
        tot = np.nansum(np.nan_to_num(ll), axis=0) + np.nansum(np.nan_to_num(ls), axis=0)
        k = int(np.argmax(tot))
        rows = sorted(((-(float(np.nan_to_num(ll[i][k])) + float(np.nan_to_num(ls[i][k]))), c, i) for i, c in enumerate(coins)))[:3]
        mk['worst_liq'] = None if tot[k] <= 0 else {'usd': float(tot[k]), 'minute': k, 'top': [c for _, c, _ in rows],
                                                     'top_usd': [{'coin': c, 'usd': -u, 'long': float(np.nan_to_num(ll[i][k])),
                                                                  'short': float(np.nan_to_num(ls[i][k]))} for u, c, i in rows if -u > 0]}
    else:
        mk['worst_liq'] = None
    # the previous days: close, change and range, read from the lab (locked or not built days skipped)
    d0 = datetime.date(int(str(day)[:4]), int(str(day)[4:6]), int(str(day)[6:]))
    back = {c: [] for c in coins}; used = []
    for k in range(1, C['days_back'] + 1):
        dd = int((d0 - datetime.timedelta(days=k)).strftime('%Y%m%d'))
        if V2._locked(dd, S):
            continue
        a, h, l_ = rd(C['price'], dd), rd(C['high'], dd), rd(C['low'], dd)
        if a is None:
            continue
        used.append(dd)
        lq = None
        if k <= C['liq_days_back']:
            la, sa = rd(C['liq_long_day'], dd), rd(C['liq_short_day'], dd)
            if la is not None and sa is not None:
                lq = [V2.day_sum(la[i]) if not (np.all(np.isnan(la[i])) and np.all(np.isnan(sa[i])))
                      else None for i in range(len(coins))]
                lq = [None if x is None else x + (V2.day_sum(sa[i]) or 0) for i, x in enumerate(lq)]
        for i, c in enumerate(coins):
            cl = V2.last_present(a[i], a.shape[1])[0]; ch = V2.change_first_last(a[i])
            hv = extreme(h[i], 'max')[0] if h is not None else None; lv = extreme(l_[i], 'min')[0] if l_ is not None else None
            back[c].append({'k': k, 'close': cl, 'ret': ch, 'range': None if hv is None or not lv else hv / lv - 1,
                            'liq': None if lq is None else lq[i]})
    mk['days_back_used'] = used
    return {'coins': out, 'back': back, 'market': mk}


def context_enrich(body, ctx, X):
    """sessions, key levels, VWAP, is the move big, funding paid, worst liquidation minute, sectors (all from the gathered reads)"""
    C = X['context']; coins = body['coins']; m = body['market']; L = X['lists_n']
    sess = [(z['name'], z['from_h'], z['to_h']) for z in C['sessions']]
    for c, r in coins.items():
        d = r['derived']; g = ctx['coins'][c]; bk = ctx['back'][c]
        close, ret = _v(r.get('PRICE')), _v(r.get('RET'))
        d['DAY_OPEN'], d['DAY_HIGH'], d['DAY_LOW'] = g['open'], g['high'], g['low']
        d['PATH_OPEN'] = day_line(ret, g['open'], _v(r.get('PRICE_H')))
        d['DAY_HIGH_MIN'], d['DAY_LOW_MIN'] = g['high_min'], g['low_min']
        d['VWAP'] = g['vwap']
        d['VS_VWAP'] = None if g['vwap'] is None or close is None else close / g['vwap'] - 1
        d['SESSIONS'] = session_returns(g['open'], _v(r.get('PRICE_H')) or [], sess)
        dh, dl = _v(r.get('PRIOR_HIGH_DIST')), _v(r.get('PRIOR_LOW_DIST'))
        d['PRIOR_DAY'] = None if dh is None or dl is None else (C['words']['ABOVE'] if dh < 0 else C['words']['BELOW'] if dl < 0
                                                               else C['words']['INSIDE'])
        def back_close(k):
            x = next((b for b in bk if b['k'] == k), None)
            return None if x is None else x['close']
        c7, c30 = back_close(7), back_close(30)
        d['RET_7D'] = None if close is None or not c7 else close / c7 - 1
        d['RET_30D'] = None if close is None or not c30 else close / c30 - 1
        usual = _median(abs(b['ret']) for b in bk if b['ret'] is not None)
        n_ok = sum(1 for b in bk if b['ret'] is not None)
        d['USUAL_MOVE'] = usual if n_ok >= C['min_days'] else None
        d['MOVE_VS_USUAL'] = None if ret is None or not d['USUAL_MOVE'] else abs(ret) / d['USUAL_MOVE']
        rng = None if g['high'] is None or not g['low'] else g['high'] / g['low'] - 1
        ur = _median(b['range'] for b in bk if b['range'] is not None)
        d['DAY_RANGE'] = rng
        d['RANGE_VS_USUAL'] = None if rng is None or not ur or sum(1 for b in bk if b['range'] is not None) < C['min_days'] else rng / ur
        d['FUNDING_PAID'] = funding_paid(_v(r.get('FUND_H')), _v(r.get('OI_H')), _v(r.get('PRICE_H')))
        d['WORST_LIQ_MINUTE'] = g['worst_liq']
        d['CANDLES_H'] = g.get('candles_h')
        d['SECTOR'] = C['sectors'].get(c, C['sector_other'])
        bw, br = _v(r.get('BN_WHALE_NET')), _v(r.get('BN_RETAIL_NET'))
        d['BN_WHALE_NET'], d['BN_RETAIL_NET'] = bw, br
        d['BN_FLOW_EDGE'] = flow_edge(d.get('NET_TAKER'), bw, br)
    # market
    m['SESSIONS'] = {z[0]: _median(coins[c]['derived']['SESSIONS'].get(z[0]) for c in coins) for z in sess}
    m['WORST_LIQ_MINUTE'] = ctx['market']['worst_liq']
    po = [coins[c]['derived']['PATH_OPEN'] for c in coins if coins[c]['derived'].get('PATH_OPEN')]
    m['PATH_OPEN_MEDIAN'] = [_median(p[h] for p in po) for h in range(len(po[0]))] if po else None
    m['DAYS_BACK_USED'] = ctx['market']['days_back_used']
    fp = [coins[c]['derived']['FUNDING_PAID'] for c in coins if coins[c]['derived']['FUNDING_PAID'] is not None]
    m['FUNDING_PAID'] = {'value': float(sum(fp)) if fp else None, 'how': 'sum of coins, estimated over the day (rate x OI x price, hourly); + = longs paid shorts'}
    for k in ('BN_WHALE_NET', 'BN_RETAIL_NET'):
        xs = [coins[c]['derived'][k] for c in coins if coins[c]['derived'][k] is not None]
        m[k] = {'value': float(sum(xs)) if xs else None, 'how': 'sum of coins (Binance fills of 25k USD or more / under 25k)'}
    m['BN_FLOW_EDGE'] = {'value': flow_edge(_v(m.get('NET_TAKER')), _v(m.get('BN_WHALE_NET')), _v(m.get('BN_RETAIL_NET'))),
                         'how': X['context']['flow_edge_how']}
    for k in ('RET_7D', 'RET_30D', 'MOVE_VS_USUAL'):
        m[k] = {'value': _median(coins[c]['derived'][k] for c in coins), 'how': 'median of coins'}
    big = [(c, coins[c]['derived']['MOVE_VS_USUAL']) for c in coins if coins[c]['derived']['MOVE_VS_USUAL'] is not None]
    m['BIGGEST_FOR_THEM'] = [c for c, _ in sorted(big, key=lambda t: (-t[1], t[0]))[:L]]
    sec = {}
    for c in coins:
        sec.setdefault(coins[c]['derived']['SECTOR'], []).append(c)
    rows = []
    for name, cs in sec.items():
        rs = [(c, _v(coins[c].get('RET'))) for c in cs]; rs = [t for t in rs if t[1] is not None]
        rows.append({'sector': name, 'coins': sorted(cs), 'n': len(cs), 'ret_median': _median(v for _, v in rs),
                     'best': max(rs, key=lambda t: (t[1], t[0]))[0] if rs else None, 'worst': min(rs, key=lambda t: (t[1], t[0]))[0] if rs else None,
                     'up_share': (sum(1 for _, v in rs if v > 0) / len(rs)) if rs else None})
    m['SECTORS'] = sorted(rows, key=lambda r: (-(r['ret_median'] if r['ret_median'] is not None else -9), r['sector']))
    for c, r in coins.items():
        bk = ctx['back'][c]
        ul = _median(b.get('liq') for b in bk if b.get('liq') is not None)
        n_l = sum(1 for b in bk if b.get('liq') is not None)
        lt = (_v(r.get('LIQ_LONG')) or 0) + (_v(r.get('LIQ_SHORT')) or 0) if (_v(r.get('LIQ_LONG')) is not None or _v(r.get('LIQ_SHORT')) is not None) else None
        r['derived']['LIQ_VS_USUAL'] = None if lt is None or not ul or n_l < C['min_days'] else lt / ul
    days = {}
    for c in coins:
        for b in ctx['back'][c]:
            if b.get('liq') is not None:
                days[b['k']] = days.get(b['k'], 0.0) + b['liq']
    ml = (_v(m.get('LIQ_LONG')) or 0) + (_v(m.get('LIQ_SHORT')) or 0)
    um = _median(days.values()) if len(days) >= C['min_days'] else None
    m['LIQ_VS_USUAL'] = {'value': None if not um else ml / um, 'how': 'market liquidations today / median of the previous days'}
    unusual_flags(body, X)
    for c, r in coins.items():
        r['verdict'] = verdict_coin(c, r, X)
    body['verdict'] = verdict_market(body, X)
    m['RETURN_BUCKETS'] = return_buckets({c: _v(r.get('RET')) for c, r in coins.items()}, X['report']['return_edges'])
    m['HEADLINES'] = headlines(body, X)


def path_from_open(open_, closes):
    """the day line from the day's open (R21, QUANT browser check of V9.3: the line started at the first hourly close, so its end
    (+0.5% median, ZEC +6.06%) did not match the day move printed next to it (+0.7%, ZEC +6.2%)). 25 points: 0.0 at 00:00 UTC, then
    each hourly close / open - 1; the last point = close / open - 1 = the day move. No open or no closes -> None; a missing close -> None"""
    if not open_ or not closes:
        return None
    return [0.0] + [None if x is None else float(x / open_ - 1) for x in closes]


def day_line(ret, open_, closes):
    """R23 (UI 10:14Z: BONK and OP on 28 Oct drew a 2-point stub): a coin with no day move gets no day line (None), so it is not
    drawn and stays out of the market median; otherwise path_from_open"""
    if ret is None:
        return None
    return path_from_open(open_, closes)


def flow_edge(net, whale, retail):
    """what the size split does not cover: takers net (minute sums over the day) minus whales and retail (5-minute windows, the
    last one ending 23:55 UTC, the minute at 00:00 belonging to the day before). Whales + retail + edge = takers net, exactly.
    QUANT diag/flow_gap_v1.py, 27 Oct: S03 windows = S04 + S05 to $9; the whole gap is the day's edge minutes"""
    if net is None or whale is None or retail is None:
        return None
    return float(net - whale - retail)


def _round_half_up(x):
    """80,868.5 -> 80,869 (as the page prints it), never banker's rounding"""
    import decimal
    return int(decimal.Decimal(repr(float(x))).quantize(decimal.Decimal('1'), rounding=decimal.ROUND_HALF_UP))


def _susd(x):
    """signed money: +$44.4M, -$123.9M"""
    return ('-' if x < 0 else '+') + _usd(abs(x))


def return_buckets(rets, edges):
    """coins counted by day return between settings edges (fractions, ascending): [{label, lo, hi, n, coins}], lowest first; a bucket
    holds lo <= ret < hi (lo None = no floor, hi None = no ceiling); coins inside a bucket sorted by return, best first; None skipped"""
    bounds = [None] + list(edges) + [None]; out = []
    for lo, hi in zip(bounds[:-1], bounds[1:]):
        cs = sorted((c for c, x in rets.items() if x is not None and (lo is None or x >= lo) and (hi is None or x < hi)),
                    key=lambda c: (-rets[c], c))
        label = ('under %s' % _pct(hi) if lo is None else '%s or more' % _pct(lo) if hi is None else '%s to %s' % (_pct(lo), _pct(hi)))
        out.append({'label': label, 'lo': lo, 'hi': hi, 'n': len(cs), 'coins': cs})
    return out


def headlines(body, X):
    """the day in up to 5 findings, past tense, each with its numbers (a daily report: , 'it is a daily report')
    words in settings v3.report.headline_words; a line whose numbers are missing is left out, never filled with 0"""
    m = body['market']; W = X['report']['headline_words']; out = []
    ret, up, rb, pb = _v(m.get('RET')), _v(m.get('UP')), m.get('RET_BTC'), m.get('PRICE_BTC')
    if ret is not None and up is not None:
        t = W['move'] % (_pct(ret), _pct(up, False))
        if rb is not None and pb is not None:
            t += W['move_btc'] % (_pct(rb), '${:,}'.format(_round_half_up(pb)))
        out.append(t + '.')
    q = m.get('QUADRANT_COUNTS') or {}; oi = _v(m.get('OI_CHG'))
    lead = [k for k in sorted(q, key=lambda k: (-q[k], k)) if k != X['quadrant']['words']['FLAT']]
    if oi is not None and lead:
        out.append(W['leverage'] % (_pct(oi), W['drivers'].get(lead[0], lead[0]), q[lead[0]]) + '.')
    ll, ls = _v(m.get('LIQ_LONG')), _v(m.get('LIQ_SHORT'))
    if ll is not None and ls is not None and ll + ls > 0:
        t = W['forced'] % (_usd(ll + ls), _pct(ll / (ll + ls), False))
        lu = _v(m.get('LIQ_VS_USUAL'))
        if lu is not None:
            t += W['forced_usual'] % lu
        wm = m.get('WORST_LIQ_MINUTE') or {}
        if wm.get('minute') is not None and wm.get('usd'):
            t += W['forced_worst'] % ('%02d:%02d' % divmod(int(wm['minute']), 60), _usd(wm['usd']), ', '.join(wm.get('top') or []))
        hl_l, hl_s = _v(m.get('HL_LIQ_LONG')), _v(m.get('HL_LIQ_SHORT'))
        if hl_l is not None and hl_s is not None and hl_l + hl_s > 0:
            t += W['forced_hl'] % (_usd(hl_l + hl_s), _pct(hl_l / (hl_l + hl_s), False))
        out.append(t + '.')
    nt, bw, br = _v(m.get('NET_TAKER')), _v(m.get('BN_WHALE_NET')), _v(m.get('BN_RETAIL_NET'))
    if nt is not None:
        t = W['flow'] % ('bought' if nt >= 0 else 'sold', _usd(abs(nt)))
        if bw is not None and br is not None:
            t += W['flow_size'] % (_susd(bw), _susd(br))
            ed = _v(m.get('BN_FLOW_EDGE'))
            if ed is not None and abs(ed) >= 0.5e6:
                t += W['flow_edge'] % _susd(ed)
        hw = _v(m.get('HL_WHALE_NET'))
        if hw is not None:
            t += W['flow_hl'] % _susd(hw)
        out.append(t + '.')
    ses = {k: v for k, v in (m.get('SESSIONS') or {}).items() if v is not None}; secs = m.get('SECTORS') or []
    if ses and len(secs) >= 2 and secs[0].get('ret_median') is not None and secs[-1].get('ret_median') is not None:
        best = max(ses, key=lambda k: (ses[k], k)); worst = min(ses, key=lambda k: (ses[k], k))
        out.append(W['when_where'] % (best, _pct(ses[best]), worst, _pct(ses[worst]), secs[0]['sector'], _pct(secs[0]['ret_median']),
                                      secs[-1]['sector'], _pct(secs[-1]['ret_median'])) + '.')
    return out[:X['report']['headlines_max']]


def _band_score(word, U):
    """how far out a band word is: settings scores for the edge words (top/bottom 0.1%, 99 to 99.9%, ...); normal -> None"""
    if not word:
        return None
    return U['band_scores'].get(word.split(',')[0].strip())


def unusual_flags(body, X):
    """the 'unusual today' strip: at most U['max'] flags per coin and for the market, each {key, section, text, score}, highest score
    first; every rule and threshold from settings X['unusual']; the page only shows them"""
    U = X['unusual']; coins = body['coins']; m = body['market']; cal = body.get('calendar') or []
    for c, r in coins.items():
        d = r['derived']; f = []
        mv = d.get('MOVE_VS_USUAL')
        if mv is not None and mv >= U['move_x']:
            f.append({'key': 'MOVE', 'section': 'move', 'score': mv, 'text': 'moved %.1fx its usual (%s)' % (mv, _pct(_v(r.get('RET'))))})
        rg = d.get('RANGE_VS_USUAL')
        if rg is not None and rg >= U['range_x']:
            f.append({'key': 'RANGE', 'section': 'move', 'score': rg, 'text': 'day range %.1fx its usual' % rg})
        lq = d.get('LIQ_VS_USUAL')
        if lq is not None and lq >= U['liq_x']:
            f.append({'key': 'LIQ', 'section': 'risk', 'score': lq, 'text': 'liquidations %.1fx usual' % lq})
        act = d.get('ACTIVITY')
        if act is not None and act > 0 and (act >= U['activity_x'] or act <= 1 / U['activity_x']):
            f.append({'key': 'ACTIVITY', 'section': 'flows', 'score': max(act, 1 / act), 'text': 'trading %.1fx its usual' % act})
        fa = d.get('FUND_ANN_BN')
        if fa is not None and abs(fa) >= U['funding_ann_abs']:
            f.append({'key': 'FUNDING', 'section': 'positioning', 'score': abs(fa) / U['funding_ann_abs'] * U['funding_weight'],
                      'text': 'funding %s a year' % _pct(fa)})
        for name in U['band_readings']:
            cell = r.get(name) or {}
            sc = _band_score(cell.get('band_word'), U)
            if sc and not (name == X['cost_reading'] and d.get('COST_FLAG') == 'OK'):
                f.append({'key': name, 'section': U['band_sections'][name], 'score': sc,
                          'text': band_text(U['names'][name], cell['band_word'])})
        lad = d.get('LADDER') or {}
        for side, word in (('down_share_oi', 'below'), ('up_share_oi', 'above')):
            sh = (lad.get(side) or [None])[-1]
            if sh is not None and sh >= U['ladder_share']:
                f.append({'key': 'LADDER_' + side[:2].upper(), 'section': 'risk', 'score': sh / U['ladder_share'] * U['ladder_weight'],
                          'text': '%s of OI may be forced out within %d%% %s (est.)' % (_pct(sh, False), lad['pct'][-1], word)})
        if d.get('PRIOR_DAY') and d['PRIOR_DAY'] != X['context']['words']['INSIDE']:
            f.append({'key': 'PRIOR_DAY', 'section': 'move', 'score': U['prior_day_score'],
                      'text': d['PRIOR_DAY'].lower().replace('_', ' ').replace('yesterdays', "yesterday's")})
        if any(i.get('level') == 'P1' for i in (r.get('news') or {}).get('items', [])):
            f.append({'key': 'NEWS_P1', 'section': 'why', 'score': U['p1_news_score'], 'text': 'top-level news on the day'})
        d['UNUSUAL_TODAY'] = sorted(f, key=lambda x: (-x['score'], x['key']))[:U['max']]
    f = []
    up = _v(m.get('UP'))
    if up is not None and (up >= U['breadth_share'] or up <= 1 - U['breadth_share']):
        f.append({'key': 'BREADTH', 'section': 'move', 'score': U['breadth_score'], 'text': '%s of coins %s' % (_pct(up if up >= 0.5 else 1 - up, False), 'up' if up >= 0.5 else 'down')})
    lv = _v(m.get('LIQ_VS_USUAL'))
    if lv is not None and lv >= U['liq_x']:
        f.append({'key': 'LIQ', 'section': 'risk', 'score': lv, 'text': 'liquidations %.1fx the usual day' % lv})
    big = [c for c in coins if (coins[c]['derived'].get('MOVE_VS_USUAL') or 0) >= U['move_x']]
    if len(big) >= U['big_movers_n']:
        f.append({'key': 'BIG_MOVERS', 'section': 'coins', 'score': U['big_movers_score'] + len(big) / 10,
                  'text': '%d coins moved %.0fx their usual or more' % (len(big), U['move_x'])})
    secs = m.get('SECTORS') or []
    if len(secs) >= 2 and secs[0].get('ret_median') is not None and secs[-1].get('ret_median') is not None:
        sp = secs[0]['ret_median'] - secs[-1]['ret_median']
        if sp >= U['sector_spread']:
            f.append({'key': 'SECTORS', 'section': 'move', 'score': sp / U['sector_spread'] * U['sector_weight'],
                      'text': 'sectors split: %s %s, %s %s' % (secs[0]['sector'], _pct(secs[0]['ret_median']), secs[-1]['sector'], _pct(secs[-1]['ret_median']))})
    if lv is not None and 0 < lv <= 1 / U['liq_x']:
        f.append({'key': 'LIQ_LOW', 'section': 'risk', 'score': (1 / lv) / U['liq_x'] * U['quiet_weight'],
                  'text': 'liquidations only %.1fx the usual day (a quiet day for forced orders)' % lv})
    n = len(coins); vl = m.get('VOL_LOW_COINS') or 0; vh = m.get('VOL_HIGH_COINS') or 0
    if n and max(vl, vh) / n >= U['vol_share']:
        f.append({'key': 'VOL_LOW' if vl >= vh else 'VOL_HIGH', 'section': 'move', 'score': max(vl, vh) / n / U['vol_share'] * U['quiet_weight'],
                  'text': 'volatility %s for %d of %d coins (vs their own 14 days)' % ('low' if vl >= vh else 'high', max(vl, vh), n)})
    fsc = m.get('FUND_STATE_COUNTS') or {}; fb = fsc.get(X['funding']['words']['BELOW'], 0); fa_ = fsc.get(X['funding']['words']['ABOVE'], 0)
    if n and max(fb, fa_) / n >= U['funding_share']:
        f.append({'key': 'FUNDING_BROAD', 'section': 'positioning', 'score': max(fb, fa_) / n / U['funding_share'] * U['funding_weight'],
                  'text': ('funding below base on %d of %d coins (shorts crowded or longs paid less)' if fb >= fa_ else
                           'longs paying above base funding on %d of %d coins') % (max(fb, fa_), n)})
    hw, hr_ = _v(m.get('HL_WHALE_NET')), _v(m.get('HL_RETAIL_NET'))
    if hw is not None and abs(hw) >= U['hl_whale_usd']:
        f.append({'key': 'HL_WHALES', 'section': 'flows', 'score': abs(hw) / U['hl_whale_usd'] * U['hl_weight'],
                  'text': 'Hyperliquid whales net %s %s' % ('bought' if hw > 0 else 'sold', _usd(abs(hw)))})
    if any(i.get('level') == 'P1' for i in (body.get('news_market') or {}).get('items', []) + (body.get('news_macro') or {}).get('items', [])):
        f.append({'key': 'NEWS_P1', 'section': 'why', 'score': U['p1_news_score'], 'text': 'top-level market news on the day'})
    m['UNUSUAL_TODAY'] = sorted(f, key=lambda x: (-x['score'], x['key']))[:U['max']]


def _missing(body, name, r, S):
    """a part not built: its cells say Unavailable; an OPTIONAL part (no daily source, e.g. Hyperliquid) is listed in optional_missing
    and leaves the day COMPLETE; any other part makes the day PARTIAL"""
    for c in body['coins']:
        body['coins'][c][name] = {'value': None, 'unit': r['unit'], 'minute': None, 'reason': 'UNAVAILABLE_PART_MISSING'}
    if r.get('optional'):
        body['optional_missing'].append(name)
    else:
        body['reasons']['UNAVAILABLE_PART_MISSING'] = body['reasons'].get('UNAVAILABLE_PART_MISSING', 0) + len(body['coins'])
        body['status'] = 'PARTIAL'


def _sha16(b):
    return hashlib.sha256(b).hexdigest()[:16]


def load_prev(out_dir, day):
    """the previous day's INTEL file written by this tool (the day before D), or (None, None): changes need it, nothing else does"""
    d0 = datetime.date(int(str(day)[:4]), int(str(day)[4:6]), int(str(day)[6:])) - datetime.timedelta(days=1)
    p = os.path.join(out_dir, 'day=%s' % d0.strftime('%Y%m%d'), 'INTEL_%s.json' % d0.strftime('%Y%m%d'))
    if not os.path.isfile(p):
        return None, None
    raw = open(p, 'rb').read()
    return json.loads(raw), _sha16(raw)


def run_day(src, day, S, out_dir, news, calendar, steps=None, code_shas=None, input_shas=None, rebuild=False,
            settings_sha16=None, extra_inputs=None):
    ddir = os.path.join(out_dir, 'day=%d' % int(day))
    if os.path.exists(ddir) and not rebuild:
        raise Refused('%s exists: a committed day is not rewritten without --rebuild' % ddir)
    prev, prev_sha = load_prev(out_dir, day)
    body = build_day(src, day, S, news, calendar, steps=steps, prev=prev)
    extra_inputs = dict(extra_inputs or {}, prev_intel_sha16=prev_sha)
    intel = json.dumps(V2._clean(body), sort_keys=True, indent=1, allow_nan=False).encode()
    receipt = {'day': int(day), 'version': 'intel_day_v3', 'intel_sha16': _sha16(intel), 'settings_sha16': settings_sha16,
               'code_sha16s': code_shas or {}, 'input_index_sha16s': input_shas or {}, 'extra_inputs': extra_inputs or {},
               'reasons': body['reasons'], 'status': body['status'], 'coins': len(body['coins'])}
    os.makedirs(out_dir, exist_ok=True)
    stamp = datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%S%fZ')
    tmp = os.path.join(out_dir, '.tmp_%d_%s' % (int(day), stamp)); os.mkdir(tmp)
    with open(os.path.join(tmp, 'INTEL_%d.json' % int(day)), 'wb') as f:
        f.write(intel)
    with open(os.path.join(tmp, 'RECEIPT_INTEL_%d.json' % int(day)), 'w') as f:
        json.dump(V2._clean(receipt), f, sort_keys=True, indent=1, allow_nan=False)
    if os.path.exists(ddir):
        os.rename(ddir, '%s.aside_%s' % (ddir, stamp))
    os.rename(tmp, ddir)
    return receipt


def dropped_codes(S):
    """R24 (QUANT 30 Oct 2026; the owner's ruling, LAYERS hb 11:32:44Z): every reading or hour reading whose code belongs to a family in
    S['v3']['dropped_families'] (A6, COIN_C1, COIN_C1B: a model the owner ruled wrong) -> sorted [(name, code)]; empty = clean"""
    fam = set(S.get('v3', {}).get('dropped_families') or ())
    rs = list(S.get('readings', {}).items()) + list(S.get('v3', {}).get('hour_readings', {}).items())
    return sorted((n, r.get('code')) for n, r in rs if isinstance(r, dict) and str(r.get('code', '')).split('.')[0] in fam)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=('run',)); ap.add_argument('--day', required=True, type=int)
    ap.add_argument('--settings', required=True); ap.add_argument('--out-dir'); ap.add_argument('--rebuild', action='store_true')
    a = ap.parse_args(argv)
    S = json.load(open(a.settings)); out_dir = a.out_dir or S['out_dir']
    dc = dropped_codes(S)
    if dc:
        print('REFUSED %s: the settings read dropped families (%s): %s' % (a.day, ', '.join(S['v3']['dropped_families']),
              ', '.join('%s=%s' % x for x in dc))); return 2
    why = V2._locked(a.day, S)
    if why:
        print('REFUSED %s: %s' % (a.day, why)); return 3
    src = LiveOverlaySource(S)
    nroot = S['v3']['news_root']
    news = news_rows(nroot, a.day)
    calp = os.path.join(nroot, 'state', 'calendar.json')
    cal = json.load(open(calp)) if os.path.exists(calp) else {}
    extra = {'live_overlay_root': src.root if src.live is not None else None, 'news_rows': len(news), 'calendar_sha16': _sha16(open(calp, 'rb').read()) if os.path.exists(calp) else None}
    codes = {os.path.basename(p): V2._file_sha16(p) for p in (os.path.abspath(__file__), V2.__file__, V2.PR.__file__)}
    run_day(src, a.day, S, out_dir, news, cal, code_shas=codes, rebuild=a.rebuild,
                 settings_sha16=V2._file_sha16(a.settings), extra_inputs=extra)
    rcp = os.path.join(out_dir, 'day=%d' % a.day, 'RECEIPT_INTEL_%d.json' % a.day)
    rec = json.load(open(rcp)); rec['input_index_sha16s'] = src.input_shas(a.day)
    with open(rcp + '.tmp', 'w') as f:
        json.dump(rec, f, sort_keys=True, indent=1)
    os.replace(rcp + '.tmp', rcp)
    print(json.dumps(rec, sort_keys=True))
    return 0 if rec['status'] == 'COMPLETE' else 2



# ---------- what changed since yesterday, and what is worth watching ----------
def _get(entity, key):
    """a value of a coin row or of the market: derived first, then a cell or {value}; 'A.B' reads a key inside a dict;
    LIQ_TOTAL = LIQ_LONG + LIQ_SHORT"""
    if entity is None:
        return None
    if key == 'LIQ_TOTAL':
        a, b = _get(entity, 'LIQ_LONG'), _get(entity, 'LIQ_SHORT')
        return None if a is None or b is None else a + b
    if '.' in key:
        k, sub = key.split('.', 1)
        v = entity.get(k)
        return (v or {}).get(sub) if isinstance(v, dict) else None
    d = entity.get('derived') or {}
    if key in d:
        return d[key]
    v = entity.get(key)
    return _v(v) if isinstance(v, dict) else v


def _fmt(x, unit):
    if isinstance(x, str):
        return x.lower().replace('_', ' ')
    return {'pct': lambda v: _pct(v), 'share': lambda v: _pct(v, False), 'usd': _usd, 'susd': _susd, 'n': lambda v: '%d' % v,
            'x': lambda v: '%.1fx' % v, 'num': lambda v: '%.1f' % v}[unit](x)


def change_item(rule, today, yest):
    """one rule (settings v3.changes.rules) on one pair of values: {key, section, score, text, today, yesterday} or None"""
    if today is None or yest is None:
        return None
    k, lab, u, w = rule['kind'], rule['label'], rule['unit'], rule.get('weight', 1.0)
    base = {'key': rule['key'], 'section': rule['section'], 'today': today, 'yesterday': yest}
    if k == 'word':
        if today == yest:
            return None
        return dict(base, score=w, text='%s: %s (the day before: %s)' % (lab, _fmt(today, u), _fmt(yest, u)))
    if k == 'flip':
        m = rule.get('min_abs', 0)
        if abs(today) < m or abs(yest) < m or (today > 0) == (yest > 0):
            return None
        return dict(base, score=w, text='%s turned %s: %s (the day before %s)' % (lab, rule['pos'] if today > 0 else rule['neg'],
                                                                                 _fmt(today, u), _fmt(yest, u)))
    if k == 'diff':
        dd = today - yest
        if abs(dd) < rule['threshold']:
            return None
        return dict(base, score=abs(dd) / rule['threshold'] * w,
                    text='%s %s, %s from %s' % (lab, _fmt(today, u), 'up' if dd > 0 else 'down', _fmt(yest, u)))
    if k == 'ratio':
        if today <= 0 or yest <= 0:
            return None
        r = today / yest
        if r < rule['threshold'] and r > 1 / rule['threshold']:
            return None
        return dict(base, score=max(r, 1 / r) / rule['threshold'] * w,
                    text='%s %s, %.1fx the day before (%s)' % (lab, _fmt(today, u), r, _fmt(yest, u)) if r >= 1 else
                    '%s %s, down from %s' % (lab, _fmt(today, u), _fmt(yest, u)))
    raise ValueError('unknown change kind ' + k)


def report_changes(body, prev, X):
    """market.CHANGES and coins[C].derived.CHANGES: what changed against the day before (the tool's own previous file), at most
    X['changes']['max'] each, highest score first; no previous file -> None with CHANGES_REASON"""
    C = X['changes']; m = body['market']
    if prev is None:
        m['CHANGES'] = None; m['CHANGES_REASON'] = 'NO_PREVIOUS_DAY'
        for r in body['coins'].values():
            r['derived']['CHANGES'] = None
        return
    pm = prev.get('market') or {}
    items = [change_item(rule, _get(m, rule['key']), _get(pm, rule['key'])) for rule in C['market_rules']]
    m['CHANGES'] = sorted([i for i in items if i], key=lambda x: (-x['score'], x['key']))[:C['max']]
    m['CHANGES_REASON'] = None
    for c, r in body['coins'].items():
        pr = (prev.get('coins') or {}).get(c)
        if pr is None:
            r['derived']['CHANGES'] = None
            continue
        items = [change_item(rule, _get(r, rule['key']), _get(pr, rule['key'])) for rule in C['coin_rules']]
        r['derived']['CHANGES'] = sorted([i for i in items if i], key=lambda x: (-x['score'], x['key']))[:C['max']]


def watch_signals(c, r, X):
    """the reasons a coin is worth watching after the day (settings v3.watch): [{key, section, weight, text, why}]; facts of the
    closed day only, no forecast"""
    W = X['watch']; d = r['derived']; out = []
    def add(key, section, text):
        out.append({'key': key, 'section': section, 'weight': W['weights'][key], 'text': text, 'why': W['why'][key]})
    mv = d.get('MOVE_VS_USUAL'); ret = _v(r.get('RET'))
    if mv is not None and mv >= W['move_x'] and ret is not None and abs(ret) >= W['move_min_abs']:
        add('BIG_MOVE', 'move', 'moved %s, %.1fx its usual day' % (_pct(ret), mv))
        out[-1]['weight'] = W['weights']['BIG_MOVE'] * min(mv, W['move_cap']) / W['move_x']
    q, oi = d.get('QUADRANT'), _v(r.get('OI_CHG'))
    if q in {X['quadrant']['words']['UP_OI_UP'], X['quadrant']['words']['DOWN_OI_UP']} and oi is not None and oi >= W['oi_build']:
        add('LEVERAGE_BUILT', 'positioning', 'open interest %s with %s' % (_pct(oi), q.lower().replace('_', ' ')))
    al, tl = d.get('HL_ACCTS_LONG_SHARE'), _v(r.get('HL_TOP100_LONG'))
    if al is not None and tl is not None and abs(al - tl) >= W['crowd_gap']:
        add('CROWD_VS_WHALES', 'positioning', 'Hyperliquid: %s of accounts long, the 100 largest %s long' % (_pct(al, False), _pct(tl, False)))
    lad = d.get('LADDER') or {}
    for side, word in (('up_share_oi', 'above'), ('down_share_oi', 'below')):
        sh = (lad.get(side) or [None])[-1]
        if sh is not None and sh >= W['ladder_share']:
            add('FORCED_' + ('UP' if side.startswith('up') else 'DOWN'), 'next',
                '%s of open interest could be forced out within %d%% %s the close (est.)' % (_pct(sh, False), lad['pct'][-1], word))
    fz = _v(r.get('FUND_Z'))
    if fz is not None and abs(fz) >= W['fund_z']:
        add('FUNDING_EXTREME', 'positioning', 'funding far %s its own normal (%.1f standard deviations)' % ('below' if fz < 0 else 'above', abs(fz)))
    ns = d.get('NET_TAKER_SHARE')
    if ret is not None and ns is not None and abs(ret) >= W['flow_min_move'] and abs(ns) >= W['flow_share'] and (ret > 0) != (ns > 0):
        add('FLOW_AGAINST_MOVE', 'flows', 'price %s while takers were net %s (%s of taker volume)' % (_pct(ret), 'buyers' if ns > 0 else 'sellers', _pct(abs(ns), False)))
    for ch in d.get('CHANGES') or []:
        if ch['key'] in W['change_keys']:
            add('CHANGED_' + ch['key'], ch['section'], ch['text'])
    if any(i.get('level') == 'P1' for i in (r.get('news') or {}).get('items', [])):
        add('NEWS_P1', 'why', 'top-level news on the day')
    return out


def worth_watching(body, X):
    """market.WATCH: the coins where several facts of the day line up, best first: [{coin, score, ret, signals, why}]; a coin needs
    at least X['watch']['min_signals'] signals; why = the plain reasons of its two strongest signals"""
    W = X['watch']; rows = []
    for c, r in body['coins'].items():
        sig = sorted(watch_signals(c, r, X), key=lambda s: (-s['weight'], s['key']))
        sc = sum(s['weight'] for s in sig)
        if sc < W['min_score']:
            continue
        rows.append({'coin': c, 'score': round(sc, 3), 'ret': _v(r.get('RET')),
                     'signals': [{k: s[k] for k in ('key', 'section', 'text', 'why')} for s in sig],
                     'why': ' '.join(dict.fromkeys(s['why'] for s in sig[:2]))})
    body['market']['WATCH'] = sorted(rows, key=lambda x: (-x['score'], x['coin']))[:W['max']]


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
