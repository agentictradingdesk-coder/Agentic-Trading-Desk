"""T2 real tests of old_day_part_swap (tester5, 8 Dec 2026): the tool on the real_sample stores of answers.toml.

The live lab_days is never written: each test makes a scratch lab_days root whose day folder holds one symlink per
entry of the real day folder (a rename of a symlink never touches its target), and a scratch built folder. The test
root and the compare file are the real ones, read only. Paths come from answers.toml real_sample, never from code.
"""
import hashlib
import inspect
import json
import math
import os
import re
import shutil
import struct
import sys
import tomllib
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

CODEC = pa.Codec('lz4')


def answers():
    """answers.toml of the tool, found by walking up from this file"""
    for parent in Path(__file__).resolve().parents:
        for cand in (parent / 'answers.toml', parent / 'testlab' / 'tools' / 'old_day_part_swap' / 'answers.toml'):
            if cand.is_file() and (cand.parent / 'ASK.md').is_file() and cand.parent.name == 'old_day_part_swap':
                return tomllib.loads(cand.read_text())
    raise AssertionError('answers.toml of old_day_part_swap not found above %s' % __file__)


def real_paths():
    """(live lab_days root, compare file, test root folder) from real_sample"""
    paths = [p.strip() for p in answers()['real_sample'].split(';')]
    day_dir = next(Path(p) for p in paths if Path(p).name.startswith('day='))
    compare = next(Path(p) for p in paths if p.endswith('.txt'))
    return day_dir.parent, compare, compare.parent


def call_tool(argv):
    """main() of the tool in-process, its exit code"""
    import old_day_part_swap as tool
    old_argv = sys.argv
    sys.argv = ['old_day_part_swap.py'] + list(argv)
    try:
        rc = tool.main(list(argv)) if inspect.signature(tool.main).parameters else tool.main()
    except SystemExit as exc:
        rc = exc.code
    finally:
        sys.argv = old_argv
    return 0 if rc is None else rc


def scratch_lab(tmp_path, day):
    """a scratch lab_days root whose day=<day> holds a symlink to every entry of the real day (lock files left out)"""
    live, _cmp, _troot = real_paths()
    real_day = live / ('day=%s' % day)
    lab = tmp_path / 'lab_days'
    dd = lab / ('day=%s' % day)
    dd.mkdir(parents=True)
    if real_day.is_dir():
        for name in sorted(os.listdir(real_day)):
            if not name.startswith('.lock_'):
                (dd / name).symlink_to(real_day / name)
    built = tmp_path / 'built'
    built.mkdir()
    return lab, dd, built


def listing(dd):
    """the scratch day folder as names and link targets"""
    return sorted((n, os.readlink(dd / n) if (dd / n).is_symlink() else 'real') for n in os.listdir(dd)
                  if not n.startswith('.lock_'))


def run(tmp_path, day, parts, new_root, compare=None, lab=None, built=None):
    """one call on the scratch lab; (exit code, receipt rows)"""
    _live, cmp, _troot = real_paths()
    out = tmp_path / ('RECEIPT_%s.parquet' % len(list(tmp_path.glob('RECEIPT_*'))))
    argv = ['--day', day]
    for part in parts:
        argv += ['--part', part]
    argv += ['--new-root', str(new_root), '--compare', str(compare or cmp), '--lab-days', str(lab), '--built',
             str(built), '--out', str(out)]
    rc = call_tool(argv)
    return rc, pq.ParquetFile(out).read().to_pylist()


def refused(rc, rows, parts, *needles):
    """every row REFUSED with one reason holding the needles, exit 2"""
    assert rc == 2
    assert [r['part'] for r in rows] == list(parts)
    assert {r['verdict'] for r in rows} == {'REFUSED'}
    reasons = {r['reason'] for r in rows}
    assert len(reasons) == 1
    reason = reasons.pop()
    for needle in needles:
        assert needle in reason, (needle, reason)
    assert {r['marker_rc'] for r in rows} == {-1}


def test_real_example3_price_on_a_posx_compare(tmp_path):
    """example 3, ruling 1: day 20261207 part PRICE on the real COMPARE_ALL.txt: one reason, no line and X1.POSX not PRICE"""
    lab, dd, built = scratch_lab(tmp_path, '20251201')
    _live, _cmp, troot = real_paths()
    before = listing(dd)
    rc, rows = run(tmp_path, '20261207', ['PRICE'], troot / 'day_20251201', lab=lab, built=built)
    refused(rc, rows, ['PRICE'], 'no line for 20261207', 'X1.POSX', 'PRICE')
    assert listing(dd) == before and not os.listdir(built)


def test_real_example1c_posx_alone_names_its_readers(tmp_path):
    """example 1(c): X1.POSX alone on 20251201: dependents not in the call, PCT and BAND.X1.POSX"""
    lab, dd, built = scratch_lab(tmp_path, '20251201')
    _live, _cmp, troot = real_paths()
    before = listing(dd)
    rc, rows = run(tmp_path, '20251201', ['X1.POSX'], troot / 'day_20251201', lab=lab, built=built)
    refused(rc, rows, ['X1.POSX'], 'dependents not in the call', 'PCT', 'BAND.X1.POSX')
    assert listing(dd) == before


def test_real_example1b_readers_not_in_the_test_root(tmp_path):
    """example 1(b): the three parts on the test root as stored, which holds only X1.POSX: not found under new_root"""
    _live, _cmp, troot = real_paths()
    held = [p for p in ('PCT', 'BAND.X1.POSX')
            if (troot / 'day_20251201' / 'A' / 'lab' / 'day=20251201' / p / 'index.json').is_file()]
    assert not held, 'the maker has since written %s into the test root: example 1(b) no longer holds' % held
    lab, dd, built = scratch_lab(tmp_path, '20251201')
    before = listing(dd)
    parts = ['X1.POSX', 'PCT', 'BAND.X1.POSX']
    rc, rows = run(tmp_path, '20251201', parts, troot / 'day_20251201', lab=lab, built=built)
    refused(rc, rows, parts, 'PCT', 'BAND.X1.POSX', 'not found under new_root')
    assert listing(dd) == before


def test_real_example2_aside_partial_run(tmp_path):
    """example 2: new_root = the set-aside partial run of 20251220: refused, nothing changed"""
    _live, _cmp, troot = real_paths()
    aside = sorted(troot.glob('aside_partial_day_20251220_*'))
    assert aside, 'no aside_partial_day_20251220 folder in %s' % troot
    lab, dd, built = scratch_lab(tmp_path, '20251220')
    before = listing(dd)
    rc, rows = run(tmp_path, '20251220', ['X1.POSX'], aside[0], lab=lab, built=built)
    refused(rc, rows, ['X1.POSX'])
    assert listing(dd) == before


def test_real_day_edge_next_day_test_root(tmp_path):
    """the day edge: a day is its folder day=<D>; the next day's test root never serves day D"""
    _live, _cmp, troot = real_paths()
    lab, dd, built = scratch_lab(tmp_path, '20251201')
    before = listing(dd)
    parts = ['X1.POSX', 'PCT', 'BAND.X1.POSX']
    rc, rows = run(tmp_path, '20251201', parts, troot / 'day_20251202', lab=lab, built=built)
    refused(rc, rows, parts)
    assert listing(dd) == before


def nonempty_v(part_dir, code, coin):
    """separate recount: the cells of coin in code's v block that hold a number (not NaN)"""
    index = json.loads((part_dir / 'index.json').read_text())
    reading = index['readings'][code]
    rows, cols = reading['shape']
    raw = CODEC.decompress((part_dir / ('%s.v.lz4' % code)).read_bytes(), decompressed_size=rows * cols * 8,
                           asbytes=True)
    row = index['coins'].index(coin)
    values = struct.unpack_from('<%dd' % cols, raw, row * cols * 8)
    return sum(1 for v in values if not math.isnan(v))


def test_real_swap_20251201_and_recount_zec(tmp_path):
    """example 1(a) on a scratch copy: X1.POSX from the real test root with PCT and BAND.X1.POSX made the same as the
    lab's; all three SWAPPED, X1.POSX equals the test root file for file, and a recount of X1.POSX.S13/S14 ZEC gives the
    compare's numbers (20251201: 0->1440 and 0->1440)"""
    live, cmp, troot = real_paths()
    lab, dd, built = scratch_lab(tmp_path, '20251201')
    src = troot / 'day_20251201' / 'A' / 'lab' / 'day=20251201' / 'X1.POSX'
    nr = tmp_path / 'test_root' / 'day_20251201' / 'A' / 'lab' / 'day=20251201'
    shutil.copytree(src, nr / 'X1.POSX')
    for part in ('PCT', 'BAND.X1.POSX'):
        shutil.copytree(live / 'day=20251201' / part, nr / part)
    parts = ['X1.POSX', 'PCT', 'BAND.X1.POSX']
    rc, rows = run(tmp_path, '20251201', parts, tmp_path / 'test_root' / 'day_20251201', lab=lab, built=built)
    assert rc == 0
    assert [r['verdict'] for r in rows] == ['SWAPPED'] * 3
    assert len({r['other_parts_total'] for r in rows}) == 1
    assert all(r['other_parts_same'] == r['other_parts_total'] > 0 for r in rows)
    assert all(r['index_json'] == 'yes' for r in rows)
    for part in parts:
        got = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (dd / part).iterdir() if p.is_file()}
        want = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (nr / part).iterdir() if p.is_file()}
        assert got == want, part
        assert not (dd / part).is_symlink()
    aside = Path(rows[0]['aside'])
    assert aside.is_symlink() and os.path.realpath(aside) == os.path.realpath(live / 'day=20251201' / 'X1.POSX')
    line = next(ln for ln in cmp.read_text().splitlines() if ln.split()[:1] == ['20251201'])
    for code, old, new in re.findall(r'(X1\.POSX\.S1[34]) ZEC (\d+)->(\d+)', line):
        assert nonempty_v(dd / 'X1.POSX', code, 'ZEC') == int(new)
        assert nonempty_v(aside, code, 'ZEC') == int(old)
    assert not os.listdir(built)
