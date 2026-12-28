"""T3 extra tests of old_day_part_swap_v1_1 (tester, 15 Dec 2026): the planted faults that survived the first T3 run.

Each test calls one unit of src/ on a small planted folder and checks the exact row, path, reason or verdict.
"""
import fcntl
import io
import json
from pathlib import Path
from types import SimpleNamespace

import pyarrow as pa
import pyarrow.parquet as pq
import rs_after
import rs_plan
import rs_read

D = '20230103'
DAY_BEFORE = '20230102'


def test_extra_dry_roll_check_names_build_raw_with_pass(tmp_path):
    """the next day's dry look is one row at year_root/build_raw (exact name) with check PASS when nothing differs"""
    year = tmp_path / 'year'
    ctx = rs_plan.Ctx(SimpleNamespace(year_root=str(year), pack_maker='none.py'), 's')
    ctx.days = [D]
    rs_after.dry_roll_check(ctx)
    assert len(ctx.items) == 1
    it = ctx.items[0]
    assert (it.day, it.place, str(it.dst), it.verdict, it.check) == ('20230104', 'built', str(year / 'build_raw'),
                                                                     'SAME', 'PASS')


def test_extra_newest_day_input_with_a_day_is_kept_whole(tmp_path):
    """an input key that already names its day (D/PART) is looked up as it is, not under the newest day"""
    lab = tmp_path / 'lab'
    part = lab / ('day=%s' % D) / 'X1.BETA'
    part.mkdir(parents=True)
    (part / 'index.json').write_text(json.dumps({'inputs': {'%s/X1.ALPHA' % DAY_BEFORE: '0123456789abcdef'}}))
    ctx = rs_plan.Ctx(SimpleNamespace(lab_days=str(lab)), 's')
    ctx.days, ctx.real = [D], {D: lab / ('day=%s' % D)}
    rs_after.read_newest_pct(ctx)
    assert ctx.items[-1].check == 'STALE_INPUT: X1.BETA names %s/X1.ALPHA' % DAY_BEFORE


def test_extra_refused_row_link_is_empty_text_when_no_link(tmp_path):
    """a REFUSED row of a day that is no link has link '' (a string column), never None"""
    ctx = rs_plan.Ctx(SimpleNamespace(), 's')
    ctx.days, ctx.roots, ctx.reasons = [D], {D: tmp_path}, ['one reason']
    rows = rs_after.refused_rows(ctx)
    assert len(rows) == 1
    assert rows[0]['link'] == ''
    assert (rows[0]['verdict'], rows[0]['reason']) == ('REFUSED', 'one reason')


def test_extra_moves_are_items_with_a_source_and_no_verdict(tmp_path):
    """only an item with a source and no verdict is copied: a check row (no source) and a SAME item are not"""
    move = rs_plan.Item(D, 'feed_file', tmp_path / 'a', tmp_path / 'b')
    check_row = rs_plan.Item(D, 'built', tmp_path / 'c')
    same = rs_plan.Item(D, 'feed_file', tmp_path / 'd', tmp_path / 'e', verdict='SAME')
    ctx = rs_plan.Ctx(SimpleNamespace(), 's')
    ctx.items = [move, check_row, same]
    assert rs_after.rs_plan_moves(ctx) == [move]


def test_extra_hash_plan_same_with_equal_along_file(tmp_path):
    """a union table and its .from.txt equal to the live ones: SAME, nothing to move"""
    src, dst, src2, dst2 = (tmp_path / n for n in ('s.tsv', 'd.tsv', 's.from.txt', 'd.from.txt'))
    src.write_bytes(b'u\n')
    dst.write_bytes(b'u\n')
    src2.write_bytes(b'f\n')
    dst2.write_bytes(b'f\n')
    it = rs_plan.Item(D, 'union', dst, src, rel='union/d.tsv', along=[(src2, dst2, 'union/d.from.txt')])
    ctx = rs_plan.Ctx(SimpleNamespace(), 's')
    ctx.items = [it]
    rs_plan.hash_plan(ctx)
    assert (it.verdict, it.src, it.along, ctx.reasons) == ('SAME', None, [], [])


def test_extra_union_rel_names_the_lower_case_folder(tmp_path):
    """the union table and its .from.txt go aside under old/union/ (exact name, the lab disk ignores case)"""
    src_fu = tmp_path / 'root_fu'
    src_fu.mkdir()
    name = 'UNION_%s_%s.tsv' % (D, D)
    (src_fu / name).write_text('u\n')
    (src_fu / ('UNION_%s_%s.from.txt' % (D, D))).write_text('f\n')
    ctx = rs_plan.Ctx(SimpleNamespace(feed_union=str(tmp_path / 'fu')), 's')
    rs_plan.pick_union_and_fill(ctx, src_fu, {D})
    assert [it.rel for it in ctx.items] == ['union/' + name]
    assert [rel for _s, _d, rel in ctx.items[0].along] == ['union/UNION_%s_%s.from.txt' % (D, D)]


def test_extra_busy_lock_reason_text(tmp_path):
    """a --busy-lock folder present: the reason reads 'nightly build running (<lock>)'"""
    year = tmp_path / 'year'
    (year / 'build_raw').mkdir(parents=True)
    (year / 'build_raw' / 'RAWROLL.lock').touch()
    (tmp_path / 'locks').mkdir()
    busy = tmp_path / 'busy'
    busy.mkdir()
    ctx = rs_plan.Ctx(SimpleNamespace(hourly_lock=str(tmp_path / 'locks' / '.hourly'), year_root=str(year),
                                      busy_lock=[str(busy)]), 's')
    try:
        rs_plan.take_locks(ctx)
    finally:
        rs_plan.release_locks(ctx)
    assert ctx.reasons == ['nightly build running (%s)' % busy]


def test_extra_part_lock_reason_text(tmp_path):
    """a part lock held by another: the reason reads 'part lock held: <lock>'"""
    day_dir = tmp_path / ('day=%s' % D)
    part = day_dir / 'X1.BETA'
    part.mkdir(parents=True)
    (part / 'index.json').write_text('{}')
    lock = day_dir / '.lock_X1.BETA'
    lock.touch()
    other = io.FileIO(lock, 'r')
    ctx = rs_plan.Ctx(SimpleNamespace(), 's')
    ctx.days, ctx.real = [D], {D: day_dir}
    try:
        fcntl.flock(other.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        rs_plan.take_part_locks(ctx)
    finally:
        for fh in ctx.held:
            fh.close()
        other.close()
    assert ctx.reasons == ['part lock held: %s' % lock]


def test_extra_receipt_inputs_have_only_the_receipt_columns(tmp_path):
    """a root RECEIPT with an extra column: each input row has exactly RECEIPT_COLUMNS, other kinds dropped"""
    cols = rs_read.RECEIPT_COLUMNS + ['extra']
    rows = [{c: 'x' for c in cols}, {c: 'x' for c in cols}]
    rows[0]['row_kind'], rows[1]['row_kind'] = 'input', 'output'
    path = Path(tmp_path / 'RECEIPT.parquet')
    pq.write_table(pa.Table.from_pylist(rows, schema=pa.schema([(c, pa.string()) for c in cols])), path)
    got = rs_read.read_receipt_inputs(path)
    assert len(got) == 1
    assert list(got[0]) == rs_read.RECEIPT_COLUMNS
