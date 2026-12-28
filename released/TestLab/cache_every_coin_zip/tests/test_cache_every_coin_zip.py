"""T2 tests of cache_every_coin_zip (tester2, 9 Dec 2026), written from SCOPE, ASK.md (rulings 1 and 2), answers.toml and
ARCHITECTURE.md, never from src/.

The network is planted: urllib.request.urlopen is replaced, before the tool is imported, by ROUTER, which answers the Binance
.CHECKSUM and zip URLs from the plan of the running test (PLAN) and records every URL (CALLS). The released fetch takes its
default opener from urllib.request.urlopen when it is loaded, so whenever the tool loads it, the router is what it gets.
With no plan for a coin, the router raises: no test ever reaches the real network.
Ruling 7 (tester4, 10 Dec 2026): only where the real files come from changed: the template row is one row of the tool's
receipts/real_sample_rows.parquet; real day 20261208 (and 20261209 hour 00) is rebuilt once per session from the archive
tars (archive_feed); every expected answer is unchanged."""
import contextlib
import datetime
import glob
import hashlib
import io
import os
import re
import subprocess
import tempfile
import time
import urllib.error
import urllib.request

import pyarrow as pa
import pyarrow.parquet as pq
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

CALLS = []
PLAN = {}        # symbol -> mode: match / mismatch / 404 / raise ; ZIPS: symbol -> bytes served for a download
ZIPS = {}
SUMS = {}        # symbol -> checksum hex to serve when mode is match (else computed from the cache or ZIPS)
CACHE_DIR = ['']


def readb(p):
    with open(p, 'rb') as f:
        return f.read()


def ROUTER(url, *args, **kwargs):
    CALLS.append(url)
    name = url.rsplit('/', 1)[-1]
    sym = name.split('-trades-')[0]
    mode = PLAN.get(sym)
    if mode is None:
        raise urllib.error.URLError('no planted answer for %s' % url)
    if mode == 'raise':
        raise urllib.error.URLError('planted network failure')
    if mode == '404':
        raise urllib.error.HTTPError(url, 404, 'Not Found', None, None)  # pyright: ignore[reportArgumentType]
    zipname = name[:-len('.CHECKSUM')] if name.endswith('.CHECKSUM') else name
    if name.endswith('.CHECKSUM'):
        if mode == 'mismatch':
            hexd = '0' * 64
        elif sym in SUMS:
            hexd = SUMS[sym]
        else:
            p = os.path.join(CACHE_DIR[0], zipname)
            data = readb(p) if os.path.exists(p) else ZIPS[sym]
            hexd = hashlib.sha256(data).hexdigest()
        return io.BytesIO(('%s  %s\n' % (hexd, zipname)).encode())
    return io.BytesIO(ZIPS[sym])


urllib.request.urlopen = ROUTER

try:
    import cache_every_coin_zip as tool
except ImportError:
    tool = None

REAL_SETTINGS = '${HOME_DIR}/volat_release/Live/feed_refill/current/settings/SETTINGS_MAC_MINI.env'
CARD_PYTHON = '/Library/Frameworks/Python.framework/Versions/3.11/bin/python3'
SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src', 'cache_every_coin_zip.py')
COLS = ['day', 'symbol', 'status', 'zip_bytes', 'sha256', 'at_utc']
TYPES = ['string', 'string', 'string', 'int64', 'string', 'string']
AT_RE = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$')


def real_settings():
    out = {}
    for line in readb(REAL_SETTINGS).decode().splitlines():
        if '=' in line and not line.startswith('#'):
            k, v = line.split('=', 1)
            out[k.strip()] = v.strip()
    return out


REAL = real_settings()
REAL_FEED = REAL['FEED_ROOT']


def tool_home():
    """ruling 7 a: the tool's home is the first parent of this file holding receipts/real_sample_rows.parquet (works from a
    copy of tests/ at any depth, never a fixed __file__ depth)"""
    here = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.exists(os.path.join(here, 'receipts', 'real_sample_rows.parquet')):
            return here
        up = os.path.dirname(here)
        if up == here:
            raise FileNotFoundError('no receipts/real_sample_rows.parquet above %s' % __file__)
        here = up


REAL_SAMPLE = os.path.join(tool_home(), 'receipts', 'real_sample_rows.parquet')
SAMPLE_SCHEMA = os.path.join(tool_home(), 'receipts', 'real_sample_schema.parquet')

# ruling 7 b: day 20261208 left the recorder's live store for the archive; the real-day tests read a copy rebuilt once per
# test session from the archive tars (each extracted file checked against its tar's .sha256.tsv), the archive only read.
ARCHIVE = '/Volumes/SEAGATE8/volat_archive/feed_v2'
ARCH_FEED = []


def day_key(name, day):
    mark = 'sealed/day=%s/' % day
    name = name.replace('\\', '/')
    return name.split(mark, 1)[1] if mark in name else None


def tsv_sums(path, day):
    sums = {}
    for line in readb(path).decode().splitlines():
        fields = [f.strip() for f in line.split('\t')]
        hexes = [f.lower() for f in fields if re.match(r'^[0-9a-fA-F]{64}$', f)]
        for f in fields:
            k = day_key(f, day)
            if k is not None and hexes:
                sums[k] = hexes[0]
    return sums


def extract_hour(feed, day, hh, keys):
    """extract the members of archive tar <day><hh> whose day key is in keys (a function) into feed, sha-checked"""
    import tarfile
    tar_path = os.path.join(ARCHIVE, 'feed_v2_sealed_hour=%s%02d.tar' % (day, hh))
    if not os.path.exists(tar_path):   # 20 Dec 2026 (TESTLAB): the hour tars were packed into one day tar, same member names
        tar_path = os.path.join(ARCHIVE, 'feed_v2_sealed_day=%s.tar' % day)
    sums = tsv_sums(tar_path + '.sha256.tsv', day)
    target = os.path.join(feed, 'sealed', 'day=%s' % day)
    got = []
    with tarfile.open(tar_path, 'r:*') as tar:
        for member in tar:
            key = day_key(member.name, day)
            if not member.isfile() or key is None or not keys(key):
                continue
            assert key in sums, '%s: no .sha256.tsv row for %s' % (tar_path, key)
            dst = os.path.join(target, key)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            h = hashlib.sha256()
            src = tar.extractfile(member)
            with open(dst, 'wb') as f:
                for b in iter(lambda: src.read(1 << 20), b''):
                    h.update(b)
                    f.write(b)
            assert h.hexdigest() == sums[key], '%s: sha256 of %s differs from its .sha256.tsv' % (tar_path, key)
            got.append(key)
    return got


def wanted_d(key):
    return (key == 'MANIFEST.tsv' or (key.startswith('SEALED_') and key.endswith('.ok'))
            or (key.startswith('trade/hour=') and key.endswith('.parquet') and '/' not in key[6:]))


def archive_feed():
    """a read-only-built FEED_ROOT holding sealed day 20261208 (24 trade hours, SEALED_*.ok, MANIFEST.tsv) and day 20261209
    trade hour 00 for the day edge; built once per test session in a temp folder, removed at exit"""
    if ARCH_FEED:
        return ARCH_FEED[0]
    import atexit
    import shutil
    root = tempfile.mkdtemp(prefix='cache_zip_arch_')
    atexit.register(shutil.rmtree, root, True)
    feed = os.path.join(root, 'feed')
    if os.path.exists(os.path.join(ARCHIVE, 'feed_v2_sealed_hour=2026120800.tar')):
        for hh in range(24):
            extract_hour(feed, '20261208', hh, wanted_d)
    else:                              # one day tar: one pass gives all 24 hours
        extract_hour(feed, '20261208', 0, wanted_d)
    extract_hour(feed, '20261209', 0, lambda k: k == 'trade/hour=00.parquet')
    day = os.path.join(feed, 'sealed', 'day=20261208')
    assert len(glob.glob(os.path.join(day, 'trade', 'hour=??.parquet'))) == 24
    assert os.path.exists(os.path.join(day, 'SEALED_2026120823.ok'))
    assert os.path.exists(os.path.join(feed, 'sealed', 'day=20261209', 'trade', 'hour=00.parquet'))
    ARCH_FEED.append(feed)
    return feed


def iso(day):
    return '%s-%s-%s' % (day[:4], day[4:6], day[6:])


def zname(sym, day):
    return '%s-trades-%s.zip' % (sym, iso(day))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def template_row():
    """ruling 7 a: one real row of the B7 real sample, schema as stored: the keeper keeps the trade hour's columns and types in
    receipts/real_sample_schema.parquet (path, column, type) and its rows as JSON text in real_sample_rows.parquet"""
    import json
    rows = pq.ParquetFile(REAL_SAMPLE).read().to_pylist()
    rows = [r for r in rows if '/trade/hour=' in r['path']]
    path = rows[0]['path']
    cols = [r for r in pq.ParquetFile(SAMPLE_SCHEMA).read().to_pylist() if r['path'] == path]
    schema = pa.schema([(c['column'], pa.type_for_alias(c['type'])) for c in cols])
    assert 'symbol' in schema.names
    return pa.Table.from_pylist([json.loads(rows[0]['values'])], schema=schema)


TEMPLATE = []


def hour_table(symbols):
    if not TEMPLATE:
        TEMPLATE.append(template_row())
    t = TEMPLATE[0].take(pa.array([0] * len(symbols), type=pa.int64()))
    i = t.schema.get_field_index('symbol')
    f = t.schema.field(i)
    return t.set_column(i, f, pa.array(symbols, type=pa.string()).cast(f.type))


def write_settings(path, feed, cache, out, drop=()):
    vals = dict(REAL)
    vals.update({'FEED_ROOT': feed, 'CACHE_TRADES': cache, 'OUT': out})
    with open(path, 'w') as f:
        for k, v in vals.items():
            if k not in drop:
                f.write('%s=%s\n' % (k, v))
    return path


def make_lab(root, day, hours, sealed=True, cached=None):
    """hours: list of symbol lists, one per hour file. cached: symbol -> zip bytes put in the cache before the run."""
    feed = os.path.join(root, 'feed')
    dd = os.path.join(feed, 'sealed', 'day=%s' % day, 'trade')
    os.makedirs(dd)
    for h, syms in enumerate(hours):
        pq.write_table(hour_table(syms), os.path.join(dd, 'hour=%02d.parquet' % h))
    if sealed:
        with open(os.path.join(feed, 'sealed', 'day=%s' % day, 'SEALED_%s23.ok' % day), 'w'):
            pass
    cache = os.path.join(root, 'cache')
    out = os.path.join(root, 'out')
    os.makedirs(cache)
    os.makedirs(out)
    for s, data in (cached or {}).items():
        with open(os.path.join(cache, zname(s, day)), 'wb') as f:
            f.write(data)
    return write_settings(os.path.join(root, 'SETTINGS.env'), feed, cache, out), feed, cache, out


def reset(cache, plan=None, zips=None, sums=None):
    CALLS.clear()
    PLAN.clear()
    ZIPS.clear()
    SUMS.clear()
    PLAN.update(plan or {})
    ZIPS.update(zips or {})
    SUMS.update(sums or {})
    CACHE_DIR[0] = cache


def run(day, settings_path):
    """the tool's main in-process -> (exit code, last stdout line, all text)"""
    if tool is None:
        return None, '', ''
    o, e = io.StringIO(), io.StringIO()
    code = None
    with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e):
        try:
            code = tool.main(['check', day, '--settings', settings_path])
        except SystemExit as x:
            code = x.code
    lines = [x for x in o.getvalue().splitlines() if x.strip()]
    return code, (lines[-1].strip() if lines else ''), o.getvalue() + e.getvalue()


def read_out(out, day):
    p = os.path.join(out, 'CACHE_CHECK_%s.parquet' % day)
    return pq.ParquetFile(p).read()


def snapshot(cache):
    return {n: file_sha(os.path.join(cache, n)) for n in sorted(os.listdir(cache))}


def check_table(t, day, t0, t1):
    assert t.column_names == COLS
    assert [str(x) for x in t.schema.types] == TYPES
    rows = t.to_pylist()
    syms = [r['symbol'] for r in rows]
    assert syms == sorted(syms) and len(set(syms)) == len(syms)
    for r in rows:
        assert r['day'] == day
        assert AT_RE.match(r['at_utc'])
        assert t0 - 1 <= time.mktime(time.strptime(r['at_utc'], '%Y-%m-%dT%H:%M:%SZ')) - time.timezone <= t1 + 1
    return {r['symbol']: r for r in rows}


def recount_rows(cache, day, syms):
    """separate recount of zip_bytes and sha256 from the cache after the run"""
    out = {}
    for s in syms:
        p = os.path.join(cache, zname(s, day))
        out[s] = (os.path.getsize(p), file_sha(p)) if os.path.exists(p) else (0, '')
    return out


D = '20261208'


# ---------- known answers ----------

def test_known_all_cached_ok(tmp_path):
    zips = {'AAAUSDT': b'zip-a' * 100, 'BBBUSDT': b'zip-b' * 7, 'CCCUSDT': b'zip-c'}
    st_, feed, cache, out = make_lab(str(tmp_path), D, [['BBBUSDT', 'AAAUSDT'], ['CCCUSDT', 'AAAUSDT']], cached=zips)
    reset(cache, {s: 'match' for s in zips})
    before = snapshot(cache)
    t0 = time.time()
    code, last, _ = run(D, st_)
    t1 = time.time()
    assert (code, last) == (0, 'CACHE OK %s 3 coins' % D)
    rows = check_table(read_out(out, D), D, t0, t1)
    assert sorted(rows) == ['AAAUSDT', 'BBBUSDT', 'CCCUSDT']
    for s, data in zips.items():
        assert (rows[s]['status'], rows[s]['zip_bytes'], rows[s]['sha256']) == ('ok', len(data), sha(data))
    assert snapshot(cache) == before
    assert os.listdir(out) == ['CACHE_CHECK_%s.parquet' % D]


def test_known_proven_by_fetched_and_not_published(tmp_path):
    """ASK Generic, Proven by: all but two coins cached, one 200 with a right checksum, one 404: fetched, not_published, exit 3"""
    cached = {'AAAUSDT': b'a1', 'BBBUSDT': b'b22'}
    st_, feed, cache, out = make_lab(str(tmp_path), D, [['AAAUSDT', 'BBBUSDT'], ['CCCUSDT', 'DDDUSDT']], cached=cached)
    new = b'PK-new-zip-of-ccc' * 50
    reset(cache, {'AAAUSDT': 'match', 'BBBUSDT': 'match', 'CCCUSDT': 'match', 'DDDUSDT': '404'}, zips={'CCCUSDT': new})
    before = snapshot(cache)
    code, last, _ = run(D, st_)
    assert (code, last) == (3, 'CACHE WAIT %s 1' % D)
    rows = {r['symbol']: r for r in read_out(out, D).to_pylist()}
    assert {s: r['status'] for s, r in rows.items()} == {'AAAUSDT': 'ok', 'BBBUSDT': 'ok', 'CCCUSDT': 'fetched',
                                                         'DDDUSDT': 'not_published'}
    assert (rows['CCCUSDT']['zip_bytes'], rows['CCCUSDT']['sha256']) == (len(new), sha(new))
    assert (rows['DDDUSDT']['zip_bytes'], rows['DDDUSDT']['sha256']) == (0, '')
    after = snapshot(cache)
    assert {k: v for k, v in after.items() if k in before} == before
    assert sorted(after) == sorted(list(before) + [zname('CCCUSDT', D)])
    assert readb(os.path.join(cache, zname('CCCUSDT', D))) == new


def test_known_every_coin_checked_against_checksum(tmp_path):
    """ruling 2: the released fetch is called for every coin, a cached zip included (its .CHECKSUM is asked), no zip re-downloaded"""
    cached = {'AAAUSDT': b'a', 'BBBUSDT': b'b'}
    st_, feed, cache, out = make_lab(str(tmp_path), D, [['AAAUSDT', 'BBBUSDT', 'CCCUSDT']], cached=cached)
    reset(cache, {'AAAUSDT': 'match', 'BBBUSDT': 'match', 'CCCUSDT': 'match'}, zips={'CCCUSDT': b'c'})
    run(D, st_)
    base = 'https://data.binance.vision/data/futures/um/daily/trades/%s/%s'
    sums = sorted(u for u in CALLS if u.endswith('.CHECKSUM'))
    assert sums == sorted(base % (s, zname(s, D)) + '.CHECKSUM' for s in ['AAAUSDT', 'BBBUSDT', 'CCCUSDT'])
    assert [u for u in CALLS if u.endswith('.zip')] == [base % ('CCCUSDT', zname('CCCUSDT', D))]


def test_known_rerun_fetched_becomes_ok(tmp_path):
    st_, feed, cache, out = make_lab(str(tmp_path), D, [['AAAUSDT', 'BBBUSDT']], cached={'AAAUSDT': b'aa'})
    reset(cache, {'AAAUSDT': 'match', 'BBBUSDT': 'match'}, zips={'BBBUSDT': b'bbbb'})
    assert run(D, st_)[:2] == (0, 'CACHE OK %s 2 coins' % D)
    first = read_out(out, D).to_pylist()
    reset(cache, {'AAAUSDT': 'match', 'BBBUSDT': 'match'}, zips={'BBBUSDT': b'bbbb'})
    assert run(D, st_)[:2] == (0, 'CACHE OK %s 2 coins' % D)
    second = read_out(out, D).to_pylist()
    assert [r['status'] for r in first] == ['ok', 'fetched']
    assert [r['status'] for r in second] == ['ok', 'ok']
    drop = [{k: v for k, v in r.items() if k not in ('status', 'at_utc')} for r in first]
    assert drop == [{k: v for k, v in r.items() if k not in ('status', 'at_utc')} for r in second]
    assert [u for u in CALLS if u.endswith('.zip')] == []


def test_known_coin_list_from_sealed_hours_not_cache(tmp_path):
    """the coin list is the sealed day's symbols; a cached zip of a coin that did not trade gives no row and no call"""
    cached = {'AAAUSDT': b'a', 'ZZZUSDT': b'z'}
    st_, feed, cache, out = make_lab(str(tmp_path), D, [['AAAUSDT'], ['AAAUSDT', 'BBBUSDT'], ['CCCUSDT']], cached=cached)
    reset(cache, {'AAAUSDT': 'match', 'BBBUSDT': 'match', 'CCCUSDT': 'match', 'ZZZUSDT': 'match'},
          zips={'BBBUSDT': b'b', 'CCCUSDT': b'c'})
    code, last, _ = run(D, st_)
    assert (code, last) == (0, 'CACHE OK %s 3 coins' % D)
    assert [r['symbol'] for r in read_out(out, D).to_pylist()] == ['AAAUSDT', 'BBBUSDT', 'CCCUSDT']
    assert not [u for u in CALLS if 'ZZZUSDT' in u]


def test_known_not_sealed_wait_counts_coins_so_far(tmp_path):
    """ruling 1: no SEALED_<D>23.ok -> CACHE WAIT D n (coins of the sealed hours so far), exit 3, nothing written, no network"""
    st_, feed, cache, out = make_lab(str(tmp_path), D, [['AAAUSDT', 'BBBUSDT'], ['CCCUSDT', 'AAAUSDT']], sealed=False,
                                     cached={'AAAUSDT': b'a'})
    reset(cache, {'AAAUSDT': 'match', 'BBBUSDT': 'match', 'CCCUSDT': 'match'}, zips={'BBBUSDT': b'b', 'CCCUSDT': b'c'})
    before = snapshot(cache)
    code, last, _ = run(D, st_)
    assert (code, last) == (3, 'CACHE WAIT %s 3' % D)
    assert CALLS == []
    assert os.listdir(out) == []
    assert snapshot(cache) == before


def test_known_error_beats_not_published(tmp_path):
    st_, feed, cache, out = make_lab(str(tmp_path), D, [['AAAUSDT', 'BBBUSDT', 'CCCUSDT']], cached={'AAAUSDT': b'a'})
    reset(cache, {'AAAUSDT': 'match', 'BBBUSDT': '404', 'CCCUSDT': 'raise'})
    code, last, _ = run(D, st_)
    assert (code, last) == (1, 'CACHE ERROR %s 1' % D)
    assert [r['status'] for r in read_out(out, D).to_pylist()] == ['ok', 'not_published', 'error']


# ---------- planted wrong inputs ----------

def test_planted_mismatch_of_cached_zip_is_error_and_kept(tmp_path):
    """ruling 2 (tester at T2): a cached zip whose .CHECKSUM does not match: error, exit 1, the zip's bytes unchanged, its path named"""
    bad = b'a wrong zip left by a failed fetch' * 9
    st_, feed, cache, out = make_lab(str(tmp_path), D, [['AAAUSDT', 'BBBUSDT']], cached={'AAAUSDT': bad, 'BBBUSDT': b'b'})
    reset(cache, {'AAAUSDT': 'mismatch', 'BBBUSDT': 'match'})
    code, last, text = run(D, st_)
    assert (code, last) == (1, 'CACHE ERROR %s 1' % D)
    p = os.path.join(cache, zname('AAAUSDT', D))
    assert readb(p) == bad
    assert p in text
    rows = {r['symbol']: r for r in read_out(out, D).to_pylist()}
    assert (rows['AAAUSDT']['status'], rows['AAAUSDT']['zip_bytes'], rows['AAAUSDT']['sha256']) == ('error', len(bad), sha(bad))
    assert rows['BBBUSDT']['status'] == 'ok'


def test_planted_network_failure_others_go_on(tmp_path):
    st_, feed, cache, out = make_lab(str(tmp_path), D, [['AAAUSDT', 'BBBUSDT', 'CCCUSDT']], cached={'CCCUSDT': b'c'})
    reset(cache, {'AAAUSDT': 'raise', 'BBBUSDT': 'match', 'CCCUSDT': 'match'}, zips={'BBBUSDT': b'bb'})
    code, last, _ = run(D, st_)
    assert (code, last) == (1, 'CACHE ERROR %s 1' % D)
    rows = {r['symbol']: r for r in read_out(out, D).to_pylist()}
    assert [rows[s]['status'] for s in sorted(rows)] == ['error', 'fetched', 'ok']
    assert (rows['AAAUSDT']['zip_bytes'], rows['AAAUSDT']['sha256']) == (0, '')


def test_planted_missing_day_refused(tmp_path):
    """Example 3: no FEED_ROOT/sealed/day=D folder: REFUSED naming the day, exit 2, nothing written, no network"""
    st_, feed, cache, out = make_lab(str(tmp_path), D, [['AAAUSDT']])
    reset(cache, {'AAAUSDT': 'match'})
    code, last, _ = run('20261201', st_)
    assert code == 2
    assert last.startswith('REFUSED') and '20261201' in last
    assert os.listdir(out) == [] and CALLS == []


def test_planted_settings_key_missing_refused(tmp_path):
    for key in ('FEED_ROOT', 'CACHE_TRADES', 'OUT'):
        root = os.path.join(str(tmp_path), key)
        os.makedirs(root)
        st_, feed, cache, out = make_lab(root, D, [['AAAUSDT']], cached={'AAAUSDT': b'a'})
        write_settings(st_, feed, cache, out, drop=(key,))
        reset(cache, {'AAAUSDT': 'match'})
        code, last, _ = run(D, st_)
        assert code == 2 and last.startswith('REFUSED'), key
        assert os.listdir(out) == [] and CALLS == [], key


def test_planted_downloaded_zip_with_wrong_checksum_is_error(tmp_path):
    st_, feed, cache, out = make_lab(str(tmp_path), D, [['AAAUSDT', 'BBBUSDT']], cached={'BBBUSDT': b'b'})
    reset(cache, {'AAAUSDT': 'mismatch', 'BBBUSDT': 'match'}, zips={'AAAUSDT': b'corrupt download'})
    code, last, _ = run(D, st_)
    assert (code, last) == (1, 'CACHE ERROR %s 1' % D)
    assert [r['status'] for r in read_out(out, D).to_pylist()] == ['error', 'ok']


# ---------- random inputs (hypothesis) with a separate recount ----------

SYMS = ['AAAUSDT', 'BBBUSDT', 'CCCUSDT', 'DDDUSDT', 'EEEUSDT', 'FFFUSDT', '1000PEPEUSDT', 'BTCUSDT']
MODES = ['cached_match', 'cached_mismatch', 'cached_404', 'cached_raise', 'new_match', 'new_404', 'new_raise', 'new_badsum']
WANT = {'cached_match': 'ok', 'cached_mismatch': 'error', 'cached_404': 'not_published', 'cached_raise': 'error',
        'new_match': 'fetched', 'new_404': 'not_published', 'new_raise': 'error', 'new_badsum': 'error'}


@st.composite
def labs(draw):
    hours = draw(st.lists(st.lists(st.sampled_from(SYMS), min_size=1, max_size=6), min_size=1, max_size=4))
    coins = sorted({s for h in hours for s in h})
    modes = {s: draw(st.sampled_from(MODES)) for s in coins}
    return hours, modes


@settings(max_examples=25, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(labs())
def test_property_statuses_exit_and_cache_kept(lab):
    hours, modes = lab
    with tempfile.TemporaryDirectory() as root:
        cached = {s: ('old-' + s).encode() * 3 for s, m in modes.items() if m.startswith('cached')}
        st_, feed, cache, out = make_lab(root, D, hours, cached=cached)
        plan = {s: m.split('_')[1].replace('badsum', 'mismatch') for s, m in modes.items()}
        zips = {s: ('new-' + s).encode() * 5 for s, m in modes.items() if m.startswith('new')}
        reset(cache, plan, zips=zips)
        before = snapshot(cache)
        code, last, _ = run(D, st_)
        want = {s: WANT[m] for s, m in modes.items()}
        n_err = sum(v == 'error' for v in want.values())
        n_np = sum(v == 'not_published' for v in want.values())
        if n_err:
            assert (code, last) == (1, 'CACHE ERROR %s %d' % (D, n_err))
        elif n_np:
            assert (code, last) == (3, 'CACHE WAIT %s %d' % (D, n_np))
        else:
            assert (code, last) == (0, 'CACHE OK %s %d coins' % (D, len(want)))
        rows = read_out(out, D).to_pylist()
        assert [r['symbol'] for r in rows] == sorted(want)
        facts = recount_rows(cache, D, sorted(want))
        for r in rows:
            assert r['status'] == want[r['symbol']]
            assert (r['zip_bytes'], r['sha256']) == facts[r['symbol']]
        after = snapshot(cache)
        assert {k: v for k, v in after.items() if k in before} == before


@settings(max_examples=15, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(st.lists(st.lists(st.sampled_from(SYMS), min_size=0, max_size=6), min_size=1, max_size=5), st.booleans())
def test_property_wait_count_is_distinct_coins_so_far(hours, sealed):
    with tempfile.TemporaryDirectory() as root:
        st_, feed, cache, out = make_lab(root, D, hours, sealed=False)
        reset(cache, {s: '404' for s in SYMS})
        code, last, _ = run(D, st_)
        assert (code, last) == (3, 'CACHE WAIT %s %d' % (D, len({s for h in hours for s in h})))
        assert CALLS == [] and os.listdir(out) == []


def test_recount_rows_equal_separate_count(tmp_path):
    """the measure: status, zip_bytes, sha256 per coin equal a recount (symbols by pyarrow per file, sha256 by hashlib)"""
    hours = [['AAAUSDT', 'BBBUSDT'], ['CCCUSDT'], ['DDDUSDT', 'AAAUSDT'], ['EEEUSDT']]
    cached = {'AAAUSDT': os.urandom(5000), 'BBBUSDT': os.urandom(3), 'DDDUSDT': os.urandom(70000)}
    st_, feed, cache, out = make_lab(str(tmp_path), D, hours, cached=cached)
    reset(cache, {'AAAUSDT': 'match', 'BBBUSDT': 'mismatch', 'CCCUSDT': 'match', 'DDDUSDT': 'match', 'EEEUSDT': '404'},
          zips={'CCCUSDT': os.urandom(9000)})
    code, last, _ = run(D, st_)
    syms = set()
    for p in glob.glob(os.path.join(feed, 'sealed', 'day=%s' % D, 'trade', 'hour=*.parquet')):
        syms |= set(pq.ParquetFile(p).read(columns=['symbol']).column('symbol').to_pylist())
    facts = recount_rows(cache, D, sorted(syms))
    rows = read_out(out, D).to_pylist()
    assert [r['symbol'] for r in rows] == sorted(syms)
    got = {r['symbol']: (r['status'], r['zip_bytes'], r['sha256']) for r in rows}
    want = {s: ({'AAAUSDT': 'ok', 'BBBUSDT': 'error', 'CCCUSDT': 'fetched', 'DDDUSDT': 'ok', 'EEEUSDT': 'not_published'}[s],)
            + facts[s] for s in syms}
    assert got == want
    assert (code, last) == (1, 'CACHE ERROR %s 1' % D)


# ---------- speed ----------

def test_speed_85_coins_24_hours(tmp_path):
    syms = ['C%03dUSDT' % i for i in range(85)]
    cached = {s: os.urandom(200000) for s in syms}
    st_, feed, cache, out = make_lab(str(tmp_path), D, [syms] * 24, cached=cached)
    reset(cache, {s: 'match' for s in syms})
    t0 = time.time()
    code, last, _ = run(D, st_)
    assert time.time() - t0 < 60
    assert (code, last) == (0, 'CACHE OK %s 85 coins' % D)


# ---------- cut-off: only day D's own files ----------

def test_cutoff_other_days_never_read(tmp_path):
    """the coins, cache names and URLs of D only: a later day's sealed coins and zips change nothing"""
    root = str(tmp_path)
    st_, feed, cache, out = make_lab(root, D, [['AAAUSDT', 'BBBUSDT']], cached={'AAAUSDT': b'a', 'BBBUSDT': b'b'})
    nxt = os.path.join(feed, 'sealed', 'day=20261209', 'trade')
    os.makedirs(nxt)
    pq.write_table(hour_table(['XXXUSDT', 'AAAUSDT']), os.path.join(nxt, 'hour=00.parquet'))
    with open(os.path.join(cache, zname('XXXUSDT', '20261209')), 'wb') as f:
        f.write(b'x')
    with open(os.path.join(cache, zname('BBBUSDT', '20261207')), 'wb') as f:
        f.write(b'old')
    reset(cache, {'AAAUSDT': 'match', 'BBBUSDT': 'match', 'XXXUSDT': 'match'})
    code, last, _ = run(D, st_)
    assert (code, last) == (0, 'CACHE OK %s 2 coins' % D)
    assert [r['symbol'] for r in read_out(out, D).to_pylist()] == ['AAAUSDT', 'BBBUSDT']
    assert CALLS and all(iso(D) in u for u in CALLS)


# ---------- real data (REAL GATE) ----------

def real_day_symbols(feed, day):
    syms = set()
    for p in sorted(glob.glob(os.path.join(feed, 'sealed', 'day=%s' % day, 'trade', 'hour=??.parquet'))):
        syms |= set(pq.ParquetFile(p).read(columns=['symbol']).column('symbol').to_pylist())
    return syms


def test_real_sealed_day_with_planted_cache(tmp_path):
    """ASK Generic, Proven by, on the real sealed day 20261208: a scratch cache with all but two coins, one fetched, one 404"""
    feed = archive_feed()
    syms = sorted(real_day_symbols(feed, D))
    assert len(syms) == 85
    cache = os.path.join(str(tmp_path), 'cache')
    out = os.path.join(str(tmp_path), 'out')
    os.makedirs(cache)
    os.makedirs(out)
    for s in syms[2:]:
        with open(os.path.join(cache, zname(s, D)), 'wb') as f:
            f.write(('real-' + s).encode())
    st_ = write_settings(os.path.join(str(tmp_path), 'S.env'), feed, cache, out)
    plan = {s: 'match' for s in syms}
    plan[syms[1]] = '404'
    reset(cache, plan, zips={syms[0]: b'fetched-zip'})
    code, last, _ = run(D, st_)
    assert (code, last) == (3, 'CACHE WAIT %s 1' % D)
    rows = {r['symbol']: r for r in read_out(out, D).to_pylist()}
    assert sorted(rows) == syms
    assert rows[syms[0]]['status'] == 'fetched' and rows[syms[1]]['status'] == 'not_published'
    assert all(rows[s]['status'] == 'ok' for s in syms[2:])
    facts = recount_rows(cache, D, syms)
    assert all((rows[s]['zip_bytes'], rows[s]['sha256']) == facts[s] for s in syms)


def test_real_unsealed_day_edge_waits(tmp_path):
    """the day edge: the newest real day folder without SEALED_<D>23.ok is never judged: CACHE WAIT D n, n its coins so far"""
    days = sorted(os.path.basename(p)[4:] for p in glob.glob(os.path.join(REAL_FEED, 'sealed', 'day=*')))
    open_days = [d for d in days if not os.path.exists(os.path.join(REAL_FEED, 'sealed', 'day=%s' % d, 'SEALED_%s23.ok' % d))
                 and glob.glob(os.path.join(REAL_FEED, 'sealed', 'day=%s' % d, 'trade', 'hour=??.parquet'))]
    assert open_days
    day = open_days[-1]
    cache = os.path.join(str(tmp_path), 'cache')
    out = os.path.join(str(tmp_path), 'out')
    os.makedirs(cache)
    os.makedirs(out)
    st_ = write_settings(os.path.join(str(tmp_path), 'S.env'), REAL_FEED, cache, out)
    n0 = len(real_day_symbols(REAL_FEED, day))
    reset(cache, {})
    code, last, _ = run(day, st_)
    n1 = len(real_day_symbols(REAL_FEED, day))
    m = re.match(r'^CACHE WAIT %s (\d+)$' % day, last)
    assert code == 3 and m and n0 <= int(m.group(1)) <= n1
    assert CALLS == [] and os.listdir(out) == [] and os.listdir(cache) == []


def test_real_example1_real_cache_all_ok(tmp_path):
    """Example 1: real sealed day 20261208 and the real CACHE_TRADES, every .CHECKSUM planted equal to the recounted sha256:
    85 ok, CACHE OK 20261208 85 coins, exit 0, the cache unchanged, within 300 s"""
    cache = REAL['CACHE_TRADES']
    feed = archive_feed()
    syms = sorted(real_day_symbols(feed, D))
    paths = {s: os.path.join(cache, zname(s, D)) for s in syms}
    sums = {s: file_sha(p) for s, p in paths.items()}
    stat0 = {s: (os.path.getsize(p), os.path.getmtime(p)) for s, p in paths.items()}
    out = os.path.join(str(tmp_path), 'out')
    os.makedirs(out)
    st_ = write_settings(os.path.join(str(tmp_path), 'S.env'), feed, cache, out)
    reset(cache, {s: 'match' for s in syms}, sums=sums)
    t0 = time.time()
    code, last, _ = run(D, st_)
    assert time.time() - t0 < 300
    assert (code, last) == (0, 'CACHE OK %s 85 coins' % D)
    rows = {r['symbol']: r for r in read_out(out, D).to_pylist()}
    assert sorted(rows) == syms and len(syms) == 85
    assert all((rows[s]['status'], rows[s]['zip_bytes'], rows[s]['sha256']) == ('ok', stat0[s][0], sums[s]) for s in syms)
    assert {s: (os.path.getsize(p), os.path.getmtime(p)) for s, p in paths.items()} == stat0
    assert [u for u in CALLS if u.endswith('.zip')] == []


def test_real_example3_card_command_refuses(tmp_path):
    """Example 3 through the card's command: day 20261201 is not in the real FEED_ROOT: REFUSED naming it, exit 2, nothing written"""
    cache = os.path.join(str(tmp_path), 'cache')
    out = os.path.join(str(tmp_path), 'out')
    os.makedirs(cache)
    os.makedirs(out)
    assert not os.path.exists(os.path.join(REAL_FEED, 'sealed', 'day=20261201'))
    st_ = write_settings(os.path.join(str(tmp_path), 'S.env'), REAL_FEED, cache, out)
    r = subprocess.run([CARD_PYTHON, '-B', SRC, 'check', '20261201', '--settings', st_], capture_output=True, text=True,
                       timeout=120)
    lines = [x for x in r.stdout.splitlines() if x.strip()]
    assert r.returncode == 2
    assert lines and lines[-1].startswith('REFUSED') and '20261201' in lines[-1]
    assert os.listdir(out) == [] and os.listdir(cache) == []


def test_known_today_is_utc_day_string():
    """at_utc and day use UTC; a guard that the test clock itself is UTC-based (datetime used by the at_utc window above)"""
    assert datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d').isdigit()
    assert tool is not None
