"""cache_every_coin_zip V0.1: does every coin of the sealed feed day D have its Binance trades zip in CACHE_TRADES, checked
against Binance's .CHECKSUM; fetch the missing ones; say per coin ok / fetched / not_published / error.

Usage: python -B src/cache_every_coin_zip.py check D --settings SETTINGS_ENV
Reads FEED_ROOT, CACHE_TRADES and OUT from feed_refill's settings file (no path in the code). The fetch is the released
fetch of feed_refill (fr_l0_base.REFILL_LIB, loaded by path, its pin checked). Writes OUT/CACHE_CHECK_<D>.parquet once on a
sealed day. Exit 0 CACHE OK, 1 CACHE ERROR, 3 CACHE WAIT, 2 REFUSED (ARCHITECTURE.md 6.5; rulings 1 and 2).
"""
import argparse
import datetime
import hashlib
import importlib.util
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request

import pyarrow as pa
import pyarrow.parquet as pq

KEYS = ('FEED_ROOT', 'CACHE_TRADES', 'OUT')
PIN = '15699ac599a971e2'  # the released fetch's pin (card command; fr_l0_base.REFILL_PIN)
# the released fetch base the card names comes from src/settings.json key refill_base, beside this file (ruling 3)
BASE_KEY = 'refill_base'
HOUR_RE = re.compile(r'^hour=\d\d\.parquet$')
OUT_SCHEMA = pa.schema([('day', pa.string()), ('symbol', pa.string()), ('status', pa.string()),
                        ('zip_bytes', pa.int64()), ('sha256', pa.string()), ('at_utc', pa.string())])
EXIT_OK, EXIT_ERROR, EXIT_REFUSED, EXIT_WAIT = 0, 1, 2, 3
# 16 Dec 2026 (Baker): a read with no timeout hung 6 h on one zip (pid 60913, day 20261214) and held every hourly build;
# every request now has a socket timeout (connect and each read) and NET_TRIES tries; a coin that still fails is 'error'
NET_TIMEOUT_S, NET_TRIES = 60, 3


class Refused(Exception):
    """A call the tool refuses before any output: exit 2, nothing written."""


# ---------- L1 settings ----------

def read_settings(path):
    """KEY=value lines of feed_refill's settings file -> FEED_ROOT, CACHE_TRADES, OUT; nothing executed."""
    try:
        with open(path, encoding='utf-8') as f:
            lines = f.read().splitlines()
    except OSError as e:
        raise Refused('settings file not readable: %s' % e) from e
    vals = {}
    for line in lines:
        if '=' in line and not line.startswith('#'):
            k, v = line.split('=', 1)
            vals[k.strip()] = v.strip()
    missing = [k for k in KEYS if not vals.get(k)]
    if missing:
        raise Refused('settings %s lack %s' % (path, ', '.join(missing)))
    return {k: vals[k] for k in KEYS}


def check_day(day):
    if len(day) != 8 or not day.isdigit():
        raise Refused('day must be YYYYMMDD, got %r' % day)
    try:
        datetime.datetime.strptime(day, '%Y%m%d')
    except ValueError as e:
        raise Refused('day %s is not a real day: %s' % (day, e)) from e


# ---------- L2 readers ----------

def day_dir(feed_root, day):
    d = os.path.join(feed_root, 'sealed', 'day=%s' % day)
    if not os.path.isdir(d):
        raise Refused('the sealed day %s is not in FEED_ROOT %s' % (day, feed_root))
    return d


def day_coins(ddir):
    """distinct symbols of every sealed trade hour file of the day, column symbol only, in one read"""
    tdir = os.path.join(ddir, 'trade')
    names = sorted(n for n in os.listdir(tdir) if HOUR_RE.match(n)) if os.path.isdir(tdir) else []
    if not names:
        return []
    t = pq.ParquetDataset([os.path.join(tdir, n) for n in names]).read(columns=['symbol'])
    return sorted(s for s in t.column('symbol').unique().to_pylist() if s)


def is_sealed(ddir, day):
    return os.path.exists(os.path.join(ddir, 'SEALED_%s23.ok' % day))


def zip_name(symbol, day):
    return '%s-trades-%s-%s-%s.zip' % (symbol, day[:4], day[4:6], day[6:])


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


# ---------- L3 fetch ----------

def load_path(name, path):
    spec = importlib.util.spec_from_file_location(name, path) if os.path.exists(path) else None
    if spec is None or spec.loader is None:
        raise Refused('the released fetch file %s cannot be loaded' % path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def base_path():
    """ruling 3: the one path of the released fetch base, from src/settings.json beside this file; no default"""
    spath = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'settings.json')
    try:
        with open(spath, encoding='utf-8') as f:
            val = json.load(f).get(BASE_KEY)
    except (OSError, ValueError, AttributeError) as e:
        raise Refused('src settings.json with key %s not readable: %s' % (BASE_KEY, e)) from e
    if not isinstance(val, str) or not os.path.exists(val):
        raise Refused('src settings.json key %s missing or names no file: %r' % (BASE_KEY, val))
    return val


def load_fetch():
    """the released fetch: fr_l0_base names REFILL_LIB and its pin; the library is loaded by path and its sha16 checked"""
    base = load_path('fr_l0_base', base_path())
    lib_path = base.REFILL_LIB
    if base.REFILL_PIN != PIN or not os.path.exists(lib_path) or base.sha16(lib_path) != PIN:
        raise Refused('the released fetch %s does not hold pin %s' % (lib_path, PIN))
    return load_path('feed_v16_refill', lib_path).fetch


class Opener:
    """urllib's urlopen, looked up at each call; keeps the .CHECKSUM text Binance sent for each zip url"""

    def __init__(self, timeout=None, tries=None):
        self.want = {}
        self.timeout = NET_TIMEOUT_S if timeout is None else timeout
        self.tries = NET_TRIES if tries is None else tries

    def _open(self, url):
        """urlopen with a socket timeout (connect and every read); a timeout or connection error is retried, then raised"""
        last = None
        for _ in range(max(1, self.tries)):
            try:
                return urllib.request.urlopen(url, timeout=self.timeout)
            except urllib.error.HTTPError:  # an answer (404 = not published): never retried
                raise
            except OSError as e:  # socket timeout (TimeoutError) and URLError are both OSError
                last = e
        raise last

    def __call__(self, url):
        if not url.endswith('.CHECKSUM'):
            return self._open(url)
        with self._open(url) as r:
            data = r.read()
        words = data.decode().split()
        if words:
            self.want[url[:-len('.CHECKSUM')].rsplit('/', 1)[-1]] = words[0]
        return io.BytesIO(data)


def fetch_every(fetch, coins, day, cache, before):
    """for every coin: the released fetch -> (symbol, status, zip_bytes, sha256); one coin's failure never stops the rest"""
    opener = Opener()
    rows = []
    for sym in coins:
        name = zip_name(sym, day)
        path = os.path.join(cache, name)
        try:
            got = fetch(sym, '%s-%s-%s' % (day[:4], day[4:6], day[6:]), cache, opener)
        except Exception as e:  # noqa: BLE001  any raise of the fetch is the coin's error (ruling 2 point 4)
            print('ERROR %s %s: %s' % (sym, path, e))
            status = 'error'
        else:
            status = 'not_published' if got is None else ('ok' if name in before else 'fetched')
        rows.append((sym, status) + zip_facts(path, status, opener.want.get(name)))
    return rows


def zip_facts(path, status, want):
    """size and sha256 of the zip in the cache; a zip the fetch passed has the .CHECKSUM's sha256, never hashed twice"""
    if not os.path.exists(path):
        return 0, ''
    if status in ('ok', 'fetched') and want:
        return os.path.getsize(path), want
    return os.path.getsize(path), file_sha256(path)


# ---------- L4 writer ----------

def write_check(out, day, rows, at_utc):
    cols = list(zip(*rows, strict=True)) if rows else [(), (), (), ()]
    t = pa.table([pa.array([day] * len(rows), pa.string()), pa.array(cols[0], pa.string()),
                  pa.array(cols[1], pa.string()), pa.array(cols[2], pa.int64()), pa.array(cols[3], pa.string()),
                  pa.array([at_utc] * len(rows), pa.string())], schema=OUT_SCHEMA)
    pq.write_table(t, os.path.join(out, 'CACHE_CHECK_%s.parquet' % day))


def verdict(day, rows):
    n_err = sum(r[1] == 'error' for r in rows)
    n_np = sum(r[1] == 'not_published' for r in rows)
    if n_err:
        return EXIT_ERROR, 'CACHE ERROR %s %d' % (day, n_err)
    if n_np:
        return EXIT_WAIT, 'CACHE WAIT %s %d' % (day, n_np)
    return EXIT_OK, 'CACHE OK %s %d coins' % (day, len(rows))


# ---------- L5 entry ----------

def parse_args(argv):
    p = argparse.ArgumentParser(prog='cache_every_coin_zip')
    sub = p.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('check')
    c.add_argument('day')
    c.add_argument('--settings', required=True)
    return p.parse_args(argv)


def check(day, settings_path):
    check_day(day)
    s = read_settings(settings_path)
    for k in ('CACHE_TRADES', 'OUT'):
        if not os.path.isdir(s[k]):
            raise Refused('%s %s is not a folder' % (k, s[k]))
    ddir = day_dir(s['FEED_ROOT'], day)
    coins = day_coins(ddir)
    if not is_sealed(ddir, day):
        return EXIT_WAIT, 'CACHE WAIT %s %d' % (day, len(coins))
    fetch = load_fetch()
    at_utc = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    before = set(os.listdir(s['CACHE_TRADES']))
    rows = fetch_every(fetch, coins, day, s['CACHE_TRADES'], before)
    write_check(s['OUT'], day, rows, at_utc)
    return verdict(day, rows)


def main(argv):
    args = parse_args(argv)
    try:
        code, line = check(args.day, args.settings)
    except Refused as e:
        code, line = EXIT_REFUSED, 'REFUSED %s' % e
    print(line)
    return code


if __name__ == '__main__':  # pragma: no cover: run only as the card's command, the tests call main in-process
    sys.exit(main(sys.argv[1:]))
