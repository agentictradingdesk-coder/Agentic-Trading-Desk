#!/usr/bin/env python3
"""u2_readers/last_hour.py -- THE LAST HOUR, for the Dashboard's 'Last hour' view (UI2 V2.71, Scribe, 8 Dec 2026).
WHAT: the newest CLOSED hour of the live layer (an hour is closed once its end is CLOSE_S behind the clock), read at its last stored minute:
  market  the context producer's market readings of the hour (X1.CTXM mr_hour_* across the coins, mr_fund_*; X1.CTXP market open interest 1 h)
  coins   per coin the 1 h readings of X1.CTCA/CTCC/CTCD/CTCE: move %, open interest change %, taker balance, long and short liquidations,
          each with its position (0-100, the coin's own past, the producer's rolling reference) and its rank among the coins (1 = largest)
  news    the news process's P1 and P2 stories known inside the hour (now.json live + more)
SOURCES: U2_LIVE_COIN (coin context) and U2_LIVE_INPUTS (its MARKET rows hold X1.CTXM and X1.CTXP) (export_HH.tsv, 8 columns, no header), U2_NEWS_STATE/now.json. Only the tail of each hour file is read.
COMPUTED: one thing, said on the page: liquidation dollars = the stored bp of open interest x the stored start open interest dollars / 10,000
(the producer's own definition, ctxp_coin_v1.py c_liq_l/c_liq_s: v = sum / oi * 1e4). Everything else as stored. READ ONLY. PAPER F258."""
import json
import math
import os
import re
import threading
import time

US = 1_000_000
CLOSE_S = 90                       # an hour is read once its end is this far behind the clock (the last minute is written about 10 s after it)
TAIL = {'coin': 9_000_000, 'inputs': 2_000_000}
FOCUS = ('BTC', 'ETH', 'SOL', 'HYPE', 'ZEC')
UNUSUAL_HI, UNUSUAL_LO = 90.0, 10.0      # position at or above 90, or at or below 10, of the coin's own past = unusual (the intel page's rule)
COIN = {                                 # key -> (value, position, rank, rank_den, reason, den)
    'move': ('X1.CTCA.S13', 'X1.CTCA.S22', 'X1.CTCA.S15', 'X1.CTCA.S16', 'X1.CTCA.S23', None),
    'oi': ('X1.CTCD.S42', 'X1.CTCD.S52', 'X1.CTCD.S45', 'X1.CTCD.S46', 'X1.CTCD.S53', None),
    'taker': ('X1.CTCE.S51', 'X1.CTCE.S62', 'X1.CTCE.S55', 'X1.CTCE.S56', 'X1.CTCE.S63', None),
    'liq_long': ('X1.CTCC.S28', 'X1.CTCC.S39', 'X1.CTCC.S32', 'X1.CTCC.S33', 'X1.CTCC.S40', 'X1.CTCC.S30'),
    'liq_short': ('X1.CTCC.S84', 'X1.CTCC.S95', 'X1.CTCC.S88', 'X1.CTCC.S89', 'X1.CTCC.S96', 'X1.CTCC.S86'),
}
MARKET = {'mr_hour_n': 'X1.CTXM.S16', 'mr_hour_n_up': 'X1.CTXM.S18', 'mr_hour_n_down': 'X1.CTXM.S19', 'mr_hour_median': 'X1.CTXM.S21',
          'mr_hour_max_value': 'X1.CTXM.S27', 'mr_hour_min_value': 'X1.CTXM.S28', 'mr_hour_max_coin': 'X1.CTXM.S29', 'mr_hour_min_coin': 'X1.CTXM.S30',
          'mr_fund_n': 'X1.CTXM.S76', 'mr_fund_n_up': 'X1.CTXM.S78', 'mr_fund_n_down': 'X1.CTXM.S79', 'mr_fund_median': 'X1.CTXM.S81',
          'mr_fund_max_value': 'X1.CTXM.S87', 'mr_fund_min_value': 'X1.CTXM.S88', 'mr_fund_max_coin': 'X1.CTXM.S89', 'mr_fund_min_coin': 'X1.CTXM.S90',
          'mkt_oi_chg_1h': 'X1.CTXP.S45', 'n_oi_chg_1h': 'X1.CTXP.S51'}
WANT_COIN = {c for t in COIN.values() for c in t if c}
WANT_CTXM = set(MARKET.values())
HOUR_RE = re.compile(r'^export_(\d{2})\.tsv$')
DAY_RE = re.compile(r'^day=(\d{8})$')
_LOCK = threading.Lock()
_CACHE = {}


def _num(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def closed_hour(root, now):
    """(day, hour, path) of the newest hour file whose hour ended CLOSE_S before now; None when there is none"""
    try:
        days = sorted((m.group(1) for m in (DAY_RE.match(n) for n in os.listdir(root)) if m), reverse=True)
    except OSError:
        return None
    for d in days[:2]:
        folder = os.path.join(root, 'day=' + d)
        try:
            hours = sorted((int(m.group(1)) for m in (HOUR_RE.match(n) for n in os.listdir(folder)) if m), reverse=True)
        except OSError:
            continue
        d0 = time.mktime(time.strptime(d, '%Y%m%d')) - time.timezone          # the UTC midnight of the day folder
        for h in hours:
            if d0 + (h + 1) * 3600 + CLOSE_S <= now:
                return d, h, os.path.join(folder, 'export_%02d.tsv' % h)
    return None


def last_minute(path, want, tail):
    """{(code, coin): (value text, reason)} at each wanted code's newest stored moment in the tail, and the newest as_of in us; whole lines only"""
    with open(path, 'rb') as f:
        f.seek(0, 2); size = f.tell(); f.seek(max(0, size - tail)); raw = f.read()
    text = raw.decode('utf-8', 'replace')
    lines = text[text.find('\n') + 1 if size > tail else 0:text.rfind('\n') + 1].splitlines()
    top, rows, at = -1, {}, {}
    for ln in lines:
        c = ln.split('\t')
        if len(c) != 8 or c[0] not in want:
            continue
        try:
            a = int(c[2])
        except ValueError:
            continue
        k = (c[0], c[1])
        if a >= at.get(k, -1):                       # the newest stored moment of each code and coin (a fire row has its own odd stamp)
            at[k] = a; rows[k] = (c[4], c[7]); top = max(top, a)
    return rows, top


def _coin_rows(rows):
    coins = sorted({k[1] for k in rows})
    out = {}
    for coin in coins:
        r = {}
        for key, (cv, cp, cr, cd, cw, cn) in COIN.items():
            v = _num(rows.get((cv, coin), ('', ''))[0])
            pos = _num(rows.get((cp, coin), ('', ''))[0])
            rk = _num(rows.get((cr, coin), ('', ''))[0]); den = _num(rows.get((cd, coin), ('', ''))[0])
            why = rows.get((cv, coin), ('', ''))[1] or rows.get((cp, coin), ('', ''))[1]
            x = {'value': v, 'position': pos, 'rank': rk, 'rank_den': den, 'reason': why or ('' if v is not None else 'NOT_STORED'),
                 'unusual': pos is not None and (pos >= UNUSUAL_HI or pos <= UNUSUAL_LO)}
            if cn:
                oi = _num(rows.get((cn, coin), ('', ''))[0])
                x['usd'] = None if v is None or oi is None else v * oi / 1e4
                x['unusual'] = pos is not None and pos >= UNUSUAL_HI           # liquidations: only a big hour is unusual
            r[key] = x
        out[coin] = r
    return out


def _market(rows):
    m = {}
    for k, code in MARKET.items():
        t, why = rows.get((code, 'MARKET'), rows.get((code, ''), ('', '')))
        if not t and not why:
            hit = [v for (c, _), v in rows.items() if c == code]
            t, why = hit[0] if hit else ('', 'NOT_STORED')
        m[k] = {'value': _num(t), 'text': t if _num(t) is None and t not in ('', 'NaN', 'nan') else None, 'reason': why}
    return m


def _news(state, t0, t1):
    p = os.path.join(state or '', 'now.json')
    try:
        d = json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError) as ex:
        return {'rows': [], 'card': '%s: %s' % (type(ex).__name__, ex), 'read_from': p}
    seen, rows = set(), []
    for r in (d.get('live') or []) + (d.get('more') or []):
        k = r.get('known_at_utc') or 0
        if r.get('level') in ('P1', 'P2') and t0 <= k < t1 and r.get('cluster_id') not in seen:
            seen.add(r.get('cluster_id'))
            rows.append({'level': r.get('level'), 'coin': r.get('coin'), 'title': r.get('title'), 'source': r.get('source'), 'url': r.get('url'),
                         'known_at_utc': k})
    rows.sort(key=lambda r: (r['level'], -r['known_at_utc']))
    return {'rows': rows[:30], 'total': len(rows), 'read_from': p}


def answer(now=None):
    now = time.time() if now is None else now
    croot, mroot = os.environ.get('U2_LIVE_COIN', ''), os.environ.get('U2_LIVE_INPUTS', '')
    ch = closed_hour(croot, now)
    if ch is None:
        return {'word': 'NO-HOUR', 'why': 'no closed hour file in %s' % croot, 'read_from': croot}
    d, h, cpath = ch
    mpath = os.path.join(mroot, 'day=' + d, 'export_%02d.tsv' % h)
    try:
        key = (cpath, os.stat(cpath).st_mtime_ns, os.stat(mpath).st_mtime_ns if os.path.exists(mpath) else 0)
    except OSError as ex:
        return {'word': 'BREAK', 'why': '%s: %s' % (type(ex).__name__, ex), 'read_from': cpath}
    with _LOCK:
        hit = _CACHE.get('v')
        if hit and hit[0] == key:
            out = dict(hit[1])
        else:
            t = time.perf_counter()
            crow, ca = last_minute(cpath, WANT_COIN, TAIL['coin'])
            mrow, ma = last_minute(mpath, WANT_CTXM, TAIL['inputs']) if os.path.exists(mpath) else ({}, -1)
            d0 = int(time.mktime(time.strptime(d, '%Y%m%d')) - time.timezone)
            out = {'day': d, 'hour': h, 'from_us': (d0 + h * 3600) * US, 'to_us': (d0 + (h + 1) * 3600) * US,
                   'as_of_us': ca, 'market_as_of_us': ma, 'market': _market(mrow), 'coins': _coin_rows(crow), 'focus': list(FOCUS),
                   'read_from': [cpath, mpath], 'read_ms': int((time.perf_counter() - t) * 1000),
                   'how': {'move': 'price change over the hour, % (mid at the end against mid 60 minutes before)',
                           'oi': 'open interest change over the hour, % of contracts',
                           'taker': 'taker buying minus selling over the hour, as a share of both (-1 all selling, +1 all buying)',
                           'liq': 'liquidations in the hour, dollars = stored bp of open interest x stored start open interest dollars / 10,000',
                           'position': 'where the value sits in the coin\'s own past (0-100); unusual at 90 or above, or 10 or below (liquidations: 90 or above)',
                           'rank': '1 = the largest value among the coins this minute'}}
            _CACHE['v'] = (key, out)
            out = dict(out)
    out['news'] = _news(os.environ.get('U2_NEWS_STATE', ''), out['from_us'], out['to_us'])
    out['history'] = history(croot, mroot, d, h)
    out['standouts'] = standouts(out['coins'])
    out['next'] = upcoming(os.environ.get('U2_NEWS_STATE', ''), now)
    out['headlines'] = headlines(out)
    return out


# ---------------------------------------------------------------- V2.74 (Scribe, 8 Dec 2026)
HIST_N = 24
_HIST = {}
LABEL = {'move': 'move', 'oi': 'open interest', 'taker': 'takers', 'liq_long': 'longs liquidated', 'liq_short': 'shorts liquidated'}


def _pct(v, d=2):
    if v is None:
        return 'n/a'
    t = '%.*f' % (d, abs(v))
    return ('' if float(t) == 0 else '+' if v > 0 else '\u2212') + t + '%'


def _usd(v):
    if v is None:
        return 'n/a'
    a = abs(v)
    return '$%.1fM' % (a / 1e6) if a >= 1e6 else '$%dk' % round(a / 1e3) if a >= 1e3 else '$%d' % round(a)


def _hour_row(cpath, mpath):
    """one closed hour: BTC's move, the middle coin's move, market open interest change, and the liquidation dollars summed over the coins
    (a sum of the reader's per-coin dollars), at the hour's last stored minute; cached by file and size (a closed hour does not change)"""
    try:
        key = (cpath, os.path.getsize(cpath), os.path.getsize(mpath) if os.path.exists(mpath) else 0)
    except OSError:
        return None
    if key in _HIST:
        return _HIST[key]
    crow, ca = last_minute(cpath, WANT_COIN, TAIL['coin'])
    mrow, _ = last_minute(mpath, WANT_CTXM, TAIL['inputs']) if os.path.exists(mpath) else ({}, -1)
    co, m = _coin_rows(crow), _market(mrow)
    ll = [c['liq_long'].get('usd') for c in co.values() if c['liq_long'].get('usd') is not None]
    ls = [c['liq_short'].get('usd') for c in co.values() if c['liq_short'].get('usd') is not None]
    r = {'as_of_us': ca, 'btc': ((co.get('BTC') or {}).get('move') or {}).get('value'), 'btc_reason': ((co.get('BTC') or {}).get('move') or {}).get('reason'), 'median': m['mr_hour_median']['value'],
         'oi': m['mkt_oi_chg_1h']['value'], 'liq_long': sum(ll) if ll else None, 'liq_short': sum(ls) if ls else None, 'n_coins': len(co)}
    if len(_HIST) > 200:
        _HIST.clear()
    _HIST[key] = r
    return r


def history(croot, mroot, d, h):
    """the HIST_N closed hours up to this one, oldest first; an hour with no file is listed with no values"""
    d0 = int(time.mktime(time.strptime(d, '%Y%m%d')) - time.timezone) + h * 3600
    out = []
    for k in range(HIST_N - 1, -1, -1):
        t = d0 - k * 3600; dd = time.strftime('%Y%m%d', time.gmtime(t)); hh = time.gmtime(t).tm_hour
        cp = os.path.join(croot, 'day=' + dd, 'export_%02d.tsv' % hh); mp = os.path.join(mroot, 'day=' + dd, 'export_%02d.tsv' % hh)
        r = _hour_row(cp, mp) if os.path.exists(cp) else None
        out.append(dict(r or {}, hour_us=t * US, missing=r is None))
    return out


def standouts(coins):
    """the coins with an unusual reading, most extreme first (distance of its place from the middle of its own past), one line each"""
    out = []
    for c, r in coins.items():
        hits = [(k, r[k]) for k in LABEL if (r.get(k) or {}).get('unusual')]
        if not hits:
            continue
        score = max(abs((x.get('position') or 50) - 50) for _, x in hits)
        parts = []
        for k, x in hits:
            v = _usd(x.get('usd')) if k.startswith('liq') else ('%d%% %s' % (round(abs(x['value'] * 100)), 'buying' if x['value'] >= 0 else 'selling') if k == 'taker' else _pct(x.get('value')))
            parts.append('%s %s (%s of its past)' % (LABEL[k], v, 'top %d%%' % max(1, round(100 - x['position'])) if x['position'] >= 50 else 'bottom %d%%' % max(1, round(x['position']))))
        out.append({'coin': c, 'score': round(score, 1), 'line': '%s: %s' % (c, ', '.join(parts)), 'n': len(hits)})
    out.sort(key=lambda x: (-x['score'], -x['n'], x['coin']))
    return out[:12]


def upcoming(state, now, ahead_h=24):
    """the calendar's events in the next ahead_h hours (the news process's calendar.json), soonest first"""
    p = os.path.join(state or '', 'calendar.json')
    try:
        d = json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError):
        return []
    t0, t1 = now * US, (now + ahead_h * 3600) * US
    ev = [dict(name=e.get('name'), time_utc=e.get('time_utc'), impact=e.get('impact'), stream=e.get('stream'))
          for k in ('macro', 'crypto') for e in d.get(k) or [] if t0 <= (e.get('time_utc') or 0) < t1]
    return sorted(ev, key=lambda e: e['time_utc'])[:6]


def flow_words(price, oi):
    """the classic read of price against open interest (a lean, not a proof): up with OI up = new longs, up with OI down = shorts covering,
    down with OI up = new shorts, down with OI down = longs closing; under 0.05% (price) or 0.1% (open interest) the side is called flat"""
    if price is None or oi is None:
        return None
    p = 0 if abs(price) < 0.05 else (1 if price > 0 else -1); o = 0 if abs(oi) < 0.1 else (1 if oi > 0 else -1)
    if p == 0 and o == 0:
        return 'prices and open interest both flat: a quiet hour'
    if p == 0:
        return 'prices flat while open interest %s: positions %s without moving the price' % ('rose' if o > 0 else 'fell', 'opening' if o > 0 else 'closing')
    if o == 0:
        return 'open interest flat while prices %s: spot or existing positions moved it' % ('rose' if p > 0 else 'fell')
    return {(1, 1): 'prices up with open interest up: points to new longs', (1, -1): 'prices up with open interest down: points to shorts covering',
            (-1, 1): 'prices down with open interest up: points to new shorts', (-1, -1): 'prices down with open interest down: points to longs closing'}[(p, o)]


def headlines(L):
    """the page's headlines, in order: the market, who moved it, liquidations against the day, the leaders, what stands out, funding,
    what is next. Words from the stored values; each line names its numbers"""
    M = L['market']; mv = lambda k: M[k]['value']; mt = lambda k: M[k]['text']
    med, up, dn, btc = mv('mr_hour_median'), mv('mr_hour_n_up'), mv('mr_hour_n_down'), ((L['coins'].get('BTC') or {}).get('move') or {}).get('value')
    out = []
    if med is not None:
        out.append({'kind': 'market', 'text': 'The market %s in the hour: the middle coin %s, %d coins up and %d down; BTC %s.'
                    % ('rose' if med >= 0.05 else 'fell' if med <= -0.05 else 'was flat', _pct(med), up or 0, dn or 0, _pct(btc))})
    fw = flow_words(med, mv('mkt_oi_chg_1h'))
    if fw:
        out.append({'kind': 'flow', 'text': 'Open interest %s across all coins; %s.' % (_pct(mv('mkt_oi_chg_1h')), fw)})
    H = [x for x in L.get('history') or [] if not x.get('missing')]
    if H:
        now = H[-1]; past = [x for x in H[:-1] if x.get('liq_long') is not None and x.get('liq_short') is not None]
        tot = (now.get('liq_long') or 0) + (now.get('liq_short') or 0)
        avg = sum(x['liq_long'] + x['liq_short'] for x in past) / len(past) if past else None
        big = max(((c, (r['liq_long'].get('usd') or 0) + (r['liq_short'].get('usd') or 0)) for c, r in L['coins'].items()), key=lambda x: x[1], default=(None, 0))
        out.append({'kind': 'liq', 'text': 'Liquidations %s (longs %s, shorts %s)%s; most on %s (%s).'
                    % (_usd(tot), _usd(now.get('liq_long')), _usd(now.get('liq_short')),
                       ', %.1f times the average of the %d hours before' % (tot / avg, len(past)) if avg else '', big[0], _usd(big[1]))})
    if mt('mr_hour_max_coin'):
        out.append({'kind': 'leaders', 'text': 'Biggest mover %s %s; weakest %s %s.' % (mt('mr_hour_max_coin'), _pct(mv('mr_hour_max_value')), mt('mr_hour_min_coin'), _pct(mv('mr_hour_min_value')))})
    for x in (L.get('standouts') or [])[:3]:
        out.append({'kind': 'standout', 'coin': x['coin'], 'text': 'Stands out: ' + x['line'] + '.'})
    if mt('mr_fund_max_coin'):
        out.append({'kind': 'funding', 'text': 'Funding highest on %s (%s), lowest on %s (%s); the middle coin %s.'
                    % (mt('mr_fund_max_coin'), _pct((mv('mr_fund_max_value') or 0) * 100, 4), mt('mr_fund_min_coin'), _pct((mv('mr_fund_min_value') or 0) * 100, 4),
                       _pct((mv('mr_fund_median') or 0) * 100, 4))})
    nx = L.get('next') or []
    if nx:
        e = nx[0]
        out.append({'kind': 'next', 'at_us': e['time_utc'], 'name': e['name'], 'more': len(nx) - 1, 'text': 'Next on the calendar: %s at %s UTC%s.' % (e['name'], time.strftime('%a %H:%M', time.gmtime(e['time_utc'] // US)),
                                                                                     ' (%d more in the next 24 h)' % (len(nx) - 1) if len(nx) > 1 else '')})
    return out
