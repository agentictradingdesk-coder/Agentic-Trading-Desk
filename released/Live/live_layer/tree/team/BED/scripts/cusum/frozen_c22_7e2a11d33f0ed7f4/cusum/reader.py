"""L1 READER (BED, 15 Oct 2026; NEW_ALARMS_CUSUM_PLAN_V2 B): Binance USD-M aggTrades zip -> 3 s bins.
A trade row: agg_trade_id, price, quantity, first_trade_id, last_trade_id, transact_time (ms UTC), is_buyer_maker. Old files (2022) have no
header row; new ones do: a row whose first field is not a number is skipped.
A 3 s bin k holds the trades with transact_time in [3000 k, 3000 k + 3000) ms; its row is stamped t_end = 3 (k + 1) seconds (the bin's END,
when the bin is complete) and t_last_ms = the bin's last trade time (KILL R2 and P1: the engine stamps a close at its last trade and feeds
the closes with t_last <= t: the driver feeds on t_last); px = the price of the bin's LAST trade in file order; n = trades; buy_usd = sum of price x quantity where
is_buyer_maker is false (the buyer took the price); sell_usd the same where it is true. A bin with no trade has no row.
A GAP is two consecutive rows more than max_gap_s (40, the engine's restart rule) apart: listed, never filled."""
import csv, io, zipfile

def iter_trades(zip_path):
    """yields (t_ms, price, qty, is_buyer_maker) in file order; the zip must hold exactly one csv."""
    with zipfile.ZipFile(zip_path) as z:
        names = [n for n in z.namelist() if n.endswith('.csv')]
        if len(names) != 1:
            raise ValueError(f'{zip_path}: {len(names)} csv members, need 1')
        with z.open(names[0]) as fh:
            for row in csv.reader(io.TextIOWrapper(fh, 'ascii')):
                if not row or not row[0].isdigit():
                    continue
                yield int(row[5]), float(row[1]), float(row[2]), row[6].strip().lower() == 'true'

def bins_3s(trades, t_from_s=None, t_to_s=None):
    """trades -> rows (t_end, t_last_ms, px, n, buy_usd, sell_usd), sorted by t_end; only rows with t_from_s < t_end <= t_to_s when given.
    Trades must come in time order (aggTrades files do); a trade earlier than the bin being filled raises (never silently re-ordered)."""
    rows = []; k_cur = None; px = None; n = 0; bu = 0.0; se = 0.0; tl = None
    def flush():
        te = 3 * (k_cur + 1)
        if (t_from_s is None or te > t_from_s) and (t_to_s is None or te <= t_to_s):
            rows.append((te, tl, px, n, bu, se))
    for t_ms, p, q, ibm in trades:
        k = t_ms // 3000
        if k_cur is not None and k < k_cur:
            raise ValueError(f'trade at {t_ms} ms is before the open bin {k_cur}')
        if k != k_cur:
            if k_cur is not None:
                flush()
            k_cur, px, n, bu, se = k, p, 0, 0.0, 0.0
        px = p; n += 1; tl = t_ms
        if ibm: se += p * q
        else: bu += p * q
    if k_cur is not None:
        flush()
    return rows

def gaps(t_end, max_gap_s=40):
    """[(a, b)]: consecutive rows a, b (bin ends) with b - a > max_gap_s."""
    return [(a, b) for a, b in zip(t_end[:-1], t_end[1:]) if b - a > max_gap_s]

def gaps_last(t_last, max_gap_s=40):
    """c6, THE GAP CLOCK of the label (KILL 06:46:02Z): [(a, b)]: consecutive closes whose t_last (s) are more than max_gap_s apart."""
    return [(a, b) for a, b in zip(t_last[:-1], t_last[1:]) if b - a > max_gap_s]

def write_px3s(rows, path):
    """PX3S file, never over a file (mode 'x')."""
    with open(path, 'x') as f:
        f.write('t_end\tt_last_ms\tpx\tn\tbuy_usd\tsell_usd\n')
        for te, tl, px, n, bu, se in rows:
            f.write(f'{te}\t{tl}\t{px!r}\t{n}\t{bu!r}\t{se!r}\n')
