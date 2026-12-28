"""PX3S v2 FROM TARDIS TRADES v1 (BED, 16 Oct 2026; EDGE1 14:35:26Z 'PX-YEAR WHO: BED builds px3s_v2's Tardis reader (bins_3s_v2
unchanged, tests first)'; tests test_px3s_tardis_v1.py written first, red first). Turns Tardis's downloadable trades CSV into PX3S v2
day files with px3s_v2.bins_3s_v2 and write_px3s_v2 UNCHANGED (the same bins, the same text as the aggTrades path).
INPUT  one gzip CSV a coin and UTC day, header exchange,symbol,timestamp,local_timestamp,id,side,price,amount (Tardis's documented
       'trades' columns). timestamp = the EXCHANGE time (microseconds); local_timestamp = Tardis's ARRIVAL time, which orders the file
       and decides its day. side = the taker's side: 'sell' = the buyer was the maker (is_buyer_maker true).
THE DAY  = the EXCHANGE day: day D's trades are those with timestamp in [D, D+1 day), read from files D-1, D and D+1 (a trade of D that
       arrived after midnight sits in file D+1; one whose arrival clock ran behind sits at the end of file D-1). So D's bins end in
       (D, D+1 day], as every PX3S v2 file. File D+1 absent: NOT_READY (D's late arrivals unknown), nothing written. File D absent:
       NO_FILE. File D-1 absent: built, prev_missing said.
ORDER  sorted by (exchange time, id); rows out of exchange order inside a file are counted (out_of_order), never dropped; an id seen
       twice is kept once, counted (repeated; conflicting when the two rows differ).
REFUSED  a row that does not parse (a field missing, a side not buy or sell, a price or amount not a finite number above 0, another
       symbol): BadRow, named with the file and line; nothing written. Floats are parsed as Python's float (round trip), as the
       aggTrades reader parses them.
NOT HERE  the guard (the runner asks it before any file), the folder (ARCH names it), the comparison with block 1 (KILL's test).
python3 -B px3s_tardis_v1.py <tardis folder> <out folder> <coin,...> <YYYYMMDD,...>   (one runner job; prints one line a coin-day)"""
import csv
import datetime as dt
import gzip
import math
import os
import sys

import px3s_v2 as V

SYMBOLS = {'PEPE': '1000PEPEUSDT', 'SHIB': '1000SHIBUSDT'}            # COIN_SYMBOLS_V1 a54b361f, as step4_read_v11
FILE = os.environ.get('PX_TARDIS_FILE', 'binance-futures_trades_{date}_{symbol}.csv.gz')   # Tardis's default name; ARCH may name another
HDR = ['exchange', 'symbol', 'timestamp', 'local_timestamp', 'id', 'side', 'price', 'amount']
US = 1_000_000
_CACHE = {}                                                           # path -> parsed rows (the last 3 files: a run walks days in order


class BadRow(ValueError):
    pass


def symbol(coin):
    return SYMBOLS.get(coin, coin + 'USDT')


def file_name(coin, day):
    return FILE.format(date='%s-%s-%s' % (day[:4], day[4:6], day[6:]), symbol=symbol(coin))


def _day(d, k):
    return (dt.datetime.strptime(d, '%Y%m%d') + dt.timedelta(days=k)).strftime('%Y%m%d')


def day_s(d):
    return int(dt.datetime.strptime(d, '%Y%m%d').replace(tzinfo=dt.timezone.utc).timestamp())


def _num(x):
    v = float(x)
    if not (math.isfinite(v) and v > 0):
        raise ValueError(x)
    return v


def parse_file(path, coin):
    """-> (rows [(ts_us, id, price, amount, is_buyer_maker)] in file order, out_of_order count); BadRow on any bad row"""
    key = (path, os.path.getmtime(path))
    if key in _CACHE:
        return _CACHE[key]
    sym, rows, ooo, last = symbol(coin), [], 0, None
    name = os.path.basename(path)
    with gzip.open(path, 'rt', newline='') as f:
        r = csv.reader(f)
        head = next(r, None)
        if head != HDR:
            raise BadRow('%s line 1: header %r, not %r' % (name, head, HDR))
        for n, x in enumerate(r, start=2):
            try:
                if len(x) != 8 or x[1] != sym or x[5] not in ('buy', 'sell'):
                    raise ValueError('fields %d, symbol %r, side %r' % (len(x), x[1] if len(x) > 1 else None, x[5] if len(x) > 5 else None))
                ts, tid = int(x[2]), int(x[4])
                row = (ts, tid, _num(x[6]), _num(x[7]), x[5] == 'sell')
            except (ValueError, IndexError) as e:
                raise BadRow('%s line %d: %s (%s)' % (name, n, ','.join(x)[:120], e))
            if last is not None and ts < last:
                ooo += 1
            last = ts
            rows.append(row)
    out = (rows, ooo)
    if len(_CACHE) >= 3:
        _CACHE.pop(next(iter(_CACHE)))
    _CACHE[key] = out
    return out


def day_trades(src, coin, day):
    """the day's trades (t_ms, price, qty, is_buyer_maker) for bins_3s_v2, by exchange time, and the counts"""
    a, b = day_s(day) * US, day_s(_day(day, 1)) * US
    got, info = [], dict(out_of_order=0, repeated=0, conflicting=0, from_prev=0, from_next=0, prev_missing=False)
    for k, tag in ((-1, 'from_prev'), (0, None), (1, 'from_next')):
        p = os.path.join(src, file_name(coin, _day(day, k)))
        if not os.path.exists(p):
            if k == -1:
                info['prev_missing'] = True
                continue
            raise FileNotFoundError(p)
        rows, ooo = parse_file(p, coin)
        mine = [x for x in rows if a <= x[0] < b]
        if k == 0:
            info['out_of_order'] = ooo
        else:
            info[tag] = len(mine)
        got += mine
    got.sort(key=lambda x: (x[0], x[1]))
    seen, trades = {}, []
    for x in got:
        if x[1] in seen:
            info['repeated'] += 1; info['conflicting'] += seen[x[1]] != x
            continue
        seen[x[1]] = x
        trades.append((x[0] // 1000, x[2], x[3], x[4]))
    info['trades'] = trades
    return info


def day_bins(src, coin, day):
    info = day_trades(src, coin, day)
    info['rows'] = V.bins_3s_v2(info['trades'], day_s(day), day_s(_day(day, 1)))
    return info


def build_day(src, coin, day, out):
    if not os.path.exists(os.path.join(src, file_name(coin, day))):
        return dict(status='NO_FILE', coin=coin, day=day)
    if not os.path.exists(os.path.join(src, file_name(coin, _day(day, 1)))):
        return dict(status='NOT_READY', coin=coin, day=day, why='file %s absent' % file_name(coin, _day(day, 1)))
    info = day_bins(src, coin, day)
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, 'PX3S2_%s_%s.tsv' % (coin, day))
    V.write_px3s_v2(info['rows'], path)                               # mode 'x': never over a file
    bad = V.check_hi_lo(info['rows'])
    info.update(status='BUILT' if not bad else 'HILO_FAIL', path=path, coin=coin, day=day, n_rows=len(info['rows']),
                n_trades=len(info['trades']), hilo_fail=len(bad))
    info.pop('trades'); info.pop('rows')
    return info


if __name__ == '__main__':
    SRC, OUT, COINS, DAYS = sys.argv[1], sys.argv[2], sys.argv[3].split(','), sys.argv[4].split(',')
    rc = 0
    for c in COINS:
        for d in sorted(DAYS):
            try:
                r = build_day(SRC, c, d, OUT)
            except (BadRow, FileExistsError) as e:
                r = dict(status=type(e).__name__, coin=c, day=d, why=str(e)[:200]); rc = 4
            print('\t'.join('%s=%s' % (k, r[k]) for k in sorted(r)), flush=True)
            rc = rc or (0 if r['status'] in ('BUILT', 'NO_FILE', 'NOT_READY') else 4)
    sys.exit(rc)
