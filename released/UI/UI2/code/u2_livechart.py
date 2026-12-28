#!/usr/bin/env python3
"""u2_livechart.py (UI, 22 Oct 2026).
THE LIVE TAB IS THE DAY CHART ON THE NEW LIVE LAYER: this module answers the Day tab's own payload (mode 'L0B', the keys of
u2_lab3day.day_page) for the open UTC day, from the files u2_livesnap.py keeps of the live layer (cache_live: the PRICE bins and A1 steps
per coin, latest.json, the open-hour slot it names) and the live layer's own spill files (METRICS_ALARMS_<hour>.npz, listed in latest.json). The page
is static/dayone.js unchanged: on /live/ it asks again every live.every_s seconds with part=series and draws the new points.
NAMES: METRICS_V1 through lab3.catalog where it lists the code (A1.S01, A1.S02), else the live layer's catalogue words, said on the name.
IDS: '<P>:<rest>' as the Day tab's; a side is a word ('A01:S.long' = side +1, the longs forced; '.short' = side -1), never a '+' in a link.
NOTHING IS COMPUTED: every value is the live layer's, as stored. The spill hours are read once per coin and kept (small: one coin's rows of
one hour); the open hour is read again when its file changes. READ ONLY. PAPER F258."""
import calendar
import collections
import json
import os
import threading
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
US = 1_000_000
EVERY_S = 20                       # the page asks again this often; a new value lands once a minute (the live layer's save)
MAX_SERIES = 60
_LOCK = threading.Lock()
_HOUR = collections.OrderedDict()  # (npz path, mtime_ns, coin) -> {(code id, side): (t, v, kn, st), ...} plus extras; 96 kept

SIDE = {'long': 1, 'short': -1}
DEFAULT_IDS = ['NAUTILUS:S01', 'NAUTILUS:S02', 'NAUTILUS:S09', 'B1:S01', 'B1:S02', 'A1:S01', 'A1:S02', 'C0:S_up', 'C0:sigma', 'A01:S.long', 'A01:S.short', 'A01:bar.long', 'A01:bar.short',
               'A02:f15.long', 'A02:f15.short']
PRICE_ROLES = (('close', 'px'), ('high', 'hi'), ('low', 'lo'))


def LL():
    import u2_faces.livelayer as M
    return M


def L3():
    import u2_lab3day as M
    return M


# ---------------------------------------------------------------- ids <-> the live layer's keys
def key_of(sid):
    """'A01:S.long' -> 'A01.S.side+1'; 'C0:S_up' -> 'C0'; 'C0:sigma' -> 'C0.sigma'; 'LIVE:STEP.PRICE@MARKET' -> 'LIVE.STEP.PRICE'"""
    s = sid[:-7] if sid.endswith('@MARKET') else sid
    p, _, rest = s.partition(':')
    if p == 'C0' and rest == 'S_up':
        return 'C0'
    for w, n in SIDE.items():
        if rest.endswith('.' + w):
            return '%s.%s.side%+d' % (p, rest[:-len(w) - 1], n)
    return '%s.%s' % (p, rest)


def id_of(key):
    if key == 'C0':
        return 'C0:S_up'
    p, _, rest = key.partition('.')
    for w, n in SIDE.items():
        tag = '.side%+d' % n
        if rest.endswith(tag):
            rest = rest[:-len(tag)] + '.' + w
    return '%s:%s%s' % (p, rest, '@MARKET' if p == 'LIVE' else '')


# ---------------------------------------------------------------- reading
def snap():
    return LL()._read_json(os.path.join(LL().CACHE, 'latest.json')) or {}


def day0(D):
    return calendar.timegm(time.strptime(D, '%Y%m%d')) * US


def days_held():
    c = LL().CACHE
    return sorted(d for d in (os.listdir(c) if os.path.isdir(c) else []) if d.isdigit() and len(d) == 8)


def _coin_hour(path, coin_i, extras):
    """one coin's rows of one METRICS hour file, kept: {(code id, side): [t, v, kn, st]} and {(code id, side, extra): v}"""
    try:
        st = os.stat(path)
    except OSError:
        return None
    k = (path, st.st_mtime_ns, coin_i)
    with _LOCK:
        hit = _HOUR.get(k)
        if hit is not None:
            _HOUR.move_to_end(k)
            return hit
    try:
        z = np.load(path)
    except (OSError, ValueError):
        return None
    with z:
        m = z['coin'] == coin_i
        cols = {f: z[f][m] for f in ('code', 'side', 'as_of_us', 'v', 'known_at_us', 'stale')}
        xs = {x: z['x_' + x][m] for x in extras if ('x_' + x) in z.files}
    out = {}
    for ci in np.unique(cols['code']).tolist():
        for sd in np.unique(cols['side'][cols['code'] == ci]).tolist():
            w = (cols['code'] == ci) & (cols['side'] == sd)
            o = np.argsort(cols['as_of_us'][w], kind='stable')
            out[(ci, sd)] = [cols[f][w][o] for f in ('as_of_us', 'v', 'known_at_us', 'stale')]
            for x, col in xs.items():
                out[(ci, sd, x)] = col[w][o]
    with _LOCK:
        _HOUR[k] = out
        while len(_HOUR) > 96:
            _HOUR.popitem(last=False)
    return out


def alarm_points(s, coin, key, d0, d1):
    al = s.get('alarms') or {}
    codes = al.get('codes') or []; coins = al.get('coins') or []
    if coin not in coins:
        return None, []
    side = 0; code = key; extra = None
    if '.side' in key:
        code, sd = key.rsplit('.side', 1); side = int(sd)
    elif key.startswith('C0.') and key != 'C0.skipped_stale':
        code, extra = 'C0', key[3:]
    if code not in codes:
        return None, []
    ci = codes.index(code); co = coins.index(coin)
    files = [p for h, p in (al.get('spilled') or []) if (h + 1) * 3600 * US > d0 and h * 3600 * US < d1]
    files.append(LL().open_hours_file(s))                               # V2.16: the slot of the save on screen
    T, V, K, S = [], [], [], []
    for p in files:
        got = _coin_hour(p, co, ('S_dn', 'R_up', 'R_dn', 'feeds', 'warm', 'sigma'))
        if not got or (ci, side) not in got:
            continue
        t, v, kn, st = got[(ci, side)]
        if extra:
            v = got.get((ci, side, extra))
            if v is None:
                continue
        T.append(t); V.append(v); K.append(kn); S.append(st)
    if not T:
        return None, files                                               # UI 25 Oct 2026: no row of this coin (was an empty array: IndexError)
    t = np.concatenate(T); o = np.argsort(t, kind='stable')
    pts = (t[o], np.concatenate(V)[o], np.concatenate(K)[o], np.concatenate(S)[o])
    sel = (pts[0] >= d0) & (pts[0] < d1)
    return tuple(x[sel] for x in pts), files


def points(s, coin, key, D):
    """(as_of, value, known_at, stale, empty_reason list or None), read_from list -- every row as the live layer stored it"""
    M = LL(); c = M.CACHE; d0 = day0(D); d1 = d0 + 86_400 * US
    if key.startswith('PRICE.'):
        p = os.path.join(c, D, 'px', '%s.bin' % coin)
        if not os.path.isfile(p):
            return None, [p]
        a = M.save_rows(s, p, M.PX); f = key.split('.', 1)[1]
        return (a['t'], a[f].astype('f8'), a['kn'], a['st'], None), [p]
    if key in ('A1.S01', 'A1.S02'):
        p = os.path.join(c, D, 'a1', '%s.bin' % coin)
        if not os.path.isfile(p):
            return None, [p]
        a = M.save_rows(s, p, M.A1); rs = s.get('reasons') or [None]
        why = [rs[i] if 0 <= i < len(rs) and rs[i] else '' for i in a['why'].tolist()]
        return (a['t'], a['s01' if key.endswith('1') else 's02'], a['kn'], a['st'], why), [p]
    if key.split('.')[0] in M.FLOW_PRODUCERS:                            # engine v16's money flow (u2_livesnap: <D>/flow/<COIN>.bin)
        a, p = M.flow_rows(s, coin, key, D)
        if a is None or not len(a):
            return None, [p]
        names = (s.get('flow') or {}).get('names') or ['']
        why = [(names[i] if 0 <= i < len(names) else 'REASON_%d' % i) for i in a['why'].tolist()]
        return (a['t'], a['v'], a['kn'], a['st'], why), [p]
    if key in M.IND_CODES:                                               # engine v14's indicators (u2_livesnap: <D>/ind/<COIN>.bin)
        p = os.path.join(c, D, 'ind', '%s.bin' % coin)
        if not os.path.isfile(p):
            return None, [p]
        a = M.save_rows(s, p, M.IND); j = M.IND_CODES.index(key)
        rs = ['', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT', 'WARMUP', 'NO_VOLUME', 'LIVE_WARMUP', 'NO_FILE']
        why = [rs[i] if 0 <= i < len(rs) else 'REASON_%d' % i for i in a['why%d' % j].tolist()]
        return (a['t'], a['v%d' % j], a['kn'], a['st%d' % j], why), [p]
    if key.startswith('LIVE.'):
        p = os.path.join(c, D, 'ml.bin')
        if not os.path.isfile(p):
            return None, [p]
        a = M.save_rows(s, p, M.ML); a = a[a['s'] == (0 if key.endswith('PRICE') else 1)]
        v = (a['kn'] - a['cl']).astype('f8') if '.STEP.' in key else a['n'].astype('f8')
        return (a['t'], v, a['kn'], a['st'], None), [p]
    got, files = alarm_points(s, coin, key, d0, d1)
    if got is None or not len(got[0]):
        return None, files
    return got + (None,), files


SCALE = ("BAND p, the live layer's own (engine v16, the lab's band maker): 0 the none value, 1 to 24 the percent steps of the table "
         "day's base days, the minus kept; NO_BAND where it gives none")


def band_of(s, coin, key, D, t):
    """THE LIVE BAND of each shown row (BUILD1 INTERFACE_BANDS_FOR_UI_V1 572e4d98; LAB1 09:14:44Z: drawn, never computed here): A1.S01/S02
    from <D>/a1band/<COIN>.bin joined by the step time, a flow code from its own rows; None when the engine gives no band"""
    M = LL()
    if key in ('A1.S01', 'A1.S02'):
        p = os.path.join(M.CACHE, D, 'a1band', '%s.bin' % coin)
        if not os.path.isfile(p):
            return None
        a = M.save_rows(s, p, M.A1B); f = 'p1' if key.endswith('1') else 'p2'
        by = dict(zip(a['t'].tolist(), zip(a[f].tolist(), a['bd'].tolist())))
    elif key.split('.')[0] in M.FLOW_PRODUCERS and not key.endswith('.coverage'):
        a, p = M.flow_rows(s, coin, key, D)
        if a is None:
            return None
        by = dict(zip(a['t'].tolist(), zip(a['p'].tolist(), a['bd'].tolist())))
    else:
        return None
    g, why, days = [], [], set()
    for x in t:
        b = by.get(int(x))
        if b is None:
            g.append(None); why.append('no band row (before the bands started)')
        elif b[0] == -128 or not b[1]:                                    # TEST1 W02: table day 0 = no table = no band, whatever p says
            g.append(None); why.append('NO_BAND (no table row for this code and coin)' if b[0] == -128 else 'NO_BAND (no table: table day 0)')
        else:
            g.append(int(b[0])); why.append(''); days.add(b[1])
    if not days:
        return None
    dd = ', '.join(str(x) for x in sorted(days))
    return {'band': True, 'key': key, 'grades': g, 'grade_why': why, 'window': 14, 'pct': None,
            'pct_from': 'the PCT24 table of %s (yesterday), as the live layer read it' % dd, 'scale': SCALE,
            'graded_by': 'the live layer (engine v16), table day %s' % dd, 'chip': 'live band · table %s' % dd, 'read_from': p,
            'unit_word': 'band'}


def vtext(x):
    x = float(x)
    if x != x:
        return ''
    return repr(int(x)) if x.is_integer() and abs(x) < 1e15 else repr(x)


# ---------------------------------------------------------------- V2.38+: the new live metrics of Live/live_inputs in the picker
NEW_FAM = {False: 'New live metrics: this coin', True: 'New live metrics: the market'}   # V2.48: no TEST label
CTX_WORDS = {'X1.CTXP': 'Market context: base readings', 'X1.CTXM': 'Market context: how many coins, how big', 'X1.CTXR': 'Market context: the same, earlier',
             'X1.CTXA': 'Market context: price moves over windows', 'X1.CTXB': 'Market context: open interest and funding over windows',
             'X1.CTXC': 'Market context: volatility over windows', 'X1.CTXD': 'Market context: depth over windows', 'X1.CTXE': 'Market context: changes over time',
             'X1.CTXF': 'Market context: rolling cuts', 'X1.CTXG': 'Market context: V1.3 metrics (A)', 'X1.CTXH': 'Market context: V1.3 metrics (B)',
             'X1.CTXI': 'Market context: V1.5 curves (A)', 'X1.CTXJ': 'Market context: V1.5 curves (B)', 'X1.CTXK': 'Market context: V1.5 curves (C)'}
STORE_OF = {'X1.CTC': 'coin', 'X1.CTX': 'ctxm'}
CTX_FAM = (('X1.CTC', 'Coin context'), ('X1.CTX', 'Market context'))   # V2.59: the context readings' own families (not in PRODUCER_WORDS_V1)


def fam_of(p, fam):
    """the list family of a producer, 'NEW.A1' as 'A1': PRODUCER_WORDS_V1's family, the context producers their own, else 'Other'"""
    q = p[4:] if p.startswith('NEW.') else p
    for pre, f in CTX_FAM:
        if q.startswith(pre):
            return f
    return fam.get(q, 'Other')


def new_regroup(names):
    """V2.59: every name
    the new live metrics too, under its producer's family; the families in PRODUCER_WORDS_V1's order, the context ones before the alarms"""
    import collections
    L3().producer_words()
    fam = L3()._PW.get('fam') or {}
    n = collections.Counter()
    for it in names:
        it['ngroup'] = fam_of(it['p'], fam)
        n[it['ngroup']] += 1
    order = list(L3()._PW.get('order') or [])
    at = order.index('Live alarms') if 'Live alarms' in order else len(order)
    order[at:at] = [f for _, f in CTX_FAM]
    order = [f for f in order if n[f]] + (['Other'] if n['Other'] else [])
    return [{'id': f, 'title': f, 'one_line': '%d values about %s' % (n[f], f[0].lower() + f[1:])} for f in order]


def H():
    import u2_readers.live_hist as M
    return M


def NOW():
    import u2_readers.live_now as M
    return M


def new_p(code):
    p = code.split('.')
    return '.'.join(p[:2]) if p[0] == 'X1' else p[0]


def new_id(code, market):
    """'X1.CTCA.S01' -> 'NEW.X1.CTCA:S01'; a market row ends @MARKET"""
    p = new_p(code)
    return 'NEW.%s:%s%s' % (p, code[len(p) + 1:], '@MARKET' if market else '')


def new_store(code, market):
    """which store holds a code: the coin and market context have their own, the rest sit in the inputs store"""
    for pre, st in STORE_OF.items():
        if code.startswith(pre) and (st == 'coin') != market:
            return st
    return 'inputs'


def ensure_keeper():
    """start code/u2_livehist.py when it is not running (as u2_livefast): it ends by itself 30 min after the last ask"""
    hist = os.environ.get('U2_LIVE_HIST', '')
    if not hist:
        return None
    M = LL(); d = os.path.join(M.CACHE, 'hist'); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'hist.asked'), 'a'):
        os.utime(os.path.join(d, 'hist.asked'), None)
    v = M._read_json(os.path.join(d, 'hist.json'))
    alive = v is not None and time.time_ns() - int(v.get('made_ns') or 0) < 120 * 10 ** 9
    if not alive and _HLOCK.acquire(blocking=False):
        try:
            _HKIDS[:] = [k for k in _HKIDS if k.poll() is None]
            if not _HKIDS:
                import subprocess
                with open(os.path.join(d, 'hist.err.log'), 'a') as err:
                    _HKIDS.append(subprocess.Popen([M.PY, '-B', os.path.join(HERE, 'u2_livehist.py'), '--serve', d], cwd=HERE, start_new_session=True,
                                                   stdout=subprocess.DEVNULL, stderr=err, preexec_fn=M._nicer))
        finally:
            _HLOCK.release()
    return v


_HLOCK = threading.Lock()
_HKIDS = []


_NEWC = {}


def new_items_cached(coin, keep_s=30.0):
    """new_items of a coin, made again at most every keep_s seconds (the list changes only when a producer adds a code)"""
    now = time.time()
    with _LOCK:
        hit = _NEWC.get(coin)
        if hit and 0 <= now - hit[0] < keep_s:
            return [dict(x) for x in hit[1]]
    import u2_faces.livemetrics as _LM
    v = new_items(coin, _LM.cadence_of)
    with _LOCK:
        _NEWC[coin] = (now, v)
    return [dict(x) for x in v]


def new_items(coin, cadence_of):
    """the picker's items of every new live metric the stores hold now, for the coin and for the market (live_now's scan of the tails)"""
    if not any(os.environ.get(k) for _, k in H().STORES):
        return []
    import time as _t
    s = NOW().scan(_t.time())
    nm, cat = NOW().names(), L3().catalog()
    out, seen = [], set()
    for store, v in s.items():
        for (code, who) in v['keep']:
            if who not in (coin, 'MARKET'):
                continue
            mk = who == 'MARKET'
            sid = new_id(code, mk)
            if sid in seen:
                continue
            seen.add(sid)
            p = new_p(code); ln = cat.lines.get(code) or {}
            label, fam, part = nm.get(code, ('', '', ''))
            unit = ln.get('unit', '') or ('' if code in nm else '')
            name = ln.get('short') or label or code
            kind = 'flag' if unit == 'flag' else 'count' if unit in ('count', 'steps', 'entries') else 'number'
            it = {'p': 'NEW.' + p, 'name': code[len(p) + 1:], 'id': sid, 'code': code, 'part': 'LIVE_INPUTS', 'rows': 0, 'sw': False, 'role': 'metric',
                  'group': unit or 'new live', 'group_label': unit or 'new live metric (no unit given)', 'kind': kind, 'unit': unit, 'unit_source': 'METRICS_V1' if ln else 'context producer list',
                  'scope': 'market' if mk else 'coin', 'label': name, 'setting': '', 'variant_of': '', 'cat': 'ROW' if ln else 'LIVE-INPUTS',
                  'read_from': 'Live/live_inputs %s store' % store, 'clk': 'LIVE', 'cells': [], 'plain': name,
                  'nmean': (ln.get('meaning') or ('%s, family %s' % (label, fam) if label else '')) + ' · Live/live_inputs',
                  'ngroup': NEW_FAM[mk], 'nsyn': ' '.join([code, sid, name, label, 'new']), 'nnamed': True, 'nwhy': '', 'note': '', 'use_may': '', 'use_never': '',
                  'layer': 'NEW', 'vk': None, 'test': True, 'new': True, 'new_store': store}
            if mk:
                it['market'] = True
            if unit == 'price':
                it['group'] = 'PRICE'; it['price_by'] = 'a price (METRICS unit price): drawn on the price, as on a trading chart'
            out.append(it)
    out.sort(key=lambda x: (x['ngroup'], x['p'], x['code']))
    return out


def new_pwords(items):
    pw = {}
    for it in items:
        P = it['p']
        if P in pw:
            continue
        p = P[4:]
        w = CTX_WORDS.get(p) or (L3().producer_words().get(p)) or ('Coin context %s (STRATEGY\'s coin level)' % p[-1] if p.startswith('X1.CTC') else p)
        pw[P] = {'name': L3().wrap('%s · %s' % (w, p), 'u2_livechart.CTX_WORDS; settings/PRODUCER_WORDS_V1.tsv'), 'registry_name': L3().wrap(p, 'Live/live_inputs'),
                 'meaning': L3().wrap('%s: %d new live values (Live/live_inputs)' % (p, sum(1 for x in items if x['p'] == P)), 'Live/live_inputs'),
                 'what': L3().wrap('Live/live_inputs', 'Live/live_inputs'), 'settings': L3().card('NOT_YET', 'each value is named alone', 'Live/live_inputs')}
    return pw


def new_series(it, coin, D):
    """the day's points of one new live metric from the keeper's files"""
    mk = bool(it.get('market')); who = 'MARKET' if mk else coin
    hist = os.environ.get('U2_LIVE_HIST', '')
    store = it.get('new_store') or new_store(it['code'], mk)
    root = os.environ.get(dict(H().STORES).get(store) or '', '')
    out = {'id': it['id'], 'p': it['p'], 'name': it['name'], 'code': it['code'], 'coin': who, 'rows': 0, 'unknown': {}, 'test': True, 'new': True,
           'health': L3().card('NOT_YET', 'no HEALTH rows for the new live metrics', 'Live/live_inputs'),
           'fifths': L3().card('NOT_BUILT', 'no band of a live value', 'Live/live_inputs', show='NO-BAND<live>'),
           'banner': L3().wrap('Live/live_inputs, today as kept by u2_livehist.py', hist)}
    if mk:
        out['market'] = True
    rf = os.path.join(hist, 'day=%s' % D, store, '%s.bin' % H().safe(who))
    out['read_from'] = rf; out['file'] = rf
    ok, behind = H().caught_up(hist, store, D, root) if hist and root else (False, 'no history folder set')
    got = H().series_of(hist, store, D, who, it['code']) if hist else None
    out['clock'] = {'ruled': 'LIVE', 'why': 'each value at its own as_of, as Live/live_inputs wrote it', 'from': rf}
    if got is None:
        return L3().refused(out, L3().card('NOT_YET', 'no row of %s for %s kept yet today (%s)' % (it['code'], who, behind), rf, show='NOT-YET<%s>' % it['code']))
    AS, KN, V, ER, words = got
    unit = it.get('unit', '')
    out['draw'] = 'tags' if (words or unit == 'flag') else 'steps' if unit in ('count', 'steps', 'entries') else 'line'
    out['draw_why'] = ('words: a state strip' if words else 'unit %s: %s' % (unit or '-', out['draw']))
    out.update(v=V, as_of_us=AS, known_at_us=KN, stale=['0'] * len(V), empty_reason=ER, flags=[''] * len(V), rows=len(V))
    if not ok:
        out['flags'] = ['' for _ in V]
        out['banner'] = L3().wrap('still reading today\'s rows (%s): the line fills in' % behind, hist)
    d0 = day0(D)
    grid = sum(1 for x in AS if (int(x) - d0) % (60 * US) == 0)
    out['n_grid'], out['n_event'] = grid, len(V) - grid
    out['n_empty'] = L3().wrap(V.count(''), rf, 'count of empty over %d rows' % len(V))
    out['n_stale'] = L3().wrap(0, rf, 'the export has a stale column; the keeper does not keep it')
    out['n_flagged'] = L3().wrap(0, rf, 'no flags')
    return out


# ---------------------------------------------------------------- the payload parts
def item(key, nm, coin):
    sid = id_of(key); p, _, rest = sid.partition(':')
    rest = rest[:-7] if rest.endswith('@MARKET') else rest
    unit = nm.get('unit', '') or ''
    metrics = nm.get('source', '').startswith('METRICS')
    kind = 'flag' if unit == 'flag' else 'count' if unit in ('count', 'steps', 'entries') else 'number'
    group = unit or 'live'
    it = {'p': p, 'name': rest, 'id': sid, 'code': key, 'part': 'LIVE', 'rows': 0, 'sw': False, 'role': 'metric', 'group': group,
          'group_label': unit or 'live layer (no unit given)', 'kind': kind, 'unit': unit, 'unit_source': nm.get('source', ''), 'scope': 'coin',
          'label': nm.get('name', key), 'setting': rest, 'variant_of': '', 'cat': 'ROW' if metrics else 'LIVE-CATALOGUE',
          'read_from': nm.get('source', ''), 'clk': 'LIVE', 'cells': [], 'plain': nm.get('name', key), 'nmean': nm.get('meaning', ''),
          'ngroup': {'PRICE': 'price', 'A1': 'liquidations', 'C0': 'alarm C0', 'A01': 'alarm A01', 'A02': 'alarm A02',
                     'STATE': 'live layer', 'LIVE': 'live layer'}.get(p, p),
          'nsyn': ' '.join([key, sid, nm.get('name', '')]), 'nnamed': True,
          'nwhy': '' if metrics else 'not in METRICS_V1: the live layer\'s own catalogue words', 'note': nm.get('read_as', ''),
          'use_may': '', 'use_never': '', 'layer': p, 'vk': None}
    if p == 'LIVE':
        it['market'] = True
    if p == 'NAUTILUS' and unit == 'price':
        it['group'] = 'PRICE'; it['price_by'] = 'a price (METRICS unit price): drawn on the price, as on a trading chart'
    return it


def series(s, coin, sid, D, names_by):
    key = key_of(sid); mk = sid.endswith('@MARKET')
    p, _, rest = (sid[:-7] if mk else sid).partition(':')
    nm = names_by.get(key) or {}
    unit = nm.get('unit', '')
    out = {'id': sid, 'p': p, 'name': rest, 'code': key, 'coin': 'MARKET' if mk else coin, 'rows': 0, 'unknown': {},
           'health': L3().card('NOT_YET', 'the live layer has no HEALTH rows', 'live layer'),
           'fifths': L3().card('NOT_BUILT', 'no band of a live value (the bands are built with the day, after the seal)', 'live layer',
                               show='NO-BAND<live>'),
           'banner': L3().wrap('the live layer, as it runs (u2_livesnap.py cache)', LL().CACHE)}
    if mk:
        out['market'] = True
    got, rf = points(s, coin, key, D)
    out['read_from'] = '; '.join(rf)
    out['file'] = rf[-1] if rf else ''
    out['draw'] = 'tags' if unit == 'flag' else 'steps' if unit in ('count', 'steps', 'entries') else 'line'
    out['draw_why'] = 'unit %s: %s' % (unit or '-', out['draw'])
    out['clock'] = {'ruled': 'LIVE', 'why': 'each value at its own as_of, as the live layer wrote it', 'from': out['read_from']}
    if got is None or not len(got[0]):
        return L3().refused(out, L3().card('NOT_YET', 'the live layer holds no row of %s for %s yet today' % (key, out['coin']),
                                           out['read_from'], show='NOT-YET<%s>' % key))
    t, v, kn, st, why = got
    V = [vtext(x) for x in v.tolist()]
    ER = why if why is not None else ['' if x != '' else 'EMPTY' for x in V]
    if why is not None:
        ER = [w if V[i] == '' else '' for i, w in enumerate(why)]
    AS = [str(int(x)) for x in t.tolist()]
    out.update(v=V, as_of_us=AS, known_at_us=[str(int(x)) for x in kn.tolist()], stale=[str(int(x)) for x in st.tolist()],
               empty_reason=ER, flags=[''] * len(V), rows=len(V))
    bf = band_of(s, coin, key, D, t.tolist())
    if bf is not None:
        out['fifths'] = bf
    d0 = day0(D)
    grid = sum(1 for x in t.tolist() if (int(x) - d0) % (60 * US) == 0)
    out['n_grid'], out['n_event'] = grid, len(V) - grid
    out['n_empty'] = L3().wrap(V.count(''), out['read_from'], 'count of empty over %d rows' % len(V))
    out['n_stale'] = L3().wrap(out['stale'].count('1'), out['read_from'], 'count of stale over %d rows' % len(V))
    out['n_flagged'] = L3().wrap(0, out['read_from'], 'the live layer keeps no flags')
    return out


def minute_price(ser, D):
    """THE PRICE BY MINUTE: the chart takes a minute's price from the row AT the minute end, and the live layer's row there is
    the minute's LAST 3 s bin, empty whenever no trade fell in those 3 s (MON 19:00 to 20:00Z: 724 of 1,200 bins empty, every minute
    with trades; the record agrees bin by bin). So each minute end gets, from the live layer's own bins of that minute: close = the last
    bin with a trade (the last trade price at or before the minute end, as the Day tab's C13 close), high = the largest bin high, low =
    the smallest bin low; a minute with no trade at all keeps the previous close (high = low = it), flagged NO_TRADE. The open minute is
    the last point, flagged OPEN_MINUTE. Folded here from the stored bins, said on every series; no other source."""
    c, h, l = ser
    if not c.get('v'):
        return ser
    d0 = day0(D); M = 60 * US
    by = collections.OrderedDict()
    for i, a in enumerate(c['as_of_us']):
        te = int(a); m = (te - d0 + M - 1) // M                          # the bin (te - 3 s, te] lies in the minute ending at d0 + m x 60 s
        by.setdefault(m, []).append(i)
    last = None; out = {k: [] for k in ('c', 'h', 'l', 't', 'kn', 'st', 'fl')}
    ms = sorted(by)
    for m in range(ms[0], ms[-1] + 1):
        ix = by.get(m, [])
        tr = [i for i in ix if c['v'][i] != '']
        if tr:
            last = c['v'][tr[-1]]
            hi = max(float(h['v'][i]) for i in tr if h['v'][i] != ''); lo = min(float(l['v'][i]) for i in tr if l['v'][i] != '')
            fl = ''
        elif last is not None:
            hi = lo = float(last); fl = 'NO_TRADE'
        else:
            continue
        if m == ms[-1] and (int(c['as_of_us'][ix[-1]]) if ix else 0) < d0 + m * M:
            fl = (fl + ' ' if fl else '') + 'OPEN_MINUTE'
        out['c'].append(last); out['h'].append(vtext(hi)); out['l'].append(vtext(lo)); out['t'].append(str(d0 + m * M))
        out['kn'].append(max((c['known_at_us'][i] for i in ix), key=int) if ix else '')
        out['st'].append('1' if any(c['stale'][i] == '1' for i in ix) else '0'); out['fl'].append(fl)
    note = (' FOLDED BY MINUTE from these 3 s bins: close = the last bin with a trade at or before the minute end, high and low = the '
            'largest and smallest bin; a minute with no trade keeps the previous close (flag NO_TRADE); the last point is the open minute')
    for x, k in ((c, 'c'), (h, 'h'), (l, 'l')):
        n = len(out['t'])
        x.update(v=out[k], as_of_us=out['t'], known_at_us=out['kn'], stale=out['st'], empty_reason=[''] * n, flags=out['fl'], rows=n,
                 n_grid=n, n_event=0, read_from=x.get('read_from', '') + note, draw_why='by minute (see read_from)')
        x['n_empty'] = L3().wrap(0, x['read_from'], 'none: a minute with no trade keeps the previous close')
        x['n_flagged'] = L3().wrap(sum(1 for f in out['fl'] if f), x['read_from'], 'count of NO_TRADE and OPEN_MINUTE flags')
    return ser


def tail_rows(x, since):
    """V2.48 (UI seat, 27 Nov 2026; to the lighter Live tab): a copy of one series with only its rows whose as_of_us is
    at or after since (every list as long as as_of_us is cut the same way; the counts stay the whole day's); tail_since says so. A series
    without rows (a card) comes back whole. The page drops its own rows at or after since and appends these (static/dayone.js d0bMergeTail)."""
    if not isinstance(x, dict):
        return x
    a = x.get('as_of_us')
    if not isinstance(a, list) or not a:
        return x
    n = len(a)
    keep = []
    for i, t in enumerate(a):
        try:
            if int(t) >= since:
                keep.append(i)
        except (TypeError, ValueError):
            keep.append(i)                                       # a row without a clock is always sent
    out = {}
    for k, v in x.items():
        out[k] = [v[i] for i in keep] if isinstance(v, list) and len(v) == n else v
    out['tail_since'] = str(since)
    out['tail_rows'] = len(keep)
    return out


def price(s, coin, D, names_by):
    ser = minute_price([series(s, coin, 'PRICE:%s' % f, D, names_by) for _, f in PRICE_ROLES], D)
    out = {'roles': {r: 'PRICE:%s' % f for r, f in PRICE_ROLES}, 'series': ser,
           'read_from': 'the live layer\'s PRICE 3 s bins folded by minute (close = the last trade at or before the minute end)'}
    if ser[0].get('card'):
        out['card'] = ser[0]['card']
    return out


def fires(s, D):
    d0 = day0(D); d1 = d0 + 86_400 * US
    fl = []; rows_by = {}
    words = {'C0': 'C0 price swing', 'A01': 'A01 liquidation burst starts', 'A02': 'A02 liquidation burst peaks'}
    for f in sorted(s.get('fires') or [], key=lambda f: f.get('as_of_us') or 0):
        a = int(f.get('as_of_us') or 0)
        if not d0 <= a < d1:
            continue
        fid = '%s_%d_%s_%s' % (f.get('coin'), a // US, f.get('alarm'), f.get('setting'))
        hm = time.strftime('%H:%M:%S', time.gmtime(a // US))
        side = '▲ up' if f.get('side') == 1 else '▼ down' if f.get('side') == -1 else ''
        fl.append({'fid': fid, 'coin': f.get('coin'), 't_us': str(a), 'trigger': f.get('alarm', ''),
                   'label': '%s %s UTC %s %s%s' % (f.get('coin'), hm, words.get(f.get('alarm'), f.get('alarm')), side,
                                                   ' (warm-up)' if f.get('warm_up') else ''),
                   't_from': 'the fire\'s as_of (the live layer\'s fire list)', 'files': [f.get('alarm', '')], 'rows': 1})
        rows_by[fid] = [[f.get('alarm', ''), k, str(a), '' if v is None else str(v), str(f.get('compute_us') or ''), '1' if f.get('stale') else '0', '', '']
                        for k, v in sorted(f.items()) if k not in ('coin', 'card', 'as_of_us')]
    return fl, rows_by


# ---------------------------------------------------------------- THE PAGE
def page(params):
    t0 = time.perf_counter()
    M = LL(); s, ran = M.fresh(); s = s or {}
    out = {'mode': 'L0B', 'source': 'live_layer', 'title': 'Live', '_face_js': '/static/dayone.js',
           'heading': L3().wrap('THE LIVE DAY: the live layer as it runs, in the Day chart', M.CACHE),
           'rider2': L3().wrap('opening picks: liquidations, C0, A01, A02', 'u2_livechart.DEFAULT_IDS'),
           'rider3': L3().wrap('THE PRICE: the live layer\'s PRICE 3 s bins (close, high and low)', M.CACHE),
           'contract': L3().wrap('u2_livechart.page: the Day tab\'s payload from the live layer; nothing computed', M.CACHE),
           'sub_line': 'the live layer as it runs: every coin, every number, every alarm; new values each minute'}
    meta = s.get('meta') or {}
    D = params.get('day') or params.get('arg') or ''
    dl = days_held()
    if not dl or not s:
        out['card'] = L3().card('NOT_YET', 'the live layer has written nothing the UI can read yet (%s)' % M.CACHE, M.CACHE, show='NOT-YET<live>')
        out['live'] = {'sub': out['sub_line'], 'every_s': EVERY_S, 'card': out['card']}
        return out
    if D not in dl:
        D = dl[-1]
    now_us = int(meta.get('engine_now_us') or 0)
    minute = max(0, min(1439, (now_us - day0(D)) // (60 * US))) if now_us else ''
    wall = meta.get('wall_ns')
    live = {'home': 'LIVE', 'kind': 'LIVE', 'home_words': 'the live layer (shadow, %s) on the live feed' % meta.get('version', ''),
            'homes': [{'home': 'LIVE', 'days': dl, 'words': 'the live layer'}], 'day': D, 'every_s': EVERY_S,
            'sub': 'The live layer as it runs: pick a coin, every number of it, every alarm on the price. New values land once a minute '
                   '(the live layer\'s save); the price on the Live table moves every 3 s.',
            'feed_href': '/livelayer/', 'minute': minute, 'T_us': str(day0(D) + (minute + 1) * 60 * US) if minute != '' else '',
            'timing_from': '%s (the live layer\'s save of %s UTC)' % (meta.get('checkpoint', ''),
                                                                     time.strftime('%H:%M:%S', time.gmtime(wall / 1e9)) if wall else '?'),
            'producers': ['PRICE', 'NAUTILUS', 'B1', 'B2', 'B3', 'A1', 'C0', 'A01', 'A02'], 'late_ms': '',
            'win_from': max(0, (int(meta.get('engine_start_us') or 0) - day0(D)) // (60 * US) - 5) if meta.get('engine_start_us') else 0}
    out['live'], out['day'] = live, D
    out['days'] = L3().wrap([{'day': d, 'state': 'LIVE', 'folder': d, 'versions': [], 'manifest': ''} for d in dl], M.CACHE)
    out['days_building'] = L3().wrap([], M.CACHE)
    lat = s.get('latest') or {}
    coins = sorted(c for c in lat if c != 'MARKET')
    out['coins'] = {'v': coins, 'read_from': '%s: the coins the live layer runs' % M.CACHE,
                    'classes': L3().wrap({'market': [], 'roster': coins}, M.CACHE)}
    coin = params.get('coin') or ''
    if coin not in coins:
        coin = 'BTC' if 'BTC' in coins else (coins[0] if coins else '')
    out['coin'] = coin
    cat = L3().catalog()
    out['catalogue'] = {'state': 'LANDED', 'read_from': '%s@%s' % (cat.metrics_path, cat.sha16), 'rows': len(cat.lines),
                        'old_names': '%s@%s' % (cat.old_path, cat.old_sha16)}
    keys = sorted({k for c in (coin, 'MARKET') for k in (lat.get(c) or {})} - {'PRICE.px', 'PRICE.hi', 'PRICE.lo'})
    names_by = M.names(sorted(set(keys) | {'PRICE.px', 'PRICE.hi', 'PRICE.lo'}))
    order = ['PRICE', 'NAUTILUS', 'B1', 'B2', 'B3', 'A1', 'C0', 'A01', 'A02', 'STATE', 'LIVE']
    names = [item(k, names_by[k], coin) for k in sorted(keys, key=lambda k: (order.index(k.split('.')[0]) if k.split('.')[0] in order else 99, k))]
    asked_new = params.get('part') != 'series' or 'NEW.' in (params.get('m') or '')
    newi = new_items_cached(coin) if asked_new else []           # V2.40: a series ask lists the new metrics only when it asks one of them
    if newi:
        ensure_keeper()
    out['ledger'] = {'state': 'LIVE', 'from': live['timing_from'], 'source': 'live_layer',
                     'n_in': L3().wrap(len(order), M.CACHE, 'count of the live layer\'s blocks'), 'eras': L3().wrap([{'era': 'live'}], M.CACHE),
                     'roster': L3().wrap(coins, M.CACHE), 'producers_of_day': L3().wrap(order, M.CACHE), 'folder': L3().wrap(D, M.CACHE),
                     'seal': L3().card('NOT_YET', 'a live day is sealed into lab_days_live after 00:00Z of the next day', M.CACHE,
                                       show='LIVE<not sealed>'),
                     'verdicts': L3().wrap({}, M.CACHE), 'href': '/livelayer/'}
    out['view'] = {'mode': 'LIVE', 'file': M.CACHE, 'why': 'the live layer as it runs (its own files, read again each minute)'}
    out['names'] = names
    out['not_metrics'] = L3().wrap({}, M.CACHE)
    out['role_words'] = L3().wrap({'metric': ['metrics', 'a value of the live layer at its own time, drawn as a line, steps or tags']}, M.CACHE)
    out['groups'] = L3().groups_of(names, cat) + [dict(g, new=True) for g in (L3().groups_of(newi, cat) if newi else [])]
    out['name_groups'] = L3().regroup(names)
    if newi:                                                     # V2.59: the new live metrics in their own families
        names = names + newi
        out['names'] = names
        out['name_groups'] = new_regroup(names)
    out['name_regs'] = {'groups': L3().wrap('the live layer\'s blocks', M.CACHE), 'names': L3().wrap('METRICS short, else the live catalogue', M.CACHE),
                        'words': L3().wrap('METRICS meaning, else the live catalogue meaning', M.CACHE)}
    out['health_day'] = L3().card('NOT_YET', 'the live layer has no HEALTH rows', M.CACHE, show='NOT-YET<HEALTH>')
    prods = []
    for it in names:
        if it['p'] not in prods:
            prods.append(it['p'])
    old_prods = [P for P in prods if not P.startswith('NEW.')]
    out['producers'] = prods
    newpw = new_pwords(newi)
    out['pwords'] = {P: {'name': L3().wrap(L3().plain_producer(P), L3().PWORDS), 'registry_name': L3().wrap(P, M.CACHE),
                         'meaning': L3().wrap('%s: %d values of the live layer' % (P, sum(1 for x in names if x['p'] == P)), M.CACHE),
                         'what': L3().wrap('the live layer (%s)' % meta.get('version', ''), M.CACHE),
                         'settings': L3().card('NOT_YET', 'the live layer names each value alone', M.CACHE)} for P in prods if P not in newpw}
    out['pwords'].update(newpw)
    known = {it['id'] for it in names}
    new_by = {it['id']: it for it in newi}

    def one(x):
        return new_series(new_by[x], coin, D) if x in new_by else series(s, coin, x, D, names_by)
    out['price'] = price(s, coin, D, names_by)
    out['price_spec'] = L3().wrap({'producer': 'PRICE', 'close': 'px', 'high': 'hi', 'low': 'lo', 'mid': ''}, M.CACHE)
    fl, rows_by = fires(s, D)
    if params.get('part') == 'fire':
        fid = params.get('fid') or ''
        ent = next((x for x in fl if x['fid'] == fid), None)
        return {'mode': 'L0B_FIRE', 'source': 'live_layer', 'day': D, 'coin': coin, 'fid': fid, 'view': out['view'], 'contract': out['contract'],
                'fire': ent if ent is not None else L3().card('ABSENT', 'no fire %s today' % fid, M.CACHE, show='NOT-A-FIRE<%s>' % fid),
                'rows': {'v': rows_by.get(fid, []), 'read_from': 'the live layer\'s fire list (its checkpoint)',
                         'read': 'every field of the fire, as the live layer wrote it'}}
    fires_out = {'v': fl, 'read_from': 'the live layer\'s fires of the open day (its checkpoint)', 'fold': 'one entry per fire',
                 'n_no_fid': 0, 'no_fid': [], 'notes': []}
    if params.get('part') == 'series':
        asked = [x for x in (params.get('m') or '').split(',') if x and ':' in x]
        light = {'mode': 'L0B_SERIES', 'source': 'live_layer', 'day': D, 'coin': coin, 'view': out['view'], 'catalogue': out['catalogue'],
                 'contract': out['contract'], 'live': live, 'price': out['price'], 'fires': fires_out,
                 'unknown': [x for x in asked if x not in known]}
        asked = [x for x in asked if x in known]
        light['selected'] = asked[:MAX_SERIES]; light['not_sent'] = asked[MAX_SERIES:]
        light['series'] = [one(x) for x in light['selected']]
        since = params.get('since') or ''
        if since.isdigit():                                      # V2.48: only the rows at or after since (the page keeps the rest)
            light['since'] = since
            light['series'] = [tail_rows(x, int(since)) for x in light['series']]
            light['price'] = dict(light['price'], series=[tail_rows(x, int(since)) for x in (light['price'].get('series') or [])])
        return light
    out['strip'] = L3().card('NOT_YET', 'the live layer has no stream strip; the feed\'s state is on the Live table page', M.CACHE,
                             show='NOT-YET<strip>')
    out['fires'] = fires_out
    out['producers_where'] = L3().wrap({'day': len(old_prods), 'listed': prods, 'beside': [], 'market': ['LIVE'], 'fired_only': [], 'other': [],
                                        'coin_class': 'roster'}, M.CACHE)
    out['default_spec'] = L3().wrap({'groups': ['liquidations', 'alarms'], 'n': len(DEFAULT_IDS)}, 'u2_livechart.DEFAULT_IDS')
    out['defaults'] = [x for x in DEFAULT_IDS if x in known]
    mraw = params.get('m')
    if mraw is None:
        pick = list(out['defaults']); out['pick_from'] = 'the opening picks (nothing on the address)'
    else:
        pick = [x for x in mraw.split(',') if x and ':' in x]; out['pick_from'] = 'the address (m=)'
    out['unknown'] = [x for x in pick if x not in known]
    pick = [x for x in pick if x in known]
    out['selected'] = pick[:MAX_SERIES]; out['not_sent'] = pick[MAX_SERIES:]
    out['series'] = [one(x) for x in out['selected']]
    out['candles'] = L3().card('NOT_YET', 'no venue candles for a live day', M.CACHE)
    out['memory'] = L3().wrap({'hours_kept': len(_HOUR), 'ms': int((time.perf_counter() - t0) * 1000), 'snapshot_ran': ran},
                              'u2_livechart: one coin\'s rows of each METRICS hour kept (96 at most)')
    return out
