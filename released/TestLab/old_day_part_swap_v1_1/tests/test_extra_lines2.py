"""T3 extra tests of old_day_part_swap_v1_1, second round (tester, 15 Dec 2026): the ruling 7 lines no test ran.

Each test calls one unit of src/ on a small planted folder and checks the row, verdict or reason the rulings name.
"""
import sys
from pathlib import Path
from types import SimpleNamespace

import rs_after
import rs_plan
import rs_read

M = '20230103'


def test_extra_child_rc0_is_pass():
    """L5: a child that ends with rc 0 is the check text PASS"""
    assert rs_after.run_child([sys.executable, '-c', 'pass']) == rs_after.PASS


def test_extra_ready_missing_of_unwritten_tsv_is_empty(tmp_path):
    """ruling 7 d2e: a READY tsv that was not written names no MISSING item"""
    assert rs_read.ready_missing(tmp_path / 'READY_none.tsv') == set()


def stale_items(tmp_path):
    """three stale items: one to move that is on disk, one to move that is gone, one left out of the window"""
    there = tmp_path / 'year' / 'packs' / 'p_a.parquet'
    there.parent.mkdir(parents=True)
    there.write_bytes(b'abc')
    gone = tmp_path / 'year' / 'packs' / 'p_gone.parquet'
    kept = tmp_path / 'year' / 'packs' / 'p_old.parquet'
    kept.write_bytes(b'old')
    return [rs_plan.Item(M, 'pack', there, rel='packs_year/packs/p_a.parquet', verdict='SWAPPED', move=True),
            rs_plan.Item(M, 'pack', gone, rel='packs_year/packs/p_gone.parquet', verdict='SWAPPED', move=True),
            rs_plan.Item('20221201', 'pack', kept, rel='packs_year/packs/p_old.parquet',
                         verdict='LEFT_OUT_OF_WINDOW', move=False)]


def test_extra_packs_aside_moves_to_old_and_names_a_failed_move(tmp_path):
    """ruling 7 d2c: a stale pack goes to OLD/<rel> (never deleted); a move that fails is a check text; out of window stays"""
    old = tmp_path / 'old'
    ctx = rs_plan.Ctx(SimpleNamespace(old=str(old)), 's')
    ctx.stale = stale_items(tmp_path)
    rs_after.packs_aside(ctx)
    there, gone, kept = ctx.items
    assert there.aside == str(old / 'packs_year/packs/p_a.parquet')
    assert Path(there.aside).read_bytes() == b'abc'
    assert not there.dst.exists()
    assert there.check == ''
    assert gone.check.startswith('not moved to the old folder: ')
    assert kept.aside == '' and kept.dst.read_bytes() == b'old'
    assert len(ctx.items) == 3


def test_extra_planned_packs_on_dry(tmp_path):
    """--dry: stale packs to move read PLANNED, out of window keeps its verdict, plus a PLANNED make of M"""
    year = tmp_path / 'year'
    ctx = rs_plan.Ctx(SimpleNamespace(year_root=str(year)), 's', days=['20230102', M])
    ctx.stale = stale_items(tmp_path)
    rs_after.planned_packs(ctx)
    assert [it.verdict for it in ctx.items] == ['PLANNED', 'PLANNED', 'LEFT_OUT_OF_WINDOW', 'PLANNED']
    last = ctx.items[-1]
    assert (last.day, last.place, last.dst) == (M, 'pack', year / 'packs')
    assert ctx.items[0].dst.exists()


def settings_ctx(tmp_path, maker_there):
    """a ctx whose --ready-settings names every value on disk, k and kf apart"""
    lines = []
    for name in rs_plan.READY_NAMES:
        d = tmp_path / ('v_' + name)
        d.mkdir()
        lines.append('%s\t%s' % (name, d))
    settings = tmp_path / 'ready.tsv'
    settings.write_text('\n'.join(lines) + '\n')
    maker = tmp_path / 'year_ready_v2.py'
    if maker_there:
        maker.write_text('')
    return rs_plan.Ctx(SimpleNamespace(ready_settings=str(settings), pack_maker=str(maker)), 's')


def test_extra_missing_pack_maker_is_a_reason(tmp_path):
    """ruling 7 d3: a pack maker not on disk is a reason and the settings are not taken"""
    ctx = settings_ctx(tmp_path, maker_there=False)
    rs_plan.check_settings(ctx)
    assert ctx.reasons == ['the pack maker %s is not on disk' % (tmp_path / 'year_ready_v2.py')]
    assert ctx.ready == {}


def test_extra_good_settings_are_taken(tmp_path):
    """ruling 7 d3: whole settings and a maker on disk: no reason, every name kept"""
    ctx = settings_ctx(tmp_path, maker_there=True)
    rs_plan.check_settings(ctx)
    assert ctx.reasons == []
    assert sorted(ctx.ready) == sorted(rs_plan.READY_NAMES)


def test_extra_root_without_not_recorded_adds_nothing(tmp_path):
    """ruling 6 d1: a root with no NOT_RECORDED_D.tsv adds no row and no reason"""
    root = tmp_path / 'root'
    (root / 'fu').mkdir(parents=True)
    ctx = rs_plan.Ctx(SimpleNamespace(feed_union=str(tmp_path / 'fu')), 's', days=[M], roots={M: root})
    rs_plan.pick_not_recorded(ctx)
    assert ctx.items == [] and ctx.reasons == []


def test_extra_pack_place():
    """a DONE file is a marker, a file under fill is fill, the rest a pack"""
    assert rs_plan.pack_place(Path('/y/packs/DONE/r_20230103')) == 'marker'
    assert rs_plan.pack_place(Path('/y/fill/FILL_20230103.tsv')) == 'fill'
    assert rs_plan.pack_place(Path('/y/packs/r/20230103.parquet')) == 'pack'


def test_extra_load_packs_module_found_by_search(tmp_path, monkeypatch):
    """B4: drt_packs is found at run time under tools/*/src of an ancestor and imported"""
    src = tmp_path / 'tools' / 'drt_fake' / 'src'
    src.mkdir(parents=True)
    (src / 'drt_packs.py').write_text("FILL_READER = 'planted_reader'\n")
    monkeypatch.setattr(rs_plan, '__file__', str(tmp_path / 'tools' / 'me' / 'src' / 'rs_plan.py'))
    monkeypatch.setattr(sys, 'path', list(sys.path))
    monkeypatch.delitem(sys.modules, 'drt_packs', raising=False)
    mod = rs_plan.load_packs_module()
    assert mod.FILL_READER == 'planted_reader'
    assert sys.path[0] == str(src)
    monkeypatch.delitem(sys.modules, 'drt_packs', raising=False)


def test_extra_load_packs_module_none_when_absent(tmp_path, monkeypatch):
    """B4: no drt_packs above the file: None"""
    monkeypatch.setattr(rs_plan, '__file__', str(tmp_path / 'a' / 'b' / 'rs_plan.py'))
    assert rs_plan.load_packs_module() is None


def packs_ctx(tmp_path, swapped):
    """a ctx for pick_packs: M = 20230103, held back 1 day, reader map with one row"""
    year, kf = tmp_path / 'year', tmp_path / 'kf'
    year.mkdir()
    (kf / 'DONE').mkdir(parents=True)
    rmap = tmp_path / 'reader_map.tsv'
    rmap.write_text('reader\tpath\nfill_r\tx\n')
    win = tmp_path / 'STREAM_WINDOWS_V2.tsv'
    win.write_text('venue\tstream\theld_back\nv\ts\t1\n')
    args = SimpleNamespace(year_root=str(year), stream_windows=str(win))
    ctx = rs_plan.Ctx(args, 's', days=['20230102', M], swapped_days=set(swapped))
    ctx.ready = {'reader-map': str(rmap), 'kf': str(kf)}
    return ctx, year, kf


def planted_packs(year, kf):
    """a fake drt_packs: per day a DONE marker, a pack and a fill file, all on disk; KF fill marker of M"""
    def stale_day_packs(y, _rmap, fd, inputs, extra):
        assert (y, inputs, extra) == (year, [], [])
        out = [year / 'packs' / 'DONE' / ('fill_r_%s' % fd), year / 'packs' / 'fill_r' / ('%s.parquet' % fd),
               year / 'fill' / ('FILL_%s.tsv' % fd)]
        for p in out:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(fd)
        return out
    (kf / 'DONE' / ('fill_r_%s_fill' % M)).write_text('kf')
    return SimpleNamespace(stale_day_packs=stale_day_packs, FILL_READER='fill_r')


def test_extra_pick_packs_window_verdicts(tmp_path, monkeypatch):
    """ruling 7 d2c: before the window LEFT_OUT_OF_WINDOW (not moved), in it SWAPPED, after M LEFT_FOR_NIGHTLY;
    the KF fill marker joins a stale fill day; LEFT_FOR_NIGHTLY DONE markers are kept as (reader, day)"""
    ctx, year, kf = packs_ctx(tmp_path, ['20230101', M, '20230105'])
    monkeypatch.setattr(rs_plan, 'load_packs_module', lambda: planted_packs(year, kf))
    rs_plan.pick_packs(ctx)
    assert ctx.reasons == []
    got = {(it.day, it.place, it.rel, it.verdict, it.move) for it in ctx.stale}
    want = set()
    for fd, verdict in (('20230101', 'LEFT_OUT_OF_WINDOW'), (M, 'SWAPPED'), ('20230105', 'LEFT_FOR_NIGHTLY')):
        move = verdict != 'LEFT_OUT_OF_WINDOW'
        want |= {(fd, 'marker', 'packs_year/packs/DONE/fill_r_%s' % fd, verdict, move),
                 (fd, 'pack', 'packs_year/packs/fill_r/%s.parquet' % fd, verdict, move),
                 (fd, 'fill', 'packs_year/fill/FILL_%s.tsv' % fd, verdict, move)}
    want.add((M, 'marker', 'packs_kf/DONE/fill_r_%s_fill' % M, 'SWAPPED', True))
    assert got == want
    one = next(it for it in ctx.stale if it.rel.endswith('FILL_%s.tsv' % M))
    assert (one.old_sha, one.old_bytes) == rs_read.file_sha(one.dst)
    assert ctx.left_nightly == {('fill_r', '20230105')}


def test_extra_pick_packs_nothing_swapped(tmp_path, monkeypatch):
    """no swapped file day: no stale pack and the module is not even looked for"""
    ctx, _year, _kf = packs_ctx(tmp_path, [])
    monkeypatch.setattr(rs_plan, 'load_packs_module', lambda: (_ for _ in ()).throw(AssertionError('called')))
    rs_plan.pick_packs(ctx)
    assert ctx.stale == [] and ctx.reasons == []


def test_extra_pick_packs_module_missing_is_a_reason(tmp_path, monkeypatch):
    """drt_packs not found: a reason naming it, no stale pack"""
    ctx, _year, _kf = packs_ctx(tmp_path, [M])
    monkeypatch.setattr(rs_plan, 'load_packs_module', lambda: None)
    rs_plan.pick_packs(ctx)
    assert ctx.reasons == ['drt_packs.py not found in the lab tools: the stale packs cannot be named']
    assert ctx.stale == []
