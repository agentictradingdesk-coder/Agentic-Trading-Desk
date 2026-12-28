"""T2 real tests for day_recount (tester5, 8 Dec 2026): the tool on the lab's real stores, as answers.toml's command
names them (real_sample: the Mac sealed day 20261207, BUILT_20261207.ok, lab_days PRICE of 20261207, the union of
20261207). Hour 23 reads 20261208 hour 00 (the guard day edge: the bin ending at 00:00 of 8 Dec is day 20261207);
hour 00 never asks for the bin ending at 00:00 of 7 Dec. A separate recount, in this file's own code, counts the
present bins of a real hour from the real raw files HH and HH+1 (ruling 10) and must give the tool's
recount_value. Ruling 9: the build of 20261207 dropped the trades of its last bin received after midnight, so
BTC hour 23 is DIFFERENT in that one bin (all fields but hi).
"""
import calendar
import io
import tarfile
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

import test_day_recount as T

DAY = '20261207'
FEED = Path('${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed')
ARCHIVE = Path('/Volumes/SEAGATE8/volat_archive/feed_v2')
ROOTS = {
    '--built-root': '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built',
    '--lab-days': '${HOME_DIR}/volat_store/lab_days',
    '--lab3-code': str(T.LAB3_CODE),
    '--feed-root': str(FEED),
    '--archive-root': str(ARCHIVE),
    '--union-root': '${DATA_DRIVE}/feed_union_y26',
}
EDGE_TE = 1796688000000000
EDGE_DIFFERENT = ('n', 'px', 'lo', 'tl', 'buy_usd', 'sell_usd')


def real_run(tmp_path, pairs):
    sample = tmp_path / 'sample.parquet'
    pq.write_table(pa.table({'coin': pa.array([c for c, _ in pairs], pa.string()),
                             'hour': pa.array([h for _, h in pairs], pa.int64())}), sample)
    out = tmp_path / 'out'
    out.mkdir()
    args = ['--day', DAY, '--quote', 'USDT', '--sample', str(sample)]
    for k, v in ROOTS.items():
        args += [k, v]
    args += ['--out', str(out)]
    t0 = time.perf_counter()
    code, so, se = T.run_tool(args)
    took = time.perf_counter() - t0
    f = out / ('RECOUNT_%s.parquet' % DAY)
    return code, so, se, (T.read_rows(f) if f.exists() else None), took


def show(r):
    """the whole row as one short line, so the keeper's log keeps it"""
    keys = ('item', 'status', 'build_value', 'recount_value', 'bins_equal', 'first_diff_te', 'first_build',
            'first_recount', 'reason', 'raw_source')
    return ' '.join('%s=%s' % (k, r.get(k)) for k in keys)


def raw_table(day, hour, columns):
    """one real hour file, from the Mac day folder, else the day tar, else the hour tar (member read by name);
    None when it is in none of them"""
    p = FEED / ('day=%s' % day) / 'trade' / ('hour=%02d.parquet' % hour)
    if p.is_file():
        return pq.ParquetFile(p).read(columns=columns)
    name = T.member(day, hour)
    tars = (ARCHIVE / ('feed_v2_sealed_day=%s.tar' % day), ARCHIVE / ('feed_v2_sealed_hour=%s%02d.tar' % (day, hour)))
    for tar in tars:
        if not tar.is_file():
            continue
        with tarfile.open(tar) as tf:
            try:
                fh = tf.extractfile(name)
            except KeyError:
                continue
            return pq.ParquetFile(io.BytesIO(fh.read())).read(columns=columns)
    return None


def market_rows(t, symbol):
    keep = pc.and_(pc.equal(t['symbol'].cast(pa.string()), symbol), pc.equal(t['X'].cast(pa.string()), 'MARKET'))
    return t.filter(keep)


def own_bin_count(hour, symbol):
    """present 3 s bins of the hour from the real raw files HH and HH+1 (D+1 hour 00 for hour 23), by this file's
    own lines"""
    d0 = calendar.timegm(time.strptime(DAY, '%Y%m%d')) * 1000
    lo, hi = d0 + hour * T.HOUR_MS, d0 + (hour + 1) * T.HOUR_MS
    files = [(DAY, hour), (DAY if hour < 23 else T.next_day(DAY), (hour + 1) % 24)]
    ends = set()
    for d, h in files:
        t = raw_table(d, h, ['symbol', 'T', 'X'])
        if t is None:
            assert (d, h) != (DAY, hour), 'raw hour file missing: %s %02d' % (d, h)
            continue
        for v in market_rows(t, symbol)['T'].cast(pa.int64()).to_pylist():
            if lo <= v < hi:
                ends.add((v // T.BIN_MS + 1) * T.BIN_MS)
    return len(ends)


def own_edge_bin_n(symbol):
    """ruling 9: the trades of the bin ending 8 Dec 00:00 in day=20261207 hour=23: all of them (first_recount)
    and those received before midnight (first_build)"""
    end = calendar.timegm(time.strptime(T.next_day(DAY), '%Y%m%d')) * 1000
    t = market_rows(raw_table(DAY, 23, ['symbol', 'T', 'X', 'recv_wall_ns']), symbol)
    tt = t['T'].cast(pa.int64()).to_pylist()
    recv = t['recv_wall_ns'].cast(pa.int64()).to_pylist()
    inside = [k for k, v in enumerate(tt) if end - T.BIN_MS <= v < end]
    return len(inside), sum(1 for k in inside if recv[k] < end * 1_000_000)


def test_real_btc_hour12_equal_and_own_recount(tmp_path):
    code, so, se, rows, _ = real_run(tmp_path, [('BTC', 12)])
    assert code == 0, se
    assert [r['item'] for r in rows] == [T.item('BTC', 12, f) for f in T.FIELDS]
    want = own_bin_count(12, 'BTCUSDT')
    assert want > 1000
    for r in rows:
        assert r['day'] == DAY
        assert r['status'] == 'EQUAL', show(r)
        assert r['recount_value'] == want and r['build_value'] == want, show(r)
        assert 'hour=12.parquet' in r['raw_source']
    assert 'recount 7 of 7 equal' in so.splitlines()


def test_real_day_edge_hour23_and_hour00(tmp_path):
    """hour 23 takes the bin ending at 8 Dec 00:00; hour 00 starts after 7 Dec 00:00. Ruling 9: the build of
    20261207 dropped that last bin's trades received after midnight, so hour 23 differs there (hi only is EQUAL)"""
    assert EDGE_TE == calendar.timegm(time.strptime(T.next_day(DAY), '%Y%m%d')) * 1_000_000
    code, _, se, rows, _ = real_run(tmp_path, [('BTC', 23), ('BTC', 0)])
    assert code == 0, se
    got = T.by_item(rows)
    want = own_bin_count(0, 'BTCUSDT')
    for f in T.FIELDS:
        r = got[T.item('BTC', 0, f)]
        assert r['status'] == 'EQUAL', show(r)
        assert r['recount_value'] == want and r['build_value'] == want, show(r)
    want = own_bin_count(23, 'BTCUSDT')
    n_recount, n_build = own_edge_bin_n('BTCUSDT')
    for f in T.FIELDS:
        r = got[T.item('BTC', 23, f)]
        assert r['recount_value'] == want and r['build_value'] == want, show(r)
        if f not in EDGE_DIFFERENT:
            assert r['status'] == 'EQUAL', show(r)
            continue
        assert r['status'] == 'DIFFERENT', show(r)
        assert r['bins_equal'] == r['recount_value'] - 1, show(r)
        assert r['first_diff_te'] == EDGE_TE, show(r)
    r = got[T.item('BTC', 23, 'n')]
    assert r['first_recount'] == n_recount and r['first_build'] == n_build, show(r)


def test_real_speed_one_coin_hour_and_three_by_three(tmp_path):
    (tmp_path / 'a').mkdir()
    code, _, se, _, took = real_run(tmp_path / 'a', [('BTC', 12)])
    assert code == 0, se
    assert took < 1.0, took
    (tmp_path / 'b').mkdir()
    pairs = [(c, h) for c in ('BTC', 'ETH', 'SOL') for h in (0, 12, 23)]
    code, _, se, rows, took = real_run(tmp_path / 'b', pairs)
    assert code == 0, se
    assert took < 15.0, took
    assert len(rows) == 63
    edge = {T.item('BTC', 23, f) for f in EDGE_DIFFERENT}
    for r in rows:
        assert r['status'] == ('DIFFERENT' if r['item'] in edge else 'EQUAL'), show(r)
