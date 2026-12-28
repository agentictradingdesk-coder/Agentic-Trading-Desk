"""T3 extra tests of hl_book_merge: every function on small planted tables (lines run and planted faults).

Small worlds (a stored file of 3 days, one day file) keep each test fast, so the planted-fault run stays short.
"""
import io
import json
import math
import runpy
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import helpers_hbm as H

D15, D16, D17 = '20251015', '20251016', '20251017'
ARGS = ('--stored-dir', '--stored-pins', '--days-dir', '--coins', '--hlmin-dir', '--hlmin-pins', '--hlmin-coins', '--days',
        '--out')


def T():
    """The tool module."""
    return H.tool()


# ---------------------------------------------------------------- small planted tables
def small_vals(n, base=100.0):
    """(22, n) values, all known."""
    k = np.arange(n, dtype=np.float64)
    v = np.empty((len(H.COLS), n), dtype=np.float64)
    for j in range(len(H.COLS)):
        v[j] = base + j + k * 0.5
    v[H.I_AGE] = 1.0 + (k % 7) * 0.25
    v[H.I_SPREAD] = 0.5 + (k % 11) * 0.125
    return v


def unknown_every(v, step, off=0):
    """Make rows off, off+step, ... unknown (NaN spread)."""
    v[H.I_SPREAD, off::step] = np.nan
    return v


def ref_merge(t, sv, days, dvs):
    """Reference minute rule with clipping to the stored rows; returns (expected vals, counts {day: tuple})."""
    n = sv.shape[1]
    first = int(t[0])
    ex = sv.copy()
    inside = np.zeros(n, dtype=bool)
    counts = {}
    for d in days:
        dv = dvs[d]
        r0 = (int(H.day_ts(d)[0]) - first) // 60
        lo, hi = max(r0, 0), min(r0 + 1440, n)
        if hi < lo:
            hi = lo
        s = sv[:, lo:hi]
        dd = dv[:, lo - r0:hi - r0]
        take = ~H.known_vec(s) & H.known_vec(dd)
        nv = np.where(take[None, :], dd, s)
        ex[:, lo:hi] = nv
        inside[lo:hi] = True
        es = H.same_rows(nv, s)
        counts[d] = (hi - lo, int(H.known_vec(s).sum()), int(H.known_vec(dv).sum()), int(H.known_vec(nv).sum()),
                     int((H.same_rows(nv, dd) & ~es).sum()), int(es.sum()))
    o = ~inside
    counts['ALL_OTHER'] = (int(o.sum()), int(H.known_vec(sv[:, o]).sum()), 0, int(H.known_vec(ex[:, o]).sum()), 0,
                           int(o.sum()))
    return ex, counts


def as_vals(tb):
    """(22, n) array of a table."""
    return np.vstack([tb.column(c).to_numpy(zero_copy_only=False) for c in H.COLS])


@pytest.mark.parametrize('shift_min, days', [
    (0, (D16,)),                 # one day fully inside
    (0, (D15, D16)),             # two days, the first at the very start
    (720, (D15, D17)),           # stored starts at 15 Oct 12:01, ends 18 Oct 12:00: both days clipped
    (0, ('20251014', D16)),      # a day wholly before the stored rows
])
def test_merge_book_against_reference(shift_min, days):
    """merge_book on 4320 stored rows equals the reference minute rule and counts."""
    t = H.day_ts(D15)[0] + 60 * shift_min + 60 * np.arange(4320, dtype=np.int64)
    sv = unknown_every(small_vals(4320), 3)
    sv[H.I_AGE, 5::17] = 61.0
    dvs = {}
    for i, d in enumerate(days):
        dv = unknown_every(small_vals(1440, base=900.0 + i), 4, 1)
        dv[H.I_AGE, 2::9] = -1.0
        dvs[d] = dv
    table, counts = T().merge_book(H.table_of(t, sv), {d: H.table_of(H.day_ts(d), dvs[d]) for d in days}, list(days))
    ex, want = ref_merge(t, sv, list(days), dvs)
    assert counts == want
    assert table.schema.equals(H.SCHEMA)
    assert table.column('t').to_pylist() == t.tolist()
    got = as_vals(table)
    assert H.same_rows(got, ex).all()
    assert table.column('t').num_chunks == 1


def test_known_mask_cases():
    """Known: finite spread and age, age in [0, 60]; null and NaN and inf are unknown, never null."""
    age = pa.array([0.0, 60.0, 60.0001, -0.0001, None, float('nan'), float('inf'), 30.0, 30.0, 1.0])
    spr = pa.array([1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, None, float('nan'), float('-inf')])
    tb = pa.table({'book_age_s': age, 'spread_bp': spr})
    m = T().known_mask(tb)
    assert m.to_pylist() == [True, True, False, False, False, False, False, False, False, False]
    assert m.null_count == 0


def test_count_and_fn():
    """count of a mask, 0 on empty; fn calls compute by name."""
    t = T()
    assert t.count(pa.array([True, False, True, True])) == 3
    assert t.count(pa.array([], pa.bool_())) == 0
    assert t.count(pa.array([False, False])) == 0
    assert t.fn('add', pa.array([1, 2]), pa.array([3, 4])).to_pylist() == [4, 6]


def test_rows_equal_nan_null():
    """Equal per row: NaN equals NaN, null equals null, null differs from a value, for floats and ints."""
    x = pa.table({'a': pa.array([1.0, float('nan'), None, None, 2.0, 1.0]), 'b': pa.array([1, 2, None, 3, 4, None])})
    y = pa.table({'a': pa.array([1.0, float('nan'), None, 5.0, 2.0, 1.0]), 'b': pa.array([1, 2, None, 3, 5, 7])})
    assert T().rows_equal(x, y).to_pylist() == [True, True, True, False, False, False]
    z = pa.table({'a': pa.array([float('nan'), 1.0])})
    w = pa.table({'a': pa.array([1.0, float('nan')])})
    assert T().rows_equal(z, w).to_pylist() == [False, False]


@pytest.mark.parametrize('args, word', [
    ((1440, 1440, False, False, False), 'OK'),
    ((1439, 1440, True, True, True), 'ROWS'),
    ((1440, 1440, True, True, True), 'OUTSIDE_CHANGED'),
    ((1440, 1440, True, True, False), 'MIXED_ROW'),
    ((1440, 1440, False, True, False), 'KNOWN_LOST'),
])
def test_verdict_for_order(args, word):
    """The first broken rule in order ROWS, OUTSIDE_CHANGED, MIXED_ROW, KNOWN_LOST."""
    assert T().verdict_for(*args) == word


def test_receipt_row_dicts():
    """receipt_row: whole dicts for a day and ALL_OTHER, each verdict path."""
    t = T()
    keys = ['coin', 'file', 'day', 'rows', 'known_before', 'known_day_file', 'known_after', 'rows_from_day_file',
            'rows_equal_stored', 'verdict']
    r = t.receipt_row('BTC', 'HLBOOK_BTC.parquet', D16, (1440, 601, 1440, 1440, 839, 601))
    assert r == dict(zip(keys, ['BTC', 'HLBOOK_BTC.parquet', D16, 1440, 601, 1440, 1440, 839, 601, 'OK'], strict=True))
    assert t.receipt_row('B', 'f', D16, (1439, 0, 0, 0, 0, 1439))['verdict'] == 'ROWS'
    assert t.receipt_row('B', 'f', D16, (1440, 0, 0, 0, 1, 1438))['verdict'] == 'MIXED_ROW'
    assert t.receipt_row('B', 'f', D16, (1440, 0, 0, 0, 0, 1440))['verdict'] == 'OK'
    assert t.receipt_row('B', 'f', D16, (1440, 5, 0, 4, 0, 1440))['verdict'] == 'KNOWN_LOST'
    o = t.receipt_row('B', 'f', 'ALL_OTHER', (10, 4, 0, 4, 0, 10))
    assert o == dict(zip(keys, ['B', 'f', 'ALL_OTHER', 10, 4, 0, 4, 0, 10, 'OK'], strict=True))
    assert t.receipt_row('B', 'f', 'ALL_OTHER', (10, 4, 0, 4, 0, 9))['verdict'] == 'OUTSIDE_CHANGED'
    assert t.receipt_row('B', 'f', 'ALL_OTHER', (10, 4, 0, 3, 0, 10))['verdict'] == 'KNOWN_LOST'
    assert t.receipt_row('B', 'f', 'ALL_OTHER', (10, 4, 0, 4, 3, 10))['verdict'] == 'OK'


def test_merge_block():
    """merge_block takes the day row only where stored is unknown and the day row known."""
    s = pa.table({'t': [1, 2, 3, 4], 'book_age_s': [1.0, 1.0, 1.0, 1.0], 'spread_bp': [1.0, float('nan'), None, float('nan')]})
    d = pa.table({'t': [1, 2, 3, 4], 'book_age_s': [2.0, 2.0, 2.0, 99.0], 'spread_bp': [2.0, 2.0, 2.0, 2.0]})
    out = T().merge_block(s, d)
    assert out.column('book_age_s').to_pylist() == [1.0, 2.0, 2.0, 1.0]
    assert out.column('spread_bp').to_pylist()[:3] == [1.0, 2.0, 2.0]
    assert math.isnan(out.column('spread_bp').to_pylist()[3])
    assert out.schema.equals(s.schema)


# ---------------------------------------------------------------- small readers and text
def test_day_helpers_and_paths():
    """day_start, day_ends, sha256_bytes, book_path and day_path."""
    t = T()
    assert t.day_start(D16) == 1760572800
    e = t.day_ends(D16)
    assert len(e) == 1440 and e[0] == 1760572860 and e[-1] == 1760659200
    assert e == H.day_ts(D16).tolist()
    assert t.sha256_bytes(b'abc') == 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
    assert t.book_path('/x', 'BTC') == Path('/x/HLBOOK_BTC.parquet')
    assert t.day_path('/x', 'ETH', D16) == Path('/x/HLBOOK_ETH_20251016.parquet')


def test_read_hlmin_pins(tmp_path):
    """Pin rows of the coin only, two fields enough, value stripped."""
    p = tmp_path / 'p.tsv'
    p.write_text('# c\nfile\tsha16\nHLMIN_HYPE_1.tsv\tabc \r\nHLMIN_HYPEX_2.tsv\tzz\nHLMIN_BTC_1.tsv\tq\nHLMIN_HYPE_3.tsv\n'
                 'HLMIN_HYPE_4.tsv\tdd\textra\n')
    assert T().read_hlmin_pins(p, 'HYPE') == {'HLMIN_HYPE_1.tsv': 'abc', 'HLMIN_HYPE_4.tsv': 'dd'}


def test_fmt_and_text_known():
    """fmt as %.6g, empty for None and NaN; text_known on text fields."""
    t = T()
    assert [t.fmt(None), t.fmt(float('nan')), t.fmt(1234567.0), t.fmt(3), t.fmt(0.5)] == ['', '', '1.23457e+06', '3', '0.5']
    cases = [(['1', '2'], True), (['0', '2'], True), (['60', '2'], True), (['60.5', '2'], False), (['-1', '2'], False),
             (['', '2'], False), (['1', ''], False), (['x', '2'], False), (['1', 'nan'], False), (['inf', '2'], False),
             (['1', 'inf'], False)]
    for f, want in cases:
        assert t.text_known(f, 0, 1) is want, f
    assert t.text_known(['1', '2', '70'], 2, 1) is False


def test_line_t_cache():
    """line_t: day start from the cache plus hours and minutes."""
    starts = {}
    assert T().line_t('2025-10-16T01:02Z', starts) == 1760572800 + 3720
    assert starts == {'2025-10-16': 1760572800}
    starts['2025-10-16'] = 0
    assert T().line_t('2025-10-16T00:05Z', starts) == 300


# ---------------------------------------------------------------- HYPE lines
BOOK = ['book_age_s', 'spread_bp', 'mid']


def hype_text(rows):
    """A small minute pilot text: comment, header, lines (as_of, age, spread, mid) with a blank in the middle."""
    lines = ['# c', '\t'.join(['as_of_utc', 'x'] + BOOK)]
    for r in rows:
        lines.append('\t'.join([r[0], '7'] + list(r[1:])) if r else '')
    return '\n'.join(lines) + '\n'


def hype_day():
    """A day table with the three book columns: minute 0 and 1 known, minute 2 unknown."""
    n = 1440
    age = [1.0] * n
    spr = [2.0] * n
    spr[2] = float('nan')
    mid = [10.0 + k for k in range(n)]
    return pa.table({'t': pa.array(H.day_ts(D16)), 'book_age_s': age, 'spread_bp': spr, 'mid': mid})


def test_day_lookup():
    """DayLookup: t to (day, offset), text per row, known flags."""
    lk = T().DayLookup([D16], {D16: hype_day()}, BOOK)
    assert len(lk.at) == 1440
    assert lk.at[1760572860] == (D16, 0) and lk.at[1760659200] == (D16, 1439)
    assert lk.text[D16][0] == ['1', '2', '10'] and lk.text[D16][2] == ['1', '', '12']
    assert lk.known[D16][:3] == [True, True, False] and sum(lk.known[D16]) == 1439


def test_merge_hlmin_file_and_counts():
    """Lines: taken, kept known, unknown in both, other day; tally and new text exact; unchanged bytes are the same object."""
    t = T()
    txt = hype_text([('2025-10-16T00:01', '', '', ''), ('2025-10-16T00:02', '5', '3', '9'), None,
                     ('2025-10-16T00:03', '', '', ''), ('2025-10-15T12:00', '', '', ''), ('2025-10-16T00:01', '61', '1', '1')])
    lk = t.DayLookup([D16], {D16: hype_day()}, BOOK)
    tally = {}
    new = t.merge_hlmin_file(txt.encode(), lk, BOOK, tally, {})
    want = hype_text([('2025-10-16T00:01', '1', '2', '10'), ('2025-10-16T00:02', '5', '3', '9'), None,
                      ('2025-10-16T00:03', '', '', ''), ('2025-10-15T12:00', '', '', ''), ('2025-10-16T00:01', '1', '2', '10')])
    assert new.decode() == want
    assert tally == {D16: [4, 1, 3, 2, 2], 'ALL_OTHER': [1, 0, 0, 0, 1]}
    same = hype_text([('2025-10-16T00:02', '5', '3', '9')]).encode()
    tally2 = {D16: [1, 1, 1, 1, 1]}
    assert t.merge_hlmin_file(same, lk, BOOK, tally2, {}) is same
    assert tally2 == {D16: [2, 2, 2, 1, 2]}
    new2, counts = t.merge_hlmin('HYPE', {'a.tsv': txt.encode(), 'b.tsv': same}, {D16: hype_day()}, [D16], BOOK)
    assert new2 == {'a.tsv': want.encode(), 'b.tsv': same}
    assert counts == {D16: (5, 2, 1439, 4, 2, 3), 'ALL_OTHER': (1, 0, 0, 0, 0, 1)}
    _, c0 = t.merge_hlmin('HYPE', {}, {D16: hype_day()}, [D16], BOOK)
    assert c0 == {D16: (0, 0, 1439, 0, 0, 0), 'ALL_OTHER': (0, 0, 0, 0, 0, 0)}


# ---------------------------------------------------------------- writers
def test_writers(tmp_path):
    """write_book entry, PINS.json text, write_hlmin rows and folder, receipt order."""
    t = T()
    out = tmp_path / 'o'
    out.mkdir()
    tb = H.table_of(H.day_ts(D16), small_vals(1440))
    e = t.write_book(out, 'BTC', tb)
    b = (out / 'HLBOOK_BTC.parquet').read_bytes()
    assert e == {'sha256': H.sha256_bytes(b), 'bytes': len(b), 'rows': 1440, 'first_t': 1760572860, 'last_t': 1760659200}
    t.write_pins_json(out, {'HLBOOK_BTC.parquet': e})
    doc = {'note': 'PINS.json of hl_book_merge: sha256, bytes, rows, first_t, last_t of the HLBOOK files in this folder',
           'files': {'HLBOOK_BTC.parquet': e}}
    assert (out / 'PINS.json').read_text() == json.dumps(doc, indent=1, sort_keys=True) + '\n'
    rows = t.write_hlmin(out, 'HYPE', {'b.tsv': b'2', 'a.tsv': b'1'})
    assert rows == ['a.tsv\t%s' % H.sha256_bytes(b'1')[:16], 'b.tsv\t%s' % H.sha256_bytes(b'2')[:16]]
    assert (out / 'HLMIN' / 'HYPE' / 'b.tsv').read_bytes() == b'2'
    r = lambda c, f, d: t.receipt_row(c, f, d, (0, 0, 0, 0, 0, 0))  # noqa: E731
    n = t.write_receipt(out, [r('Z', 'f', D16), r('A', 'g', 'ALL_OTHER'), r('A', 'g', D17), r('A', 'f', D16),
                              r('A', 'g', D15)])
    got = pq.ParquetFile(out / 'MERGE_RECEIPT.parquet').read()
    assert n == 5
    assert got.schema.equals(t.RECEIPT_SCHEMA)
    assert [(x['coin'], x['file'], x['day']) for x in got.to_pylist()] == [
        ('A', 'f', D16), ('A', 'g', D15), ('A', 'g', D17), ('A', 'g', 'ALL_OTHER'), ('Z', 'f', D16)]


# ---------------------------------------------------------------- checks before writing
def small_world(root, hype=True):
    """Stored BTC of 15 to 17 Oct, day file of 16 Oct for BTC and HYPE, two HYPE files; returns argv dict."""
    root = Path(root)
    sd, dd, hd = root / 's', root / 'd', root / 'h'
    sd.mkdir(parents=True)
    dd.mkdir()
    t = H.day_ts(D15)[0] + 60 * np.arange(4320, dtype=np.int64)
    sv = unknown_every(small_vals(4320), 2)
    pin = H.write_stored(sd, 'BTC', t, sv)
    (root / 'pins.json').write_text(json.dumps({'files': {'HLBOOK_BTC.parquet': pin}}))
    H.write_day_file(dd, 'BTC', D16, unknown_every(small_vals(1440, 700.0), 3))
    H.write_day_file(dd, 'HYPE', D16, small_vals(1440, 50.0))
    (hd / 'HYPE').mkdir(parents=True)
    names = []
    for d, st in ((D16, lambda k: 'empty' if k % 2 else 'known'), (D15, lambda k: 'empty')):
        b = H.hype_file_text(d, st).encode()
        name = 'HLMIN_HYPE_%s.tsv' % d
        (hd / 'HYPE' / name).write_bytes(b)
        names.append('%s\t%s' % (name, H.sha256_bytes(b)[:16]))
    (root / 'hp.tsv').write_text('file\tsha16\n' + '\n'.join(names) + '\n')
    return {'--stored-dir': str(sd), '--stored-pins': str(root / 'pins.json'), '--days-dir': str(dd), '--coins': 'BTC',
            '--hlmin-dir': str(hd), '--hlmin-pins': str(root / 'hp.tsv'), '--hlmin-coins': 'HYPE' if hype else '',
            '--days': D16, '--out': str(root / 'n1' / 'n2' / 'out')}


def ns(args):
    """The namespace parse_args would give."""
    return SimpleNamespace(stored_dir=args['--stored-dir'], stored_pins=args['--stored-pins'], days_dir=args['--days-dir'],
                           coins=[c for c in args['--coins'].split(',') if c], hlmin_dir=args['--hlmin-dir'],
                           hlmin_pins=args['--hlmin-pins'], hlmin_coins=[c for c in args['--hlmin-coins'].split(',') if c],
                           days=sorted({d for d in args['--days'].split(',') if d}), out=args['--out'])


def refusal(a):
    """The refusal text of refuse_inputs."""
    with pytest.raises(T().Refusal) as e:
        T().refuse_inputs(a)
    return str(e.value)


def test_refusals_stored(tmp_path):
    """Each stored-file refusal text, whole."""
    args = small_world(tmp_path)
    a = ns(args)
    Path(a.out).mkdir(parents=True)
    assert refusal(a) == 'out folder %s already exists' % a.out
    a.out = str(tmp_path / 'fresh')
    pins = json.loads(Path(a.stored_pins).read_text())
    a.coins = ['ETH']
    assert refusal(a) == 'stored file HLBOOK_ETH.parquet has no entry in %s' % a.stored_pins
    pins['files']['HLBOOK_ETH.parquet'] = pins['files']['HLBOOK_BTC.parquet']
    Path(a.stored_pins).write_text(json.dumps(pins))
    assert refusal(a) == 'stored file %s is missing' % (Path(a.stored_dir) / 'HLBOOK_ETH.parquet')
    a.coins = ['BTC']
    good = dict(pins['files']['HLBOOK_BTC.parquet'])
    for bad in ({'sha256': '0' * 64}, {'bytes': good['bytes'] + 1}):
        pins['files']['HLBOOK_BTC.parquet'] = dict(good, **bad)
        Path(a.stored_pins).write_text(json.dumps(pins))
        assert refusal(a) == 'stored file %s differs from its pin' % (Path(a.stored_dir) / 'HLBOOK_BTC.parquet')
    pins['files']['HLBOOK_BTC.parquet'] = good
    Path(a.stored_pins).write_text(json.dumps(pins))
    sch = T().check_stored(a)
    assert list(sch) == ['BTC'] and sch['BTC'].equals(H.SCHEMA) and not sch['BTC'].metadata


def test_refusals_day_files(tmp_path):
    """Day file missing, other types, t not the day's minute ends."""
    a = ns(small_world(tmp_path))
    p = Path(a.days_dir) / 'HLBOOK_BTC_20251016.parquet'
    a.days = [D16, D17]
    assert refusal(a) == 'day file %s is missing' % (Path(a.days_dir) / 'HLBOOK_BTC_20251017.parquet')
    a.days = [D16]
    tb = pq.ParquetFile(p).read()
    pq.write_table(tb.set_column(1, 'book_age_s', tb.column(1).cast(pa.float32())), p)
    assert refusal(a) == 'day file %s has other columns or types than the stored file' % p
    H.write_day_file(a.days_dir, 'BTC', D16, small_vals(1440), t=H.day_ts(D16) - 60)
    assert refusal(a) == 'day file %s: t is not the 1440 minute ends of %s in steps of 60 s' % (p, D16)
    H.write_day_file(a.days_dir, 'BTC', D16, small_vals(1440))
    a.hlmin_coins = []
    days, hl = T().refuse_inputs(a)
    assert list(days) == [('BTC', D16)] and hl == {}
    assert days[('BTC', D16)].column('t').num_chunks == 1


def test_day_file_chunks_combined(tmp_path):
    """A day file written in row groups comes back as one chunk."""
    a = ns(small_world(tmp_path))
    p = Path(a.days_dir) / 'HLBOOK_BTC_20251016.parquet'
    pq.write_table(pq.ParquetFile(p).read(), p, row_group_size=100)
    out = T().check_day_files(a, 'BTC', H.SCHEMA)
    assert out[D16].column('mid').num_chunks == 1


def test_refusals_hlmin(tmp_path):
    """No pin row, missing file, pin differs, header lacks a book column; a two-line file passes."""
    a = ns(small_world(tmp_path))
    a.out = str(tmp_path / 'fresh')
    t = T()
    cols = list(H.COLS)
    hp = Path(a.hlmin_pins)
    keep = hp.read_text()
    hp.write_text('file\tsha16\n')
    assert refusal(a) == 'no pin row for coin HYPE in %s' % a.hlmin_pins
    hd = Path(a.hlmin_dir) / 'HYPE'
    hp.write_text(keep + 'HLMIN_HYPE_X.tsv\tabcd\n')
    assert refusal(a) == 'minute pilot file %s is missing' % (hd / 'HLMIN_HYPE_X.tsv')
    (hd / 'HLMIN_HYPE_X.tsv').write_bytes(b'x')
    assert refusal(a) == 'minute pilot file %s differs from its pin' % (hd / 'HLMIN_HYPE_X.tsv')
    for body in (b'# c\n' + H.HEADER.encode(), b'# c\nas_of_utc\tspread_bp\n1\n'):
        hp.write_text(keep + 'HLMIN_HYPE_X.tsv\t%s\n' % H.sha256_bytes(body)[:16])
        (hd / 'HLMIN_HYPE_X.tsv').write_bytes(body)
        assert refusal(a) == 'minute pilot file %s: its header lacks a book column' % (hd / 'HLMIN_HYPE_X.tsv')
    body = b'# c\n' + H.HEADER.encode() + b'\n'
    hp.write_text(keep + 'HLMIN_HYPE_X.tsv\t%s\n' % H.sha256_bytes(body)[:16])
    (hd / 'HLMIN_HYPE_X.tsv').write_bytes(body)
    got = t.check_hlmin(a, 'HYPE', cols)
    assert sorted(got) == ['HLMIN_HYPE_20251015.tsv', 'HLMIN_HYPE_20251016.tsv', 'HLMIN_HYPE_X.tsv']
    assert got['HLMIN_HYPE_X.tsv'] == body


# ---------------------------------------------------------------- run, main, arguments, entry
def run_main(argv):
    """main() in this process; (rc, stdout, stderr)."""
    so, se = io.StringIO(), io.StringIO()
    old = sys.argv
    sys.argv = ['hl_book_merge.py'] + argv
    try:
        with redirect_stdout(so), redirect_stderr(se):
            try:
                rc = T().main()
            except SystemExit as e:
                rc = e.code
    finally:
        sys.argv = old
    return rc, so.getvalue(), se.getvalue()


def test_main_run_small_world(tmp_path):
    """A whole small run: done line, exact files, receipt rows, HLMIN_INPUTS text; nested out folder made."""
    args = small_world(tmp_path)
    rc, so, se = run_main(H.argv_of(args))
    out = Path(args['--out'])
    assert (rc, se) == (0, '')
    assert so == 'done: %s, MERGE_RECEIPT.parquet 4 rows\n' % args['--out']
    assert sorted(p.name for p in out.iterdir()) == ['HLBOOK_BTC.parquet', 'HLMIN', 'MERGE_RECEIPT.parquet', 'PINS.json']
    assert sorted(p.name for p in (out / 'HLMIN').iterdir()) == ['HLMIN_INPUTS.tsv', 'HYPE']
    names = sorted(p.name for p in (out / 'HLMIN' / 'HYPE').iterdir())
    assert names == ['HLMIN_HYPE_20251015.tsv', 'HLMIN_HYPE_20251016.tsv']
    rows = ['%s\t%s' % (n, H.sha256_bytes((out / 'HLMIN' / 'HYPE' / n).read_bytes())[:16]) for n in names]
    assert (out / 'HLMIN' / 'HLMIN_INPUTS.tsv').read_text() == 'file\tsha16\n' + ''.join(r + '\n' for r in rows)
    rec = H.read_receipt(out)
    assert [(r['coin'], r['file'], r['day']) for r in rec] == [
        ('BTC', 'HLBOOK_BTC.parquet', D16), ('BTC', 'HLBOOK_BTC.parquet', 'ALL_OTHER'),
        ('HYPE', 'HLMIN_HYPE', D16), ('HYPE', 'HLMIN_HYPE', 'ALL_OTHER')]
    assert [r['verdict'] for r in rec] == ['OK'] * 4
    assert rec[2]['rows'] == 1440 and rec[2]['rows_from_day_file'] == 720 and rec[2]['known_day_file'] == 1440
    assert rec[3]['rows'] == 1440 and rec[3]['rows_from_day_file'] == 0
    t = H.day_ts(D15)[0] + 60 * np.arange(4320, dtype=np.int64)
    sv = unknown_every(small_vals(4320), 2)
    ex, want = ref_merge(t, sv, [D16], {D16: unknown_every(small_vals(1440, 700.0), 3)})
    assert H.same_rows(as_vals(pq.ParquetFile(out / 'HLBOOK_BTC.parquet').read()), ex).all()
    assert tuple(rec[0][k] for k in ('rows', 'known_before', 'known_day_file', 'known_after', 'rows_from_day_file',
                                     'rows_equal_stored')) == want[D16]
    pins = json.loads((out / 'PINS.json').read_text())
    assert list(pins['files']) == ['HLBOOK_BTC.parquet']
    assert pins['files']['HLBOOK_BTC.parquet']['sha256'] == H.sha256_bytes((out / 'HLBOOK_BTC.parquet').read_bytes())


def test_run_no_hlmin_coins_and_no_days(tmp_path):
    """No minute pilot coin: an empty HLMIN_INPUTS.tsv. No day: the HYPE lines all fall in ALL_OTHER."""
    args = small_world(tmp_path / 'a', hype=False)
    rc, so, _ = run_main(H.argv_of(args))
    out = Path(args['--out'])
    assert rc == 0 and so.endswith(' 2 rows\n')
    assert (out / 'HLMIN' / 'HLMIN_INPUTS.tsv').read_text() == 'file\tsha16\n'
    args = small_world(tmp_path / 'b')
    args['--days'] = ','
    rc, so, _ = run_main(H.argv_of(args))
    assert rc == 0 and so.endswith(' 2 rows\n')
    rec = H.read_receipt(args['--out'])
    assert [(r['coin'], r['day'], r['rows']) for r in rec] == [('BTC', 'ALL_OTHER', 4320), ('HYPE', 'ALL_OTHER', 2880)]


def test_main_refusal_text(tmp_path):
    """A refusal: exit 2, REFUSED line on stderr, nothing on stdout, nothing written."""
    args = small_world(tmp_path)
    args['--days'] = D17
    rc, so, se = run_main(H.argv_of(args))
    assert (rc, so) == (2, '')
    assert se == 'REFUSED: day file %s is missing\n' % (Path(args['--days-dir']) / 'HLBOOK_BTC_20251017.parquet')
    assert not Path(args['--out']).exists()


@pytest.mark.parametrize('name', ARGS)
def test_each_argument_required(name, tmp_path):
    """Leaving out any one argument: exit 2 naming it."""
    args = {k: 'x' for k in ARGS}
    del args[name]
    rc, _, se = run_main(H.argv_of(args))
    assert rc == 2 and name in se


def test_parse_args_split_and_help(monkeypatch, capsys):
    """Lists split with empties dropped, days sorted and unique; --help shows the description."""
    args = {k: 'v' for k in ARGS}
    args.update({'--coins': ',BTC,,ETH', '--hlmin-coins': 'HYPE,', '--days': '20251017,20251016,,20251017'})
    monkeypatch.setattr(sys, 'argv', ['p'] + H.argv_of(args))
    a = T().parse_args()
    assert (a.coins, a.hlmin_coins, a.days) == (['BTC', 'ETH'], ['HYPE'], [D16, D17])
    assert (a.stored_dir, a.out) == ('v', 'v')
    monkeypatch.setenv('COLUMNS', '300')
    monkeypatch.setattr(sys, 'argv', ['p', '--help'])
    with pytest.raises(SystemExit) as e:
        T().parse_args()
    assert e.value.code == 0
    assert 'Fill named days of the stored HLBOOK files from the day files.' in capsys.readouterr().out


def test_entry_runpy(tmp_path, monkeypatch):
    """The module run as __main__ exits with main()'s code."""
    args = small_world(tmp_path)
    Path(args['--out']).mkdir(parents=True)
    monkeypatch.setattr(sys, 'argv', ['hl_book_merge.py'] + H.argv_of(args))
    with pytest.raises(SystemExit) as e:
        runpy.run_path(T().__file__, run_name='__main__')
    assert e.value.code == 2
