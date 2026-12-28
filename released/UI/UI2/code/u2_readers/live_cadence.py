#!/usr/bin/env python3
"""u2_readers/live_cadence.py -- is each live metric on time? (UI2 V2.35, UI seat, 2 Nov 2026: that bar is compute time per tick, not this delay).
Reads the tail of the live export (u2_readers.live_export: same files, same reader rule; U2_LIVE_EXPORT plus any folder of U2_LIVE_EXPORT_MORE, colon list).
The cadence is METRICS_V1's step_s, never guessed: a code without a row has none, shows how often it was seen and is never called late.
LATE: the newest value of a code (or coin) ARRIVED (known_at) more than its cadence + ALLOW_S ago, so the next value has not arrived. V2.36: judged by arrival, so the planned wait
for late trades (known after, a number of its own, LIVE4) is never a late flag. Delay of a value = known_at - as_of. V2.37: read_inputs + ticks: LIVE4's trial store U2_LIVE_INPUTS (contracts/live_inputs.json: no header, no contract line, side empty, last column empty_reason; TICKS_HH.tsv compute per producer), always TEST. Missed ticks = gaps in as_of wider than the cadence, inside the part read. READ ONLY. PAPER F258."""
import json
import os
import statistics
import threading
import time

from u2_readers.common import absent
from u2_readers.live_export import CONTRACT_VERSION, contract_of, hour_size, newest_files, tail_lines

TAIL_BYTES = 4_000_000
ALLOW_S = 1.0                 # how uneven arrivals may be; not the owner's compute bar
CACHE_S = 2.0
_LOCK = threading.Lock()
_CACHE = {}


def parse_inputs(lines, seen):
    """LIVE4's trial rows: code, coin, as_of, known, value, stale, side (empty), empty_reason; first of each key wins"""
    out = {}
    for ln in lines:
        c = ln.split('\t')
        if len(c) != 8:
            continue
        try:
            as_of, known = int(c[2]), int(c[3])
        except ValueError:
            continue
        k = (c[0], c[1], as_of)
        if k in seen:
            continue
        seen.add(k)
        out.setdefault((c[0], c[1]), {}).setdefault((0, ''), []).append((as_of, known, c[4], c[5] == '1', c[7]))
    return out


def parse(lines, seen):
    """rows by (code, coin): {key(side, setting): [(as_of, known, value text, stale), ...]}; first of each key wins"""
    out = {}
    for ln in lines:
        if ln.startswith(('code\t', '#')):
            continue
        c = ln.split('\t')
        if len(c) != 8:
            continue
        try:
            as_of, known, side = int(c[2]), int(c[3]), int(c[6])
        except ValueError:
            continue
        k = (c[0], c[1], as_of, side, c[7])
        if k in seen:
            continue
        seen.add(k)
        out.setdefault((c[0], c[1]), {}).setdefault((side, c[7]), []).append((as_of, known, c[4], c[5] == '1'))
    return out


def merge(a, b):
    for k, v in b.items():
        d = a.setdefault(k, {})
        for s, rows in v.items():
            d.setdefault(s, []).extend(rows)
    return a


def read_root(root, n_bytes=None):
    """the tail of one export folder: (rows, files read, card)"""
    n_bytes = TAIL_BYTES if n_bytes is None else n_bytes
    files = newest_files(root)
    if not files:
        return {}, [], absent('NOT_YET', 'no export file yet under this folder', root)
    v = contract_of(files[0])
    if v != CONTRACT_VERSION:
        return {}, [], absent('BREAK', 'the export says contract_version %s, this UI reads %d' % (v, CONTRACT_VERSION), files[0])
    seen, rows, read = set(), {}, []
    for p in reversed(files):
        take = min(hour_size(p), n_bytes) if p == files[0] else max(0, n_bytes - hour_size(files[0]))
        if take:
            merge(rows, parse(tail_lines(p, take), seen))
            read.append(p)
    return rows, read, None


def read_inputs(root, n_bytes=None):
    """the tail of the trial store: (rows, files read, card)"""
    n_bytes = TAIL_BYTES if n_bytes is None else n_bytes
    files = newest_files(root)
    if not files:
        return {}, [], absent('NOT_YET', 'no file of the live inputs trial yet under this folder', root)
    seen, rows, read = set(), {}, []
    for p in reversed(files):
        take = min(hour_size(p), n_bytes) if p == files[0] else max(0, n_bytes - hour_size(files[0]))
        if take:
            merge(rows, parse_inputs(tail_lines(p, take), seen))
            read.append(p)
    return rows, read, None


def ticks(root, n_bytes=300_000):
    """compute per tick from TICKS_HH.tsv: per producer newest, median, worst; per tick (contract: the sum per tick_us), split by the clock it fell on"""
    days = sorted((n for n in (os.listdir(root) if os.path.isdir(root) else []) if n.startswith('day=')), reverse=True)
    from u2_readers import live_rows as LR                  # V2.50: TICKS_HH.tsv, or its parquet or arrow parts (LIVE4: columns c0..c4, the field texts)
    hrs = LR.newest(root, 'TICKS', 1) if days else []
    if not hrs:
        return {'card': absent('NOT_YET', 'no compute time file yet', root), 'producers': [], 'clocks': []}
    f0, _ = LR.form(*hrs[0])
    path = os.path.join(hrs[0][0], hrs[0][1] + '.tsv') if f0 == 'tsv' else os.path.join(*hrs[0])
    per, tot, pub = {}, {}, {}
    for ln in tail_lines(path, n_bytes):
        c = ln.split('\t')
        if len(c) != 5:
            continue
        try:
            t, ms, p = int(c[0]), float(c[3]), int(c[4])
        except ValueError:
            continue
        per.setdefault(c[1], []).append(ms)
        tot[t] = tot.get(t, 0.0) + ms
        pub[t] = p
    prods = [{'producer': k, 'newest_ms': v[-1], 'median_ms': round(statistics.median(v), 1), 'worst_ms': max(v), 'n': len(v)} for k, v in sorted(per.items())]
    clocks = []
    for name, keep in (('1 min tick', lambda t: t % 60000000 == 0), ('30 s tick', lambda t: t % 30000000 == 0 and t % 60000000), ('5 s tick', lambda t: t % 30000000)):
        ts = sorted(t for t in tot if keep(t))
        if ts:
            v = [tot[t] for t in ts]
            clocks.append({'clock': name, 'newest_ms': round(v[-1], 1), 'median_ms': round(statistics.median(v), 1), 'worst_ms': round(max(v), 1), 'n': len(v), 'over_1s': sum(x > 1000 for x in v), 'over_100ms': sum(x > 100 for x in v)})
    return {'read_from': path, 'producers': prods, 'clocks': clocks}


def contract_cadence(path=None):
    """cadence from the store's contract, in numbers: {code: s}, rest"""
    path = path or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'contracts', 'live_inputs.json')
    d = json.load(open(path))['cadence_s']
    return {c: float(k) for k, v in d.items() if k != 'rest' for c in v}, float(d['rest'])


def pct(sorted_vals, q):
    return sorted_vals[min(len(sorted_vals) - 1, int(q * len(sorted_vals)))]


def missed_ticks(times, cadence_us):
    """ticks that should lie between the sorted moments and do not (a gap of 2 cadences = 1 missed)"""
    n = 0
    for a, b in zip(times, times[1:]):
        if b - a > cadence_us:
            n += (b - a) // cadence_us - (0 if (b - a) % cadence_us else 1)
    return n


def empties(sides):
    n, why = 0, {}
    for rs in sides.values():
        for r in rs:
            if r[2] == 'NaN':
                n += 1
                if len(r) > 4 and r[4]:
                    why[r[4]] = why.get(r[4], 0) + 1
    return n, why


def state_of(since_arrival_s, cadence_s):
    if cadence_s is None:
        return 'NO_CADENCE'
    return 'LATE' if since_arrival_s > cadence_s + ALLOW_S else 'ON_TIME'


def code_rows(rows, cadence_of, now):
    """one row per code: the worst first"""
    by = {}
    for (code, coin), sides in rows.items():
        by.setdefault(code, []).append((coin, sides))
    out = []
    for code, coins in by.items():
        cad, name = cadence_of(code)
        delays, gaps = [], []
        new = arrived = 0
        empty, why = 0, {}
        missed = behind = 0
        for coin, sides in coins:
            coin_new = coin_arr = 0
            e, w = empties(sides)
            empty += e
            for k2, v2 in w.items():
                why[k2] = why.get(k2, 0) + v2
            for s, rs in sides.items():
                ts = sorted({r[0] for r in rs})
                coin_new = max(coin_new, ts[-1])
                coin_arr = max(coin_arr, max(r[1] for r in rs))
                delays.extend((r[1] - r[0]) / 1e6 for r in rs)
                gaps.extend((b - a) / 1e6 for a, b in zip(ts, ts[1:]))
                if cad:
                    missed += missed_ticks(ts, int(cad * 1e6))
            new = max(new, coin_new)
            arrived = max(arrived, coin_arr)
            if cad and now - coin_arr / 1e6 > cad + ALLOW_S:
                behind += 1
        delays.sort()
        age = round(now - new / 1e6, 1)
        since = round(now - arrived / 1e6, 1)
        out.append({'code': code, 'name': name, 'cadence_s': cad, 'seen_every_s': round(statistics.median(gaps), 1) if gaps else None, 'coins': len(coins), 'coins_late': behind,
                    'newest_as_of_us': new, 'age_s': age, 'since_arrival_s': since, 'state': state_of(since, cad), 'compute_ms': None, 'empty': empty, 'empty_why': why, 'missed': missed if cad else None,
                    'delay_p50_s': round(pct(delays, .5), 2), 'delay_p99_s': round(pct(delays, .99), 2), 'delay_max_s': round(delays[-1], 2)})
    order = {'LATE': 0, 'ON_TIME': 1, 'NO_CADENCE': 2}
    out.sort(key=lambda r: (order[r['state']], r['code']))
    return out


def value_word(text):
    """a number, None for NaN or empty, or the word itself (V2.38: some context readings are words)"""
    if text in ('NaN', ''):
        return None
    try:
        return float(text)
    except ValueError:
        return text


def coin_rows(rows, code, cadence_of, now):
    """the newest value per coin, side and setting of one code"""
    cad = cadence_of(code)[0]
    out = []
    for (c, coin), sides in rows.items():
        if c != code:
            continue
        for (side, setting), rs in sides.items():
            r = max(rs, key=lambda x: x[0])
            age = round(now - r[0] / 1e6, 1)
            since = round(now - r[1] / 1e6, 1)
            out.append({'coin': coin, 'side': side, 'setting': setting, 'value': value_word(r[2]), 'as_of_us': r[0], 'age_s': age,
                        'delay_s': round((r[1] - r[0]) / 1e6, 2), 'stale': r[3], 'empty_reason': r[4] if len(r) > 4 else '', 'since_arrival_s': since, 'state': state_of(since, cad)})
    out.sort(key=lambda r: (r['coin'], r['side'], r['setting']))
    return out


def _roots():
    more = [p for p in os.environ.get('U2_LIVE_EXPORT_MORE', '').split(':') if p]
    return [os.environ.get('U2_LIVE_EXPORT', '')] + more


def scan(now):
    with _LOCK:
        if 0 <= now - _CACHE.get('at', -1e18) < CACHE_S and _CACHE.get('roots') == _roots():
            return _CACHE['v']
        rows, read, cards = {}, [], []
        for root in _roots():
            r, f, c = read_root(root)
            merge(rows, r)
            read += f
            if c:
                cards.append(c)
        ir = os.environ.get('U2_LIVE_INPUTS', '')
        i_rows, i_read, i_card = read_inputs(ir) if ir else ({}, [], None)
        v = {'rows': rows, 'read': read, 'cards': cards, 'i_rows': i_rows, 'i_read': i_read, 'i_card': i_card, 'i_ticks': ticks(ir) if ir else None}
        _CACHE.update(at=now, v=v, roots=_roots())
        return v


def inputs_cadence(cadence_of):
    """the register first; the store's contract for a code the register does not list"""
    listed, rest = contract_cadence()

    def of(code):
        c, name = cadence_of(code)
        return (c if c else listed.get(code, rest)), name
    return of


def answer(cadence_of, code=None, now=None, store=None):
    now = time.time() if now is None else now
    s = scan(now)
    codes = code_rows(s['rows'], cadence_of, now)
    out = {'codes': codes, 'read_from': s['read'], 'cards': s['cards'], 'tail_bytes': TAIL_BYTES, 'allow_s': ALLOW_S, 'now_us': int(now * 1e6),
           'late': sum(r['state'] == 'LATE' for r in codes), 'on_time': sum(r['state'] == 'ON_TIME' for r in codes), 'no_cadence': sum(r['state'] == 'NO_CADENCE' for r in codes)}
    if code and store != 'inputs':
        out['code'] = code
        out['coins'] = coin_rows(s['rows'], code, cadence_of, now)
    if os.environ.get('U2_LIVE_INPUTS'):
        of = inputs_cadence(cadence_of)
        ic = code_rows(s['i_rows'], of, now)
        out['inputs'] = {'test': True, 'codes': ic, 'read_from': s['i_read'], 'card': s['i_card'], 'ticks': s['i_ticks'], 'late': sum(r['state'] == 'LATE' for r in ic), 'on_time': sum(r['state'] == 'ON_TIME' for r in ic), 'missed': sum(r['missed'] or 0 for r in ic)}
        if code and store == 'inputs':
            out['code'] = code
            out['store'] = 'inputs'
            out['coins'] = coin_rows(s['i_rows'], code, of, now)
    return out
