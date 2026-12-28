"""PX3S v2 FROM TARDIS TRADES v3 (BED, 16 Oct 2026; tests test_px3s_tardis_v3.py written first, red first) = px3s_tardis_v2 24c09bd0
with ONE change: a row whose amount is exactly 0 (price > 0, side, symbol good) is DROPPED and COUNTED, never refused. Jobs 13374,
13375, 13389: ZEC trades_ZECUSDT_2025-10-15.csv.gz line 1520386 (10:30:28.285Z, 270.85, amount 0, id 421639947) made v2 refuse
14, 15, 16 Oct 2025. An amount-0 row moves no money; its price is not a trade's price. day_arrays gives zero_amount (the dropped rows
of day D) and zero_lines [(file, line, exchange time us, id), ...] (EDGE1 18:33:18Z YES: 'named (file, line, time, id)'). A negative, NaN or infinite amount is still refused, named by file and line.
v2's text:
PX3S v2 FROM TARDIS TRADES v2 (BED, 16 Oct 2026; EDGE1 15:04:18Z 'the per-day build scripts ... each day checked'; tests
test_px3s_tardis_v2.py written first, red first) = px3s_tardis_v1 7bffa7000bb490ca, every rule kept (the day = the exchange day from files
D-1, D, D+1; sorted by (exchange time, id); out of order counted; a repeated id kept once, counted, conflicting counted; NOT_READY,
NO_FILE, prev_missing; a bad row refused, named by file and line), with THREE changes:
(1) COLUMNS: a file is read by pandas' C reader in chunks into numpy columns (time, id: int64; price, amount: float64 parsed round trip,
    the same double as Python's float()); v1 held every row of 3 files as Python tuples (HYPE 10 Nov: peak 1,081 MB, job 13310). The day's
    trades go to px3s_v2.bins_3s_v2 UNCHANGED as Python numbers, a million at a time. On any refusal the file is read again by v1's own
    parse_file, so the refusal names the same line v1 names. (v3: by v1's loop with v3's amount rule.)
(2) THE ROSTER: use_roster(load_roster(ROSTER_20260112.csv)) maps coin -> binance_symbol (EDGE1 15:00:45Z); a coin not in it is refused
    (KeyError). Without a roster, v1's map.
(3) THE FILE: PX3S2_<coin>_<D>.tsv.gz (gzip, mode x, no name, mtime 0); its text = write_px3s_v2's, bit for bit (test Y2).
python3 -B px3s_tardis_v3.py <tardis folder> <out folder> <coin,...> <YYYYMMDD,...> [roster.csv]   (prints one line a coin-day)"""
import csv
import gzip
import math
import os
import sys

import numpy as np
import pandas as pd

import px3s_v2 as V
import px3s_tardis_v1 as T1

BadRow, day_s, _day, HDR, US = T1.BadRow, T1.day_s, T1._day, T1.HDR, T1.US
ROSTER = None
CHUNK = 2_000_000
_CACHE = {}


def load_roster(path):
    rows = csv.DictReader(l for l in open(path) if not l.startswith('#'))
    return {r['coin']: r['binance_symbol'] for r in rows if r.get('coin') and r.get('binance_symbol')}


def use_roster(r):
    global ROSTER
    ROSTER = r


def symbol(coin):
    return ROSTER[coin] if ROSTER is not None else T1.symbol(coin)


def file_name(coin, day):
    return T1.FILE.format(date='%s-%s-%s' % (day[:4], day[4:6], day[6:]), symbol=symbol(coin))


def _amount(x):
    """v3's amount: finite and >= 0 (an exact 0 is dropped and counted later); v1's _num for prices"""
    v = float(x)
    if not (math.isfinite(v) and v >= 0):
        raise ValueError(x)
    return v


def _refuse(path, coin, why):
    """names the first bad line by v1's own loop (the same message form), with v3's one change: an amount of exactly 0 is not bad;
    if no line is bad by these rules, the C reader's own reason is given"""
    sym, name = symbol(coin), os.path.basename(path)
    with gzip.open(path, 'rt', newline='') as f:
        r = csv.reader(f)
        head = next(r, None)
        if head != HDR:
            raise BadRow('%s line 1: header %r, not %r' % (name, head, HDR))
        for n, x in enumerate(r, start=2):
            try:
                if len(x) != 8 or x[1] != sym or x[5] not in ('buy', 'sell'):
                    raise ValueError('fields %d, symbol %r, side %r' % (len(x), x[1] if len(x) > 1 else None, x[5] if len(x) > 5 else None))
                int(x[2]), int(x[4]), T1._num(x[6]), _amount(x[7])
            except (ValueError, IndexError) as e:
                raise BadRow('%s line %d: %s (%s)' % (name, n, ','.join(x)[:120], e))
    raise BadRow('%s: refused by the C reader (%s) where v3\'s line rules read it' % (name, why))


def parse_file(path, coin):
    """-> (columns ts, id, px, qty, sell (numpy), out_of_order count, amount-0 rows {ts, line, id}); BadRow on a bad row"""
    key = (path, os.path.getmtime(path))
    if key in _CACHE:
        return _CACHE[key]
    with gzip.open(path, 'rt', newline='') as f:
        head = next(csv.reader(f), None)
    if head != HDR:
        raise BadRow('%s line 1: header %r, not %r' % (os.path.basename(path), head, HDR))
    sym = symbol(coin)
    cols = {k: [] for k in ('ts', 'id', 'px', 'qty', 'sell', 'zts', 'zline', 'zid')}
    try:
        it = pd.read_csv(path, compression='gzip', header=0, usecols=['symbol', 'timestamp', 'id', 'side', 'price', 'amount'],
                         dtype={'symbol': str, 'timestamp': 'int64', 'id': 'int64', 'side': str, 'price': 'float64', 'amount': 'float64'},
                         float_precision='round_trip', chunksize=CHUNK, engine='c', na_filter=True, keep_default_na=False,
                         na_values=[''])
        for c in it:
            px, qty = c['price'].to_numpy(), c['amount'].to_numpy()
            side = c['side'].to_numpy()
            if c.isna().to_numpy().any() or not (c['symbol'].to_numpy() == sym).all() \
                    or not np.isin(side, ['buy', 'sell']).all() \
                    or not (np.isfinite(px) & (px > 0) & np.isfinite(qty) & (qty >= 0)).all():
                _refuse(path, coin, 'a value')
            zero = qty == 0                                               # v3: dropped and counted, never a trade
            ts = c['timestamp'].to_numpy(np.int64)
            if zero.any():
                cols['zts'].append(ts[zero]); cols['zline'].append(c.index.to_numpy(np.int64)[zero] + 2)   # header = line 1
                cols['zid'].append(c['id'].to_numpy(np.int64)[zero])
            k = ~zero
            cols['ts'].append(ts[k]); cols['id'].append(c['id'].to_numpy(np.int64)[k])
            cols['px'].append(px[k].astype(np.float64)); cols['qty'].append(qty[k].astype(np.float64)); cols['sell'].append(side[k] == 'sell')
    except BadRow:
        raise
    except (ValueError, pd.errors.ParserError) as e:
        _refuse(path, coin, str(e)[:120])
    z = {k: (np.concatenate(v) if v else np.zeros(0, dtype={'sell': bool, 'px': float, 'qty': float}.get(k, np.int64)))
         for k, v in cols.items()}
    ooo = int((z['ts'][1:] < z['ts'][:-1]).sum())
    zz = {'ts': z.pop('zts'), 'line': z.pop('zline'), 'id': z.pop('zid')}
    out = (z, ooo, zz)
    if len(_CACHE) >= 3:
        _CACHE.pop(next(iter(_CACHE)))
    _CACHE[key] = out
    return out


def _gen(t_ms, px, qty, sell, step=1_000_000):
    for s in range(0, len(t_ms), step):
        e = s + step
        yield from zip(t_ms[s:e].tolist(), px[s:e].tolist(), qty[s:e].tolist(), sell[s:e].tolist())


def day_arrays(src, coin, day):
    """the day's trades as columns (sorted, one row an id) and v1's counts"""
    a, b = day_s(day) * US, day_s(_day(day, 1)) * US
    info = dict(out_of_order=0, repeated=0, conflicting=0, from_prev=0, from_next=0, prev_missing=False,
                zero_amount=0, zero_lines=[])
    parts = []
    for k, tag in ((-1, 'from_prev'), (0, None), (1, 'from_next')):
        p = os.path.join(src, file_name(coin, _day(day, k)))
        if not os.path.exists(p):
            if k == -1:
                info['prev_missing'] = True
                continue
            raise FileNotFoundError(p)
        z, ooo, zz = parse_file(p, coin)
        m = (z['ts'] >= a) & (z['ts'] < b)
        mz = (zz['ts'] >= a) & (zz['ts'] < b)
        info['zero_lines'] += [(os.path.basename(p), int(n), int(t), int(i))
                               for n, t, i in zip(zz['line'][mz].tolist(), zz['ts'][mz].tolist(), zz['id'][mz].tolist())]
        if k == 0:
            info['out_of_order'] = ooo
        else:
            info[tag] = int(m.sum())
        parts.append({c: v[m] for c, v in z.items()})
    g = {c: np.concatenate([q[c] for q in parts]) for c in parts[0]}
    o = np.lexsort((g['id'], g['ts']))                                # by time, then id; stable, as v1's sort
    g = {c: v[o] for c, v in g.items()}
    _, first, inv = np.unique(g['id'], return_index=True, return_inverse=True)
    keep = np.zeros(len(g['id']), bool); keep[first] = True
    kept_at = first[inv]
    drop = ~keep
    info['repeated'] = int(drop.sum())
    if drop.any():
        k = kept_at[drop]; d = np.nonzero(drop)[0]
        diff = (g['ts'][d] != g['ts'][k]) | (g['px'][d] != g['px'][k]) | (g['qty'][d] != g['qty'][k]) | (g['sell'][d] != g['sell'][k])
        info['conflicting'] = int(diff.sum())
    g = {c: v[keep] for c, v in g.items()}
    info['zero_amount'] = len(info['zero_lines'])
    info['cols'] = g
    return info


def day_trades(src, coin, day):
    """v1's form: the day's trades as a list of (t_ms, price, qty, is_buyer_maker) Python tuples (tests; bins read _gen)"""
    info = day_arrays(src, coin, day)
    g = info.pop('cols')
    info['trades'] = list(_gen(g['ts'] // 1000, g['px'], g['qty'], g['sell']))
    return info


def day_bins(src, coin, day):
    info = day_arrays(src, coin, day)
    g = info.pop('cols')
    info['n_trades'] = len(g['ts'])
    info['rows'] = V.bins_3s_v2(_gen(g['ts'] // 1000, g['px'], g['qty'], g['sell']), day_s(day), day_s(_day(day, 1)))
    return info


def write_gz(rows, path):
    """write_px3s_v2's text, gzip, never over a file"""
    with open(path, 'xb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as f:
        f.write(b't_end\tt_last_ms\tpx\tn\tbuy_usd\tsell_usd\thi\tlo\n')
        buf = []
        for te, tl, px, n, bu, se, hi, lo in rows:
            buf.append(f'{te}\t{tl}\t{px!r}\t{n}\t{bu!r}\t{se!r}\t{hi!r}\t{lo!r}\n')
            if len(buf) >= 10_000:
                f.write(''.join(buf).encode()); buf = []
        f.write(''.join(buf).encode())


def build_day(src, coin, day, out):
    if not os.path.exists(os.path.join(src, file_name(coin, day))):
        return dict(status='NO_FILE', coin=coin, day=day)
    if not os.path.exists(os.path.join(src, file_name(coin, _day(day, 1)))):
        return dict(status='NOT_READY', coin=coin, day=day, why='file %s absent' % file_name(coin, _day(day, 1)))
    path = os.path.join(out, 'PX3S2_%s_%s.tsv.gz' % (coin, day))
    if os.path.exists(path):
        raise FileExistsError(path)
    info = day_bins(src, coin, day)
    os.makedirs(out, exist_ok=True)
    write_gz(info['rows'], path)
    bad = V.check_hi_lo(info['rows'])
    info.update(status='BUILT' if not bad else 'HILO_FAIL', path=path, coin=coin, day=day, n_rows=len(info['rows']), hilo_fail=len(bad))
    info.pop('rows')
    return info


if __name__ == '__main__':
    SRC, OUT, COINS, DAYS = sys.argv[1], sys.argv[2], sys.argv[3].split(','), sys.argv[4].split(',')
    if len(sys.argv) > 5:
        use_roster(load_roster(sys.argv[5]))
    rc = 0
    for c in COINS:
        for d in sorted(DAYS):
            try:
                r = build_day(SRC, c, d, OUT)
            except (BadRow, FileExistsError, KeyError) as e:
                r = dict(status=type(e).__name__, coin=c, day=d, why=str(e)[:200]); rc = 4
            print('\t'.join('%s=%s' % (k, r[k]) for k in sorted(r)), flush=True)
            rc = rc or (0 if r['status'] in ('BUILT', 'NO_FILE', 'NOT_READY') else 4)
    sys.exit(rc)
