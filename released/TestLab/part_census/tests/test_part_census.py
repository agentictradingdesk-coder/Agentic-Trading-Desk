"""Tests of part_census, written at T2 before the code, from answers.toml claims, SCOPE.md and ARCHITECTURE.md only.

The made-up labs copy the real formats: BUILT_D.ok as BUILT_20261206.ok (line 1 header, line 2 '# NO_FILE named in: ',
then part TAB sha16 of index.json), index.json as the real 6 Dec indexes (readings parts: 'readings' with 'shape' and
'files' {field: sha16}, data file <code>.<field>.lz4; BAND parts: 'kind' 'BAND', 'bands' with 'shape' and 'files', data
file <band>.<field>.lz4, as BAND.BASE.A2/A2.S01.p.lz4 on 6 Dec), REASONS.txt as JSON lines. The index is read through the
real lab3 reader (--lab-code). The real tests run on the real stores (answers.toml real_sample).
"""
import datetime
import hashlib
import json
import os
import time

import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

LAB_CODE = '${HOME_DIR}/volat_release/Metric_Production/lab/current/tree/team/LAB3/code'   # answers.toml command --lab-code
REAL_DAYS = '${HOME_DIR}/volat_store/lab_days'                                              # answers.toml real_sample
REAL_MARKERS = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built'   # real_sample
COLUMNS = ['day', 'part', 'index_sha16', 'rows', 'bytes', 'rows_median7', 'rows_min7', 'rows_max7', 'bytes_median7',
           'bytes_min7', 'bytes_max7', 'days_in_window', 'status']                         # ask Output table
INT_COLUMNS = COLUMNS[3:12]
REFUSAL = '%s not built: no BUILT_%s.ok; parts are read only for a built day, by the names in its marker'   # ruling 2 point 9
D = '20261120'


# ---------------------------------------------------------------- helpers: a made-up lab in the real formats

def sha16(b):
    return hashlib.sha256(b).hexdigest()[:16]


def shift(day, n):
    return (datetime.datetime.strptime(day, '%Y%m%d') + datetime.timedelta(days=n)).strftime('%Y%m%d')


def spec(blocks, kind='R', no_file=False):
    """blocks: {code: (shape, {field: nbytes})}; kind 'R' a readings part, 'B' a BAND part"""
    return {'blocks': blocks, 'kind': kind, 'no_file': no_file}


def simple(steps, nbytes, kind='R', no_file=False):
    """one block of shape [2, steps] (rows 2 x steps) with one data file of nbytes bytes"""
    return spec({'C.S01': ([2, steps], {'v': nbytes})}, kind, no_file)


def write_part(lab, day, name, sp):
    pdir = os.path.join(lab, 'day=%s' % day, name)
    os.makedirs(pdir, exist_ok=True)
    entries = {}
    for code, (shape, files) in sp['blocks'].items():
        for field, nbytes in files.items():
            with open(os.path.join(pdir, '%s.%s.lz4' % (code, field)), 'wb') as f:
                f.write(b'x' * nbytes)
        entries[code] = {'shape': list(shape), 'files': {f: sha16(b'x' * n) for f, n in files.items()}, 'kind': 'CLOCK',
                         'fields': sorted(files)}
    if sp['kind'] == 'B':
        ix = {'aside': None, 'bands': entries, 'kind': 'BAND', 'part': name, 'readings': {}, 'inputs': {}}
    else:
        ix = {'aside': None, 'part': name, 'readings': entries, 'inputs': {}}
    raw = json.dumps(ix, sort_keys=True).encode()
    with open(os.path.join(pdir, 'REASONS.txt'), 'w') as f:
        f.write('""\n' + ('"NO_FILE: no source file that day"\n' if sp['no_file'] else ''))
    with open(os.path.join(pdir, 'index.json'), 'wb') as f:
        f.write(raw)
    return sha16(raw)


def write_marker(markers, day, shas, no_file):
    os.makedirs(markers, exist_ok=True)
    lines = ['# BUILT %s (built_marker_v2 0000000000000000): %d parts, every one with its index.json' % (day, len(shas)),
             '# NO_FILE named in: ' + ', '.join(no_file)]
    lines += ['%s\t%s' % (p, s) for p, s in sorted(shas.items())]
    with open(os.path.join(markers, 'BUILT_%s.ok' % day), 'w') as f:
        f.write('\n'.join(lines) + '\n')


def build_day(root, day, parts):
    """parts: {name: spec}; writes the parts and the day's marker"""
    lab = os.path.join(root, 'lab_days')
    shas = {n: write_part(lab, day, n, sp) for n, sp in parts.items()}
    write_marker(os.path.join(root, 'markers'), day, shas, sorted(n for n, sp in parts.items() if sp['no_file']))
    return shas


def base_parts(steps=10, nbytes=500):
    return {'X1.COST': simple(steps, nbytes), 'BAND.BASE.A2': simple(steps, nbytes, kind='B'),
            'TAIL.Z3': simple(5, 60, no_file=True)}


def build_lab(root, window_parts, d_parts, day=D):
    """window_parts: list (oldest first) of parts dicts for day-len .. day-1; d_parts for the day itself"""
    n = len(window_parts)
    for i, parts in enumerate(window_parts):
        build_day(root, shift(day, i - n), parts)
    return build_day(root, day, d_parts)


def argv(root, day=D, window=7):
    return ['--day', day, '--window', str(window), '--markers', os.path.join(root, 'markers'),
            '--lab-days', os.path.join(root, 'lab_days'), '--lab-code', LAB_CODE,
            '--store', os.path.join(root, 'store'), '--out', os.path.join(root, 'out')]


def run(args):
    """runs the tool in-process and gives its exit code (0 when main returns None)"""
    import part_census
    try:
        rc = part_census.main(args)
    except SystemExit as e:
        rc = e.code
    return 0 if rc is None else rc


def result(root, day=D):
    t = pq.ParquetFile(os.path.join(root, 'out', 'PART_CENSUS_%s.parquet' % day)).read()
    return t, {r['part']: r for r in t.to_pylist()}


def files_under(path):
    out = []
    for dp, _, fs in os.walk(path):
        out += [os.path.join(dp, f) for f in fs]
    return sorted(out)


def lower_median(xs):
    s = sorted(xs)
    return s[(len(s) - 1) // 2]


# ---------------------------------------------------------------- refusals (claim 1)

def test_planted_no_marker_refused(tmp_path, capsys):
    root = str(tmp_path)
    build_lab(root, [base_parts()] * 7, base_parts())
    os.makedirs(os.path.join(root, 'lab_days', 'day=20261207'))
    rc = run(argv(root, day='20261207'))
    assert rc == 2
    assert REFUSAL % ('20261207', '20261207') in capsys.readouterr().err
    assert files_under(os.path.join(root, 'out')) == [] and files_under(os.path.join(root, 'store')) == []


def test_planted_window_below_one_refused(tmp_path):
    root = str(tmp_path)
    build_lab(root, [base_parts()] * 7, base_parts())
    assert run(argv(root, window=0)) == 2
    assert files_under(os.path.join(root, 'out')) == [] and files_under(os.path.join(root, 'store')) == []


# ---------------------------------------------------------------- known answers (claims 2, 4, 5, 6)

def test_known_columns_rows_bytes_by_kind(tmp_path):
    root = str(tmp_path)
    multi_r = spec({'X1.COST.S01': ([4, 10], {'v': 1000, 'o': 500}), 'X1.COST.S02': ([4, 10], {'v': 700})})   # rows 80, bytes 2200
    multi_b = spec({'A2.S01': ([3, 6], {'p': 300}), 'A2.S02': ([3, 4], {'p': 100})}, kind='B')               # rows 30, bytes 400
    parts = {'X1.COST': multi_r, 'BAND.BASE.A2': multi_b, 'TAIL.Z3': simple(5, 60, no_file=True)}
    shas = build_lab(root, [parts] * 7, parts)
    assert run(argv(root)) == 0
    t, rows = result(root)
    assert t.column_names == COLUMNS
    for c in INT_COLUMNS:
        assert str(t.schema.field(c).type) == 'int64', c
    assert sorted(rows) == sorted(parts) and t.num_rows == 3
    assert rows['X1.COST']['rows'] == 80 and rows['X1.COST']['bytes'] == 2200
    assert rows['BAND.BASE.A2']['rows'] == 30 and rows['BAND.BASE.A2']['bytes'] == 400
    assert rows['TAIL.Z3']['rows'] == 10 and rows['TAIL.Z3']['bytes'] == 60
    for p, r in rows.items():
        assert r['day'] == D and r['index_sha16'] == shas[p] and r['days_in_window'] == 7
    assert rows['X1.COST']['status'] == 'IN_SPREAD' and rows['BAND.BASE.A2']['status'] == 'IN_SPREAD'
    assert rows['TAIL.Z3']['status'] == 'NO_FILE'
    assert rows['X1.COST']['rows_min7'] == rows['X1.COST']['rows_max7'] == rows['X1.COST']['rows_median7'] == 80


def test_known_window_skips_missing_day(tmp_path):
    root = str(tmp_path)
    for k in range(1, 10):                       # markers on D-1 .. D-9 except D-3: 7 found by D-8
        if k != 3:
            build_day(root, shift(D, -k), base_parts(nbytes=500 + k))
    build_day(root, D, base_parts(nbytes=505))
    assert run(argv(root)) == 0
    _, rows = result(root)
    assert rows['X1.COST']['days_in_window'] == 7
    assert rows['X1.COST']['bytes_min7'] == 501 and rows['X1.COST']['bytes_max7'] == 508   # D-9 (509) not taken


def test_known_window_fewer_found_within_two_windows(tmp_path):
    root = str(tmp_path)
    for k in (1, 2, 4, 6, 9, 14, 15, 16):       # within 14 calendar days: 1 2 4 6 9 14 = 6 days; 15, 16 beyond
        build_day(root, shift(D, -k), base_parts(nbytes=500 + k))
    build_day(root, D, base_parts(nbytes=505))
    assert run(argv(root)) == 0
    _, rows = result(root)
    assert rows['X1.COST']['days_in_window'] == 6
    assert rows['X1.COST']['bytes_max7'] == 514 and rows['X1.COST']['bytes_min7'] == 501


def test_known_median_lower_middle_even_and_odd(tmp_path):
    root = str(tmp_path)
    build_lab(root, [base_parts(nbytes=b) for b in (100, 400, 200, 300)], base_parts(nbytes=250))
    assert run(argv(root, window=4)) == 0
    _, rows = result(root)
    r = rows['X1.COST']
    assert (r['bytes_min7'], r['bytes_median7'], r['bytes_max7']) == (100, 200, 400)
    assert r['days_in_window'] == 4 and r['status'] == 'IN_SPREAD'
    root2 = str(tmp_path / 'odd')
    build_lab(root2, [base_parts(nbytes=b) for b in (100, 300, 200)], base_parts(nbytes=250))
    assert run(argv(root2, window=3)) == 0
    _, rows2 = result(root2)
    assert rows2['X1.COST']['bytes_median7'] == 200


def test_known_edge_of_spread_is_in(tmp_path):
    root = str(tmp_path)
    build_lab(root, [base_parts(nbytes=b) for b in (100, 200, 300)], base_parts(nbytes=300))
    assert run(argv(root, window=3)) == 0
    _, rows = result(root)
    assert rows['X1.COST']['status'] == 'IN_SPREAD'
    root2 = str(tmp_path / 'low')
    build_lab(root2, [base_parts(nbytes=b) for b in (100, 200, 300)], base_parts(nbytes=100))
    assert run(argv(root2, window=3)) == 0
    assert result(root2)[1]['X1.COST']['status'] == 'IN_SPREAD'


# ---------------------------------------------------------------- planted faults (claims 3, 7, 9, 10)

def test_planted_halved_rows_off_spread(tmp_path, capsys):
    root = str(tmp_path)
    build_lab(root, [base_parts(steps=10)] * 7, {**base_parts(steps=10), 'X1.COST': simple(5, 500)})
    assert run(argv(root)) == 0
    _, rows = result(root)
    assert rows['X1.COST']['status'] == 'OFF_SPREAD' and rows['X1.COST']['rows'] == 10
    assert rows['BAND.BASE.A2']['status'] == 'IN_SPREAD'
    assert 'X1.COST' in capsys.readouterr().out


def test_planted_bytes_above_max_off_spread(tmp_path):
    root = str(tmp_path)
    build_lab(root, [base_parts(nbytes=b) for b in (100, 200, 300)], {**base_parts(nbytes=200),
                                                                    'BAND.BASE.A2': simple(10, 301, kind='B')})
    assert run(argv(root, window=3)) == 0
    _, rows = result(root)
    assert rows['BAND.BASE.A2']['status'] == 'OFF_SPREAD' and rows['X1.COST']['status'] == 'IN_SPREAD'


def test_planted_new_part_and_gone_part(tmp_path):
    root = str(tmp_path)
    window = [base_parts() for _ in range(7)]
    window[2] = {**base_parts(), 'BASE.Z3': simple(10, 500)}          # in one window day only: gone from D
    build_lab(root, window, {**base_parts(), 'X1.LIQX': simple(10, 500)})
    assert run(argv(root)) == 0
    t, rows = result(root)
    assert t.num_rows == 5
    new = rows['X1.LIQX']
    assert new['status'] == 'NEW_PART' and new['rows'] == 20 and new['bytes'] == 500
    assert all(new[c] is None for c in ('rows_median7', 'rows_min7', 'rows_max7', 'bytes_median7', 'bytes_min7', 'bytes_max7'))
    gone = rows['BASE.Z3']
    assert gone['status'] == 'GONE_PART' and gone['index_sha16'] is None
    assert gone['rows'] is None and gone['bytes'] is None


def test_planted_no_file_wins_and_keeps_numbers(tmp_path):
    root = str(tmp_path)
    build_lab(root, [base_parts(nbytes=500)] * 7, {**base_parts(nbytes=500), 'X1.COST': simple(10, 9999, no_file=True)})
    assert run(argv(root)) == 0
    r = result(root)[1]['X1.COST']
    assert r['status'] == 'NO_FILE' and r['bytes'] == 9999 and r['bytes_max7'] == 500 and r['rows_min7'] == 20


def test_planted_index_changed_after_marker_sha_differs(tmp_path):
    root = str(tmp_path)
    shas = build_lab(root, [base_parts()] * 7, base_parts())
    lab = os.path.join(root, 'lab_days')
    p = os.path.join(lab, 'day=%s' % D, 'X1.COST', 'index.json')
    with open(p, 'rb') as f:
        ix = json.loads(f.read())
    ix['built_utc'] = '2026-12-09T00:00:00Z'                         # same numbers, index rewritten after its marker
    with open(p, 'wb') as f:
        f.write(json.dumps(ix).encode())
    write_part(lab, D, 'TAIL.Z3', simple(5, 61, no_file=True))          # NO_FILE part changed too: SHA_DIFFERS wins
    assert run(argv(root)) == 0
    rows = result(root)[1]
    assert rows['X1.COST']['status'] == 'SHA_DIFFERS' and rows['X1.COST']['index_sha16'] != shas['X1.COST']
    with open(p, 'rb') as f:
        assert rows['X1.COST']['index_sha16'] == sha16(f.read())
    assert rows['TAIL.Z3']['status'] == 'SHA_DIFFERS'
    assert rows['BAND.BASE.A2']['status'] == 'IN_SPREAD'


def test_planted_folder_not_in_marker_never_read(tmp_path):
    root = str(tmp_path)
    build_lab(root, [base_parts()] * 7, base_parts())
    write_part(os.path.join(root, 'lab_days'), D, 'X1.FLOWX', simple(10, 500))
    write_part(os.path.join(root, 'lab_days'), shift(D, -1), 'X1.BOOKX', simple(10, 500))
    assert run(argv(root)) == 0
    t, rows = result(root)
    assert 'X1.FLOWX' not in rows and 'X1.BOOKX' not in rows and t.num_rows == 3


def test_planted_writes_only_out_and_store(tmp_path):
    root = str(tmp_path)
    build_lab(root, [base_parts()] * 7, base_parts())
    before = {p: os.path.getsize(p) for p in files_under(os.path.join(root, 'lab_days')) + files_under(os.path.join(root, 'markers'))}
    hashes = {}
    for p in before:
        with open(p, 'rb') as f:
            hashes[p] = sha16(f.read())
    assert run(argv(root)) == 0
    after = files_under(root)
    new = [p for p in after if p not in before]
    assert all(p.startswith(os.path.join(root, 'out') + os.sep) or p.startswith(os.path.join(root, 'store') + os.sep) for p in new), new
    for p, h in hashes.items():
        with open(p, 'rb') as f:
            assert sha16(f.read()) == h, p
    assert os.path.isfile(os.path.join(root, 'store', 'CENSUS_%s.parquet' % D))
    st_cols = pq.ParquetFile(os.path.join(root, 'store', 'CENSUS_%s.parquet' % D)).schema_arrow.names
    assert sorted(st_cols) == sorted(['day', 'part', 'index_sha16', 'kind', 'rows', 'bytes'])


# ---------------------------------------------------------------- the store (claim 11)

def test_planted_stored_census_read_back_not_recounted(tmp_path):
    root = str(tmp_path)
    build_lab(root, [base_parts()] * 7, base_parts())
    assert run(argv(root)) == 0
    w = shift(D, -2)
    p = os.path.join(root, 'store', 'CENSUS_%s.parquet' % w)
    t = pq.ParquetFile(p).read()
    rows = [999999 if part == 'X1.COST' else r for part, r in zip(t.column('part').to_pylist(), t.column('rows').to_pylist())]
    import pyarrow as pa
    t = t.set_column(t.column_names.index('rows'), 'rows', pa.array(rows, pa.int64()))
    pq.write_table(t, p)                                              # same sha16s as the marker: must be read back as stored
    build_day(root, shift(D, 1), base_parts())
    assert run(argv(root, day=shift(D, 1))) == 0
    r = result(root, shift(D, 1))[1]['X1.COST']
    assert r['rows_max7'] == 999999 and r['rows_min7'] == 20 and r['status'] == 'IN_SPREAD'


def test_planted_rebuilt_window_day_counted_again_new_file(tmp_path):
    root = str(tmp_path)
    build_lab(root, [base_parts(nbytes=500)] * 7, base_parts(nbytes=500))
    assert run(argv(root)) == 0
    store = os.path.join(root, 'store')
    old = {}
    for p in files_under(store):
        with open(p, 'rb') as f:
            old[p] = f.read()
    w = shift(D, -3)                                                  # still in the window of D+1
    build_day(root, w, base_parts(nbytes=800))                         # rebuilt: new indexes, new marker
    build_day(root, shift(D, 1), base_parts(nbytes=500))
    assert run(argv(root, day=shift(D, 1))) == 0
    for p, b in old.items():
        with open(p, 'rb') as f:
            assert f.read() == b, p                                    # never overwritten
    assert len(files_under(store)) == len(old) + 2                    # CENSUS of D+1 and the new count of the rebuilt day
    r = result(root, shift(D, 1))[1]['X1.COST']
    assert r['bytes_max7'] == 800 and r['status'] == 'IN_SPREAD'


# ---------------------------------------------------------------- random inputs (claims 5, 6, 7)

@settings(max_examples=25, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(win=st.lists(st.integers(1, 60), min_size=1, max_size=7), dsize=st.integers(1, 60),
       wsteps=st.lists(st.integers(1, 30), min_size=7, max_size=7), dsteps=st.integers(1, 30))
def test_property_spread_and_status_match_rule(tmp_path_factory, win, dsize, wsteps, dsteps):
    root = str(tmp_path_factory.mktemp('prop'))
    n = len(win)
    window = [{**base_parts(), 'X1.COST': simple(wsteps[i], win[i])} for i in range(n)]
    build_lab(root, window, {**base_parts(), 'X1.COST': simple(dsteps, dsize)})
    assert run(argv(root, window=n)) == 0
    r = result(root)[1]['X1.COST']
    wrows = [2 * s for s in wsteps[:n]]
    assert r['days_in_window'] == n
    assert (r['bytes_min7'], r['bytes_median7'], r['bytes_max7']) == (min(win), lower_median(win), max(win))
    assert (r['rows_min7'], r['rows_median7'], r['rows_max7']) == (min(wrows), lower_median(wrows), max(wrows))
    off = not (min(win) <= dsize <= max(win)) or not (min(wrows) <= 2 * dsteps <= max(wrows))
    assert r['status'] == ('OFF_SPREAD' if off else 'IN_SPREAD')


def test_property_rerun_gives_same_table(tmp_path):
    a, b = str(tmp_path / 'a'), str(tmp_path / 'b')
    for root in (a, b):
        build_lab(root, [base_parts(nbytes=x) for x in (100, 300, 200, 250, 150, 120, 400)], base_parts(nbytes=410))
        assert run(argv(root)) == 0
    assert result(a)[0].equals(result(b)[0])
    assert run(argv(a)) == 0                                          # a second run on the same store gives the same table
    assert result(a)[0].equals(result(b)[0])


# ---------------------------------------------------------------- the real stores (REAL GATE)

def marker_parts(day):
    with open(os.path.join(REAL_MARKERS, 'BUILT_%s.ok' % day)) as f:
        lines = f.read().splitlines()
    nofile = [x.strip() for x in lines[1].split(':', 1)[1].split(',') if x.strip()]
    return dict(ln.split('\t') for ln in lines[2:] if ln.strip()), nofile


def recount_part(day, part):
    """separate recount of rows and bytes from the real index (None where the rule is not worked here)"""
    pdir = os.path.join(REAL_DAYS, 'day=%s' % day, part)
    with open(os.path.join(pdir, 'index.json')) as f:
        ix = json.load(f)

    def prod(s):
        out = 1
        for v in s:
            out *= int(v)
        return out
    if 'bins' in ix:
        frames = [fr for b in ix['bins'].values() for fr in b['frames']]
        return int(ix['rows']), sum(int(fr[1]) for fr in frames)
    if 'tables' in ix:
        tabs = ix['tables'].values() if isinstance(ix['tables'], dict) else ix['tables']
        return sum(int(t['rows']) for t in tabs), None
    blocks = ix['bands'] if ix.get('kind') == 'BAND' else ix['readings']
    nbytes = sum(os.stat(os.path.join(pdir, '%s.%s.lz4' % (c, f))).st_size for c, b in blocks.items() for f in b['files'])
    if any('shapes' in b or 'shape' not in b for b in blocks.values()):
        return None, nbytes
    return sum(prod(b['shape']) for b in blocks.values()), nbytes


@pytest.fixture(scope='module')
def real_1206(tmp_path_factory):
    root = str(tmp_path_factory.mktemp('real1206'))
    common = ['--markers', REAL_MARKERS, '--lab-days', REAL_DAYS, '--lab-code', LAB_CODE,
              '--store', os.path.join(root, 'store'), '--out', os.path.join(root, 'out')]
    watched = [os.path.join(REAL_MARKERS, 'BUILT_%s.ok' % d) for d in ('20261205', '20261206')]
    watched += [os.path.join(REAL_DAYS, 'day=20261206', p, 'index.json') for p in ('X1.COST', 'PRICE', 'PCT')]
    before = {}
    for p in watched:
        with open(p, 'rb') as f:
            before[p] = (sha16(f.read()), os.stat(p).st_mtime_ns)
    t0 = time.perf_counter()
    rc1 = run(['--day', '20261205', '--window', '7'] + common)        # first run: fills the store, 8 days
    t1 = time.perf_counter()
    rc2 = run(['--day', '20261206', '--window', '7'] + common)        # only 6 Dec's 131 indexes are new
    t2 = time.perf_counter()
    after = {}
    for p in watched:
        with open(p, 'rb') as f:
            after[p] = (sha16(f.read()), os.stat(p).st_mtime_ns)
    return {'root': root, 'rc': (rc1, rc2), 'first_s': t1 - t0, 'second_s': t2 - t1, 'same': before == after}


def test_real_example1_20261206(real_1206):
    assert real_1206['rc'] == (0, 0)
    t, rows = result(real_1206['root'], '20261206')
    shas, nofile = marker_parts('20261206')
    assert t.column_names == COLUMNS
    assert len(shas) == 131 and sorted(rows) == sorted(shas) and t.num_rows == 131
    assert all(rows[p]['index_sha16'] == s for p, s in shas.items())
    assert {r['days_in_window'] for r in rows.values()} == {7}
    assert sorted(nofile) == ['BASE.A1', 'TAIL.A1', 'X1.POSX', 'X1.VOLX']
    assert sorted(p for p, r in rows.items() if r['status'] == 'NO_FILE') == sorted(nofile)
    assert all(r['status'] in ('IN_SPREAD', 'OFF_SPREAD') for p, r in rows.items() if p not in nofile)
    assert rows['PRICE']['rows'] == 1793373                          # design Reuses: the PRICE index rows on 6 Dec
    assert real_1206['same']


def test_recount_real_rows_and_bytes_20261206(real_1206):
    _, rows = result(real_1206['root'], '20261206')
    worked = 0
    for p, r in rows.items():
        n, b = recount_part('20261206', p)
        assert r['rows'] > 0 and r['bytes'] > 0, p
        if n is not None:
            assert r['rows'] == n, p
        if b is not None:
            assert r['bytes'] == b, p
        worked += (n is not None) + (b is not None)
    assert worked >= 200


def test_speed_real_first_run_and_one_day(real_1206):
    assert real_1206['first_s'] < 10.0, real_1206['first_s']          # design Speed budget: first run, 7 days, under 10 s
    assert real_1206['second_s'] < 1.0, real_1206['second_s']         # one day's 131 indexes under 1 s


def test_real_example2_20261201(tmp_path):
    root = str(tmp_path)
    rc = run(['--day', '20261201', '--window', '7', '--markers', REAL_MARKERS, '--lab-days', REAL_DAYS,
              '--lab-code', LAB_CODE, '--store', os.path.join(root, 'store'), '--out', os.path.join(root, 'out')])
    assert rc == 0
    _, rows = result(root, '20261201')
    assert {r['days_in_window'] for r in rows.values()} == {7}
    assert rows['X1.POSX']['status'] == 'NO_FILE'
    assert rows['X1.POSX']['rows_max7'] is not None                   # 30 Nov had a file: spread filled (ruling 1)


def test_real_window_edge_20261028_has_6(tmp_path):
    root = str(tmp_path)
    rc = run(['--day', '20261028', '--window', '7', '--markers', REAL_MARKERS, '--lab-days', REAL_DAYS,
              '--lab-code', LAB_CODE, '--store', os.path.join(root, 'store'), '--out', os.path.join(root, 'out')])
    assert rc == 0
    _, rows = result(root, '20261028')
    assert {r['days_in_window'] for r in rows.values()} == {6}


def test_real_day_edge_window_is_the_day_before_not_D(tmp_path):
    """the day edge: D itself is never in its window; window 1 of 20261206 is 20261205 alone"""
    root = str(tmp_path)
    rc = run(['--day', '20261206', '--window', '1', '--markers', REAL_MARKERS, '--lab-days', REAL_DAYS,
              '--lab-code', LAB_CODE, '--store', os.path.join(root, 'store'), '--out', os.path.join(root, 'out')])
    assert rc == 0
    _, rows = result(root, '20261206')
    shas5, _ = marker_parts('20261205')
    shas6, _ = marker_parts('20261206')
    n5, b5 = recount_part('20261205', 'X1.COST')
    r = rows['X1.COST']
    assert r['days_in_window'] == 1
    assert r['bytes_min7'] == r['bytes_max7'] == r['bytes_median7'] == b5
    if n5 is not None:
        assert r['rows_min7'] == r['rows_max7'] == n5
    assert {p for p, x in rows.items() if x['status'] == 'GONE_PART'} == set(shas5) - set(shas6)


def test_real_refuses_unbuilt_day(tmp_path, capsys):
    root = str(tmp_path)
    day = '20261231'                                                  # no marker: not built
    assert not os.path.exists(os.path.join(REAL_MARKERS, 'BUILT_%s.ok' % day))
    rc = run(['--day', day, '--window', '7', '--markers', REAL_MARKERS, '--lab-days', REAL_DAYS,
              '--lab-code', LAB_CODE, '--store', os.path.join(root, 'store'), '--out', os.path.join(root, 'out')])
    assert rc == 2
    assert REFUSAL % (day, day) in capsys.readouterr().err
    assert files_under(root) == []
