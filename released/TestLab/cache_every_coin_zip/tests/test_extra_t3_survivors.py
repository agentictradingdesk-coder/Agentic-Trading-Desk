"""T3 extra tests of cache_every_coin_zip (tester2, 9 Dec 2026): the planted faults that survived the first T3 run
(fetch_every without the opener, the module names given to load_path, parse_args dest, write_check types on an empty
day, zip_facts on a fetched zip, Opener keeping the .CHECKSUM text). Each is called in-process."""
import hashlib
import io
import os

import pyarrow.parquet as pq

import cache_every_coin_zip as tool

DAY = '20261208'
SYM = 'BTCUSDT'
NAME = 'BTCUSDT-trades-2026-12-08.zip'


def write_bytes(path, data):
    with open(path, 'wb') as f:
        f.write(data)


def test_extra_fetch_every_passes_the_opener(tmp_path):
    seen = []

    def fetch(sym, day, cache, opener):
        seen.append((sym, day, cache, type(opener).__name__))

    rows = tool.fetch_every(fetch, [SYM], DAY, str(tmp_path), set())
    assert seen == [(SYM, '2026-12-08', str(tmp_path), 'Opener')]
    assert rows == [(SYM, 'not_published', 0, '')]


def test_extra_fetched_zip_takes_the_checksum_sha(tmp_path):
    want = 'a' * 64

    def fetch(sym, day, cache, opener):
        path = os.path.join(cache, NAME)
        write_bytes(path, b'zip bytes')
        opener.want[NAME] = want
        return path

    rows = tool.fetch_every(fetch, [SYM], DAY, str(tmp_path), set())
    assert rows == [(SYM, 'fetched', 9, want)]


def test_extra_zip_facts_fetched_uses_want(tmp_path):
    p = str(tmp_path / NAME)
    write_bytes(p, b'abc')
    assert tool.zip_facts(p, 'fetched', 'f' * 64) == (3, 'f' * 64)
    assert tool.zip_facts(p, 'ok', 'e' * 64) == (3, 'e' * 64)
    assert tool.zip_facts(p, 'error', 'e' * 64) == (3, hashlib.sha256(b'abc').hexdigest())


def test_extra_load_fetch_module_names(monkeypatch):
    names = []

    class Base:
        REFILL_LIB = __file__
        REFILL_PIN = tool.PIN

        @staticmethod
        def sha16(p):
            return tool.PIN

    class Lib:
        @staticmethod
        def fetch():
            return 'lib'

    def spy(name, path):
        names.append(name)
        return Base if len(names) == 1 else Lib

    monkeypatch.setattr(tool, 'base_path', lambda: 'base.py')
    monkeypatch.setattr(tool, 'load_path', spy)
    assert tool.load_fetch()() == 'lib'
    assert names == ['fr_l0_base', 'feed_v16_refill']


def test_extra_parse_args_command():
    a = tool.parse_args(['check', DAY, '--settings', 's.env'])
    assert (a.cmd, a.day, a.settings) == ('check', DAY, 's.env')


def test_extra_write_check_empty_day_schema(tmp_path):
    tool.write_check(str(tmp_path), DAY, [], '2026-12-09T12:00:00Z')
    t = pq.ParquetFile(str(tmp_path / ('CACHE_CHECK_%s.parquet' % DAY))).read()
    assert t.num_rows == 0
    assert [(f.name, str(f.type)) for f in t.schema] == [
        ('day', 'string'), ('symbol', 'string'), ('status', 'string'),
        ('zip_bytes', 'int64'), ('sha256', 'string'), ('at_utc', 'string')]


def test_extra_opener_keeps_checksum_text(monkeypatch):
    urls = []

    def urlopen(url, **kw):
        urls.append(url)
        return io.BytesIO(('%s  %s\n' % ('c' * 64, NAME)).encode())

    monkeypatch.setattr(tool.urllib.request, 'urlopen', urlopen)
    op = tool.Opener()
    url = 'https://data.binance.vision/data/futures/um/daily/trades/BTCUSDT/' + NAME
    got = op(url + '.CHECKSUM')
    assert got.read() == ('%s  %s\n' % ('c' * 64, NAME)).encode()
    assert op.want == {NAME: 'c' * 64}
    assert op(url).read().startswith(b'c')
    assert op.want == {NAME: 'c' * 64}
    assert urls == [url + '.CHECKSUM', url]


def test_extra_opener_empty_checksum_keeps_nothing(monkeypatch):
    monkeypatch.setattr(tool.urllib.request, 'urlopen', lambda url, **kw: io.BytesIO(b''))
    op = tool.Opener()
    assert op('https://x/y/' + NAME + '.CHECKSUM').read() == b''
    assert op.want == {}
