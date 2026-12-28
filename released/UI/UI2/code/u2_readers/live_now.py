#!/usr/bin/env python3
"""u2_readers/live_now.py -- the newest value of every new live metric, for one coin and for the market (UI2 V2.38, UI seat, 3 Nov 2026). Stores of Live/live_inputs (DATA_DICTIONARY.tsv of its release; contracts
live_inputs.json, live_coin.json, live_ctxm.json): U2_LIVE_INPUTS (inputs, coin rows and MARKET), U2_LIVE_COIN (the coin context, about 5 MB a minute) and
U2_LIVE_CTXM (the market context). Same 8 columns, no header; the last column is the empty reason. Only the tail of each newest file is read (TAILS), at most
once every CACHE_S for all coins. Cadence: METRICS_V1 first, then the store's contract. LATE: the newest value of a code arrived (known_at) more than its
cadence + 1 s ago. Names: METRICS_V1 short names; context codes from settings/LIVE_CTX_NAMES_V1.tsv (the released context producer's list). READ ONLY. PAPER F258."""
import os
import threading
import time

from u2_readers.common import absent
from u2_readers.live_cadence import ALLOW_S, contract_cadence, state_of, tail_lines, ticks
from u2_readers.live_export import hour_size, newest_files

STORES = (('inputs', 'U2_LIVE_INPUTS', 4_000_000), ('coin', 'U2_LIVE_COIN', 12_000_000), ('ctxm', 'U2_LIVE_CTXM', 1_500_000))
CACHE_S = 4.0
_LOCK = threading.Lock()
_CACHE = {}
_NAMES = {}


def names(path=None):
    """{code: (label, family, part)} of the context readings; read again when the file changes"""
    path = path or os.environ.get('U2_LIVE_CTX_NAMES', '')
    try:
        st = os.stat(path)
    except OSError:
        return {}
    key = (path, st.st_mtime_ns, st.st_size)
    if _NAMES.get('key') != key:
        d = {}
        for ln in open(path, encoding='utf-8'):
            c = ln.rstrip('\n').split('\t')
            if ln.startswith('#') or len(c) != 4 or c[0] == 'code':
                continue
            d[c[0]] = (c[1], c[2], c[3])
        _NAMES.clear(); _NAMES.update(key=key, v=d)
    return _NAMES['v']


def newest(lines, keep, seen):
    """keep {(code, coin): [as_of, known, value text, stale, reason, n]}: the newest moment, first of each key wins"""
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
        o = keep.get((c[0], c[1]))
        if o is None:
            keep[(c[0], c[1])] = [as_of, known, c[4], c[5] == '1', c[7], 1]
        else:
            o[5] += 1
            if as_of > o[0]:
                o[:5] = [as_of, known, c[4], c[5] == '1', c[7]]
    return keep


def read_store(root, n_bytes):
    files = newest_files(root)
    if not files:
        return {}, [], absent('NOT_YET', 'no file yet under this folder', root)
    keep, seen, read = {}, set(), []
    for p in reversed(files):
        take = min(hour_size(p), n_bytes) if p == files[0] else max(0, n_bytes - hour_size(files[0]))
        if take:
            newest(tail_lines(p, take), keep, seen)
            read.append(p)
    return keep, read, None


def scan(now):
    with _LOCK:
        if 0 <= now - _CACHE.get('at', -1e18) < CACHE_S:
            return _CACHE['v']
        v = {}
        for store, key, n in STORES:
            root = os.environ.get(key, '')
            if not root:
                continue
            keep, read, card = read_store(root, n)
            v[store] = {'keep': keep, 'read': read, 'card': card, 'ticks': ticks(root)}
        _CACHE.update(at=now, v=v)
        return v


def value_of(text):
    """a number, None for NaN or empty, or the word itself (some context readings are words, e.g. LONGS_PAY)"""
    if text in ('NaN', ''):
        return None
    try:
        return float(text)
    except ValueError:
        return text


def group_of(code, nm):
    """(group, name): a register family (A1, C1 ...) or a context part with its family word"""
    if code in nm:
        label, fam, part = nm[code]
        return '%s %s' % (part, fam), label
    p = code.split('.')
    return ('.'.join(p[:2]) if p[0] == 'X1' else p[0]), ''


def rows_for(keep, who, cadence_of, nm, now):
    out = []
    for (code, coin), r in keep.items():
        if coin != who:
            continue
        cad, short = cadence_of(code)
        grp, label = group_of(code, nm)
        since = round(now - r[1] / 1e6, 1)
        out.append({'code': code, 'group': grp, 'name': label or short, 'value': value_of(r[2]), 'empty_reason': r[4],
                    'as_of_us': r[0], 'age_s': round(now - r[0] / 1e6, 1), 'since_arrival_s': since, 'delay_s': round((r[1] - r[0]) / 1e6, 2),
                    'cadence_s': cad, 'state': state_of(since, cad), 'stale': r[3], 'seen': r[5]})
    out.sort(key=lambda x: (x['group'], x['code']))
    return out


def groups(rows):
    g = {}
    for r in rows:
        x = g.setdefault(r['group'], {'group': r['group'], 'n': 0, 'late': 0, 'empty': 0})
        x['n'] += 1; x['late'] += r['state'] == 'LATE'; x['empty'] += r['value'] is None
    return sorted(g.values(), key=lambda x: (-x['late'], x['group']))


def gaps(root):
    """V2.44: Live/live_inputs V0_12's GAPS.tsv of the newest day: the minutes the process wrote nothing, and why (never backfilled)"""
    try:
        days = sorted((n for n in os.listdir(root) if n.startswith('day=') and len(n) == 12), reverse=True)
    except OSError:
        return {'rows': [], 'read_from': root}
    for d in days[:1]:
        pp = os.path.join(root, d, 'GAPS.parquet')          # V2.51: LIVE4 V0_14_2 writes the gap log typed (same columns); each value given as text
        if os.path.exists(pp):
            try:
                import pyarrow.parquet as pq
                t = pq.read_table(pp)
                cols = {k: t.column(k).to_pylist() for k in t.column_names}
                rows = [{k: ('' if cols[k][i] is None else str(cols[k][i])) for k in t.column_names} for i in range(t.num_rows)]
                return {'rows': rows, 'read_from': pp}
            except Exception as ex:
                return {'rows': [], 'read_from': pp, 'card': absent('BREAK', 'GAPS.parquet unreadable: %s' % ex, pp)}
        p = os.path.join(root, d, 'GAPS.tsv')
        try:
            lines = [l.rstrip('\n').split('\t') for l in open(p, encoding='utf-8') if l.strip()]
        except OSError:
            return {'rows': [], 'read_from': p, 'card': absent('HAVE', 'no GAPS.tsv for this day: no gap written', p)}
        head = lines[0] if lines else []
        rows = [dict(zip(head, r)) for r in lines[1:] if len(r) == len(head)]
        return {'rows': rows, 'read_from': p}
    return {'rows': [], 'read_from': root}


def answer(cadence_of, coin, now=None):
    now = time.time() if now is None else now
    s = scan(now)
    if not s:
        return {'card': absent('NOT_YET', 'no store of the new live metrics is set in the settings', '')}
    listed, rest = contract_cadence()

    def cad(code):
        c, short = cadence_of(code)
        return (c if c else listed.get(code, rest)), short
    nm = names()
    out = {'test': True, 'coin': coin, 'allow_s': ALLOW_S, 'stores': {}, 'gaps': gaps(os.environ.get('U2_LIVE_INPUTS', ''))}
    coin_rows, mkt_rows = [], []
    for store, v in s.items():
        out['stores'][store] = {'read_from': v['read'], 'card': v['card'], 'clocks': (v['ticks'] or {}).get('clocks', []), 'ticks_from': (v['ticks'] or {}).get('read_from')}
        coin_rows += rows_for(v['keep'], coin, cad, nm, now)
        mkt_rows += rows_for(v['keep'], 'MARKET', cad, nm, now)
    for k, rows in (('coin_rows', coin_rows), ('market_rows', mkt_rows)):
        rows.sort(key=lambda x: (x['group'], x['code']))
        out[k] = rows
        out[k.replace('rows', 'groups')] = groups(rows)
        out[k.replace('rows', 'late')] = sum(r['state'] == 'LATE' for r in rows)
    return out
