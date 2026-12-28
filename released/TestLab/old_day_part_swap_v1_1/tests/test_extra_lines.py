"""T3 extra tests of old_day_part_swap_v1_1 (tester, 15 Dec 2026): the lines no T2 test ran, each with a checked answer.

Each test calls one unit of src/ on a small planted folder and checks the reason, row or value the contract names.
"""
import json
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import row_swap
import rs_after
import rs_move
import rs_plan
import rs_read
from helpers_rs import Store

D = '20230103'


def lock_args(tmp_path, **kw):
    """arguments enough for take_locks and release_locks"""
    year = tmp_path / 'year'
    (year / 'build_raw').mkdir(parents=True)
    (year / 'build_raw' / 'RAWROLL.lock').touch()
    base = {'hourly_lock': str(tmp_path / 'locks' / '.hourly'), 'year_root': str(year), 'busy_lock': [],
            'row': str(tmp_path / 'NO_ROW.tsv'), 'lab_days': str(tmp_path / 'lab')}
    base.update(kw)
    (tmp_path / 'locks').mkdir(exist_ok=True)
    return SimpleNamespace(**base)


def test_extra_plan_unreadable_row_is_a_reason(tmp_path):
    """F12: a row file that cannot be read refuses with 'the inputs cannot be read', and the locks are released"""
    ctx = rs_plan.Ctx(lock_args(tmp_path), '20261215T000000Z')
    assert row_swap.plan(ctx) is False
    assert any(r.startswith('the inputs cannot be read: ') for r in ctx.reasons), ctx.reasons
    rs_plan.release_locks(ctx)
    assert not (tmp_path / 'locks' / '.hourly').exists()


def test_extra_main_guard_runs_main(tmp_path, monkeypatch):
    """L6: run as a script, the file calls main and exits with its code (here argparse's 2 for no arguments)"""
    monkeypatch.setattr(sys, 'argv', ['row_swap.py'])
    with pytest.raises(SystemExit) as got:
        runpy.run_path(row_swap.__file__, run_name='__main__')
    assert got.value.code == 2


def test_extra_hourly_lock_in_missing_folder_is_a_reason(tmp_path):
    """F12 locks: an hourly lock that cannot be made (no parent folder) is a reason, not a crash"""
    args = lock_args(tmp_path, hourly_lock=str(tmp_path / 'none' / 'deeper' / '.hourly'))
    ctx = rs_plan.Ctx(args, 's')
    rs_plan.take_locks(ctx)
    assert any('hourly move lock' in r and 'cannot be taken' in r for r in ctx.reasons), ctx.reasons
    assert ctx.hourly_made is False
    rs_plan.release_locks(ctx)


def test_extra_empty_row_is_a_reason():
    """F3: a row file with no day refuses"""
    ctx = rs_plan.Ctx(SimpleNamespace(), 's')
    rs_plan.check_row(ctx, {}, '')
    assert ctx.reasons == ['the row file names no day']


def test_extra_work_listed_skips_a_missing_folder(tmp_path):
    """F5: a listed chain file whose folder does not exist adds no reason"""
    (tmp_path / 'work').mkdir()
    ctx = rs_plan.Ctx(SimpleNamespace(work=str(tmp_path / 'work')), 's')
    rs_plan.check_work_listed(ctx, D, {'X1_FLOWX/nofolder/%s.npz' % D})
    assert ctx.reasons == []


def test_extra_root_without_parts_and_missing_chain_file(tmp_path):
    """F4, F5: a root with no lab_days parts and a CHAIN_STATE row whose file is missing: both named"""
    root = tmp_path / 'root'
    cs = root / 'chain_state'
    cs.mkdir(parents=True)
    (cs / 'CHAIN_STATE.tsv').write_text('day\tpath\tbytes\tsha256\tfrom\n%s\tX1/c/%s.npz\t3\tabc\tr\n' % (D, D))
    (tmp_path / 'work').mkdir()
    ctx = rs_plan.Ctx(SimpleNamespace(work=str(tmp_path / 'work')), 's')
    ctx.roots, ctx.real = {D: root}, {D: tmp_path / 'live'}
    rs_plan.check_root(ctx, D)
    assert 'root of %s has no lab_days/day=%s parts (%s)' % (D, D, root) in ctx.reasons
    assert 'root of %s misses the chain file X1/c/%s.npz' % (D, D) in ctx.reasons
    assert 'root of %s has no RECEIPT.parquet' % D in ctx.reasons


def test_extra_missing_live_day_is_a_reason(tmp_path):
    """F3: a row day with no day=D in the live lab refuses"""
    (tmp_path / 'lab').mkdir()
    ctx = rs_plan.Ctx(SimpleNamespace(lab_days=str(tmp_path / 'lab')), 's')
    ctx.days = [D]
    rs_plan.resolve_days(ctx)
    assert ctx.reasons == ['the live lab has no day=%s' % D]


def test_extra_in_window_feed_file_missing_from_root(tmp_path):
    """F8: a feed file inside the window that differs from the live one but is missing in the root refuses"""
    root = tmp_path / 'root'
    root.mkdir()
    name = 'trades_BTCUSDT_2023-01-03.csv.gz'
    row = {'row_kind': 'input', 'exchange': 'binance', 'kind': 'trades', 'symbol': 'BTCUSDT',
           'file_day': '2023-01-03', 'source_root': '', 'sha256': 'f' * 64, 'bytes': 9}
    schema = pa.schema([(c, pa.int64() if c == 'bytes' else pa.string()) for c in rs_read.RECEIPT_COLUMNS])
    pq.write_table(pa.Table.from_pylist([row], schema=schema), root / 'RECEIPT.parquet')
    win = tmp_path / 'W.tsv'
    win.write_text('venue\tstream\theld_back\nbinance\ttrades\t2\n')
    args = SimpleNamespace(feed_union=str(tmp_path / 'fu'), year_root=str(tmp_path / 'year'), stream_windows=str(win))
    ctx = rs_plan.Ctx(args, 's')
    ctx.days, ctx.roots = [D], {D: root}
    assert rs_plan.pick_feed_files(ctx) == set()
    want = 'the root has no repaired feed file binance/%s (%s)' % (name, root / 'fu' / 'binance' / name)
    assert ctx.reasons == [want]


def test_extra_mount_of_a_missing_path_is_its_folders_mount(tmp_path):
    """F11: the disk of a place not made yet is the disk of its nearest folder"""
    assert rs_plan.mount_of(tmp_path / 'a' / 'b' / 'c') == rs_plan.mount_of(tmp_path)


def test_extra_old_folder_not_empty_refuses(tmp_path):
    """F12: an old folder that already holds a file refuses, naming it"""
    store = Store(tmp_path)
    store.put(store.old / 'left.txt', b'x')
    rc, rows = store.run()
    assert rc == 2
    refused = [r for r in rows if r['verdict'] == 'REFUSED']
    assert refused and all('the old folder %s is not empty' % store.old in r['reason'] for r in refused)


def test_extra_chain_file_other_bytes_than_listed(tmp_path):
    """F5: a root chain file whose sha256 or bytes differ from CHAIN_STATE.tsv refuses with both values"""
    src = tmp_path / 'c.npz'
    src.write_bytes(b'abc')
    it = rs_plan.Item(D, 'chain_state', tmp_path / 'live.npz', src, rel='chain_state/c.npz', new_sha='0' * 64,
                      new_bytes=3)
    ctx = rs_plan.Ctx(SimpleNamespace(), 's')
    ctx.items = [it]
    rs_plan.hash_plan(ctx)
    sha = rs_read.file_sha(src)[0]
    assert ctx.reasons == ['chain_state/c.npz of %s: the root copy has sha256 %s and 3 bytes, the list says %s and 3'
                           % (D, sha, '0' * 64)]


def test_extra_second_names_none_when_no_shared_file():
    """F9: no replaced file with other names adds no row"""
    ctx = SimpleNamespace(items=[])
    rs_after.second_names(ctx)
    assert ctx.items == []


def test_extra_marker_tool_found_by_search(tmp_path):
    """L5, CA014: built_marker_v2.py is found under tools/<name>/ of an ancestor of the BUILT folder"""
    tool = tmp_path / 'tools' / 'built_marker_v2' / 'built_marker_v2.py'
    tool.parent.mkdir(parents=True)
    tool.write_text('')
    (tmp_path / 'lab' / 'built').mkdir(parents=True)
    assert rs_after.find_marker_tool(tmp_path / 'lab' / 'built') == tool.resolve()


def test_extra_child_failure_names_rc_and_last_line():
    """F13 after checks: a child that fails is 'rc N: <its last line>'"""
    cmd = [sys.executable, '-c', 'import sys; print("one", file=sys.stderr); print("last", file=sys.stderr); sys.exit(4)']
    assert rs_after.run_child(cmd) == 'rc 4: last'


def test_extra_newest_day_stale_input_is_named(tmp_path):
    """F13: an input of the newest day naming a part that no longer stands is STALE_INPUT"""
    lab = tmp_path / 'lab'
    part = lab / ('day=%s' % D) / 'X1.BETA'
    part.mkdir(parents=True)
    (part / 'index.json').write_text(json.dumps({'inputs': {'X1.ALPHA': '0123456789abcdef'}}))
    ctx = rs_plan.Ctx(SimpleNamespace(lab_days=str(lab)), 's')
    ctx.days, ctx.real = [D], {D: lab / ('day=%s' % D)}
    rs_after.read_newest_pct(ctx)
    assert ctx.items[-1].check == 'STALE_INPUT: X1.BETA names %s/X1.ALPHA' % D


def test_extra_copy_that_does_not_read_back_raises(tmp_path):
    """F10: an unfinished copy whose sha256 is not the planned one stops the swap"""
    tmp = tmp_path / '.tmp_x'
    tmp.write_bytes(b'abc')
    it = rs_plan.Item(D, 'fill', tmp_path / 'x', tmp_path / 'src', new_sha='0' * 64, new_bytes=3)
    it.tmp = tmp
    with pytest.raises(rs_move.SwapError, match='does not read back'):
        rs_move.read_back(SimpleNamespace(items=[it]))


def test_extra_day_folder_changed_under_the_stop_raises(tmp_path):
    """F10: a day=D that resolves elsewhere than at the plan stops the swap"""
    (tmp_path / 'lab' / ('day=%s' % D)).mkdir(parents=True)
    ctx = SimpleNamespace(args=SimpleNamespace(lab_days=str(tmp_path / 'lab')), real={D: tmp_path / 'elsewhere'})
    with pytest.raises(rs_move.SwapError, match='now resolves to'):
        rs_move.guard_days(ctx)


def test_extra_read_pairs_skips_blank_lines(tmp_path):
    """L2: a blank line in the row file is no day"""
    p = tmp_path / 'ROW.tsv'
    p.write_text('%s\t/r1\n\n%s\t/r2\n' % (D, '20230104'))
    assert rs_read.read_row(p) == [(D, Path('/r1')), ('20230104', Path('/r2'))]


def test_extra_parts_of_a_missing_day_is_empty(tmp_path):
    """L2: a day folder that does not exist has no parts"""
    assert rs_read.parts_of(tmp_path / 'none') == {}
