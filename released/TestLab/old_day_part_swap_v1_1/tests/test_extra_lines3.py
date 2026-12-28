"""T3 extra tests of old_day_part_swap_v1_1, third round (tester, 15 Dec 2026): one test per planted fault that survived.

Each test calls one unit of src/ on a small planted folder and checks the exact text, place or set the unit must give.
"""
import json
import sys
from types import SimpleNamespace

import rs_after
import rs_plan
import rs_read

D = '20230103'


def test_extra_packs_aside_two_packs_in_one_folder_both_move(tmp_path):
    """ruling 7 d2c: a second stale pack whose old folder already exists is moved too, with no failure text"""
    packs = tmp_path / 'year' / 'packs'
    packs.mkdir(parents=True)
    items = []
    for name in ('p_a.parquet', 'p_b.parquet'):
        (packs / name).write_bytes(name.encode())
        items.append(rs_plan.Item(D, 'pack', packs / name, rel='packs_year/packs/' + name, verdict='SWAPPED', move=True))
    old = tmp_path / 'old'
    ctx = rs_plan.Ctx(SimpleNamespace(old=str(old)), 's')
    ctx.stale = items
    rs_after.packs_aside(ctx)
    assert [it.check for it in ctx.items] == ['', '']
    assert (old / 'packs_year/packs/p_b.parquet').read_bytes() == b'p_b.parquet'


def stale_ctx(tmp_path):
    """the newest day D with one part whose index names two inputs that no part stands for"""
    lab = tmp_path / 'lab'
    part = lab / ('day=%s' % D) / 'a'
    part.mkdir(parents=True)
    (part / 'index.json').write_text(json.dumps({'inputs': {'x': 'deadbeefdeadbeef', 'y': 'cafecafecafecafe'}}))
    return rs_plan.Ctx(SimpleNamespace(lab_days=str(lab)), 's', days=[D], real={D: lab / ('day=%s' % D)})


def test_extra_newest_day_two_stale_inputs_joined_by_comma(tmp_path):
    """lab3 STALE_INPUT: every stale input named, sorted, joined by ', '"""
    ctx = stale_ctx(tmp_path)
    rs_after.read_newest_pct(ctx)
    assert ctx.items[-1].check == 'STALE_INPUT: a names %s/x, a names %s/y' % (D, D)


def test_extra_ready_after_make_row_is_place_pack(tmp_path, monkeypatch):
    """ruling 7 d2d: the make of M is a receipt row with place pack (lower case), verdict SWAPPED"""
    ctx = rs_plan.Ctx(SimpleNamespace(year_root=str(tmp_path / 'year')), 's', days=[D])
    monkeypatch.setattr(rs_after, 'ready_call', lambda _c, _mode, _day, tag: (0, tmp_path / ('%s.tsv' % tag)))
    rs_after.ready_after(ctx)
    make = ctx.items[0]
    assert (make.day, make.place, make.verdict, make.check) == (D, 'pack', 'SWAPPED', rs_after.PASS)
    assert [it.place for it in ctx.items] == ['pack', 'pack', 'pack']


def test_extra_child_failure_names_the_last_of_three_lines():
    """L5: a failed child's check names its rc and its last line, not an earlier one"""
    code = "import sys; sys.stderr.write('one\\ntwo\\nthree\\n'); sys.exit(2)"
    assert rs_after.run_child([sys.executable, '-c', code]) == 'rc 2: three'


def test_extra_run_markers_runs_the_found_tool(tmp_path, monkeypatch):
    """L5: the built_marker_v2 found is the program run for the day: rc 0 gives PASS"""
    tool = tmp_path / 'marker_ok.py'
    tool.write_text('import sys\nsys.exit(0 if sys.argv[1] == %r else 4)\n' % D)
    monkeypatch.setattr(rs_after, 'find_marker_tool', lambda _built: tool)
    ctx = rs_plan.Ctx(SimpleNamespace(built=str(tmp_path / 'BUILT')), 's', days=[D])
    rs_after.run_markers(ctx, dry=False)
    assert ctx.items[0].check == rs_after.PASS


def test_extra_room_short_disk_row_reads_short(tmp_path):
    """a disk below the floor: its row's check starts with SHORT: and the call is refused"""
    dst = tmp_path / 'dst.bin'
    it = rs_plan.Item(D, 'feed_file', dst, src=tmp_path / 'src.bin', size=1)
    ctx = rs_plan.Ctx(SimpleNamespace(min_free_gb=10.0 ** 9), 's', items=[it])
    rs_plan.check_room(ctx)
    assert ctx.room_short
    assert ctx.disks[0].check.startswith('SHORT: ')


def test_extra_standing_sha16_of_a_nested_part_name(tmp_path):
    """a key D/part/sub splits once: the part part/sub, not on disk, stands as none"""
    ctx = rs_plan.Ctx(SimpleNamespace(lab_days=str(tmp_path)), 's')
    assert rs_plan.standing_sha16(ctx, '%s/part/sub' % D, {}) == 'none'


def test_extra_parts_of_leaves_out_hidden_and_index_less_folders(tmp_path):
    """only folders with index.json that are not hidden are parts"""
    for name, index in (('good', True), ('.hidden', True), ('no_index', False)):
        (tmp_path / name).mkdir()
        if index:
            (tmp_path / name / 'index.json').write_text('{}')
    assert rs_read.parts_of(tmp_path) == {'good': tmp_path / 'good'}


def test_extra_read_pairs_drops_header_keeps_later_lines(tmp_path):
    """a first line with no day is a header; later lines are kept even when their first field is no day"""
    p = tmp_path / 'row.tsv'
    p.write_text('day\troot\n%s\t/r1\nnote\t/r2\n' % D)
    assert rs_read.read_pairs(p) == [(D, '/r1'), ('note', '/r2')]


def test_extra_ready_missing_without_what_column_is_empty_text(tmp_path):
    """a READY tsv with no what column names the MISSING day with an empty what"""
    p = tmp_path / 'READY.tsv'
    p.write_text('step\tday\tstate\nmake\t%s\tMISSING\n' % D)
    assert rs_read.ready_missing(p) == {('', D)}
