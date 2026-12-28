"""make_price_past_v1.py (LAYERS, 22 Oct 2026; THE ) = BED's team/PRICES/code/make_price_tardis_v5.py 33162cd58b748c7c
ONE change: day D's PRICE reads the trades files of D-1 and D only, NEVER D+1's: no NOT_READY (D+1 absent is no reason), from_next always 0.
A day-D trade whose receipt time fell after midnight sits in D+1's Tardis file and is NOT in D's PRICE (the owner's rule). Everything else as
v5 (the guard, the roster, the bins, write_bins, the receipt). v5's text follows.
make_price_tardis_v5.py (BED 20 Oct 12:4xZ, N9: 20260605 stopped twice at relief's 3.6 GiB watchdog, J27281, J27652): = v4 a86fa634
with MEMORY lines only in day_bins_lm (values unchanged): the three window parts freed once joined, the sort order and the unique's
inverse freed once used, so one copy of a coin's trades is held at a time. Below: v4 text.) make_price_tardis_v4.py (BED 20 Oct 09:3xZ: = v3 10c81253 with ONE line changed, the run line names this file (TREE 09:25:33Z item). Below: v3 text.) make_price_tardis_v3.py (BED, 20 Oct 2026; = v2 12888fb1 with symbol and side read as pandas categories (J27045: v2 peaked
3,762 MB; no Python string a row), values unchanged. Below: v2's text.) make_price_tardis_v2.py (= v1 01855e9c with ONE change, the MEMORY law (J27041: v1 peaked 5,013 MB on
real days): day_bins_lm parses each trade file a chunk at a time STRAIGHT TO DAY D's WINDOW (every row still checked by v3's rules,
the out-of-order count still over the whole D file, zero-amount rows counted in the window as v3), never holding the three files whole;
the same counts and arrays as px3s_tardis_v3.day_bins (tests). Below: v1's text.
 kanban 6.17, days after 9 Mar 2026; LAB1 06:18:57Z: no new PX3S day, so no text).
One day from Tardis trades STRAIGHT to the PRICE part of lab_days: the same per-coin logic as px3s_tardis_day_v4 b8bbb7b3 (roster order,
NOT_LISTED, NOSUCH, ABSENT, EMPTY, NOT_READY when D+1's file is absent, REFUSED on a bad row, HILO_FAIL) and the same bins
(px3s_tardis_v3.day_bins -> px3s_v2.bins_3s_v2, unchanged), but the rows go to lab3/bins.write_bins as arrays, never to a text file.
The arrays are exactly what read_px3s2 would read back from v4's text (te s x 1e6, tl ms x 1e3, px/hi/lo/buy/sell as floats, n int):
the test proves it bit for bit on a planted Tardis world. write_bins refuses by name every rule read_px3s2 refuses.
The PRICE part is written ONLY when the day is COMPLETE (every roster coin CHECKED, NOT_LISTED or NOSUCH), as v4's day receipt; else
nothing is written, the receipt says INCOMPLETE. Missing coins (NOT_LISTED, NOSUCH) are named in the part's coins_missing; sources =
the sha16 of each coin's day-D trades file. Receipt <receipts>/PRICE_DAY_<D>.tsv written LAST (mode x; a second run: _run2, ...).
exit 0 COMPLETE (part written); 3 INCOMPLETE (ABSENT, EMPTY, NOT_READY); 4 a REFUSED, BADBINS or HILO_FAIL coin; 5 a PRICE part of D exists.
THE GUARD is asked first (purpose build) by the caller's guard object (main: lab.guard_v5 as lab/prices.main does).
python3 -B make_price_tardis_v4.py <tardis root (holds binance-futures/)> <lab_days root> <receipts dir> <roster.csv> <e_px2 dir>
    <lab code dir> <lab3 code dir> <D1,D2,...>"""
import hashlib, os, sys
import numpy as np

COLS = ('coin', 'symbol', 'status', 'rows', 'trades', 'out_of_order', 'repeated', 'conflicting', 'from_prev', 'from_next', 'raw_sha16',
        'why')
US = 1_000_000


def rows_to_arrays(rows):
    """bins_3s_v2's rows (te s, tl ms, px, n, buy, sell, hi, lo) -> the 8 arrays read_px3s2 reads from their text"""
    if not rows:
        z = np.zeros(0)
        return dict(te=z.astype(np.int64), tl=z.astype(np.int64), px=z.copy(), hi=z.copy(), lo=z.copy(), n=z.astype(np.int32),
                    buy=z.copy(), sell=z.copy())
    te, tl, px, n, bu, se, hi, lo = (list(c) for c in zip(*rows))
    return dict(te=np.array(te, np.int64) * US, tl=np.array(tl, np.int64) * 1000, px=np.array(px, np.float64),
                hi=np.array(hi, np.float64), lo=np.array(lo, np.float64), n=np.array(n, np.int32),
                buy=np.array(bu, np.float64), sell=np.array(se, np.float64))


def parse_window(T2, path, coin, a, b):
    """v3's parse_file (1c377c48) row for row, each chunk cut to a <= ts < b before it is kept: -> (cols in the window, out-of-order count
    over the WHOLE file's kept rows, zero-amount rows in the window). BadRow exactly as v3 (its _refuse names the first bad line)."""
    import gzip, csv
    pd = T2.pd
    with gzip.open(path, 'rt', newline='') as f:
        head = next(csv.reader(f), None)
    if head != T2.HDR:
        raise T2.BadRow('%s line 1: header %r, not %r' % (os.path.basename(path), head, T2.HDR))
    sym = T2.symbol(coin)
    cols = {k: [] for k in ('ts', 'id', 'px', 'qty', 'sell', 'zts', 'zline', 'zid')}
    ooo, last = 0, None
    try:
        it = pd.read_csv(path, compression='gzip', header=0, usecols=['symbol', 'timestamp', 'id', 'side', 'price', 'amount'],
                         dtype={'symbol': 'category', 'timestamp': 'int64', 'id': 'int64', 'side': 'category', 'price': 'float64', 'amount': 'float64'},
                         float_precision='round_trip', chunksize=CHUNK, engine='c', na_filter=True, keep_default_na=False,
                         na_values=[''])
        for c in it:
            px, qty = c['price'].to_numpy(), c['amount'].to_numpy()
            side = np.asarray(c['side'].astype(object))
            if c.isna().to_numpy().any() or not (np.asarray(c['symbol'].astype(object)) == sym).all() \
                    or not np.isin(side, ['buy', 'sell']).all() \
                    or not (np.isfinite(px) & (px > 0) & np.isfinite(qty) & (qty >= 0)).all():
                T2._refuse(path, coin, 'a value')
            zero = qty == 0
            ts = c['timestamp'].to_numpy(np.int64)
            kts = ts[~zero]
            if len(kts):                                                       # v3's ooo over the whole file's kept rows, by chunks
                ooo += int((kts[1:] < kts[:-1]).sum()) + (1 if last is not None and kts[0] < last else 0)
                last = int(kts[-1])
            w = (ts >= a) & (ts < b)
            zw, kw = zero & w, (~zero) & w
            if zw.any():
                cols['zts'].append(ts[zw]); cols['zline'].append(c.index.to_numpy(np.int64)[zw] + 2)
                cols['zid'].append(c['id'].to_numpy(np.int64)[zw])
            if kw.any():
                cols['ts'].append(ts[kw]); cols['id'].append(c['id'].to_numpy(np.int64)[kw])
                cols['px'].append(px[kw].astype(np.float64)); cols['qty'].append(qty[kw].astype(np.float64)); cols['sell'].append(side[kw] == 'sell')
            del c, px, qty, side, ts, kts
    except T2.BadRow:
        raise
    except (ValueError, pd.errors.ParserError) as e:
        T2._refuse(path, coin, str(e)[:120])
    z = {k: (np.concatenate(v) if v else np.zeros(0, dtype={'sell': bool, 'px': float, 'qty': float}.get(k, np.int64)))
         for k, v in cols.items()}
    zz = {'ts': z.pop('zts'), 'line': z.pop('zline'), 'id': z.pop('zid')}
    return z, ooo, zz


CHUNK = 500_000


def day_bins_lm(T2, src, coin, day):
    """px3s_tardis_v3.day_arrays + day_bins, with parse_window: the same info (out_of_order, repeated, conflicting, from_prev,
    from_next, prev_missing, zero_amount, zero_lines, n_trades, rows)"""
    a, b = T2.day_s(day) * US, T2.day_s(T2._day(day, 1)) * US
    info = dict(out_of_order=0, repeated=0, conflicting=0, from_prev=0, from_next=0, prev_missing=False, zero_amount=0, zero_lines=[])
    parts = []
    for k, tag in ((-1, 'from_prev'), (0, None)):                       # past_v1: never the D+1 file (the owner 11:40 Berlin 22 Oct)
        p = os.path.join(src, T2.file_name(coin, T2._day(day, k)))
        if not os.path.exists(p):
            if k == -1:
                info['prev_missing'] = True
                continue
            raise FileNotFoundError(p)
        z, ooo, zz = parse_window(T2, p, coin, a, b)
        info['zero_lines'] += [(os.path.basename(p), int(n), int(t), int(i))
                               for n, t, i in zip(zz['line'].tolist(), zz['ts'].tolist(), zz['id'].tolist())]
        if k == 0:
            info['out_of_order'] = ooo
        else:
            info[tag] = int(len(z['ts']))
        parts.append(z)
    g = {}
    for c in list(parts[0]):
        g[c] = np.concatenate([q.pop(c) for q in parts])                     # v5: each part's column freed as it is joined
    del parts
    o = np.lexsort((g['id'], g['ts']))
    for c in list(g):
        g[c] = g[c][o]                                                         # v5: one column re-ordered at a time
    del o
    _, first, inv = np.unique(g['id'], return_index=True, return_inverse=True)
    del _
    keep = np.zeros(len(g['id']), bool); keep[first] = True
    kept_at = first[inv]
    del inv, first
    drop = ~keep
    info['repeated'] = int(drop.sum())
    if drop.any():
        kk = kept_at[drop]; d = np.nonzero(drop)[0]
        diff = (g['ts'][d] != g['ts'][kk]) | (g['px'][d] != g['px'][kk]) | (g['qty'][d] != g['qty'][kk]) | (g['sell'][d] != g['sell'][kk])
        info['conflicting'] = int(diff.sum())
    del kept_at
    for c in list(g):
        g[c] = g[c][keep]                                                      # v5: one column at a time
    del keep
    info['zero_amount'] = len(info['zero_lines'])
    info['n_trades'] = len(g['ts'])
    info['rows'] = T2.V.bins_3s_v2(T2._gen(g['ts'] // 1000, g['px'], g['qty'], g['sell']), T2.day_s(day), T2.day_s(T2._day(day, 1)))
    return info


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def make_day(root, lab_days, rec_dir, roster, D, guard, reader):
    import px3s_tardis_day_v4 as V4
    T2, BN, DY = V4.T2, __import__('lab3.bins', fromlist=['x']), __import__('lab3.days', fromlist=['x'])
    D = str(D)
    guard.ask(D, 'build', reader)                                            # the guard FIRST: a refused day reads nothing
    dd = os.path.join(lab_days, 'day=%s' % D)
    if os.path.isdir(dd) and DY.is_part(dd, BN.PART):
        print('DAY %s: a PRICE part exists in %s: refused, nothing touched' % (D, lab_days)); return 5
    os.makedirs(rec_dir, exist_ok=True)
    rec, run = os.path.join(rec_dir, 'PRICE_DAY_%s.tsv' % D), 1
    while os.path.exists(rec):
        run += 1; rec = os.path.join(rec_dir, 'PRICE_DAY_%s_run%d.tsv' % (D, run))
    src = os.path.join(root, 'binance-futures')
    rows_all = V4.roster_rows(roster)
    T2.use_roster({r['coin']: r['binance_symbol'] for r in rows_all})
    nos = V4.nosuch(root)
    day_iso = '%s-%s-%s' % (D[:4], D[4:6], D[6:])
    lines, worst, bins, sources, missing = [], 0, {}, {}, []
    for r in rows_all:
        c = r['coin']; row = dict(coin=c, symbol=r['binance_symbol'], status='', why='')
        name = T2.file_name(c, D)
        try:
            if not os.path.exists(os.path.join(src, name)):
                if (r.get('onboard_date') or '') > day_iso:
                    row['status'] = 'NOT_LISTED'
                elif 'binance-futures/' + name in nos:
                    row['status'] = 'NOSUCH'
                else:
                    row['status'] = 'ABSENT'; row['why'] = name
            elif V4._empty(os.path.join(src, name)):
                row['status'] = 'NOT_LISTED' if (r.get('onboard_date') or '') > day_iso else 'EMPTY'
                row['why'] = 'an empty file: ' + name
            else:
                info = day_bins_lm(T2, src, c, D)
                row.update({k: info.get(k, '') for k in ('out_of_order', 'repeated', 'conflicting', 'from_prev', 'from_next')})
                row['rows'] = len(info['rows']); row['trades'] = info['n_trades']; row['raw_sha16'] = sha16_file(os.path.join(src, name))
                for f_, n_, t_, i_ in info.get('zero_lines', []):
                    print('ZERO_AMOUNT\t%s\t%s\tline %d\t%s\tid %d' % (c, f_, n_, V4._iso(t_), i_), flush=True)
                if info.get('zero_amount'):
                    row['why'] = 'dropped %d amount-0 row(s)' % info['zero_amount']
                if T2.V.check_hi_lo(info['rows']):
                    row['status'] = 'HILO_FAIL'
                else:
                    a = rows_to_arrays(info['rows'])
                    try:
                        BN.check_bins(c, a, D)                                    # read_px3s2's rules, by name
                        bins[c] = a; sources[c] = row['raw_sha16']; row['status'] = 'CHECKED'
                    except BN.BadBins as e:
                        row['status'] = 'BADBINS'; row['why'] = str(e)[:200]
        except (T2.BadRow, FileExistsError) as e:
            row['status'] = 'REFUSED'; row['why'] = str(e)[:200]
        T2._CACHE.clear()
        s = row['status']
        if s in ('NOT_LISTED', 'NOSUCH'):
            missing.append(c)
        worst = max(worst, 4 if s in ('REFUSED', 'BADBINS', 'HILO_FAIL') else (3 if s in ('ABSENT', 'NOT_READY', 'EMPTY') else 0))
        lines.append('\t'.join(str(row.get(k, '')) for k in COLS))
        print('\t'.join('%s=%s' % (k, row.get(k, '')) for k in COLS), flush=True)
    done = 'COMPLETE' if worst == 0 else 'INCOMPLETE'
    ix = None
    if done == 'COMPLETE':
        have = sorted(bins)
        ix = BN.write_bins(lab_days, int(D), have, bins, sources, missing=missing)
    counts = {}
    for l in lines:
        counts[l.split('\t')[2]] = counts.get(l.split('\t')[2], 0) + 1
    with open(rec, 'x') as f:
        f.write('\t'.join(COLS) + '\n' + ''.join(l + '\n' for l in lines))
        f.write('%s\t%s\trun=%d\t%s\tpart=%s\n' % (done, D, run, ' '.join('%s=%d' % kv for kv in sorted(counts.items())),
                                                  'PRICE rows %d coins %d' % (ix['rows'], len(ix['coins'])) if ix else 'none'))
    print('%s %s run %d %s %s' % (done, D, run, counts, ('PRICE rows %d' % ix['rows']) if ix else 'no part written'), flush=True)
    return worst


def main(argv):
    root, lab_days, rec_dir, roster, epx2, lab, lab3, days = argv[1:9]
    sys.path[:0] = [epx2, lab3, lab]
    from lab import guard_v5 as G5, paths as P
    g = G5.lab_guard(os.path.join(P.TEAM_LAB, 'reads', 'SEEN_EDGE1.tsv'))
    rc = 0
    for D in days.split(','):
        r = make_day(root, lab_days, rec_dir, roster, D, g, 'bed_make_price_tardis_v3')   # past_v1: the same guard reader name
        rc = max(rc, r)
        if r in (3, 4):
            print('STOP at %s: days are made in date order; a later day waits for this one' % D, flush=True)
            break
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv))
