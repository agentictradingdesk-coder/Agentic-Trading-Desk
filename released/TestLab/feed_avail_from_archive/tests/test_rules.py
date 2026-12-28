"""Rules that always hold (hypothesis), the recount by other code, and the time of a planted hour."""
import tempfile
import time
from pathlib import Path

import faa_world as W
import feed_avail_from_archive as tool
from hypothesis import given, settings
from hypothesis import strategies as st

assert tool
H = '2026030510'
HOURS = ['2026030509', H, '2026030511']
COPY = st.tuples(st.integers(0, 12), st.integers(0, 3500), st.integers(0, 90), st.sampled_from(['a', 'b']))


def two_recorders(w, stream, copies):
    """replaces the parts of H: each copy is (n, second, delay, role); one batch a copy, declared 1 s after it came, every fifth never"""
    at = W.start_ns(H)
    for p in w.live(H).glob(stream + '.*'):
        p.unlink()
    for role in ('a', 'b'):
        mine = sorted((c for c in copies if c[3] == role), key=lambda c: c[1] + c[2])
        batches = []
        for n, second, delay, _ in mine:
            recv = at + (second + delay) * W.SEC + n + (500 if role == 'b' else 0)          # no two copies of one key at one moment
            exch = at + (n * 290) * W.SEC                                  # the key (symbol, time) is n, so copies of one n are one key
            batches.append(([W.make_row(stream, 'BTCUSDT', n, exch, recv)], recv + W.SEC))
        if batches and len(batches) % 5 == 0:
            batches[-1] = (batches[-1][0], None)
        if role == 'a' or batches:
            W.write_part(w.live(H), stream, batches, role=role)


def make(w):
    code, said = W.call(w.argv(hours=[H]))
    assert code == 0, said
    rows = [r for r in w.data_rows(H) if r['kind'] == 'main']
    assert len(rows) == 1, said
    return rows[0]


@settings(max_examples=12, deadline=None)
@given(st.lists(COPY, min_size=1, max_size=14, unique_by=lambda c: (c[0], c[3])))
def test_property_live_and_tar_agree_with_the_recount(copies):
    """any mix of copies from two recorders: live and tar give the same bytes, and every clock is the recount's"""
    with tempfile.TemporaryDirectory() as tmp:
        w = W.World(Path(tmp) / 'w', HOURS, seal=[])
        two_recorders(w, 'openInterest', copies)
        w.seal(H)                                                          # the signed sealer reads recorder A only
        want = W.recount(w, 'openInterest', H)
        live = make(w)
        assert W.clocks(w.side(live), 'openInterest') == want
        data = (w.out / live['file']).read_bytes()
        w.archive(*HOURS)
        w.drop_live(*HOURS)
        w.out = w.tmp / 'again'
        from_tar = make(w)
        assert (w.out / from_tar['file']).read_bytes() == data
        assert all((c[0] is None) or c[0] >= c[3] for c in want.values())       # nothing is known before it came


def test_recount_two_recorders_first_declared_copy_wins(tmp_path):
    """B declared first but A received first: the known time is B's, the audit columns are A's"""
    w = W.World(tmp_path / 'w', HOURS, seal=[])
    at = W.start_ns(H)
    for p in w.live(H).iterdir():
        p.unlink()
    exch = at + 60 * W.SEC
    both = [(at + 61 * W.SEC, at + 90 * W.SEC, 'a'), (at + 62 * W.SEC, at + 63 * W.SEC, 'b')]
    for recv, wall, role in both:
        W.write_part(w.live(H), 'openInterest', [([W.make_row('openInterest', 'BTCUSDT', 1, exch, recv)], wall)], role=role)
    w.seal(H)
    row = make(w)
    got = W.clocks(w.side(row), 'openInterest')
    key = ('BTCUSDT', exch // 1_000_000)
    assert got[key] == (at + 63 * W.SEC, at + 63 * W.SEC, 'B', at + 61 * W.SEC, 'A', at + 90 * W.SEC)
    assert got == W.recount(w, 'openInterest', H)


def test_recount_every_stream_by_other_code(tmp_path):
    """the five streams of one hour from the tar against plain Python over the raw parts"""
    w = W.World(tmp_path / 'w', HOURS, W.FIVE)
    want = {s: W.recount(w, s, H) for s in W.FIVE}
    w.archive(*HOURS)
    w.drop_live(*HOURS)
    code, said = W.call(w.argv(hours=[H]))
    assert code == 0, said
    got = {r['stream']: W.clocks(w.side(r), r['stream']) for r in w.data_rows(H)}
    assert got == want and {len(v) for v in want.values()} == {16}


def test_recount_extra_key_is_counted(tmp_path):
    """a key only recorder B has is not in the signed file: keys_extra 1, keys_missing 0"""
    w = W.World(tmp_path / 'w', HOURS)
    at = W.start_ns(H)
    W.write_part(w.live(H), 'openInterest', [([W.make_row('openInterest', 'BTCUSDT', 77, at + 77 * W.SEC, at + 78 * W.SEC)], at + 79 * W.SEC)], role='b')
    row = make(w)
    assert (row['keys_signed'], row['keys_avail'], row['keys_missing'], row['keys_extra'], row['rows']) == ('16', '17', '0', '1', '17')


def test_speed_planted_hour_five_streams_from_three_tars(tmp_path):
    """a planted hour is a few kB: over 60 s means waiting, not work. The limit on a real hour (1200 s, ruling 1 point 4) is timed in test_real_hours"""
    w = W.World(tmp_path / 'w', HOURS, W.FIVE)
    w.archive(*HOURS)
    w.drop_live(*HOURS)
    begin = time.monotonic()
    code, said = W.call(w.argv(hours=[H]))
    assert code == 0, said
    assert time.monotonic() - begin < 60 and len(w.data_rows(H)) == 5
