"""hl_book_merge tests on planted worlds with the real schema (T2, written before the code).

Claims from SCOPE.md, ASK.md (Examples, Steps, Meanings decided) and ARCHITECTURE.md F1 to F9, N1, N5.
"""
import json
import tempfile
import time
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

import helpers_hbm as H

DAYS = ('20251016', '20251017')
RECEIPT_COLS = ['coin', 'file', 'day', 'rows', 'known_before', 'known_day_file', 'known_after', 'rows_from_day_file',
                'rows_equal_stored', 'verdict']


@pytest.fixture(scope='module')
def done(tmp_path_factory):
    """One planted run: BTC and HYPE, days 16 and 17 Oct 2025."""
    root = tmp_path_factory.mktemp('w')
    args, info = H.make_world(root)
    before = {p: p.read_bytes() for p in root.rglob('*') if p.is_file()}
    rc, so, se = H.run_tool(args)
    return {'root': root, 'args': args, 'info': info, 'rc': rc, 'out': Path(args['--out']), 'so': so, 'se': se,
            'before': before}


def listing(root):
    """Every file under root with its bytes."""
    return {p: p.read_bytes() for p in Path(root).rglob('*') if p.is_file()}


# ---------------------------------------------------------------- known answers
def test_known_exit_0_and_out_files(done):
    """F7, F8: exit 0, and out holds the new book, PINS.json, the HYPE files, HLMIN_INPUTS.tsv and the receipt."""
    assert done['rc'] == 0, done['se']
    out = done['out']
    names = {str(p.relative_to(out)) for p in out.rglob('*') if p.is_file()}
    want = {'HLBOOK_BTC.parquet', 'PINS.json', 'MERGE_RECEIPT.parquet', 'HLMIN/HLMIN_INPUTS.tsv'}
    want |= {'HLMIN/HYPE/HLMIN_HYPE_%s.tsv' % d for d in H.HYPE_FILES}
    assert names == want


def test_known_stdout_names_out(done):
    """6.5: done prints the out folder."""
    assert str(done['out']) in done['so']


def test_known_new_book_schema_rows_sorted(done):
    """F5: the stored schema and types, 380,160 rows, t sorted and unique."""
    tb = pq.ParquetFile(done['out'] / 'HLBOOK_BTC.parquet').read()
    assert tb.schema.remove_metadata().equals(H.SCHEMA)
    assert tb.num_rows == H.NROWS
    t = tb.column('t').to_numpy()
    assert (np.diff(t) == 60).all() and int(t[0]) == H.T0


def test_known_minute_rule_rows(done):
    """F4: in the days each row is the stored row when it knows, else the day file row when it knows, else the stored row."""
    t, sv = done['info']['stored']['BTC']
    nt, nv = H.read_cols(done['out'] / 'HLBOOK_BTC.parquet')
    dfs = {d: done['info']['dayfile'][('BTC', d)] for d in DAYS}
    _, expect = H.recount_book(sv, dfs, DAYS, nv)
    assert (nt == t).all()
    assert H.same_rows(nv, expect).all()


def test_known_outside_days_equal_stored(done):
    """F5: every row outside the given days equal value by value to the stored row."""
    _, sv = done['info']['stored']['BTC']
    _, nv = H.read_cols(done['out'] / 'HLBOOK_BTC.parquet')
    inside = np.zeros(H.NROWS, bool)
    for d in DAYS:
        r0 = H.index_of(H.day_ts(d)[0])
        inside[r0:r0 + 1440] = True
    assert H.same_rows(nv[:, ~inside], sv[:, ~inside]).all()


def test_known_day_edge_midnight(done):
    """5.3: the minute ending 17 Oct 00:00 belongs to 16 Oct (filled from that day file); the one ending 16 Oct 00:00 does not."""
    _, sv = done['info']['stored']['BTC']
    _, nv = H.read_cols(done['out'] / 'HLBOOK_BTC.parquet')
    last = H.index_of(H.day_ts('20251016')[-1])
    dv = done['info']['dayfile'][('BTC', '20251016')]
    assert H.same_rows(nv[:, last:last + 1], dv[:, 1439:1440]).all()
    before = H.index_of(H.day_ts('20251016')[0]) - 1
    assert H.same_rows(nv[:, before:before + 1], sv[:, before:before + 1]).all()


def test_known_age_60_and_0_are_known(done):
    """Meanings: age exactly 60 s and 0 s are known; such a stored row stays."""
    _, sv = done['info']['stored']['BTC']
    _, nv = H.read_cols(done['out'] / 'HLBOOK_BTC.parquet')
    r0 = H.index_of(H.day_ts('20251016')[0])
    for k in (1, 2):
        assert H.same_rows(nv[:, r0 + k:r0 + k + 1], sv[:, r0 + k:r0 + k + 1]).all()


def test_known_receipt_schema_and_order(done):
    """F8, 6.7: the receipt columns and types; sorted by coin, file, day, ALL_OTHER last within a coin and file."""
    tb = pq.ParquetFile(done['out'] / 'MERGE_RECEIPT.parquet').read()
    assert tb.column_names == RECEIPT_COLS
    for c in RECEIPT_COLS[3:9]:
        assert str(tb.schema.field(c).type) == 'int64', c
    for c in ('coin', 'file', 'day', 'verdict'):
        assert str(tb.schema.field(c).type) in ('string', 'large_string'), c
    rows = tb.to_pylist()
    keys = [(r['coin'], r['file'], r['day']) for r in rows]
    assert keys == [('BTC', 'HLBOOK_BTC.parquet', '20251016'), ('BTC', 'HLBOOK_BTC.parquet', '20251017'),
                    ('BTC', 'HLBOOK_BTC.parquet', 'ALL_OTHER'), ('HYPE', 'HLMIN_HYPE', '20251016'),
                    ('HYPE', 'HLMIN_HYPE', '20251017'), ('HYPE', 'HLMIN_HYPE', 'ALL_OTHER')]


def test_known_receipt_book_counts(done):
    """F8: the planted day counts, worked by hand from default_states: day 16 stored 480 known plus ages 60 and 0."""
    rows = H.read_receipt(done['out'])
    r16 = H.receipt_row(rows, 'BTC', '20251016')
    # stored: k % 3 == 0 known (480 minutes, k = 0 among them), k = 1 and 2 known (age 60, 0), k = 1439 unknown (1439 % 3 != 0)
    assert r16['known_before'] == 482
    # day file: k % 10 == 7 unknown (144 minutes), k = 4 and 5 made known by age 60 and 0 (they were known already)
    assert r16['known_day_file'] == 1296
    assert r16['rows'] == 1440
    assert r16['rows_equal_stored'] + r16['rows_from_day_file'] == 1440
    assert r16['verdict'] == 'OK'
    r17 = H.receipt_row(rows, 'BTC', '20251017')
    assert r17['known_before'] == 0 and r17['known_day_file'] == 1296 and r17['known_after'] == 1296
    assert r17['rows_from_day_file'] == 1296 and r17['rows_equal_stored'] == 144 and r17['verdict'] == 'OK'
    ro = H.receipt_row(rows, 'BTC', 'ALL_OTHER')
    assert ro['rows'] == H.NROWS - 2880 and ro['rows_equal_stored'] == H.NROWS - 2880
    assert ro['rows_from_day_file'] == 0 and ro['known_before'] == ro['known_after'] == H.NROWS - 2880
    assert ro['verdict'] == 'OK'


def test_known_pins_json(done):
    """F7: PINS.json in the form of HLBOOK_INPUTS_V1.json, with sha256, bytes, rows, first_t, last_t of the bytes written."""
    pins = json.loads((done['out'] / 'PINS.json').read_text())
    e = pins['files']['HLBOOK_BTC.parquet']
    b = (done['out'] / 'HLBOOK_BTC.parquet').read_bytes()
    assert e['sha256'] == H.sha256_bytes(b) and e['bytes'] == len(b)
    assert e['rows'] == H.NROWS and e['first_t'] == H.T0 and e['last_t'] == H.T0 + 60 * (H.NROWS - 1)


def test_known_hlmin_inputs(done):
    """F7: HLMIN/HLMIN_INPUTS.tsv: header 'file<TAB>sha16', one row a file, sha16 of the bytes written."""
    lines = (done['out'] / 'HLMIN' / 'HLMIN_INPUTS.tsv').read_text().split('\n')
    body = [ln for ln in lines if ln and not ln.startswith('#')]
    assert body[0] == 'file\tsha16'
    got = dict(ln.split('\t')[:2] for ln in body[1:])
    want = {p.name: H.sha256_bytes(p.read_bytes())[:16] for p in (done['out'] / 'HLMIN' / 'HYPE').iterdir()}
    assert got == want


def test_known_hype_outside_days_byte_equal(done):
    """F6: pinned HYPE files that meet no t of the days are copied byte for byte."""
    for d in ('20251015', '20251018'):
        old = done['root'] / 'hlmin' / 'HYPE' / ('HLMIN_HYPE_%s.tsv' % d)
        new = done['out'] / 'HLMIN' / 'HYPE' / ('HLMIN_HYPE_%s.tsv' % d)
        assert new.read_bytes() == old.read_bytes()


def test_known_hype_lines_by_rule(done):
    """F6: the rule on the 22 book fields; first line, header and other columns as written; day values in %.6g."""
    for d in DAYS:
        old = (done['root'] / 'hlmin' / 'HYPE' / ('HLMIN_HYPE_%s.tsv' % d)).read_text()
        new = (done['out'] / 'HLMIN' / 'HYPE' / ('HLMIN_HYPE_%s.tsv' % d)).read_text()
        want = H.expected_hype_lines(old, d, done['info']['dayfile'][('HYPE', d)])
        assert new.split('\n') == want


def test_known_hype_books_none_first_line_kept(done):
    """Meanings: a 'books none' file keeps its first line; its lines of the days are filled by the rule."""
    new = (done['out'] / 'HLMIN' / 'HYPE' / 'HLMIN_HYPE_20251017.tsv').read_text().split('\n')
    old = (done['root'] / 'hlmin' / 'HYPE' / 'HLMIN_HYPE_20251017.tsv').read_text().split('\n')
    assert new[0] == old[0] and 'books none' in new[0]
    assert new[1] == H.HEADER


def test_known_hype_receipt(done):
    """F8: HYPE rows of the receipt: day 16 old file known on even k (720), day file 1296; 17 Oct books none."""
    rows = H.read_receipt(done['out'])
    r16 = H.receipt_row(rows, 'HYPE', '20251016')
    assert r16['file'] == 'HLMIN_HYPE' and r16['rows'] == 1440
    assert r16['known_before'] == 720 and r16['known_day_file'] == 1296
    # unknown old lines: odd k (720); taken when the day file knows (k % 10 != 7): odd k with k % 10 == 7 are 144
    assert r16['rows_from_day_file'] == 576 and r16['known_after'] == 1296 and r16['rows_equal_stored'] == 864
    assert r16['verdict'] == 'OK'
    r17 = H.receipt_row(rows, 'HYPE', '20251017')
    assert r17['known_before'] == 0 and r17['known_after'] == 1296 and r17['rows_from_day_file'] == 1296
    ro = H.receipt_row(rows, 'HYPE', 'ALL_OTHER')
    assert ro['rows_from_day_file'] == 0 and ro['rows_equal_stored'] == ro['rows'] and ro['verdict'] == 'OK'


def test_known_inputs_unchanged(done):
    """Not its job: the stored files, pins, HYPE files and day files are never written."""
    after = {p: b for p, b in listing(done['root']).items() if done['out'] not in p.parents}
    assert after == done['before']


def test_known_same_output_twice(done, tmp_path):
    """N5: a second run into a new out folder gives the same bytes in every file."""
    args = dict(done['args'])
    args['--out'] = str(tmp_path / 'out2')
    rc, _, se = H.run_tool(args)
    assert rc == 0, se
    a = {p.relative_to(done['out']): b for p, b in listing(done['out']).items()}
    b = {p.relative_to(tmp_path / 'out2'): x for p, x in listing(tmp_path / 'out2').items()}
    assert a == b


# ---------------------------------------------------------------- planted wrong inputs
def refused(args, root):
    """Run, and check exit 2 with out not made and nothing else written."""
    before = listing(root)
    rc, _, se = H.run_tool(args)
    assert rc == 2, (rc, se)
    assert not Path(args['--out']).exists()
    assert listing(root) == before
    return se


@pytest.fixture()
def world(tmp_path):
    """A fresh planted world, not run."""
    args, info = H.make_world(tmp_path)
    return tmp_path, args, info


def test_planted_out_exists(world):
    """F1, Example 3: an out folder that exists is refused, nothing written, the message says it exists."""
    root, args, _ = world
    out = Path(args['--out'])
    out.mkdir()
    (out / 'keep.txt').write_text('x')
    before = listing(root)
    rc, _, se = H.run_tool(args)
    assert rc == 2
    assert listing(root) == before
    assert 'exist' in se.lower()


def test_planted_stored_pin_differs(world):
    """F2: a stored HLBOOK file whose sha256 differs from its pin."""
    root, args, _ = world
    pf = Path(args['--stored-pins'])
    p = json.loads(pf.read_text())
    p['files']['HLBOOK_BTC.parquet']['sha256'] = '0' * 64
    pf.write_text(json.dumps(p))
    refused(args, root)


def test_planted_stored_not_pinned(world):
    """F2: a stored file with no entry in the pin file."""
    root, args, _ = world
    pf = Path(args['--stored-pins'])
    pf.write_text(json.dumps({'note': 'x', 'files': {}}))
    refused(args, root)


def test_planted_hype_pin_differs(world):
    """F2: a HYPE minute pilot file whose sha16 differs from its pin."""
    root, args, _ = world
    f = Path(args['--hlmin-dir']) / 'HYPE' / 'HLMIN_HYPE_20251016.tsv'
    f.write_bytes(f.read_bytes() + b'\n')
    refused(args, root)


def test_planted_day_file_missing(world):
    """F3: a day file missing for a coin and day."""
    root, args, _ = world
    (Path(args['--days-dir']) / 'HLBOOK_BTC_20251017.parquet').unlink()
    refused(args, root)


def test_planted_hype_day_file_missing(world):
    """F3: a HYPE day file missing."""
    root, args, _ = world
    (Path(args['--days-dir']) / 'HLBOOK_HYPE_20251016.parquet').unlink()
    refused(args, root)


def test_planted_day_file_other_columns(world):
    """F3: a day file with a column less."""
    root, args, _ = world
    p = Path(args['--days-dir']) / 'HLBOOK_BTC_20251016.parquet'
    tb = pq.ParquetFile(p).read()
    pq.write_table(tb.drop_columns(['ask_reach_pct']), p)
    refused(args, root)


def test_planted_day_file_other_type(world):
    """F3: a day file whose t is float64 instead of int64."""
    root, args, _ = world
    p = Path(args['--days-dir']) / 'HLBOOK_BTC_20251016.parquet'
    tb = pq.ParquetFile(p).read()
    import pyarrow as pa
    tb = tb.set_column(0, 't', tb.column('t').cast(pa.float64()))
    pq.write_table(tb, p)
    refused(args, root)


def test_planted_day_file_float32(world):
    """F3: a day file with a float32 book column."""
    root, args, _ = world
    p = Path(args['--days-dir']) / 'HLBOOK_BTC_20251016.parquet'
    tb = pq.ParquetFile(p).read()
    import pyarrow as pa
    i = tb.column_names.index('mid')
    tb = tb.set_column(i, 'mid', tb.column('mid').cast(pa.float32()))
    pq.write_table(tb, p)
    refused(args, root)


def test_planted_day_file_short(world):
    """F3: a day file of 1439 rows."""
    root, args, info = world
    H.write_day_file(Path(args['--days-dir']), 'BTC', '20251016', info['dayfile'][('BTC', '20251016')][:, :1439],
                     t=H.day_ts('20251016')[:1439])
    refused(args, root)


def test_planted_day_file_step_not_60(world):
    """F3: a day file with one t moved by 30 s."""
    root, args, info = world
    t = H.day_ts('20251016').copy()
    t[700] += 30
    H.write_day_file(Path(args['--days-dir']), 'BTC', '20251016', info['dayfile'][('BTC', '20251016')], t=t)
    refused(args, root)


def test_planted_day_file_of_another_day(world):
    """5.1: a day file whose 1440 t are the minute ends of another day (shifted one minute) is refused."""
    root, args, info = world
    t = H.day_ts('20251016') + 60
    H.write_day_file(Path(args['--days-dir']), 'BTC', '20251016', info['dayfile'][('BTC', '20251016')], t=t)
    refused(args, root)


def test_planted_conflict_keeps_stored_row(tmp_path):
    """F4, Generic: a day file that knows a minute the stored file knows, with another value: the stored row stays, whole."""
    states = H.default_states(DAYS)
    s, ds = states['20251016']
    for k in range(1440):
        s[k] = 'known'
    states['20251016'] = (s, {})
    args, info = H.make_world(tmp_path, states=states)
    rc, _, se = H.run_tool(args)
    assert rc == 0, se
    _, sv = info['stored']['BTC']
    _, nv = H.read_cols(Path(args['--out']) / 'HLBOOK_BTC.parquet')
    r0 = H.index_of(H.day_ts('20251016')[0])
    assert H.same_rows(nv[:, r0:r0 + 1440], sv[:, r0:r0 + 1440]).all()
    r = H.receipt_row(H.read_receipt(args['--out']), 'BTC', '20251016')
    assert r['rows_equal_stored'] == 1440 and r['rows_from_day_file'] == 0 and r['known_after'] == 1440


def test_planted_neither_knows_keeps_stored_nan(tmp_path):
    """5.4: a minute neither source knows keeps the stored row as stored, NaN stays NaN."""
    states = {d: ({k: 'nan_spread' for k in range(1440)}, {k: 'age61' for k in range(1440)}) for d in DAYS}
    args, info = H.make_world(tmp_path, states=states)
    rc, _, se = H.run_tool(args)
    assert rc == 0, se
    _, sv = info['stored']['BTC']
    _, nv = H.read_cols(Path(args['--out']) / 'HLBOOK_BTC.parquet')
    assert H.same_rows(nv, sv).all()
    r = H.receipt_row(H.read_receipt(args['--out']), 'BTC', '20251017')
    assert r['known_after'] == 0 and r['rows_equal_stored'] == 1440 and r['verdict'] == 'OK'


@pytest.mark.parametrize('drop', ['--stored-dir', '--stored-pins', '--days-dir', '--coins', '--hlmin-dir', '--hlmin-pins',
                                  '--hlmin-coins', '--days', '--out'])
def test_planted_argument_missing(world, drop):
    """F9: every argument is required, none has a default: leaving one out stops the run, out not made."""
    root, args, _ = world
    a = {k: v for k, v in args.items() if k != drop}
    before = listing(root)
    rc, _, _ = H.run_tool(a)
    assert rc != 0
    assert not Path(args['--out']).exists()
    assert listing(root) == before


# ---------------------------------------------------------------- property (hypothesis)
STATES = ['known', 'age60', 'age0'] + list(H.UNKNOWN_KINDS)


@settings(max_examples=6, deadline=None, suppress_health_check=list(HealthCheck))
@given(st.dictionaries(st.integers(0, 1439), st.sampled_from(STATES), min_size=1, max_size=200),
       st.dictionaries(st.integers(0, 1439), st.sampled_from(STATES), max_size=200))
def test_property_rule_and_counts(stored_states, day_states):
    """F4, F8: for any known and unknown minutes, the rows follow the rule and the receipt counts add up."""
    days = ('20251016',)
    with tempfile.TemporaryDirectory() as td:
        args, info = H.make_world(td, days=days, states={days[0]: (stored_states, day_states)})
        rc, _, se = H.run_tool(args)
        assert rc == 0, se
        _, sv = info['stored']['BTC']
        _, nv = H.read_cols(Path(args['--out']) / 'HLBOOK_BTC.parquet')
        dfs = {days[0]: info['dayfile'][('BTC', days[0])]}
        counts, expect = H.recount_book(sv, dfs, days, nv)
        assert H.same_rows(nv, expect).all()
        r = H.receipt_row(H.read_receipt(args['--out']), 'BTC', days[0])
        c = counts[days[0]]
        assert r['rows_from_day_file'] + r['rows_equal_stored'] == 1440
        assert r['known_after'] >= r['known_before'] and r['known_after'] >= 0
        assert r['known_after'] == r['known_before'] + r['rows_from_day_file']
        assert {k: r[k] for k in c} == c


# ---------------------------------------------------------------- recount by other code
def test_recount_planted_receipt(done):
    """Accepted when: a separate count by other code gives the same receipt numbers, every day of every coin."""
    rows = H.read_receipt(done['out'])
    _, sv = done['info']['stored']['BTC']
    _, nv = H.read_cols(done['out'] / 'HLBOOK_BTC.parquet')
    dfs = {d: done['info']['dayfile'][('BTC', d)] for d in DAYS}
    counts, _ = H.recount_book(sv, dfs, DAYS, nv)
    for d in DAYS:
        r = H.receipt_row(rows, 'BTC', d)
        assert {k: r[k] for k in counts[d]} == counts[d], d
    for d in DAYS:
        old = (done['root'] / 'hlmin' / 'HYPE' / ('HLMIN_HYPE_%s.tsv' % d)).read_text().split('\n')
        new = (done['out'] / 'HLMIN' / 'HYPE' / ('HLMIN_HYPE_%s.tsv' % d)).read_text().split('\n')
        body_old = [ln.split('\t') for ln in old[2:] if ln]
        body_new = [ln.split('\t') for ln in new[2:] if ln]
        dv = done['info']['dayfile'][('HYPE', d)]
        r = H.receipt_row(rows, 'HYPE', d)
        assert r['known_before'] == sum(H.hype_known(f[17:]) for f in body_old)
        assert r['known_after'] == sum(H.hype_known(f[17:]) for f in body_new)
        assert r['known_day_file'] == int(H.known_vec(dv).sum())
        assert r['rows_equal_stored'] == sum(a == b for a, b in zip(body_old, body_new))


# ---------------------------------------------------------------- speed
def test_speed_one_coin_planted(tmp_path):
    """N1: one coin of 380,160 rows with its days and the HYPE set: under 5 s."""
    args, _ = H.make_world(tmp_path)
    t0 = time.perf_counter()
    rc, _, se = H.run_tool(args)
    took = time.perf_counter() - t0
    assert rc == 0, se
    assert took < 5.0, took
