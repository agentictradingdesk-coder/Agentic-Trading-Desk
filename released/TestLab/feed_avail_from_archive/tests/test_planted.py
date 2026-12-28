"""Planted faults: what the tool must refuse, flag or survive (ARCHITECTURE.md 3.1, 5.4, 6.5; rulings 1 and 2)."""
import shutil
import time

import faa_world as W
import feed_avail_from_archive as tool
import pytest

assert tool
H = '2026030510'
BEFORE, AFTER, TWO_ON = '2026030509', '2026030511', '2026030512'
PART = 'openInterest.r1.arrow'
LOG = 'openInterest.r1.fsync.tsv'


def world(tmp_path, streams=('openInterest',), **more):
    return W.World(tmp_path / 'w', [BEFORE, H, AFTER, TWO_ON], streams, seal=[H], **more)


def run(w, *extra, hours=(H,), held=False, **change):
    code, said = W.call(w.argv(*extra, hours=list(hours), held=held, **change))
    assert code == 0, said
    return said


def results(w):
    return [(r['stream'], r['hour'], r['result']) for r in w.runs()]


def open_hour(w, said, word, part_hour):
    """the hour stayed open with this word and the missing part's hour in the reason"""
    assert w.data_rows() == []
    last = w.runs()[-1]
    assert (last['hour'], last['result']) == (H, word)
    assert part_hour in last['reason'] and 'openInterest' in last['reason']
    assert word in said


# ---------------------------------------------------------------- parts that are nowhere (F3, F17)
def test_planted_drive_away_is_archive_not_ready(tmp_path):
    w = world(tmp_path)
    w.drop_live(BEFORE, H, AFTER)
    shutil.rmtree(w.tars)
    open_hour(w, run(w), 'ARCHIVE_NOT_READY', '20260305')               # all three hours are gone: any of them may be named
    assert w.rows() == []


def test_planted_empty_archive_folder_is_archive_not_ready(tmp_path):
    w = world(tmp_path)
    w.drop_live(H)
    said = run(w)
    open_hour(w, said, 'ARCHIVE_NOT_READY', H)
    assert w.rows() == [] and not [line for line in said.splitlines() if line.startswith('RED')]


def test_planted_tar_without_receipt_is_archive_not_ready(tmp_path):
    w = world(tmp_path)
    w.archive(BEFORE, H, AFTER, TWO_ON)
    w.receipt_path(H).unlink()
    w.drop_live(H)
    open_hour(w, run(w), 'ARCHIVE_NOT_READY', H)
    assert w.rows() == []


def test_planted_tar_of_the_next_hour_alone_is_not_enough(tmp_path):
    """ruling 2 point 3: the archive job can work one pair out of order, so only a tar two hours later proves the tar does not exist"""
    w = world(tmp_path)
    w.archive(BEFORE, AFTER)
    w.drop_live(H)
    open_hour(w, run(w), 'ARCHIVE_NOT_READY', H)
    assert w.rows() == []


def test_planted_missing_tar_with_one_two_hours_later_is_red(tmp_path):
    """NO_LIVE_PARTS: a RED line and one row in the old format, not repeated by later runs, and the hour is done once the tar comes"""
    w = world(tmp_path)
    w.archive(H)
    tar, receipt = w.tar_path(H).read_bytes(), w.receipt_path(H).read_bytes()
    w.archive(TWO_ON)
    w.tar_path(H).unlink()
    w.receipt_path(H).unlink()
    w.drop_live(H)
    for _ in range(3):
        said = run(w)
        open_hour(w, said, 'NO_LIVE_PARTS', H)
        assert [line for line in said.splitlines() if line.startswith('RED') and 'NO_LIVE_PARTS' in line]
    rows = w.rows()
    assert len(rows) == 1
    signed = w.manifest(H)[0]
    assert list(rows[0].values())[:13] == ['openInterest', H, 'main', '-', '-', '0', '-', '-', '-', '-', signed[3], signed[4], 'TESTCODE']
    assert rows[0]['written_utc'].endswith('Z NO_LIVE_PARTS')
    w.tar_path(H).write_bytes(tar)
    w.receipt_path(H).write_bytes(receipt)
    run(w)
    assert len(w.data_rows(H)) == 1 and len(w.rows()) == 2


def test_planted_receipt_without_the_stream_is_red(tmp_path):
    w = world(tmp_path, ('trade', 'openInterest'))
    w.archive(H, skip_receipt=(PART, LOG), skip_tar=(PART, LOG))
    w.drop_live(H)
    said = run(w)
    assert [line for line in said.splitlines() if line.startswith('RED') and 'openInterest' in line]
    assert ('openInterest', H, 'NO_LIVE_PARTS') in results(w)
    assert [r['written_utc'][-13:] for r in w.rows() if r['stream'] == 'openInterest'] == ['NO_LIVE_PARTS']


@pytest.mark.parametrize('gone', [BEFORE, AFTER])
def test_planted_missing_neighbour_hour_keeps_the_hour_open(tmp_path, gone):
    """the twin needs H-1 and H+1: without one the times could be wrong without a word"""
    w = world(tmp_path)
    w.drop_live(gone)
    open_hour(w, run(w), 'ARCHIVE_NOT_READY', gone)


def test_planted_open_hour_does_not_use_up_the_run(tmp_path):
    """F9: the oldest hour is open, the run makes the next; the drive comes back and the old hour is made"""
    W.quiet_clock()
    hours = [W.ago(k) for k in (14, 13, 12, 9, 8, 7)]
    w = W.World(tmp_path / 'w', hours, seal=[hours[1], hours[4]])
    w.archive(*hours[:3])
    w.drop_live(*hours[:3])
    away = w.tars.rename(w.tmp / 'away')
    assert W.call(w.argv())[0] == 0
    assert w.done() == [hours[4]]
    assert ('openInterest', hours[1], 'ARCHIVE_NOT_READY') in results(w)
    away.rename(w.tars)
    assert W.call(w.argv())[0] == 0
    assert w.done() == [hours[4], hours[1]]


# ---------------------------------------------------------------- tars that fail (F5, F10)
BROKEN = {'changed part': {'changed': PART}, 'changed log': {'changed': LOG}, 'missing in tar': {'skip_tar': (LOG,)}, 'missing in receipt': {'skip_receipt': (LOG,)}}


@pytest.mark.parametrize('fault', [*BROKEN, 'cut', 'swapped'])
def test_planted_broken_tar_is_refused_and_the_next_hour_goes_on(tmp_path, fault):
    """ASK Example 3: refused with the file's name, no row with data, the next hour is made"""
    hours = [W.add(H, n) for n in range(6)]
    w = W.World(tmp_path / 'w', hours, seal=[hours[1], hours[4]])
    w.archive(hours[1], **BROKEN.get(fault, {}))
    if fault == 'cut':
        w.tar_path(hours[1]).write_bytes(w.tar_path(hours[1]).read_bytes()[:1500])
    if fault == 'swapped':                                       # the right sha256 stands on another member's line
        lines = w.receipt_path(hours[1]).read_text().splitlines()
        one, two = lines[1].split('\t'), lines[2].split('\t')
        lines[1], lines[2] = '\t'.join([one[0], one[1], two[2]]), '\t'.join([two[0], two[1], one[2]])
        w.receipt_path(hours[1]).write_text('\n'.join(lines) + '\n')
    w.drop_live(hours[1])
    said = run(w, hours=(hours[1], hours[4]))
    assert results(w) == [('openInterest', hours[1], 'REFUSED_TAR'), ('openInterest', hours[4], 'DONE')]
    named = {'changed part': PART, 'changed log': LOG, 'missing in tar': LOG, 'missing in receipt': LOG}.get(fault, 'openInterest')
    assert named in w.runs()[0]['reason'] and 'REFUSED_TAR' in said
    assert [r['hour'] for r in w.rows()] == [hours[4]]
    refused = w.refused()
    assert len(refused) == 1 and set(refused[0]) == {'tar', 'bytes', 'modified_s', 'member', 'refused_utc_s'}
    assert w.tar_path(hours[1]).name in refused[0]['tar'] and named in refused[0]['member']
    stat = w.tar_path(hours[1]).stat()
    assert (refused[0]['bytes'], refused[0]['modified_s']) == (stat.st_size, int(stat.st_mtime))
    assert w.work_left() == []


def test_planted_refused_tar_is_passed_over_until_it_changes_f10(tmp_path):
    W.quiet_clock()
    hours = [W.ago(k) for k in (9, 8, 7)]
    w = W.World(tmp_path / 'w', hours)
    w.archive(hours[1], changed=PART)
    broken = w.tar_path(hours[1]).stat()
    live = w.tmp / 'saved'
    shutil.move(w.live(hours[1]), live)
    for _ in range(2):
        assert W.call(w.argv())[0] == 0
        assert w.data_rows() == [] and len(w.refused()) == 1
    w.archive(hours[1], source=live)
    assert w.tar_path(hours[1]).stat().st_mtime_ns != broken.st_mtime_ns
    time.sleep(max(0.0, int(broken.st_mtime) + 1.05 - time.time()))
    w.tar_path(hours[1]).touch()
    assert W.call(w.argv())[0] == 0
    assert [r['hour'] for r in w.data_rows()] == [hours[1]]


def test_planted_member_name_that_leaves_its_folder_writes_nothing_outside(tmp_path):
    w = world(tmp_path)
    w.archive(H, extra=[('live/hour=%s/../../../../openInterest.r9.arrow' % H, b'evil')])
    w.drop_live(H)
    run(w)
    assert [p for p in tmp_path.rglob('openInterest.r9.arrow')] == []


# ---------------------------------------------------------------- live, held and kept parts that fail (F5)
@pytest.mark.parametrize('place', ['live', 'held'])
@pytest.mark.parametrize('name', [PART, LOG])
def test_planted_changed_part_is_an_error_and_not_replaced(tmp_path, place, name):
    """ruling 1 point 6: a part that fails its sha256 is an error, not a missing one, though a good tar is there"""
    w = world(tmp_path)
    w.archive(BEFORE, H, AFTER)
    if place == 'held':
        w.hold(H)
        w.drop_live(H)
        W.flip(w.held / 'live' / ('hour=' + H) / name)
    else:
        W.flip(w.live(H) / name)
    said = run(w, held=place == 'held')
    last = w.runs()[-1]
    assert last['result'] == 'FAILED' and name in last['reason'] and place in last['reason']
    assert w.rows() == [] and 'FAILED' in said


def test_planted_live_part_shorter_than_the_manifest_fails_without_a_receipt(tmp_path):
    """ruling 2 point 1: with no receipt the bytes the signed MANIFEST lists are the check"""
    w = world(tmp_path)
    path = w.live(H) / PART
    path.write_bytes(path.read_bytes()[:-8])
    run(w)
    assert w.runs()[-1]['result'] == 'FAILED' and PART in w.runs()[-1]['reason'] and w.rows() == []


def test_planted_live_parts_without_receipt_are_used_and_counted(tmp_path):
    """ruling 2 point 1: a live hour never waits for the drive; parts_unchecked counts the parts with no receipt"""
    w = world(tmp_path)
    w.archive(BEFORE)
    run(w)
    assert [(r['result'], r['source'], r['parts_unchecked']) for r in w.runs()] == [('DONE', 'live', 2)]
    shutil.rmtree(w.tars)
    w.out = w.tmp / 'second'
    run(w)
    assert [(r['result'], r['source'], r['parts_unchecked']) for r in w.runs()] == [('DONE', 'live', 3)]


def test_planted_held_part_without_receipt_is_not_used(tmp_path):
    """decisions.toml: a held part whose receipt cannot be read is not used"""
    w = world(tmp_path)
    w.hold(H)
    w.drop_live(H)
    run(w, held=True)
    assert w.runs()[-1]['result'] == 'ARCHIVE_NOT_READY' and w.rows() == []


def test_planted_part_of_the_second_recorder_missing_in_live_sends_the_hour_on(tmp_path):
    """complete = every member the receipt lists, role B too, though the MANIFEST names role A only"""
    w = world(tmp_path)
    W.write_part(w.live(H), 'openInterest', W.hour_batches('openInterest', H), role='b')
    w.archive(H)
    (w.live(H) / 'openInterest.b.r1.arrow').unlink()
    (w.live(H) / 'openInterest.b.r1.fsync.tsv').unlink()
    run(w)
    assert [(r['result'], r['source']) for r in w.runs()] == [('DONE', 'mixed')]


def test_planted_changed_kept_part_fails_f18(tmp_path):
    """a kept part is counted against its receipt again before it is read"""
    W.quiet_clock()
    hours = [W.ago(k) for k in (10, 9, 8, 7)]
    w = W.World(tmp_path / 'w', hours)
    w.archive(*hours)
    w.drop_live(*hours)
    assert W.call(w.argv())[0] == 0
    W.flip(w.work / 'kept' / ('hour=' + hours[2]) / PART)
    assert W.call(w.argv())[0] == 0
    last = [r for r in w.runs() if r['hour'] == hours[2]][-1]
    assert last['result'] == 'FAILED' and PART in last['reason']
    assert w.data_rows(hours[2]) == []


def test_planted_changed_signed_file_makes_no_row(tmp_path):
    """6.5: a signed file that differs from its sha16 gives no row with data"""
    w = world(tmp_path, ('trade', 'openInterest'))
    W.flip(w.root / 'sealed' / w.manifest(H)[0][3])
    run(w)
    assert results(w) == [('trade', H, 'FAILED'), ('openInterest', H, 'DONE')]
    assert [r['stream'] for r in w.rows()] == ['openInterest']


# ---------------------------------------------------------------- runs that break (F8, F11, F12)
def test_planted_fault_in_computing_leaves_the_other_streams_and_no_folder_f11(tmp_path):
    twin = W.planted_twin(tmp_path / 'twin', 'if stream == "trade": raise RuntimeError("planted fault")')
    w = world(tmp_path, ('trade', 'openInterest'))
    code, said = W.spawn(w.argv(hours=[H], twin=twin))
    assert code == 0, said
    assert results(w) == [('trade', H, 'FAILED'), ('openInterest', H, 'DONE')]
    assert 'planted fault' in w.runs()[0]['reason']
    assert [r['stream'] for r in w.rows()] == ['openInterest'] and w.work_left() == []


def test_planted_killed_run_is_finished_by_the_next_f8_f11(tmp_path):
    """killed in the second stream: the first keeps its row and file, the next run clears the folder and makes the rest"""
    twin = W.planted_twin(tmp_path / 'twin', 'if stream == "openInterest": os.kill(os.getpid(), signal.SIGKILL)')
    w = world(tmp_path, ('trade', 'openInterest'))
    code, _ = W.spawn(w.argv(hours=[H], twin=twin))
    assert code == -9
    assert [r['stream'] for r in w.rows()] == ['trade']
    first = W.snapshot(w.out / 'day=20260305/trade')
    assert len(first) == 1
    run(w)
    assert [r['stream'] for r in w.rows()] == ['trade', 'openInterest']
    assert W.snapshot(w.out / 'day=20260305/trade') == first
    assert [p.name for p in w.work.iterdir() if p.name.startswith('run_')] == []


def test_planted_side_file_without_a_row_is_made_again_f8(tmp_path):
    w = world(tmp_path)
    left = w.out / 'day=20260305/openInterest/hour=10.avail.parquet'
    left.parent.mkdir(parents=True)
    left.write_bytes(b'half a file')
    run(w)
    rows = w.rows()
    assert len(rows) == 1 and rows[0]['sha16'] == W.sha(left)[:16]
    assert W.clocks(w.side(rows[0]), 'openInterest') == W.recount(w, 'openInterest', H)
    assert [p.name for p in left.parent.iterdir()] == [left.name]


def test_planted_second_run_at_once_ends_with_3_f12(tmp_path):
    """one lock on --out and one on --work: the second run changes nothing"""
    here, go = tmp_path / 'here', tmp_path / 'go'
    twin = W.planted_twin(tmp_path / 'twin', 'open(%r, "w").close(); [time.sleep(0.05) for _ in range(1200) if not os.path.exists(%r)]' % (str(here), str(go)))
    w = world(tmp_path)
    first = W.start(w.argv(hours=[H], twin=twin))
    try:
        until = time.time() + 60
        while not here.exists() and time.time() < until:
            time.sleep(0.05)
        assert here.exists()
        before = W.snapshot(w.out, w.work)
        for change in ({}, {'out': w.tmp / 'other_out'}, {'work': w.tmp / 'other_work'}):
            code, said = W.call(w.argv(hours=[H], **change))
            assert code == 3 and said.strip() != ''
        assert W.snapshot(w.out, w.work) == before
        assert not list((w.tmp / 'other_out').rglob('*.parquet'))
    finally:
        go.touch()
        said, _ = first.communicate(timeout=60)
    assert first.returncode == 0, said
    assert len(w.data_rows()) == 1


def test_planted_slow_stream_stops_new_streams_after_max_seconds(tmp_path):
    """--max-seconds stops new streams, not a running one; the next run does the rest"""
    W.quiet_clock()
    twin = W.planted_twin(tmp_path / 'twin', 'time.sleep(2.1)')
    hours = [W.ago(k) for k in (9, 8, 7)]
    w = W.World(tmp_path / 'w', hours, ('trade', 'openInterest'))
    code, said = W.spawn(w.argv('--max-seconds', 2, twin=twin))
    assert code == 0, said
    assert [r['stream'] for r in w.rows()] == ['trade']
    assert W.call(w.argv())[0] == 0
    assert [r['stream'] for r in w.rows()] == ['trade', 'openInterest']


# ---------------------------------------------------------------- refusals before anything is read or written (F15)
def refused(w, argv):
    before = W.snapshot(w.tmp)
    folders = sorted(str(p) for p in w.tmp.rglob('*'))
    code, said = W.call(argv)
    assert code == 2 and 'REFUSED' in said, said
    assert W.snapshot(w.tmp) == before and sorted(str(p) for p in w.tmp.rglob('*')) == folders


@pytest.mark.parametrize('name', ['out', 'work'])
@pytest.mark.parametrize('place', ['root', 'tars', 'held'])
def test_planted_output_inside_a_source_is_refused(tmp_path, name, place):
    w = world(tmp_path)
    w.hold(H)
    folder = getattr(w, place)
    refused(w, w.argv(hours=[H], held=True, **{name: folder / 'sub'}))
    refused(w, w.argv(hours=[H], held=True, **{name: folder}))


def test_planted_both_or_neither_of_auto_and_hours_is_refused(tmp_path):
    w = world(tmp_path)
    refused(w, w.argv('--auto', hours=[H]))
    refused(w, [a for a in w.argv() if a != '--auto'])


@pytest.mark.parametrize('bad', ['2026030524', '2026133110', '20260305', '2026030510x', H + ',', 'abc'])
def test_planted_malformed_hour_is_refused(tmp_path, bad):
    w = world(tmp_path)
    refused(w, w.argv(hours=[bad]))


def test_planted_unknown_stream_is_refused(tmp_path):
    w = world(tmp_path)
    refused(w, w.argv(hours=[H], streams='openInterest,noSuchStream'))


@pytest.mark.parametrize('gone', ['root', 'out', 'archive', 'work', 'twin', 'streams'])
def test_planted_missing_argument_names_itself(tmp_path, gone):
    w = world(tmp_path)
    argv = w.argv(hours=[H])
    at = argv.index('--' + gone)
    code, said = W.call(argv[:at] + argv[at + 2:])
    assert code == 2 and '--' + gone in said and not w.out.exists()


def test_planted_load_option_is_unknown(tmp_path):
    """there is no load option (answers.toml command); unknown arguments are refused"""
    w = world(tmp_path)
    code, said = W.call(w.argv('--max-load', 40, hours=[H]))
    assert code == 2 and '--max-load' in said and not w.out.exists()
