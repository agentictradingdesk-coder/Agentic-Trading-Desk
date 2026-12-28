"""T3 extra tests for the 16 planted faults that survived the first T3 run (tester2, 12 Dec 2026).

The locked file shares one module fixture (lab), and planted faults only run the tests that called the function, so a fault in
the filler meets only the first test that opened the fixture (which reads the run without --depth5). Every test here makes and
runs its own small world, so each one meets the code it checks. Worlds, helpers and expected counts come from the T2 file."""
import json
import os
import re

import pyarrow.parquet as pq

import feedbook_v3
from test_feedbook_depth5_gaps import (A, A_ASKS1, A_BIDS1, B, D, D0, US, args, base_d5, base_feed, book_path, gaps_rows,
                                       lines_gz, make_home, ms, msg, ns, quotes_path, run2, run3, write_d5, write_feed)

PREV = '20261214'   # the day before D (D is 20261215 in the T2 file)


def world(t, d5rows=None, prev=False):
    """the T2 base feed in t/feed (and the day before when prev), the home stand-in, and a depth5 root when d5rows"""
    feed, home = str(t / 'feed'), make_home(str(t / 'home'))
    depth, snaps = base_feed()
    write_feed(feed, D, depth, snaps)
    if prev:
        write_feed(feed, PREV, {}, {})
    d5 = None
    if d5rows is not None:
        d5 = str(t / 'd5')
        write_d5(d5, D, d5rows)
    return feed, home, d5


def manifest(out):
    with open(os.path.join(out, 'feedbook_%s_manifest.json' % D)) as f:
        return json.load(f)


def coins_rows(out):
    with open(os.path.join(out, 'feedbook_%s_coins.tsv' % D)) as f:
        ls = f.read().splitlines()
    head = ls[0].split('\t')
    return {x.split('\t')[0]: dict(zip(head, x.split('\t'))) for x in ls[1:]}, ls


def test_extra_fresh_fill_counts_and_manifest(tmp_path):
    """filler and manifest on a run of their own: rows_filled per gap (d11 equal to v2's last row is not written, d14 d15
    received at or after d0 + DAY are not used), depth5_root as given, gaps_depth5, gaps_none, rows_filled_book and
    rows_filled_quotes equal to the rows v3 added over feedbook_v2"""
    feed, home, d5 = world(tmp_path, base_d5())
    o2, o3 = str(tmp_path / 'o2'), str(tmp_path / 'o3')
    assert run2(args(D, feed, o2, home, '--no-warm')).returncode == 0
    r = run3(args(D, feed, o3, home, '--no-warm', '--depth5', d5))
    assert r.returncode == 0, r.stdout + r.stderr
    _, rows, _ = gaps_rows(o3, D)
    d0us = D0 * US
    got = [(x['symbol'], x['kind'], int(x['from_us']), x['filled_by'], int(x['rows_filled'])) for x in rows]
    assert got == [(B, 'start', d0us, 'NONE', 0), (B, 'break', d0us + 42 * US, 'NONE', 0),
                   (A, 'start', d0us, 'depth5', 2), (A, 'break', d0us + 40 * US, 'depth5', 3),
                   (A, 'break', d0us + 86350 * US, 'depth5', 2)]
    man = manifest(o3)
    assert man['depth5_root'] == d5
    assert man['gaps_depth5'] == 3 and man['gaps_none'] == 2
    assert man['rows_filled_book'] == 7
    added_b = len(lines_gz(book_path(o3, A, D))) - len(lines_gz(book_path(o2, A, D)))
    added_q = len(lines_gz(quotes_path(o3, A, D))) - len(lines_gz(quotes_path(o2, A, D)))
    assert added_b == 7
    assert added_q > 0 and man['rows_filled_quotes'] == added_q


def test_extra_one_row_gap_counts_as_depth5(tmp_path):
    """a gap filled with exactly one row is a depth5 gap in the manifest (gaps_depth5 1, gaps_none 4) and in the gaps file"""
    one = {0: [msg(A, 2, 2, 1, ms(1), ns(1, 7_000_000), A_BIDS1, A_ASKS1)]}
    feed, home, d5 = world(tmp_path, one)
    o3 = str(tmp_path / 'o3')
    r = run3(args(D, feed, o3, home, '--no-warm', '--depth5', d5))
    assert r.returncode == 0, r.stdout + r.stderr
    _, rows, _ = gaps_rows(o3, D)
    filled = [(x['symbol'], x['kind'], x['filled_by'], x['rows_filled']) for x in rows]
    assert filled == [(B, 'start', 'NONE', '0'), (B, 'break', 'NONE', '0'), (A, 'start', 'depth5', '1'),
                      (A, 'break', 'NONE', '0'), (A, 'break', 'NONE', '0')]
    man = manifest(o3)
    assert man['gaps_depth5'] == 1 and man['gaps_none'] == 4
    assert man['rows_filled_book'] == 1


class SpyFile(pq.ParquetFile):
    """pq.ParquetFile that keeps (path, columns) of every read_row_groups"""
    calls: list = []

    def __init__(self, source, *a, **k):
        super().__init__(source, *a, **k)
        self.spy_src = str(source)

    def read_row_groups(self, row_groups, columns=None, *a, **k):
        SpyFile.calls.append((self.spy_src, None if columns is None else tuple(columns)))
        return super().read_row_groups(row_groups, columns, *a, **k)


def test_extra_depth5_reads_named_columns_only(tmp_path, monkeypatch):
    """ARCHITECTURE speed design: a depth5 hour is read first by its four light columns (symbol, u, E, recv_wall_ns), then the
    price and amount lists only of the row groups a gap touches; never every column"""
    feed, home, d5 = world(tmp_path, base_d5())
    SpyFile.calls = []
    monkeypatch.setattr(feedbook_v3.pq, 'ParquetFile', SpyFile)
    r = run3(args(D, feed, str(tmp_path / 'o3'), home, '--no-warm', '--depth5', d5))
    monkeypatch.undo()
    assert r.returncode == 0, r.stdout + r.stderr
    mine = [c for p, c in SpyFile.calls if p.startswith(d5)]
    assert mine, 'no depth5 read seen'
    assert all(c is not None for c in mine)
    assert set(mine) == {('symbol', 'u', 'E', 'recv_wall_ns'), feedbook_v3.D5_READ}


def test_extra_quote_text_missing_side():
    """'' for a missing side, in feedbook_v2's order ask_amount, ask_price, bid_price, bid_amount"""
    assert feedbook_v3.quote_text([], [('99.5', '2')]) == ',,99.5,2'
    assert feedbook_v3.quote_text([('100.5', '3')], []) == '3,100.5,,'
    assert feedbook_v3.quote_text([], []) == ',,,'


def test_extra_coins_filter(tmp_path):
    """--coins BTC with --quote USDT keeps BTCUSDT only: manifest coins, the csv files, book and quotes bytes equal feedbook_v2"""
    feed, home, _ = world(tmp_path)
    o2, o3 = str(tmp_path / 'o2'), str(tmp_path / 'o3')
    assert run2(args(D, feed, o2, home, '--no-warm', '--coins', 'BTC')).returncode == 0
    r = run3(args(D, feed, o3, home, '--no-warm', '--coins', 'BTC'))
    assert r.returncode == 0, r.stdout + r.stderr
    assert manifest(o3)['coins'] == [A]
    assert sorted(os.listdir(os.path.join(o3, 'csv'))) == sorted(os.listdir(os.path.join(o2, 'csv')))
    assert sorted(os.listdir(os.path.join(o3, 'csv'))) == ['book_snapshot_25_BTC_%s.csv.gz' % D, 'quotes_%s_%s.csv.gz' % (A, D)]
    for p in (book_path, quotes_path):
        with open(p(o2, A, D), 'rb') as f2, open(p(o3, A, D), 'rb') as f3:
            assert f2.read() == f3.read()


def test_extra_warm_reads_previous_day_hour_23(tmp_path):
    """without --no-warm, hour 23 of the day before (depth and depthSnapshot) is read first, as feedbook_v2 does: manifest
    warm true, the first feed entry names day=<D-1> hour 23 for both streams; book bytes equal feedbook_v2's warm run"""
    feed, home, _ = world(tmp_path, prev=True)
    o2, o3 = str(tmp_path / 'o2'), str(tmp_path / 'o3')
    assert run2(args(D, feed, o2, home)).returncode == 0
    r = run3(args(D, feed, o3, home))
    assert r.returncode == 0, r.stdout + r.stderr
    man = manifest(o3)
    assert man['warm'] is True
    assert len(man['feed']) == 25
    first = man['feed'][0]
    assert 'day=%s' % PREV in first[0] and 'depth/' in first[0] and 'hour=23' in first[0]
    assert 'day=%s' % PREV in first[3] and 'depthSnapshot/' in first[3] and 'hour=23' in first[3]
    assert first[6] is False
    with open(os.path.join(o2, 'feedbook_%s_manifest.json' % D)) as f:
        assert json.load(f)['feed'] == man['feed']
    for sym in (A, B):
        with open(book_path(o2, sym, D), 'rb') as f2, open(book_path(o3, sym, D), 'rb') as f3:
            assert f2.read() == f3.read()


COIN = re.compile(r'COIN (\S+) msgs (\d+) book_rows (\d+) quote_rows (\d+) gaps (\d+) \((\d+) s\) breaks (\d+) '
                  r'snap eq/uneq (\d+)/(\d+) crossed (\d+) \|')
TOTAL = re.compile(r'FEEDBOOK (\d+): coins (\d+) refused (\d+), msgs (\d+) book_rows (\d+) quote_rows (\d+) \|')


def test_extra_v2_refusal_and_printed_stats(tmp_path, monkeypatch):
    """a coin feedbook_v2 refuses is passed on as v2 writes it (coins row, printed REFUSED line with its reason, counted in the
    FEEDBOOK line); the COIN line and the FEEDBOOK line print the same numbers as the coins file (a planted snap_unequal 7
    and a stats dict with no crossed key, which reads 0)"""
    orig = feedbook_v3.load_v2

    def load(path):
        m = orig(path)
        rc = m.run_coin

        def run_coin(sym, *a, **k):
            if sym == B:
                raise m.Refused('%s: planted refusal' % sym)
            st, gaps = rc(sym, *a, **k)
            st = dict(st)
            st.pop('crossed', None)
            st['snap_unequal'] = 7
            return st, gaps
        vars(m)['run_coin'] = run_coin
        return m
    monkeypatch.setattr(feedbook_v3, 'load_v2', load)
    feed, home, _ = world(tmp_path)
    o3 = str(tmp_path / 'o3')
    r = run3(args(D, feed, o3, home, '--no-warm'))
    assert r.returncode == 0, r.stdout + r.stderr
    rows, ls = coins_rows(o3)
    assert '%s\tREFUSED: %s: planted refusal' % (B, B) in ls
    assert 'REFUSED %s %s: planted refusal' % (B, B) in r.stdout.splitlines()
    c = rows[A]
    m = COIN.search(r.stdout)
    assert m is not None, r.stdout
    assert m.group(1) == A
    assert int(c['msgs']) > 0 and int(c['book_rows']) > 0
    assert [int(x) for x in m.group(2, 3, 4, 7, 8, 9, 10)] == [
        int(c['msgs']), int(c['book_rows']), int(c['quote_rows']), int(c['breaks']), int(c['snap_equal']), 7, 0]
    assert c['snap_unequal'] == '7' and c['crossed'] == '0'
    t = TOTAL.search(r.stdout)
    assert t is not None, r.stdout
    assert [int(x) for x in t.group(2, 3, 4, 5, 6)] == [1, 1, int(c['msgs']), int(c['book_rows']), int(c['quote_rows'])]
