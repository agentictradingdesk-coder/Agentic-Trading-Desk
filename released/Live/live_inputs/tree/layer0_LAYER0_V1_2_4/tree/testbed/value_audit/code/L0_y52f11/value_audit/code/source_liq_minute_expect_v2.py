#!/usr/bin/env python3
"""source_liq_minute_expect_v2.py (the JUDGE, 4 Oct 2026). PAPER F258. EDITION 2 = edition 1 (crashed before any output: the rows of
all files kept their own index, so the per-minute long dollars could not be picked; now one fresh index and a long-dollar column). WORKFLOW STEP 2 CHECK for long_liq_60s, measured on the 3 standard days from the raw liquidation files only (no
producer, no old code, no trades: the alive and thin rules are not applied here):
 1 LEVELS: share of minutes whose market long sum (window (m-60 s, m] by exchange time, received by m) is 0, >= $50k, >= $100k, >= $250k
 2 LATE ROWS: dollars stamped inside a minute's window but received after its end (no minute row ever counts them); minutes whose floor
   class changes because of them
 3 THE 1-PER-SECOND LIMIT: contract-minutes with a row in 50 or more of the 60 seconds (Binance pushes at most one liquidation per symbol
   per 1000 ms) and their share of the long dollars
 4 THE FIRE: at every fire of the record (ENTRYFULL fire_ts_used), the market long of the last full minute (the old read), of the 60 s
   ending at the fire second (received by it), and of the fire's own minute; fires where the $50k floor reads differently.
Long = side sell; USDT and USDC; the roster of the day's week (knowledge/roster/ROSTER_<monday>.csv). Read only; prints its tables."""
import csv, datetime, gzip, hashlib, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
US = 1_000_000; MIN = 60 * US
DAYS = [('20260917', 'normal'), ('20260728', 'holes'), ('20260819', 'busy')]


def ymd(D):
    return '%s-%s-%s' % (D[:4], D[4:6], D[6:])


def d0_us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def shift(D, k):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)
    return d.strftime('%Y%m%d')


def roster(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])); mon = (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')
    p = os.path.join(PT.FOR, 'knowledge', 'roster', 'ROSTER_%s.csv' % mon)
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]


def liq(base, D):
    out = []
    for q in ('USDT', 'USDC'):
        p = '%s/liquidations_%s%s_%s.csv.gz' % (PT.STORE, base, q, ymd(D))
        if not os.path.exists(p):
            continue
        try:
            df = pd.read_csv(p, usecols=['timestamp', 'local_timestamp', 'side', 'price', 'amount'])
        except pd.errors.EmptyDataError:
            continue
        df['q'] = q
        out.append(df)
    return pd.concat(out) if out else None


def fires(D):
    p = os.path.join(PT.FOR, 'tardis1_20260910', 'out', 'l1', D, 'ENTRYFULL_%s.csv' % D)
    if os.path.islink(p):
        t = os.readlink(p)
        if not os.path.exists(t) and t.startswith('/Volumes/Expansion'):
            t = t.replace('/Volumes/Expansion', os.path.expanduser('~/mnt/Expansion'), 1)
        p = t
    out = set()
    with open(p) as f:
        for r in csv.DictReader(l for l in f if not l.startswith('#')):
            try:
                out.add((r['coin'], int(round(float(r['fire_ts_used']) * US))))
            except (KeyError, ValueError):
                pass
    return sorted(out, key=lambda x: x[1])


def main():
    tot = {}
    for D, kind in DAYS:
        d0 = d0_us(D); ro = roster(D); frames = []
        for coin, sym in ro:
            for dd in (shift(D, -1), D):
                df = liq(sym[:-4], dd)
                if df is not None:
                    df['coin'] = coin; frames.append(df)
        a = pd.concat(frames, ignore_index=True)
        t = a['timestamp'].to_numpy(np.int64); arr = a['local_timestamp'].to_numpy(np.int64)
        usd = (a['price'].astype(float) * a['amount'].astype(float)).to_numpy(); sell = (a['side'] == 'sell').to_numpy()
        k = -((d0 - t) // MIN)                                                     # ceil((t - d0) / MIN): row k holds (m_k - 60 s, m_k]
        keep = (k >= 0) & (k <= 1439) & sell
        kk = k[keep]; uu = usd[keep]; got = arr[keep] <= d0 + kk * MIN
        allk = np.bincount(kk, uu, 1440); arrk = np.bincount(kk[got], uu[got], 1440)
        lv = lambda x: (int((x == 0).sum()), int((x >= 50000).sum()), int((x >= 100000).sum()), int((x >= 250000).sum()))
        late = float(uu[~got].sum()); allsum = float(uu.sum())
        cross = {f: int(((allk >= f) & (arrk < f)).sum()) for f in (50000, 100000, 250000)}
        # the 1-per-second limit, per contract (each symbol has its own throttle)
        b = a[(a['timestamp'] > d0 - MIN) & (a['timestamp'] <= d0 + 1439 * MIN)].copy()
        b['k'] = -((d0 - b['timestamp']) // MIN); b['sec'] = b['timestamp'] // US
        b['usd'] = np.where(b['side'] == 'sell', b['price'].astype(float) * b['amount'].astype(float), 0.0)
        g = b.groupby(['coin', 'q', 'k']).agg(nsec=('sec', 'nunique'), usd=('usd', 'sum'))
        sat = g[g['nsec'] >= 50]
        # the fires
        fl = fires(D); rows = []
        for coin, f in fl:
            m0 = (f // MIN) * MIN; k0 = (m0 - d0) // MIN
            if not 0 <= k0 <= 1438:
                continue
            w = sell & (t > f - MIN) & (t <= f) & (arr <= f)
            rows.append((coin, f, arrk[k0], float(usd[w].sum()), arrk[k0 + 1], (f - m0) / US))
        R = np.array([(x[2], x[3], x[4], x[5]) for x in rows]) if rows else np.zeros((0, 4))
        old, sec, own, age = (R[:, i] for i in range(4)) if len(R) else (np.zeros(0),) * 4
        F = 50000
        res = dict(day=D, kind=kind, coins=len(ro), long_day_usd=round(allsum), levels=lv(arrk), late_usd=round(late), late_share=round(late / allsum * 100, 2) if allsum else 0,
                   cross=cross, sat_minutes=len(sat), sat_max_nsec=int(g['nsec'].max()) if len(g) else 0, sat_usd_share=round(float(sat['usd'].sum()) / allsum * 100, 1) if allsum else 0,
                   fires=len(R), fire_age_median_s=round(float(np.median(age)), 1) if len(age) else None,
                   fire_old_ge50=int((old >= F).sum()), fire_sec_ge50=int((sec >= F).sum()), fire_own_ge50=int((own >= F).sum()),
                   fire_sec_yes_old_no=int(((sec >= F) & (old < F)).sum()), fire_sec_no_old_yes=int(((sec < F) & (old >= F)).sum()),
                   fire_own_yes_old_no=int(((own >= F) & (old < F)).sum()))
        tot[D] = res
        print(res)
    print('code sha16', hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:16])


if __name__ == '__main__':
    main()
