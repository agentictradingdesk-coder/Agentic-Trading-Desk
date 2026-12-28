"""T3: the lines the locked tests do not run, and the exact texts, figures and edges (ARCHITECTURE.md 5.4, 6.5, 7.1 to 7.4; rulings 1 and 2)."""
import ast
import fcntl
import os
import re
import runpy
import shutil
import sys
from types import SimpleNamespace

import faa_base as base
import faa_inputs as inputs
import faa_parts as parts
import faa_rules as rules
import faa_store as store
import faa_world as W
import feed_avail_from_archive as tool
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import test_planted as P

H, BEFORE, AFTER = P.H, P.BEFORE, P.AFTER
PART, LOG = P.PART, P.LOG
IN_TAR = 'live/hour=%s/' % H
TAR = 'feed_v2_hour=%s.tar' % H
TWIN_LINE = 'TWIN feed_v16_seal.py ' + W.sha(W.TWIN / 'feed_v16_seal.py')[:16]


def auto(w, *extra, **change):
    code, said = W.call(w.argv(*extra, **change))
    assert code == 0, said
    return said.splitlines()


def sizes(w, hour):
    """the bytes of the live members of one receipt, read here by other code"""
    cells = [line.split('\t') for line in w.receipt_path(hour).read_text().splitlines() if line.startswith('live/')]
    assert len(cells) == 2 * len(w.streams)
    return sum(int(c[1]) for c in cells)


def told(w, word, reason, red=''):
    """one run of H: its whole output and the reason in RUNS, word for word"""
    lines = P.run(w).splitlines()
    assert lines == [TWIN_LINE, '%s%s openInterest %s %s' % (red, word, H, reason)]
    last = w.runs()[-1]
    assert (last['result'], last['reason'], last['source']) == (word, reason, 'none')
    assert (last['tar_files'], last['tar_bytes_read'], last['rows'], last['keys_missing'], last['keys_extra']) == ('', 0, 0, 0, 0)
    assert (last['seconds_compute'], last['parts_unchecked'], last['hours_behind']) == (0.0, 0, None)


# ---------------------------------------------------------------- lines no locked test runs
def test_x_work_folder_on_another_disk_copies_the_parts(tmp_path, monkeypatch):
    w = P.world(tmp_path)
    P.run(w)
    want = (w.out / w.rows()[0]['file']).read_bytes()
    w.out = w.tmp / 'second'

    def no_link(source, target):
        raise OSError(18, 'Cross-device link')
    monkeypatch.setattr(os, 'link', no_link)
    P.run(w)
    assert (w.out / w.rows()[0]['file']).read_bytes() == want and w.work_left() == []


def test_x_stream_no_list_knows_in_the_hour_before_is_not_waited_for(tmp_path):
    """the MANIFEST names no part of the hour before and there is none: the hour is made from the two others"""
    w = W.World(tmp_path / 'w', [BEFORE, H, AFTER], seal=[])
    w.drop_live(BEFORE)
    w.seal(H)
    P.run(w)
    assert [(r['result'], r['source'], r['parts_unchecked'], r['rows']) for r in w.runs()] == [('DONE', 'live', 2, 16)]


def test_x_full_disk_is_failed_and_leaves_nothing(tmp_path, monkeypatch):
    w = P.world(tmp_path)
    w.archive(BEFORE, H, AFTER)
    w.drop_live(H)
    need = sizes(w, H)
    monkeypatch.setattr(shutil, 'disk_usage', lambda _: SimpleNamespace(free=need - 1))
    why = OSError('the work folder has %d bytes free, the parts of %s need %d' % (need - 1, TAR, need))
    told(w, 'FAILED', 'getting the parts: %r' % why)
    assert w.rows() == [] and w.work_left() == []
    monkeypatch.setattr(shutil, 'disk_usage', lambda _: SimpleNamespace(free=need))
    P.run(w)
    assert w.runs()[-1]['result'] == 'DONE'


def test_x_twin_that_makes_no_file_is_failed(tmp_path):
    w = P.world(tmp_path)
    twin = W.planted_twin(tmp_path / 'twin', 'return')
    P.run(w, twin=twin)
    last = w.runs()[-1]
    assert (last['result'], last['source'], last['rows']) == ('FAILED', 'live', 0)
    assert last['reason'] == 'RuntimeError: the twin made no file for the signed file day=20260305/openInterest/hour=10.parquet'
    assert w.rows() == [] and w.work_left() == []


def test_x_budget_stops_the_next_stream_in_this_process(tmp_path):
    W.quiet_clock()
    hours = [W.ago(k) for k in (9, 8, 7)]
    w = W.World(tmp_path / 'w', hours, ('trade', 'openInterest'))
    twin = W.planted_twin(tmp_path / 'twin', 'time.sleep(1.1)')
    lines = auto(w, '--max-seconds', 1, twin=twin)
    assert lines[1:] == ['BEHIND 1 hours, the oldest is ' + hours[1], 'DONE trade %s from live, 16 rows' % hours[1],
                         'BUDGET 1 s are over: openInterest and what follows is left to the next run ' + hours[1]]
    assert [r['stream'] for r in w.rows()] == ['trade']


def test_x_program_line_ends_with_the_exit_code(tmp_path, monkeypatch, capsys):
    w = P.world(tmp_path)
    monkeypatch.setattr(sys, 'argv', [str(W.TOOL), *w.argv(hours=[H])])
    with pytest.raises(SystemExit) as end:
        runpy.run_path(str(W.TOOL), run_name='__main__')
    assert end.value.code == 0 and len(w.data_rows()) == 1
    assert capsys.readouterr().out.splitlines() == [TWIN_LINE, 'DONE openInterest %s from live, 16 rows' % H]


# ---------------------------------------------------------------- refusals and the command line, word for word
def test_x_refusals_word_for_word(tmp_path):
    w = P.world(tmp_path)
    w.hold(H)
    empty = tmp_path / 'empty'
    empty.mkdir()
    inside = w.tars / 'sub'
    cases = [(w.argv(hours=[H], twin=empty), '--twin %s has no feed_v16_seal.py' % empty),
             (w.argv('--auto', hours=[H]), 'one of --auto and --hours is needed, not both'),
             (w.argv(hours=[H, 'abc']), "not an hour YYYYMMDDHH: 'abc'"),
             (w.argv(hours=[H], out=inside), '--out %s is inside the source folder %s' % (inside, w.tars)),
             (w.argv(hours=[H], work=inside), '--work %s is inside the source folder %s' % (inside, w.tars)),
             (w.argv(hours=[H], held=True, work=w.held), '--work %s is inside the source folder %s' % (w.held, w.held)),
             (w.argv(hours=[H], streams='openInterest,noSuch,other'), "the twin does not know the stream 'noSuch'")]
    for argv, why in cases:
        assert W.call(argv) == (2, 'REFUSED %s\n' % why)
    assert not w.out.exists() and not w.work.exists()


def test_x_locked_word_for_word(tmp_path):
    w = P.world(tmp_path)
    for mine in ('out', 'work'):
        folder = getattr(w, mine)
        folder.mkdir(exist_ok=True)
        with open(folder / '.lock_feed_avail_from_archive', 'a') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            assert W.call(w.argv(hours=[H])) == (3, 'LOCKED another run works on %s or %s\n' % (w.out, w.work))
    assert '.lock_feed_avail_from_archive' in os.listdir(w.out) and '.lock_feed_avail_from_archive' in os.listdir(w.work)


def test_x_arguments_defaults_and_help(monkeypatch, capsys):
    need = ['--root', 'r', '--out', 'o', '--archive', 'a', '--work', 'w', '--twin', 't', '--streams', 's']
    assert vars(tool.parse(need)) == {'root': 'r', 'out': 'o', 'archive': 'a', 'work': 'w', 'twin': 't', 'streams': 's', 'held': None, 'auto': False,
                                      'hours': None, 'back_hours': 240, 'live_keep_hours': 3, 'max_hours': 1, 'max_seconds': 1200, 'code_sha16': ''}
    with pytest.raises(SystemExit) as end:
        tool.parse([*need, '--back', '3'])
    assert end.value.code == 2 and 'unrecognized arguments: --back 3' in capsys.readouterr().err
    monkeypatch.setenv('COLUMNS', '200')
    monkeypatch.setattr(sys, 'argv', ['other_name'])
    with pytest.raises(SystemExit):
        tool.parse(['--help'])
    said = capsys.readouterr().out
    assert said.startswith('usage: feed_avail_from_archive ')
    assert ' '.join(said.split('options:')[1].split()) == (
        '-h, --help show this help message and exit --root ROOT the record, with live/ and sealed/ --out OUT where the side files and AVAIL.tsv are '
        '--archive ARCHIVE the hour tars --work WORK the work folder --twin TWIN the folder of the released seal twin '
        '--streams STREAMS names, comma separated --held HELD a folder with live/ parts put back earlier --auto find the missing hours '
        '--hours HOURS named hours YYYYMMDDHH, comma separated --back-hours BACK_HOURS how far --auto looks back '
        '--live-keep-hours LIVE_KEEP_HOURS how long live parts stay after their hour --max-hours MAX_HOURS hours one --auto run makes '
        "--max-seconds MAX_SECONDS no new stream after this in an --auto run --code-sha16 CODE_SHA16 the edition's mark")


# ---------------------------------------------------------------- reasons, word for word
def test_x_open_hour_reasons(tmp_path):
    w = P.world(tmp_path)
    w.drop_live(H)
    lost = IN_TAR + PART + ' is in no place, and '
    told(w, 'ARCHIVE_NOT_READY', lost + 'there is no tar of its hour')
    w.tar_path(H).write_bytes(b'x')
    told(w, 'ARCHIVE_NOT_READY', lost + 'its tar has no receipt')
    w.receipt_path(H).write_text('# head\nlive/hour=%s/trade.r1.arrow\t1\tabc\n# tar_sha256\tabc\n' % H)
    told(w, 'NO_LIVE_PARTS', lost + 'the receipt of %s lists no part of the stream' % TAR, red='RED ')


def test_x_lost_part_is_told_before_one_not_there_yet(tmp_path):
    """H is lost (a tar two hours later is there), the hour after only not there yet"""
    w = P.world(tmp_path)
    w.archive(P.TWO_ON)
    w.drop_live(H, AFTER)
    told(w, 'NO_LIVE_PARTS', '%s%s is in no place, and there is no tar of its hour' % (IN_TAR, PART), red='RED ')


@pytest.mark.parametrize(('fault', 'name', 'why'), [
    ('changed part', PART, 'differs from its sha256 in the receipt'), ('missing in tar', LOG, 'is not in the tar'),
    ('missing in receipt', LOG, 'is not in the receipt')])
def test_x_refused_tar_reasons_and_list(tmp_path, fault, name, why):
    w = P.world(tmp_path)
    w.archive(H, **P.BROKEN[fault])
    shutil.move(w.live(H), w.tmp / 'saved')
    told(w, 'REFUSED_TAR', '%s: %s%s %s' % (TAR, IN_TAR, name, why))
    first, = w.refused()
    assert (first['tar'], first['member'], first['refused_utc_s']) == (TAR, IN_TAR + name, w.runs()[0]['run_utc_s'])
    assert w.kept() == []
    w.archive(H, source=w.tmp / 'saved')
    P.run(w)
    assert w.runs()[-1]['result'] == 'DONE' and w.refused() == []


def test_x_cut_tar_reason(tmp_path):
    w = P.world(tmp_path)
    w.archive(H, zst=True)
    w.tar_path(H, zst=True).write_bytes(b'this is not a zst file at all')
    w.drop_live(H)
    P.run(w)
    last = w.runs()[-1]
    assert last['result'] == 'REFUSED_TAR'
    assert re.fullmatch(re.escape('%s.zst: %s%s could not be read, the tar is cut or broken (' % (TAR, IN_TAR, PART)) + r'.+\)', last['reason'])


def test_x_passed_over_tar_reason(tmp_path):
    W.quiet_clock()
    hours = [W.ago(k) for k in (9, 8, 7)]
    w = W.World(tmp_path / 'w', hours)
    w.archive(hours[1], changed=PART)
    w.drop_live(hours[1])
    auto(w)
    auto(w)
    name, tar = 'live/hour=%s/%s' % (hours[1], PART), w.tar_path(hours[1]).name
    assert [r['reason'] for r in w.runs()] == ['%s: %s differs from its sha256 in the receipt' % (tar, name),
                                               '%s: %s, unchanged since it was refused' % (tar, name)]


def test_x_failed_live_part_and_signed_file_reasons(tmp_path):
    w = P.world(tmp_path)
    path = w.live(H) / PART
    data = path.read_bytes()
    path.write_bytes(data[:-8])
    told(w, 'FAILED', 'the live part %s%s has %d bytes, the MANIFEST lists %d' % (IN_TAR, PART, len(data) - 8, len(data)))
    path.write_bytes(data)
    w.archive(H)
    W.flip(path)
    told(w, 'FAILED', 'the live part %s%s differs from its sha256 in the receipt' % (IN_TAR, PART))
    path.write_bytes(data)
    W.flip(w.root / 'sealed' / w.manifest(H)[0][3])
    P.run(w)
    assert w.runs()[-1]['reason'] == 'RuntimeError: the signed file day=20260305/openInterest/hour=10.parquet differs from its sha16 in the MANIFEST'


def test_x_nothing_missing_word_for_word(tmp_path):
    w = P.world(tmp_path)
    P.run(w)
    assert P.run(w).splitlines() == [TWIN_LINE, 'NOTHING_MISSING every sealed hour asked for has its rows with data']
    last = w.runs()[-1]
    assert (last['reason'], last['tar_files'], last['tar_bytes_read'], last['rows'], last['seconds_parts']) == ('', '', 0, 0, 0.0)


# ---------------------------------------------------------------- what is counted, called and kept
def test_x_tar_files_and_bytes_counted_once(tmp_path):
    """the first run reads three tars; the second finds two hours kept and reads one; a changed kept hour fails once and is unpacked again"""
    W.quiet_clock()
    hours = [W.ago(k) for k in (11, 10, 9, 8, 7)]
    w = W.World(tmp_path / 'w', hours)
    w.archive(*hours)
    w.drop_live(*hours)
    auto(w)
    auto(w)
    names = [w.tar_path(h).name for h in hours]
    runs = w.runs()
    assert [r['tar_files'] for r in runs] == [','.join(names[:3]), ','.join(names[1:4])]
    assert [r['tar_bytes_read'] for r in runs] == [sum(sizes(w, h) for h in hours[:3]), sizes(w, hours[3])]
    assert {(r['source'], r['parts_unchecked']) for r in runs} == {('tar', 0)}
    assert sorted(p.name for p in (w.work / 'kept' / ('hour=' + hours[2])).iterdir()) == [PART, LOG, 'receipt.tsv']
    W.flip(w.work / 'kept' / ('hour=' + hours[2]) / PART)
    auto(w)
    assert w.runs()[-1]['reason'] == 'the kept part live/hour=%s/%s differs from its sha256 in the receipt' % (hours[2], PART)
    auto(w)
    assert w.done() == hours[1:4]


def test_x_kept_hour_is_used_with_its_receipt_when_the_drive_is_away(tmp_path):
    W.quiet_clock()
    hours = [W.ago(k) for k in (10, 9, 8, 7)]
    w = W.World(tmp_path / 'w', hours)
    w.archive(*hours)
    w.drop_live(*hours[:3])
    auto(w)
    shutil.rmtree(w.tars)
    auto(w)
    assert [(r['hour'], r['result'], r['source'], r['parts_unchecked']) for r in w.runs()] == [(hours[1], 'DONE', 'tar', 0), (hours[2], 'DONE', 'mixed', 1)]
    assert w.runs()[1]['tar_files'] == ','.join(hours[1:3])


def test_x_the_twin_gets_the_view_and_its_own_folders(tmp_path):
    w = P.world(tmp_path)
    seen = tmp_path / 'seen.txt'
    twin = W.planted_twin(tmp_path / 'twin', 'open(%r, "w").write(repr((root, out_root, stream, H, rest, sorted(os.listdir(root + "/live")))))' % str(seen))
    P.run(w, twin=twin)
    root, made, stream, hour, rest, view = ast.literal_eval(seen.read_text())
    run = os.path.dirname(root)
    assert re.fullmatch(r'run_\d{8}T\d{6}Z_%d' % os.getpid(), os.path.basename(run)) and os.path.dirname(run) == str(w.work)
    assert (root, made, stream, hour) == (run + '/view', run + '/twin', 'openInterest', H)
    assert rest == ('{"avail": "v17_3"}', 'TESTCODE', run + '/spill')
    assert view == ['hour=' + h for h in (BEFORE, H, AFTER)]


def test_x_failed_hour_goes_last_until_one_of_its_tars_changes(tmp_path):
    W.quiet_clock()
    hours = [W.ago(k) for k in (14, 13, 12, 10, 9, 8)]
    one, two = hours[1], hours[4]
    w = W.World(tmp_path / 'w', hours, seal=[one, two])
    W.flip(w.root / 'sealed' / w.manifest(one)[0][3])
    auto(w)
    w.archive(hours[2])
    ahead = w.runs()[0]['run_utc_s'] + 1000
    os.utime(w.tar_path(hours[2]), (ahead, ahead))
    auto(w)
    os.utime(w.tar_path(hours[2]), (1000, 1000))
    auto(w)
    assert [(r['hour'], r['result']) for r in w.runs()] == [(one, 'FAILED'), (one, 'FAILED'), (two, 'DONE')]


# ---------------------------------------------------------------- the small rules at their edges
def test_x_rules_at_their_edges():
    start = rules.start_s(H)
    assert start == W.start_ns(H) // W.SEC
    leaves = start + 4 * 3600
    assert [rules.leaves_soon(H, 3, leaves - s) for s in (0, 1, 3600, 3601)] == [False, True, True, False]
    assert [rules.behind([AFTER, H], start + 3600 + s) for s in (7200, 7201)] == [0, 2]
    assert rules.behind([], start) == 0
    assert rules.back_hours(start + 5, 2) == ['2026030508', BEFORE]
    assert rules.trio('2026030100') == ['2026022823', '2026030100', '2026030101']
    assert [rules.open_word(H, tars) for tars in ([], [AFTER], ['2026030512'], [BEFORE, '2026030513'], [H, '2026030513'])] == [
        'ARCHIVE_NOT_READY', 'ARCHIVE_NOT_READY', 'NO_LIVE_PARTS', 'NO_LIVE_PARTS', 'ARCHIVE_NOT_READY']
    assert rules.order(list('abcdef'), {'d', 'e', 'f'}, {'a': 9, 'b': 5, 'f': 5}) == ['e', 'd', 'c', 'b', 'f', 'a']


def test_x_archive_and_receipt(tmp_path):
    for name in (TAR, TAR + '.zst', 'feed_v2_hour=2026030511.tar.zst', 'x' + TAR, TAR + '.part', TAR + '.zst.sha256.tsv'):
        (tmp_path / name).write_bytes(b'x')
    receipt = tmp_path / (TAR + '.sha256.tsv')
    receipt.write_text('# head\na\t5\tabc\nb\t6\tdef\n# tar_sha256\tx\n')
    os.utime(tmp_path / TAR, (777, 777))
    found = inputs.Archive(str(tmp_path))
    assert found.tars == {H: str(tmp_path / TAR), AFTER: str(tmp_path / 'feed_v2_hour=2026030511.tar.zst')}
    assert found.receipts == {H: str(receipt)}
    assert found.receipt(H) == {'a': (5, 'abc'), 'b': (6, 'def')} and found.receipt(AFTER) is None
    assert (found.changed_s(H), found.changed_s(BEFORE)) == (777, 0)
    receipt.write_text('# head\na\t5\tabc\n')
    assert inputs.read_receipt(str(receipt)) is None and inputs.read_receipt(str(tmp_path / 'none')) is None


def test_x_key_counts_take_an_empty_cell_as_its_own_value(tmp_path):
    def table(name, rows):
        schema = pa.schema([('s', pa.string()), ('n', pa.int64()), ('other', pa.int64())])
        pq.write_table(pa.Table.from_pylist([dict(zip(schema.names, r, strict=True)) for r in rows], schema=schema), tmp_path / name)
        return str(tmp_path / name)
    signed = table('signed', [('a', 1, 1), ('a', 1, 2), ('', 0, 3), (None, 0, 4), ('', None, 5), ('gone', 7, 6)])
    made = table('made', [('a', 1, 1), ('', 0, 1), (None, 0, 1), ('', None, 1), ('new', 1, 1), ('new', 2, 1)])
    assert inputs.key_counts(signed, made, ['s', 'n']) == (5, 6, 1, 2)


def test_x_lists_read_whole_lines_only(tmp_path):
    path = tmp_path / 'f.tsv'
    path.write_text('a\tb\n1\t2\n3\n4\t\n5\t6\t7\n')
    assert inputs.read_lines(str(path), 2) == [['1', '2'], ['4', '']] and inputs.read_lines(str(tmp_path / 'none'), 2) == []


def test_x_store_files(tmp_path):
    """rows after a line without an end, zstd run files, the refused list by name, bytes and time, the last failure of each hour"""
    out = tmp_path / 'out'
    lists = inputs.Lists(str(tmp_path / 'record'), str(out))
    s = store.Store(str(out), lists, 1_772_704_800.9)                       # 2026-03-05 10:00:00 UTC
    signed = base.Signed('trade', H, 'main', 'day=20260305/trade/hour=10.parquet', 'abcd', '')
    index = out / 'day=20260305' / 'AVAIL.tsv'
    index.parent.mkdir(parents=True)
    index.write_text('\t'.join(W.HEAD))
    assert not lists.has_row(signed, with_data=False)
    s.add_row(signed, ('-', '-', 0, '-', '-', '-', '-'), 'CODE', ' NOTE')
    line = '\t'.join(['trade', H, 'main', '-', '-', '0', '-', '-', '-', '-', signed.file, 'abcd', 'CODE', '2026-03-05T10:00:00Z NOTE'])
    assert index.read_text() == '\t'.join(W.HEAD) + '\n' + line + '\n'
    assert lists.has_row(signed, with_data=False) and not lists.has_row(signed, with_data=True)
    assert os.listdir(index.parent) == ['AVAIL.tsv']

    s.run_rows([{'hour': H, 'result': 'FAILED'}, {'hour': AFTER, 'result': 'REFUSED_TAR'}, {'hour': BEFORE, 'result': 'DONE'}])
    s.write_runs()
    s.write_runs()
    assert os.listdir(out / 'RUNS') == ['day=20260305.parquet']
    with pq.ParquetFile(out / 'RUNS' / 'day=20260305.parquet') as f:
        assert f.metadata.num_rows == 3 and f.metadata.row_group(0).column(0).compression == 'ZSTD'
    assert s.failed_hours(1_772_704_800) == {H: 1_772_704_800, AFTER: 1_772_704_800} and s.failed_hours(1_772_704_800 + 86400) == {}

    tar = tmp_path / TAR
    tar.write_bytes(b'12345')
    os.utime(tar, (500, 500))
    s.mark_tar(str(tar), 'm')
    assert store.Store(str(out), lists, 5).passed_over({H: str(tar)}) == {H: 'm'}
    assert 'REFUSED.parquet' in os.listdir(out)
    assert store.read_rows(str(out / 'REFUSED.parquet'), ['tar', 'bytes', 'modified_s', 'member', 'refused_utc_s']) == [
        {'tar': TAR, 'bytes': 5, 'modified_s': 500, 'member': 'm', 'refused_utc_s': 1_772_704_800}]
    os.utime(tar, (501, 501))
    assert s.passed_over({H: str(tar)}) == {}
    s.mark_tar(str(tar), None)
    assert s.refused == [] and pq.ParquetFile(out / 'REFUSED.parquet').schema_arrow.field('bytes').type == pa.int64()


def test_x_names_of_parts(tmp_path):
    """role B and every run number; another stream that begins the same is not taken"""
    assert parts.log_of('trade.b.r12.arrow') == 'trade.b.r12.fsync.tsv'
    folder = tmp_path / 'live' / ('hour=' + H)
    folder.mkdir(parents=True)
    mine = {'trade.r1.arrow', 'trade.r1.fsync.tsv', 'trade.b.r12.arrow'}
    for name in mine | {'tradeX.r1.arrow', 'trade.c.r1.arrow', 'trade.r1.arrow.part', 'trade.rx.arrow'}:
        (folder / name).write_bytes(b'')
    p = parts.Parts(str(tmp_path), None, str(tmp_path / 'work'), None, None, {})
    assert p.names_in(p.live, H, 'trade') == mine and p.names_in(p.live, AFTER, 'trade') == set()
