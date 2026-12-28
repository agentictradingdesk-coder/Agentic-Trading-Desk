"""T2 tests of old_day_part_swap (tester5, 8 Dec 2026), written from SCOPE.md, answers.toml, decisions.toml and
ARCHITECTURE.md only (the code is not read before T3).

Every planted test builds a scratch lab_days root in the real lab3 layout (day=<D>/<part>/index.json plus
<code>.<field>.lz4 blocks compressed with pyarrow lz4 frame, as the real index.json of day=20251201/X1.POSX
says), a scratch built folder and a scratch test root, then calls the tool in-process through main().
The planted days (20230105 with a marker, 20230106 without) are days the real lab does not hold, so a
built marker run against the live store can only answer NOT BUILT.
"""
import fcntl
import hashlib
import inspect
import itertools
import json
import os
import random
import re
import subprocess
import sys
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

CODEC = pa.Codec('lz4')
D_MARK = '20230105'
D_FREE = '20230106'
COINS = ['BTC', 'ETH', 'ZEC']
SHAPE = (3, 60)
COLUMNS = ['day', 'part', 'verdict', 'reason', 'aside', 'other_parts_same', 'other_parts_total', 'index_json',
           'new_index_sha16', 'old_index_sha16', 'dependents', 'compare_line', 'marker_rc', 'stamp']
INT_COLUMNS = ('other_parts_same', 'other_parts_total', 'marker_rc')
STAMP = re.compile(r'^\d{8}T\d{12}Z$')
OLD = time.time() - 100000


def sha16_bytes(data):
    """sha16 as lab3 writes it: the first 16 hex of sha256"""
    return hashlib.sha256(data).hexdigest()[:16]


def sha16_file(path):
    """sha16 of a file's bytes"""
    return sha16_bytes(Path(path).read_bytes())


def block_bytes(rng, field, shape):
    """random raw bytes of one block: f8 for v, i4 for a"""
    size = 8 if field == 'v' else 4
    return rng.randbytes(shape[0] * shape[1] * size)


def write_part(day_dir, part, day, codes, seed, inputs=None, bad_block=False, shape=SHAPE, index_day=None,
               index_part=None):
    """one lab3 part folder: lz4 blocks, then index.json last; returns the index sha16"""
    pdir = Path(day_dir) / part
    pdir.mkdir(parents=True)
    rng = random.Random(seed)
    readings = {}
    for code in codes:
        files = {}
        for field in ('v', 'a'):
            data = CODEC.compress(block_bytes(rng, field, shape), asbytes=True)
            (pdir / ('%s.%s.lz4' % (code, field))).write_bytes(data)
            files[field] = sha16_bytes(data)
        if bad_block:
            files['v'] = '0' * 16
        readings[code] = {'coins_with_rows': COINS, 'dtypes': {'a': '<i4', 'v': '<f8'}, 'exact_k': False,
                          'fields': ['v', 'a'], 'files': files, 'kind': 'CLOCK', 'shape': list(shape), 'step': 60,
                          'value_kind': 'NUMBER'}
    index = {'aside': None, 'built_utc': '2026-10-20T10:34:52Z', 'coins': COINS,
             'day': int(index_day or day), 'format': {'block': '(coins, steps) C order', 'codec': 'pyarrow lz4 frame',
                                                     'edition': 3, 'store': 'lab_days'},
             'inputs': inputs or {}, 'part': index_part or part, 'readings': readings, 'seal': None, 'sources': {}}
    (pdir / 'index.json').write_text(json.dumps(index, sort_keys=True))
    return sha16_file(pdir / 'index.json')


def compare_line(day, fields):
    """a compare line in the maker's form"""
    return '%s TOTAL cells 4320 changed 0 filled 10 emptied 0  %s \n' % (day, ' '.join('%s ZEC 0->10' % f for f in fields))


class Lab:
    """a planted lab_days root, built folder and test root"""

    def __init__(self, base):
        self.base = Path(base).resolve()
        self.lab = self.base / 'lab_days'
        self.built = self.base / 'built'
        self.troot = self.base / 'test_roots'
        self.out = self.base / 'out' / 'RECEIPT.parquet'
        self.out.parent.mkdir(parents=True)
        self.built.mkdir()
        for day in (D_MARK, D_FREE):
            self.make_day(day)
        (self.built / ('BUILT_%s.ok' % D_MARK)).write_text('# BUILT %s planted\n' % D_MARK)
        self.cmp_ab = self.write_compare('COMPARE_AB.txt', [compare_line(d, ['X1.ALPHA.S01', 'BAND.X1.ALPHA.S01'])
                                                           for d in (D_MARK, D_FREE)])
        self.cmp_beta = self.write_compare('COMPARE_BETA.txt', [compare_line(d, ['X1.BETA.S01'])
                                                               for d in (D_MARK, D_FREE)])

    def day_dir(self, day):
        """the lab day folder"""
        return self.lab / ('day=%s' % day)

    def new_root(self, day):
        """the test-root day folder of a day"""
        return self.troot / ('day_%s' % day)

    def new_part_dir(self, day, part):
        """the folder of a new part under the test root"""
        return self.new_root(day) / 'A' / 'lab' / ('day=%s' % day) / part

    def make_day(self, day):
        """old parts in the lab, new parts in the test root"""
        dd = self.day_dir(day)
        old_alpha = write_part(dd, 'X1.ALPHA', day, ['X1.ALPHA.S01', 'X1.ALPHA.S02'], seed=day + 'a')
        write_part(dd, 'BAND.X1.ALPHA', day, ['BAND.X1.ALPHA.S01'], seed=day + 'b',
                   inputs={'%s/X1.ALPHA' % day: old_alpha})
        write_part(dd, 'X1.BETA', day, ['X1.BETA.S01'], seed=day + 'c')
        write_part(dd, 'BASE', day, ['BASE.S01'], seed=day + 'd')
        nd = self.new_part_dir(day, 'X1.ALPHA').parent
        new_alpha = write_part(nd, 'X1.ALPHA', day, ['X1.ALPHA.S01', 'X1.ALPHA.S02'], seed=day + 'A')
        write_part(nd, 'BAND.X1.ALPHA', day, ['BAND.X1.ALPHA.S01'], seed=day + 'B',
                   inputs={'%s/X1.ALPHA' % day: new_alpha})
        write_part(nd, 'X1.BETA', day, ['X1.BETA.S01'], seed=day + 'C')
        for root, _dirs, files in os.walk(dd):
            for name in files:
                os.utime(os.path.join(root, name), (OLD, OLD))

    def write_compare(self, name, lines):
        """a compare file written after the lab parts"""
        path = self.troot / name
        path.write_text(''.join(lines))
        return path


@pytest.fixture
def lab(tmp_path):
    """a fresh planted lab"""
    return Lab(tmp_path)


def call_tool(argv):
    """main() of the tool in-process (main(argv) or sys.argv), its exit code"""
    import old_day_part_swap as tool
    old_argv = sys.argv
    sys.argv = ['old_day_part_swap.py'] + list(argv)
    try:
        if inspect.signature(tool.main).parameters:
            rc = tool.main(list(argv))
        else:
            rc = tool.main()
    except SystemExit as exc:
        rc = exc.code
    finally:
        sys.argv = old_argv
    return 0 if rc is None else rc


def run(lab, day, parts, new_root=None, compare=None, lab_days=None, built=None):
    """run one call; returns (exit code, receipt rows)"""
    argv = ['--day', day]
    for part in parts:
        argv += ['--part', part]
    argv += ['--new-root', str(new_root or lab.new_root(day)), '--compare', str(compare or lab.cmp_ab),
             '--lab-days', str(lab_days or lab.lab), '--built', str(built or lab.built), '--out', str(lab.out)]
    if lab.out.exists():
        lab.out.unlink()
    rc = call_tool(argv)
    assert lab.out.exists(), 'the receipt is written either way'
    return rc, pq.ParquetFile(lab.out).read().to_pylist()


def snapshot(*roots):
    """sha of every file and the list of folders under each root (lock files left out: they are empty)"""
    got = {}
    for root in roots:
        for here, dirs, files in os.walk(root):
            got[here] = 'dir'
            for name in files:
                if name.startswith('.lock_'):
                    continue
                path = os.path.join(here, name)
                got[path] = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return got


def assert_refused(rc, rows, parts, *needles):
    """the refusal shape every refusal shares"""
    assert rc == 2
    assert [r['part'] for r in rows] == list(parts)
    assert all(r['verdict'] == 'REFUSED' for r in rows)
    reasons = {r['reason'] for r in rows}
    assert len(reasons) == 1 and '' not in reasons
    assert all(r['aside'] == '' for r in rows)
    assert all(r['marker_rc'] == -1 for r in rows)
    reason = reasons.pop()
    for needle in needles:
        assert needle in reason, (needle, reason)
    return reason


def files_of(folder):
    """{name: bytes} of a part folder"""
    return {p.name: p.read_bytes() for p in Path(folder).iterdir() if p.is_file()}


# ---- known answers ----------------------------------------------------------------------------------------------

def test_known_swap_marked_day_with_reader(lab):
    """F7, F9: X1.ALPHA with its reader BAND.X1.ALPHA on a marked day: both SWAPPED, byte copies, old parts aside"""
    dd = lab.day_dir(D_MARK)
    old = {p: files_of(dd / p) for p in ('X1.ALPHA', 'BAND.X1.ALPHA')}
    old_sha = {p: sha16_file(dd / p / 'index.json') for p in old}
    rc, rows = run(lab, D_MARK, ['X1.ALPHA', 'BAND.X1.ALPHA'])
    assert rc == 0
    assert [r['part'] for r in rows] == ['X1.ALPHA', 'BAND.X1.ALPHA']
    stamps = {r['stamp'] for r in rows}
    assert len(stamps) == 1
    stamp = stamps.pop()
    assert STAMP.match(stamp)
    for r in rows:
        part = r['part']
        assert r['day'] == D_MARK and r['verdict'] == 'SWAPPED' and r['reason'] == ''
        assert files_of(dd / part) == files_of(lab.new_part_dir(D_MARK, part))
        aside = dd / ('%s.aside_%s' % (part, stamp))
        assert os.path.realpath(r['aside']) == os.path.realpath(aside)
        assert files_of(aside) == old[part]
        assert r['other_parts_total'] == 2 and r['other_parts_same'] == 2
        assert r['index_json'] == 'yes'
        assert r['new_index_sha16'] == sha16_file(lab.new_part_dir(D_MARK, part) / 'index.json')
        assert r['old_index_sha16'] == old_sha[part]
        assert r['compare_line'].startswith(D_MARK + ' TOTAL') and 'emptied 0' in r['compare_line']
        assert isinstance(r['marker_rc'], int) and r['marker_rc'] != -1
    assert rows[0]['dependents'] == 'BAND.X1.ALPHA'
    assert not [n for n in os.listdir(dd) if '.tmp_' in n]


def test_known_swap_unmarked_day_writes_no_marker(lab):
    """D4, D7: a day with no marker counts as built when every part has its index.json; no marker is written"""
    rc, rows = run(lab, D_FREE, ['X1.BETA'], compare=lab.cmp_beta)
    assert rc == 0
    assert len(rows) == 1 and rows[0]['verdict'] == 'SWAPPED'
    assert rows[0]['marker_rc'] == -1
    assert rows[0]['other_parts_total'] == 3 and rows[0]['other_parts_same'] == 3
    assert rows[0]['dependents'] == ''
    assert not (lab.built / ('BUILT_%s.ok' % D_FREE)).exists()
    assert files_of(lab.day_dir(D_FREE) / 'X1.BETA') == files_of(lab.new_part_dir(D_FREE, 'X1.BETA'))


def test_known_receipt_columns_and_types(lab):
    """F9, output_row: the receipt columns in order, three int64 columns, the rest text"""
    run(lab, D_FREE, ['X1.BETA'], compare=lab.cmp_beta)
    schema = pq.ParquetFile(lab.out).schema_arrow
    assert schema.names == COLUMNS
    for name in COLUMNS:
        if name in INT_COLUMNS:
            assert schema.field(name).type == pa.int64(), name
        else:
            assert schema.field(name).type in (pa.string(), pa.large_string()), name


def test_known_other_day_untouched(lab):
    """a call is one day: the other day of the lab stays byte-identical"""
    before = snapshot(lab.day_dir(D_FREE))
    rc, _rows = run(lab, D_MARK, ['X1.ALPHA', 'BAND.X1.ALPHA'])
    assert rc == 0
    assert snapshot(lab.day_dir(D_FREE)) == before


def test_known_same_answer_twice(lab, tmp_path):
    """N5: the same inputs give the same verdicts and sha16 (stamp aside)"""
    other = Lab(tmp_path / 'second')
    _rc, a = run(lab, D_FREE, ['X1.BETA'], compare=lab.cmp_beta)
    _rc, b = run(other, D_FREE, ['X1.BETA'], compare=other.cmp_beta)
    keep = ('day', 'part', 'verdict', 'other_parts_same', 'other_parts_total', 'index_json', 'new_index_sha16',
            'old_index_sha16', 'dependents', 'compare_line', 'marker_rc')
    assert [{k: r[k] for k in keep} for r in a] == [{k: r[k] for k in keep} for r in b]


# ---- planted faults: each is REFUSED, exit 2, nothing changed --------------------------------------------------

def refused_unchanged(lab, day, parts, *needles, **kw):
    """run a call that must refuse; lab days and built folder byte-identical"""
    before = snapshot(lab.lab, lab.built)
    rc, rows = run(lab, day, parts, **kw)
    reason = assert_refused(rc, rows, parts, *needles)
    assert snapshot(lab.lab, lab.built) == before
    return reason


def test_planted_reader_left_out(lab):
    """F4, example 1(c): X1.ALPHA alone, its reader left out"""
    refused_unchanged(lab, D_MARK, ['X1.ALPHA'], 'dependents not in the call', 'BAND.X1.ALPHA')


def test_planted_part_not_under_new_root(lab):
    """F2, example 1(b): a named part with no folder under new_root"""
    for name in ('index.json',):
        (lab.new_part_dir(D_MARK, 'BAND.X1.ALPHA') / name).unlink()
    refused_unchanged(lab, D_MARK, ['X1.ALPHA', 'BAND.X1.ALPHA'], 'BAND.X1.ALPHA', 'not found under new_root')


def test_planted_two_folders_under_new_root(lab):
    """F2: two day=<D>/<part> folders with index.json under new_root"""
    src = lab.new_part_dir(D_MARK, 'X1.BETA')
    dst = lab.new_root(D_MARK) / 'B' / 'lab' / ('day=%s' % D_MARK) / 'X1.BETA'
    dst.mkdir(parents=True)
    for p in src.iterdir():
        (dst / p.name).write_bytes(p.read_bytes())
    refused_unchanged(lab, D_MARK, ['X1.BETA'], 'X1.BETA', compare=lab.cmp_beta)


def test_planted_aside_new_root(lab):
    """F2, example 2: a new_root whose path holds aside"""
    aside = lab.troot / ('aside_partial_day_%s_20261206T083957Z' % D_MARK)
    lab.new_root(D_MARK).rename(aside)
    refused_unchanged(lab, D_MARK, ['X1.ALPHA', 'BAND.X1.ALPHA'], new_root=aside)


def test_planted_tmp_new_root(lab):
    """F2: a new_root whose path holds .tmp_"""
    tmp = lab.troot / ('day_%s.tmp_20261206T083957Z' % D_MARK)
    lab.new_root(D_MARK).rename(tmp)
    refused_unchanged(lab, D_MARK, ['X1.ALPHA', 'BAND.X1.ALPHA'], new_root=tmp)


def test_planted_new_index_wrong_day(lab):
    """F2: the new index.json names another day"""
    nd = lab.new_part_dir(D_FREE, 'X1.BETA')
    for p in nd.iterdir():
        p.unlink()
    nd.rmdir()
    write_part(nd.parent, 'X1.BETA', D_FREE, ['X1.BETA.S01'], seed='w', index_day=D_MARK)
    refused_unchanged(lab, D_FREE, ['X1.BETA'], compare=lab.cmp_beta)


def test_planted_new_index_wrong_part(lab):
    """F2: the new index.json names another part"""
    nd = lab.new_part_dir(D_FREE, 'X1.BETA')
    for p in nd.iterdir():
        p.unlink()
    nd.rmdir()
    write_part(nd.parent, 'X1.BETA', D_FREE, ['X1.BETA.S01'], seed='w', index_part='X1.GAMMA')
    refused_unchanged(lab, D_FREE, ['X1.BETA'], compare=lab.cmp_beta)


def test_planted_compare_no_line(lab):
    """F1: the compare has no line for the day"""
    cmp = lab.write_compare('NO_LINE.txt', [compare_line('20230107', ['X1.BETA.S01'])])
    refused_unchanged(lab, D_FREE, ['X1.BETA'], 'no line for %s' % D_FREE, compare=cmp)


def test_planted_compare_two_lines(lab):
    """F1, design step 4: exactly one line whose first word is D"""
    line = compare_line(D_FREE, ['X1.BETA.S01'])
    cmp = lab.write_compare('TWO_LINES.txt', [line, line])
    refused_unchanged(lab, D_FREE, ['X1.BETA'], compare=cmp)


def test_planted_compare_emptied_not_zero(lab):
    """F1: the line does not say emptied 0"""
    cmp = lab.write_compare('EMPTIED.txt', [compare_line(D_FREE, ['X1.BETA.S01']).replace('emptied 0', 'emptied 7')])
    refused_unchanged(lab, D_FREE, ['X1.BETA'], compare=cmp)


def test_planted_compare_names_other_part_field(lab):
    """F1: the line names a field that is not a reading code of a named part"""
    cmp = lab.write_compare('OTHER.txt', [compare_line(D_FREE, ['X1.BETA.S01', 'X1.GAMMA.S07'])])
    refused_unchanged(lab, D_FREE, ['X1.BETA'], 'X1.GAMMA.S07', compare=cmp)


def test_planted_lab_part_newer_than_compare(lab):
    """F1: the lab part's index.json is newer than the compare file"""
    later = time.time() + 100000
    os.utime(lab.day_dir(D_FREE) / 'X1.BETA' / 'index.json', (later, later))
    refused_unchanged(lab, D_FREE, ['X1.BETA'], compare=lab.cmp_beta)


def test_planted_example3_both_faults_named(lab):
    """F1, example 3, ruling 1: no line for the day and the file covers another part: one reason names both"""
    cmp = lab.write_compare('ONLY_ALPHA.txt', [compare_line(D_FREE, ['X1.ALPHA.S01'])])
    refused_unchanged(lab, D_MARK, ['X1.BETA'], 'no line for %s' % D_MARK, 'X1.ALPHA', 'X1.BETA', compare=cmp)


def test_planted_compare_checked_before_built(lab):
    """D2: the compare is checked first: a day not in the lab, with no compare line, says no line"""
    cmp = lab.write_compare('NO_LINE2.txt', [compare_line(D_FREE, ['X1.BETA.S01'])])
    reason = refused_unchanged(lab, '20230109', ['X1.BETA'], 'no line for 20230109', compare=cmp,
                               new_root=lab.new_root(D_FREE))
    assert 'not built' not in reason


def test_planted_day_not_in_lab(lab):
    """F3: no lab_days/day=D"""
    nr = lab.new_root('20230109')
    write_part(nr / 'A' / 'lab' / 'day=20230109', 'X1.BETA', '20230109', ['X1.BETA.S01'], seed='x')
    cmp = lab.write_compare('D9.txt', [compare_line('20230109', ['X1.BETA.S01'])])
    refused_unchanged(lab, '20230109', ['X1.BETA'], 'not built', compare=cmp)


def test_planted_unmarked_day_with_part_lacking_index(lab):
    """F3, D4: no marker and a part folder without its index.json: not built"""
    (lab.day_dir(D_FREE) / 'BASE' / 'index.json').unlink()
    refused_unchanged(lab, D_FREE, ['X1.BETA'], 'not built', compare=lab.cmp_beta)


def test_planted_named_part_missing_in_lab(lab):
    """F3: a named part without index.json in the lab day, even with a marker"""
    (lab.day_dir(D_MARK) / 'X1.BETA' / 'index.json').unlink()
    refused_unchanged(lab, D_MARK, ['X1.BETA'], 'not built', compare=lab.cmp_beta)


def test_planted_marked_day_with_part_lacking_index_is_built(lab):
    """D4: with BUILT_<D>.ok the day is built even if an unnamed part folder lacks its index.json"""
    (lab.day_dir(D_MARK) / 'BASE' / 'index.json').unlink()
    rc, rows = run(lab, D_MARK, ['X1.BETA'], compare=lab.cmp_beta)
    assert rc == 0 and rows[0]['verdict'] == 'SWAPPED'


def test_planted_held_lock(lab):
    """F5: a held .lock_<part> refuses, and every lock taken is released"""
    lock = lab.day_dir(D_MARK) / '.lock_BAND.X1.ALPHA'
    for part in ('X1.ALPHA', 'BAND.X1.ALPHA'):
        (lab.day_dir(D_MARK) / ('.lock_' + part)).touch()
    holder = subprocess.Popen([sys.executable, '-c', 'import fcntl,sys,time\nf=open(sys.argv[1],"a")\n'
                               'fcntl.flock(f,fcntl.LOCK_EX)\nprint("held",flush=True)\ntime.sleep(120)\n', str(lock)],
                              stdout=subprocess.PIPE, text=True)
    try:
        assert holder.stdout is not None and holder.stdout.readline().strip() == 'held'
        refused_unchanged(lab, D_MARK, ['X1.ALPHA', 'BAND.X1.ALPHA'], 'the build is writing', 'BAND.X1.ALPHA')
    finally:
        holder.kill()
        holder.wait()
    with open(lab.day_dir(D_MARK) / '.lock_X1.ALPHA', 'a') as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fcntl.flock(f, fcntl.LOCK_UN)


def test_planted_bad_block(lab):
    """F6: a block that fails to read back: REFUSED, only its tmp removed, lab unchanged"""
    nd = lab.new_part_dir(D_FREE, 'X1.BETA')
    for p in nd.iterdir():
        p.unlink()
    nd.rmdir()
    write_part(nd.parent, 'X1.BETA', D_FREE, ['X1.BETA.S01'], seed='bad', bad_block=True)
    refused_unchanged(lab, D_FREE, ['X1.BETA'], compare=lab.cmp_beta)
    assert not [n for n in os.listdir(lab.day_dir(D_FREE)) if '.tmp_' in n]


# ---- properties (hypothesis) ------------------------------------------------------------------------------------

RUNS = itertools.count()
FAULTS = ('reader_left_out', 'no_line', 'emptied', 'other_field', 'newer', 'aside_root', 'missing_new', 'bad_index')


def plant(lab, fault):
    """plant one fault on D_MARK; returns the call's keyword arguments and parts"""
    parts = ['X1.ALPHA', 'BAND.X1.ALPHA']
    kw = {}
    if fault == 'reader_left_out':
        parts = ['X1.ALPHA']
    elif fault == 'no_line':
        kw['compare'] = lab.write_compare('P1.txt', [compare_line(D_FREE, ['X1.ALPHA.S01'])])
    elif fault == 'emptied':
        kw['compare'] = lab.write_compare('P2.txt', [compare_line(D_MARK, ['X1.ALPHA.S01']).replace('emptied 0',
                                                                                                   'emptied 1')])
    elif fault == 'other_field':
        kw['compare'] = lab.write_compare('P3.txt', [compare_line(D_MARK, ['X1.ALPHA.S01', 'X1.BETA.S01'])])
    elif fault == 'newer':
        later = time.time() + 100000
        os.utime(lab.day_dir(D_MARK) / 'X1.ALPHA' / 'index.json', (later, later))
    elif fault == 'aside_root':
        aside = lab.troot / 'aside_partial_day'
        lab.new_root(D_MARK).rename(aside)
        kw['new_root'] = aside
    elif fault == 'missing_new':
        (lab.new_part_dir(D_MARK, 'X1.ALPHA') / 'index.json').unlink()
    elif fault == 'bad_index':
        nd = lab.new_part_dir(D_MARK, 'BAND.X1.ALPHA')
        for p in nd.iterdir():
            p.unlink()
        nd.rmdir()
        write_part(nd.parent, 'BAND.X1.ALPHA', D_MARK, ['BAND.X1.ALPHA.S01'], seed='z', bad_block=True)
    return parts, kw


@settings(max_examples=12, deadline=None, suppress_health_check=list(HealthCheck))
@given(fault=st.sampled_from(FAULTS), salt=st.integers(0, 10 ** 6))
def test_property_any_fault_refuses_all_and_changes_nothing(tmp_path, fault, salt):
    """F8, D1: whatever single fault is planted, every row is REFUSED with one reason and nothing changes"""
    lab = Lab(tmp_path / ('p%d_%d_%s' % (next(RUNS), salt, fault)))
    parts, kw = plant(lab, fault)
    refused_unchanged(lab, D_MARK, parts, **kw)


@settings(max_examples=8, deadline=None, suppress_health_check=list(HealthCheck))
@given(seed=st.integers(0, 10 ** 9), steps=st.integers(1, 200))
def test_property_swap_is_byte_copy_and_old_kept(tmp_path, seed, steps):
    """F7, N7: any new block content and size is copied byte for byte; the old part is kept whole in aside"""
    lab = Lab(tmp_path / ('s%d_%d_%d' % (next(RUNS), seed, steps)))
    nd = lab.new_part_dir(D_FREE, 'X1.BETA')
    for p in nd.iterdir():
        p.unlink()
    nd.rmdir()
    write_part(nd.parent, 'X1.BETA', D_FREE, ['X1.BETA.S01'], seed=str(seed), shape=(3, steps))
    dd = lab.day_dir(D_FREE)
    old = files_of(dd / 'X1.BETA')
    others = snapshot(dd / 'BASE', dd / 'X1.ALPHA', dd / 'BAND.X1.ALPHA')
    rc, rows = run(lab, D_FREE, ['X1.BETA'], compare=lab.cmp_beta)
    assert rc == 0 and rows[0]['verdict'] == 'SWAPPED'
    assert files_of(dd / 'X1.BETA') == files_of(nd)
    assert files_of(rows[0]['aside']) == old
    assert snapshot(dd / 'BASE', dd / 'X1.ALPHA', dd / 'BAND.X1.ALPHA') == others


@settings(max_examples=8, deadline=None, suppress_health_check=list(HealthCheck))
@given(offset=st.integers(1, 3000))
def test_property_compare_of_another_day_refuses(tmp_path, offset):
    """F1: a compare whose only line is for any other day refuses the call"""
    lab = Lab(tmp_path / ('o%d_%d' % (next(RUNS), offset)))
    other = str(int(D_FREE) + offset)
    cmp = lab.write_compare('OTHER_DAY.txt', [compare_line(other, ['X1.BETA.S01'])])
    refused_unchanged(lab, D_FREE, ['X1.BETA'], 'no line for %s' % D_FREE, compare=cmp)


# ---- recount by separate code -----------------------------------------------------------------------------------

def test_recount_receipt_counts_and_shas(lab):
    """the receipt's counts and sha16 recounted from the folders by separate code"""
    dd = lab.day_dir(D_MARK)
    named = ['X1.ALPHA', 'BAND.X1.ALPHA']
    others = [n for n in os.listdir(dd) if (dd / n / 'index.json').is_file() and '.tmp_' not in n
              and '.aside_' not in n and n not in named]
    before = {n: sha16_file(dd / n / 'index.json') for n in others}
    olds = {n: sha16_file(dd / n / 'index.json') for n in named}
    rc, rows = run(lab, D_MARK, named)
    assert rc == 0
    after = {n: sha16_file(dd / n / 'index.json') for n in others}
    same = sum(1 for n in others if before[n] == after[n])
    for r in rows:
        assert r['other_parts_total'] == len(others)
        assert r['other_parts_same'] == same
        assert r['old_index_sha16'] == olds[r['part']]
        assert r['new_index_sha16'] == sha16_file(dd / r['part'] / 'index.json')
        index = json.loads((dd / r['part'] / 'index.json').read_text())
        for code, reading in index['readings'].items():
            for field, sha in reading['files'].items():
                assert sha16_file(dd / r['part'] / ('%s.%s.lz4' % (code, field))) == sha


def test_recount_dependents_from_inputs(lab):
    """the dependents named are the parts whose index inputs name the part, found by separate code"""
    dd = lab.day_dir(D_MARK)
    readers = sorted(n for n in os.listdir(dd) if (dd / n / 'index.json').is_file()
                     and any(k in ('X1.ALPHA', '%s/X1.ALPHA' % D_MARK)
                             for k in json.loads((dd / n / 'index.json').read_text()).get('inputs', {})))
    rc, rows = run(lab, D_MARK, ['X1.ALPHA', 'BAND.X1.ALPHA'])
    assert rc == 0
    assert [s.strip() for s in rows[0]['dependents'].split(',')] == readers


# ---- speed ------------------------------------------------------------------------------------------------------

def test_speed_real_sized_part_under_30_s(lab):
    """N1: one part of 56 blocks the size of a real X1.POSX block (52 x 1440) swaps in under 30 s"""
    nd = lab.new_part_dir(D_FREE, 'X1.BETA')
    for p in nd.iterdir():
        p.unlink()
    nd.rmdir()
    codes = ['X1.BETA.S%02d' % i for i in range(1, 29)]
    write_part(nd.parent, 'X1.BETA', D_FREE, codes, seed='speed', shape=(52, 1440))
    cmp = lab.write_compare('SPEED.txt', [compare_line(D_FREE, ['X1.BETA.S13', 'X1.BETA.S14'])])
    start = time.monotonic()
    rc, rows = run(lab, D_FREE, ['X1.BETA'], compare=cmp)
    took = time.monotonic() - start
    assert rc == 0 and rows[0]['verdict'] == 'SWAPPED'
    assert took < 30.0, took
