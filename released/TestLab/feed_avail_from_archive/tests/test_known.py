"""Known answers on planted hours in the real layout (faa_world). The id after each test name is the requirement of ARCHITECTURE.md 3.1."""
import os
import subprocess
import sys
import time

import faa_world as W
import feed_avail_from_archive as tool
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

H = '2026030510'
BEFORE, AFTER = '2026030509', '2026030511'
LATER = '2026030512'
RUN_COLUMNS = {'run_utc_s': 'int64', 'stream': 'string', 'hour': 'string', 'source': 'string', 'result': 'string', 'reason': 'string', 'tar_files': 'string',
               'tar_bytes_read': 'int64', 'rows': 'int64', 'keys_missing': 'int64', 'keys_extra': 'int64', 'seconds_parts': 'double',
               'seconds_compute': 'double', 'peak_memory_bytes': 'int64', 'hours_behind': 'int64', 'code_sha16': 'string', 'parts_unchecked': 'int64'}


def world(tmp_path, streams=('openInterest',), **more):
    return W.World(tmp_path / 'w', [BEFORE, H, AFTER], streams, **more)


def present_edition(w, out):
    """the released edition on the same record (it is what the new one must equal)"""
    p = subprocess.run([sys.executable, '-B', str(W.PRESENT), '--root', str(w.root), '--out', str(out), '--hours', H, '--streams', ','.join(w.streams),
                        '--max-load', '1e9', '--code-sha16', 'OLD'], capture_output=True, text=True, check=False)
    assert p.returncode == 0 and 'FAILED' not in p.stdout, p.stdout + p.stderr


def plain(rows):
    """the rows without the two columns that may differ (answers.toml output_row)"""
    return [{k: v for k, v in r.items() if k not in ('code_sha16', 'written_utc')} for r in rows]


def made(w, *extra, held=False, hours=(H,)):
    code, said = W.call(w.argv(*extra, hours=list(hours), held=held))
    assert code == 0, said
    return said


def test_known_live_hour_equals_the_present_edition_f6(tmp_path):
    """ASK Example 1: five rows with data from the live parts, the bytes of the present edition, the late file too"""
    w = world(tmp_path, W.FIVE, late=(H,))
    old = tmp_path / 'old'
    present_edition(w, old)
    said = made(w)
    rows = w.rows()
    assert [r['stream'] for r in rows if r['kind'] == 'main'] == list(W.FIVE)
    assert [r['stream'] for r in rows if r['kind'] == 'late'] == list(W.FIVE)
    files = sorted(str(p.relative_to(old)) for p in old.rglob('*.parquet'))
    assert len(files) == 10
    assert sorted(str(p.relative_to(w.out)) for p in (w.out / 'day=20260305').rglob('*.parquet')) == files
    for name in files:
        assert (w.out / name).read_bytes() == (old / name).read_bytes(), name
    lines = [dict(zip(W.HEAD, line.split('\t'), strict=True)) for line in (old / 'day=20260305/AVAIL.tsv').read_text().splitlines()[1:]]
    by_name = {r['signed_file']: r for r in plain(lines)}
    assert {r['signed_file']: r for r in plain(rows)} == by_name
    assert {r['code_sha16'] for r in rows} == {'TESTCODE'}
    assert {(r['source'], r['result'], r['reason'], r['parts_unchecked']) for r in w.runs()} == {('live', 'DONE', '', 3)}
    assert W.sha(W.TWIN / 'feed_v16_seal.py')[:16] in said


def test_known_hour_back_from_the_tar(tmp_path):
    """ASK Example 2: NO_LIVE_PARTS rows, no live parts, the tars there: rows with data added after the old lines, which stay (ruling 1 point 1)"""
    w = world(tmp_path, W.FIVE)
    w.archive(BEFORE, H, AFTER)
    w.drop_live(BEFORE, H, AFTER)
    w.no_parts_rows(H)
    index = w.out / 'day=20260305/AVAIL.tsv'
    old = index.read_text()
    made(w)
    assert index.read_text().startswith(old)
    rows = w.rows()
    assert [r['file'] for r in rows[:5]] == ['-'] * 5 and len(rows) == 10
    assert [r['stream'] for r in rows[5:]] == list(W.FIVE)
    for r in rows[5:]:
        assert r['file'] == 'day=20260305/%s/hour=10.avail.parquet' % r['stream']
        assert (r['keys_missing'], r['keys_extra'], r['rows']) == ('0', '0', r['keys_signed'])
        assert r['keys_avail'] == r['keys_signed'] == '16'
        assert r['sha16'] == W.sha(w.out / r['file'])[:16]
        assert r['signed_file'] == 'day=20260305/%s/hour=10.parquet' % r['stream']
        assert r['signed_sha16'] == W.sha(w.root / 'sealed' / r['signed_file'])[:16]
        time.strptime(r['written_utc'], '%Y-%m-%dT%H:%M:%SZ')


def test_known_side_file_layout_and_folder_listing(tmp_path):
    """Output unchanged: key columns and six clock columns, int64 ns and text; the folder holds the named files and nothing else (names by case too)"""
    w = world(tmp_path)
    made(w)
    table = w.side(w.rows()[0])
    assert [(f.name, str(f.type)) for f in table.schema] == [
        ('symbol', 'string'), ('time', 'int64'), ('first_declared_ns', 'int64'), ('feed_known_ns', 'int64'), ('role_first_declared', 'string'),
        ('min_recv_wall_ns_audit', 'int64'), ('role_first_received_audit', 'string'), ('audit_known_ns', 'int64')]
    today = time.strftime('%Y%m%d', time.gmtime())
    names = sorted(str(p.relative_to(w.out)) for p in w.out.rglob('*') if p.is_file() and 'lock' not in p.name.lower())
    assert names == ['RUNS/day=%s.parquet' % today, 'day=20260305/AVAIL.tsv', 'day=20260305/openInterest/hour=10.avail.parquet']


def test_known_clocks_worked_by_hand(tmp_path):
    """the fsync line that declared the batch is the known time: 500 s, 1500 s and 3002 s into the hour by the plan of hour_batches"""
    w = world(tmp_path)
    w.archive(BEFORE, H, AFTER)
    w.drop_live(BEFORE, H, AFTER)
    made(w)
    got = W.clocks(w.side(w.rows()[0]), 'openInterest')
    at = W.start_ns(H)
    assert got[('BTCUSDT', at // 1_000_000 + 5000)] == (at + 500 * W.SEC, at + 500 * W.SEC, 'A', at + 5 * W.SEC + W.SEC // 4, 'A', at + 500 * W.SEC)
    assert got[('ETHUSDT', at // 1_000_000 + 1_205_000)][0] == at + 1500 * W.SEC
    assert got[('BTCUSDT', at // 1_000_000 + 3_000_000)][0] == at + 3002 * W.SEC
    seam = at + 3600 * W.SEC
    assert got[('BTCUSDT', seam // 1_000_000 - 100)][0] == seam + 500 * W.SEC           # received in the next hour, inside the grace
    assert len(got) == 16


def test_known_row_never_declared_has_null_clocks(tmp_path):
    """5.4: a batch written but never declared keeps null clocks, never a filled time"""
    w = world(tmp_path, ('trade',))
    made(w)
    table = w.side(w.rows()[0])
    assert table.num_rows == 16 and table.column('first_declared_ns').null_count == 1
    assert table.column('feed_known_ns').null_count == 1 and table.column('min_recv_wall_ns_audit').null_count == 0


def test_known_live_held_tar_and_zst_give_the_same_f2_f4_f6(tmp_path):
    """an hour read every way is the same: side-file bytes and rows"""
    streams = ('trade', 'openInterest')
    results = {}
    for way in ('live', 'held', 'tar', 'zst', 'mixed'):
        w = world(tmp_path / way, streams, late=(H,))
        w.archive(BEFORE, H, AFTER, zst=way == 'zst')
        if way == 'held':
            w.hold(BEFORE, H, AFTER)
        if way == 'mixed':
            w.hold(BEFORE)
            w.drop_live(BEFORE, AFTER)
        elif way != 'live':
            w.drop_live(BEFORE, H, AFTER)
        made(w, held=way in ('held', 'mixed'))
        assert {(r['source'], r['result'], r['parts_unchecked']) for r in w.runs()} == {({'zst': 'tar'}.get(way, way), 'DONE', 0)}
        results[way] = (plain(w.rows()), [(w.out / r['file']).read_bytes() for r in w.rows()])
        assert len(results[way][1]) == 4
    for way in ('held', 'tar', 'zst', 'mixed'):
        assert results[way] == results['live'], way


def test_known_live_goes_before_held_f2(tmp_path):
    """ruling 1 point 6: live parts first, then the held folder"""
    w = world(tmp_path)
    w.archive(BEFORE, H, AFTER)
    w.hold(BEFORE, H, AFTER)
    made(w, held=True)
    assert [r['source'] for r in w.runs()] == ['live']


def test_known_run_record_f16(tmp_path):
    """RUNS: the columns of answers.toml with parts_unchecked (ARCHITECTURE 7.4), one row per stream-hour, later runs added"""
    w = world(tmp_path, ('trade', 'openInterest'))
    w.archive(BEFORE, H, AFTER)
    w.drop_live(BEFORE, H, AFTER)
    begin = int(time.time())
    made(w)
    path = next((w.out / 'RUNS').glob('*.parquet'))
    schema = pq.ParquetFile(path).schema_arrow
    assert {f.name: str(f.type).replace('large_', '') for f in schema} == RUN_COLUMNS
    rows = w.runs()
    assert [(r['stream'], r['hour'], r['result'], r['rows'], r['keys_missing'], r['keys_extra'], r['code_sha16']) for r in rows] == [
        ('trade', H, 'DONE', 16, 0, 0, 'TESTCODE'), ('openInterest', H, 'DONE', 16, 0, 0, 'TESTCODE')]
    for r in rows:
        assert begin <= r['run_utc_s'] <= time.time()
        assert r['peak_memory_bytes'] > 1_000_000 and r['seconds_parts'] >= 0 and r['seconds_compute'] > 0
    assert all('feed_v2_hour=%s.tar' % h in ' '.join(r['tar_files'] for r in rows) for h in (BEFORE, H, AFTER))
    assert max(r['tar_bytes_read'] for r in rows) > 0
    made(w)
    after = w.runs()
    assert after[:2] == rows and len(after) == 3
    assert (after[2]['stream'], after[2]['hour'], after[2]['result'], after[2]['source']) == ('', '', 'NOTHING_MISSING', 'none')


def test_known_second_run_touches_nothing_f7(tmp_path):
    """a row with data and its file are never made again"""
    w = world(tmp_path, late=(H,))
    made(w)
    before = W.snapshot(w.out / 'day=20260305')
    assert len(before) == 3
    made(w)
    assert W.snapshot(w.out / 'day=20260305') == before


def test_known_hour_at_midnight_belongs_to_the_day_in_its_name(tmp_path):
    """hour 00 goes to the day that starts there; its late row of hour 23 goes to the day before"""
    hours = ['2026030423', '2026030500', '2026030501']
    w = W.World(tmp_path / 'w', hours, late=('2026030500',))
    w.archive(*hours)
    w.drop_live(*hours)
    made(w, hours=('2026030500',))
    assert [(r['hour'], r['kind'], r['file']) for r in w.rows('20260305')] == [('2026030500', 'main', 'day=20260305/openInterest/hour=00.avail.parquet')]
    assert [(r['hour'], r['kind'], r['file']) for r in w.rows('20260304')] == [
        ('2026030423', 'late', 'day=20260304/openInterest/hour=23.avail.late_by_2026030500.parquet')]


def test_known_named_hours_in_the_order_given(tmp_path):
    """--hours: the order given, not cut by --max-hours (7.1)"""
    hours = [W.add(H, n) for n in range(-1, 4)]
    w = W.World(tmp_path / 'w', hours)
    made(w, '--max-hours', 1, hours=(hours[3], hours[1], hours[2]))
    assert [r['hour'] for r in w.rows()] == [hours[3], hours[1], hours[2]]


def auto(w, *extra):
    code, said = W.call(w.argv(*extra))
    assert code == 0, said
    return said


def test_known_auto_wants_hours_without_data_for_the_main_file_f1(tmp_path):
    """a NO_LIVE_PARTS row and a late row alone are not done; a full hour and an unsealed hour are not wanted"""
    W.quiet_clock()
    hours = [W.ago(k) for k in range(10, 3, -1)]
    w = W.World(tmp_path / 'w', hours, seal=hours[1:5])
    w.no_parts_rows(hours[1])
    late = ['openInterest', hours[2], 'late', 'day=x/f.parquet', 'x', '1', '1', '1', '0', '0', 'day=x/late', 'x', 'OLD', '2026-12-12T00:00:00Z']
    (w.out / ('day=' + hours[2][:8])).mkdir(parents=True, exist_ok=True)
    index = w.out / ('day=' + hours[2][:8]) / 'AVAIL.tsv'
    index.write_text((index.read_text() if index.exists() else '\t'.join(W.HEAD) + '\n') + '\t'.join(late) + '\n')
    made(w, hours=(hours[3],))
    (w.root / 'sealed' / ('day=' + hours[4][:8]) / ('SEALED_%s.ok' % hours[4])).unlink()
    auto(w, '--max-hours', 9, '--live-keep-hours', 30)
    assert w.done() == [hours[3], hours[1], hours[2]]


def test_known_auto_makes_one_hour_the_oldest_first_f9(tmp_path):
    """one hour a run, oldest first, --max-hours raises it, --back-hours bounds it (parts kept 30 hours, so none is about to leave)"""
    W.quiet_clock()
    hours = [W.ago(k) for k in range(13, 5, -1)]
    old, *rest = hours[1], hours[4], hours[5], hours[6]                    # 12, then 9, 8 and 7 hours ago
    w = W.World(tmp_path / 'w', hours, seal=[old, *rest])
    auto(w, '--back-hours', 10, '--live-keep-hours', 30)
    assert w.done() == [rest[0]]
    auto(w, '--live-keep-hours', 30)
    assert w.done() == [rest[0], old]
    auto(w, '--max-hours', 2, '--live-keep-hours', 30)
    assert w.done() == [rest[0], old, rest[1], rest[2]]


def test_known_hour_about_to_leave_the_mac_goes_first_f9(tmp_path):
    """live parts stay 3 hours: the hour that ended 2 to 3 hours ago leaves within the next 3600 s, so it goes before an older one"""
    W.quiet_clock()
    hours = [W.ago(k) for k in (9, 8, 7, 4, 3, 2, 1)]
    w = W.World(tmp_path / 'w', hours, seal=[hours[1], hours[4], hours[5]])
    auto(w)
    assert w.done() == [hours[4]]
    auto(w)
    assert w.done() == [hours[4], hours[1]]


def test_known_live_keep_hours_moves_the_line_f9(tmp_path):
    """with parts kept 30 hours nothing leaves within the hour: the oldest goes first"""
    W.quiet_clock()
    hours = [W.ago(k) for k in (9, 8, 7, 4, 3, 2)]
    w = W.World(tmp_path / 'w', hours, seal=[hours[1], hours[4]])
    auto(w, '--live-keep-hours', 30)
    assert [r['hour'] for r in w.data_rows()] == [hours[1]]


@pytest.mark.parametrize(('k', 'behind'), [(3, True), (2, False)])
def test_known_behind_line_f14(tmp_path, k, behind):
    """7200 s: the hour that ended 2 to 3 hours ago is over, the one that ended 1 to 2 hours ago is not"""
    W.quiet_clock()
    hours = [W.ago(n) for n in (k + 1, k, k - 1)]
    w = W.World(tmp_path / 'w', hours)
    lines = [line for line in auto(w).splitlines() if line.startswith('BEHIND')]
    if behind:
        assert len(lines) == 1 and lines[0].startswith('BEHIND 1 hours') and hours[1] in lines[0]
        assert [r['hours_behind'] for r in w.runs()] == [1]
    else:
        assert lines == []


def test_known_behind_counts_open_hours_too_f14(tmp_path):
    """n is every wanted hour, those with no parts included, and the oldest is named"""
    W.quiet_clock()
    hours = [W.ago(k) for k in range(11, 5, -1)]
    w = W.World(tmp_path / 'w', hours)
    w.drop_live(*hours)
    lines = [line for line in auto(w).splitlines() if line.startswith('BEHIND')]
    assert len(lines) == 1 and lines[0].startswith('BEHIND 4 hours') and hours[1] in lines[0]


def test_known_unpacked_hours_are_kept_for_the_next_wanted_hour_f18(tmp_path):
    """two hours in a row: the shared tars are read once, also between runs; kept hours go when no hour needs them"""
    W.quiet_clock()
    hours = [W.ago(k) for k in (10, 9, 8, 7)]
    w = W.World(tmp_path / 'w', hours)
    w.archive(*hours)
    w.drop_live(*hours)
    auto(w)
    assert [r['hour'] for r in w.data_rows()] == [hours[1]]
    assert w.kept() == ['hour=' + hours[1], 'hour=' + hours[2]]
    assert w.work_left() == []
    for shared in hours[1:3]:
        w.tar_path(shared).write_bytes(b'')                     # a second read of a shared tar could not succeed
    auto(w)
    assert [r['hour'] for r in w.data_rows()] == [hours[1], hours[2]]
    assert w.kept() == [] and w.work_left() == []
    assert {r['source'] for r in w.runs()} == {'tar'}


def test_known_kept_hour_nobody_needs_is_cleared_at_the_start_f18(tmp_path):
    """a kept hour the first wanted hour does not read goes, and so does the folder of a dead run"""
    w = world(tmp_path)
    made(w)
    for name in ('kept/hour=2020010100', 'run_20200101T000000Z_1/view/live'):
        (w.work / name).mkdir(parents=True)
        (w.work / name / 'old.arrow').write_bytes(b'old')
    made(w)
    assert w.kept() == [] and [p.name for p in w.work.iterdir() if p.name.startswith('run_')] == []


def test_known_load_is_never_read_f13(tmp_path, monkeypatch):
    """a run with the load above 100 neither pauses nor fails, and never asks"""
    asked = []

    def load():
        asked.append(1)
        return (150.0, 150.0, 150.0)

    def no_sleep(seconds):
        raise AssertionError('the tool waited %s s' % seconds)
    w = world(tmp_path)
    monkeypatch.setattr(os, 'getloadavg', load)
    monkeypatch.setattr(time, 'sleep', no_sleep)
    made(w)
    assert len(w.data_rows()) == 1 and asked == []
    assert 'getloadavg' not in ''.join(p.read_text() for p in W.TOOL.parent.glob('*.py'))


def test_known_sources_are_only_read(tmp_path):
    """live, held, sealed and the archive are unchanged by runs that read each of them"""
    w = world(tmp_path)
    w.archive(BEFORE, H, AFTER)
    w.hold(H)
    w.drop_live(H, AFTER)
    before = W.snapshot(w.root, w.tars, w.held)
    made(w, held=True)
    assert [r['source'] for r in w.runs()] == ['mixed']
    assert W.snapshot(w.root, w.tars, w.held) == before


def test_known_command_line_exit_codes(tmp_path):
    """the one command of 7.1 as its own process: 0 and the same file as in this process"""
    w = world(tmp_path)
    code, said = W.spawn(w.argv(hours=[H]))
    assert code == 0, said
    assert len(w.data_rows()) == 1
    assert pa.types.is_int64(w.side(w.rows()[0]).schema.field('feed_known_ns').type)
    assert tool
