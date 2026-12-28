#!/usr/bin/env python3
"""dvol_pull.py -- hourly BTC DVOL from Deribit's public API, one file per UTC day (JUDGE, 30 Sep 2026; job 2041's pull, kept).

Source  https://www.deribit.com/api/v2/public/get_volatility_index_data  (currency BTC, resolution 3600; public, no key)
Writes  <root>/deribit/deribit_dvol_BTC_<YYYY-MM-DD>.csv.gz, the file the producer reads (sources.py load_dvol)
Format  exchange,symbol,timestamp,local_timestamp,open,high,low,close
        timestamp = the candle START in microseconds; local_timestamp = the pull time in microseconds
        (a history pull has no live receive stamp). Rule of record: a candle is final at start + 3600 s.
Rules   Only days strictly before today (UTC) are written, so no day file is ever partial by our doing. A day the
        source serves with fewer than 24 candles is written as served and named in the receipt; a day with none is
        not written. A day file with 24 rows is kept and never overwritten. A day file with FEWER rows (a day pulled while it
        was still open, as 2026-09-23 was by job 4092) is moved aside as <file>.pre_<n>rows_<stamp>, never deleted, when the
        source now serves more candles for that day, and the day is written again; the receipt names it under 'healed'
        (EDITION 2, SELLER lane 30 Sep 2026, the JUDGE's row 4722 (a); edition 1 is dvol_pull.py.v_2770cffe77dcea33).
        A short day the source cannot improve is kept and named under 'incomplete'. Nothing is deleted.
        Receipt: <root>/_receipts/RECEIPT_DVOL_PULL_<stamp>.json.
Exit    0 every day written or already there, 24 candles each | 1 some day short or empty at the source (named) | 2 fatal
"""
import utc_time                      # first: the process runs in UTC (the pack's utc_time.py)
import argparse, calendar, collections, datetime as dt, gzip, hashlib, json, os, sys, time, urllib.parse, urllib.request

URL = 'https://www.deribit.com/api/v2/public/get_volatility_index_data'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True, help='the seller folder on the download drive (deribit/ is made under it)')
    ap.add_argument('--first', default='2025-09-30', help='first UTC day (YYYY-MM-DD)')
    ap.add_argument('--last', default='', help='last UTC day (default: yesterday UTC)')
    a = ap.parse_args()
    root = os.path.abspath(os.path.expanduser(a.root))
    if not os.path.isdir(root):
        print('FATAL no root folder %s' % root)
        return 2
    out_dir = os.path.join(root, 'deribit')
    os.makedirs(out_dir, exist_ok=True)
    today = dt.datetime.now(dt.timezone.utc).date()
    last = dt.date.fromisoformat(a.last) if a.last else today - dt.timedelta(days=1)
    last = min(last, today - dt.timedelta(days=1))
    first = dt.date.fromisoformat(a.first)
    t_start = calendar.timegm(first.timetuple()) * 1000
    t_end = calendar.timegm((last + dt.timedelta(days=1)).timetuple()) * 1000 - 1
    pull_us = int(time.time() * 1e6)
    rows, calls, end = {}, [], t_end
    for page in range(60):
        q = urllib.parse.urlencode({'currency': 'BTC', 'start_timestamp': t_start, 'end_timestamp': end, 'resolution': '3600'})
        with urllib.request.urlopen(URL + '?' + q, timeout=60) as r:
            body = json.loads(r.read().decode())
        res = body.get('result') or {}
        data, cont = res.get('data') or [], res.get('continuation')
        calls.append({'url': URL + '?' + q, 'points': len(data), 'continuation': cont})
        for p in data:
            if t_start <= int(p[0]) <= t_end:
                rows[int(p[0])] = p
        if not cont or cont <= t_start:
            break
        end = int(cont)
        time.sleep(0.5)
    by_day = collections.defaultdict(list)
    for ts in sorted(rows):
        by_day[dt.datetime.fromtimestamp(ts / 1000, dt.timezone.utc).strftime('%Y-%m-%d')].append(rows[ts])
    rec = {'source': URL, 'currency': 'BTC', 'resolution': 3600, 'pulled_utc': dt.datetime.fromtimestamp(pull_us / 1e6, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
           'range': [first.isoformat(), last.isoformat()], 'calls': len(calls), 'points': len(rows), 'written': {}, 'kept': [], 'incomplete': {}, 'healed': {}}
    d = first
    while d <= last:
        day = d.isoformat()
        ps = by_day.get(day, [])
        p = os.path.join(out_dir, 'deribit_dvol_BTC_%s.csv.gz' % day)
        if os.path.exists(p):
            try:
                with gzip.open(p, 'rt') as fo:
                    n_old = sum(1 for _ in fo) - 1
            except Exception:
                n_old = 0
            if n_old >= 24 or len(ps) <= n_old:
                rec['kept'].append(day)
                if n_old < 24:
                    rec['incomplete'][day] = n_old       # short, and the source serves no more: kept as it is, named
                d += dt.timedelta(days=1)
                continue
            aside = p + '.pre_%drows_%s' % (n_old, utc_time.file_stamp())
            os.rename(p, aside)                          # never deleted: the short file stays beside the new one
            rec['healed'][day] = {'old_rows': n_old, 'aside': os.path.basename(aside)}
        if not ps:
            rec['incomplete'][day] = 0
        else:
            if len(ps) != 24:
                rec['incomplete'][day] = len(ps)          # a gap at the source (the day is past): written as served, named here
            tmp = p + '.part'
            with gzip.open(tmp, 'wt') as f:
                f.write('exchange,symbol,timestamp,local_timestamp,open,high,low,close\n')
                for x in ps:
                    f.write('deribit,BTC,%d,%d,%s,%s,%s,%s\n' % (int(x[0]) * 1000, pull_us, x[1], x[2], x[3], x[4]))
            os.rename(tmp, p)
            rec['written'][day] = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
        d += dt.timedelta(days=1)
    rd = os.path.join(root, '_receipts')
    os.makedirs(rd, exist_ok=True)
    rp = os.path.join(rd, 'RECEIPT_DVOL_PULL_%s.json' % utc_time.file_stamp())
    json.dump(rec, open(rp, 'w'), indent=1)
    print('DVOL %s .. %s: %d points, %d days written, %d kept, %d healed %s, %d short or empty %s | receipt %s' % (
        first, last, len(rows), len(rec['written']), len(rec['kept']), len(rec['healed']), sorted(rec['healed'])[:10], len(rec['incomplete']), sorted(rec['incomplete'])[:10], rp))
    return 1 if rec['incomplete'] else 0


if __name__ == '__main__':
    sys.exit(main())
