"""T2 tests of old_day_part_swap_v1_1 (tester, 15 Dec 2026), from SCOPE.md, answers.toml, decisions.toml and
ARCHITECTURE.md only (src/ is not read before T3). Each test names the requirement (F1-F13, N5, N7) it proves.

The planted store is in helpers_rs.py. A full planted run ends 0 or 3: the after checks (built_marker_v2, the lab3 PCT
read, the dry raw roll check) are released children that may not pass on planted days, and exit 3 means the swap stands
(answers.toml command); every test of a full run therefore checks the store itself, not only the exit code.
"""
import hashlib
import os
import re
import shutil
import tempfile
import time
from pathlib import Path

import pyarrow.parquet as pq
import pytest
from helpers_rs import (DAYS, EX, IN_WINDOW, LATER, OUT_COLUMNS, OUT_WINDOW, PARTS, Store, call_tool, held_flock,
                        mount_of, part_files, receipt_row, same_part, sha16_file, sha_file, write_part)
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

STAMP = re.compile(r'^\d{8}T\d{6}Z$')
DONE = {'SWAPPED', 'SAME', 'LEFT_OUT_OF_WINDOW'}


@pytest.fixture
def store(tmp_path):
    """a fresh planted store"""
    return Store(tmp_path)


def full_run(store):
    """a full run that must not refuse; returns the rows"""
    rc, rows = store.run()
    assert rc in (0, 3), [r['reason'] for r in rows if r['verdict'] == 'REFUSED']
    assert not [r for r in rows if r['verdict'] == 'REFUSED']
    return rows


def assert_refused(store, before, rc, rows, *needles):
    """the shape every refusal shares: exit 2, one REFUSED row per row day with every reason, nothing changed"""
    assert rc == 2
    refused = [r for r in rows if r['verdict'] == 'REFUSED']
    assert sorted(r['day'] for r in refused) == sorted(set(r['day'] for r in refused))
    assert {r['day'] for r in refused} == set(store.rowfile.read_text().split()[0::2])
    for r in refused:
        for needle in needles:
            assert needle in r['reason'], (needle, r['reason'])
        assert r['aside'] in ('', None)
    assert not [r for r in rows if r['verdict'] in ('SWAPPED', 'PLANNED')]
    assert store.snapshot() == before, 'a refusal changes nothing'
    assert not store.hourly.exists(), 'the hourly lock the call made is removed'
    assert not store.old.exists() or not any(store.old.rglob('*')), 'nothing is moved to the old folder'


def refuse(store, *needles, **kw):
    """run once on a planted fault and check the refusal"""
    before = store.snapshot()
    rc, rows = store.run(**kw)
    assert_refused(store, before, rc, rows, *needles)
    return rows


# ---------------------------------------------------------------- known answers

def test_known_full_run_store_equals_roots(store):
    """F10, F13, proof of meaning: after a full run every part and chain file of each day equals its own root"""
    full_run(store)
    for day in DAYS:
        for part in PARTS:
            assert same_part(store.live_day(day) / part, store.root_days(day) / ('day=%s' % day) / part), (day, part)
        for rel in ('X1_FLOWX/carry/FLOWX/%s.npz' % day, 'X1_FLOWX/day=%s/MANIFEST_X1_%s_FLOWX.tsv' % (day, day)):
            assert sha_file(store.work / rel) == sha_file(store.root(day) / 'chain_state' / rel), rel
    rfu = store.root(DAYS[-1]) / 'fu'
    assert sha_file(store.fu / EX / IN_WINDOW) == sha_file(rfu / EX / IN_WINDOW)
    assert sha_file(store.year / 'build_raw' / EX / IN_WINDOW) == sha_file(rfu / EX / IN_WINDOW)
    assert sha_file(store.fu / 'UNION_20230103_20230103.tsv') == sha_file(rfu / 'UNION_20230103_20230103.tsv')


def test_known_takes_day_d_only_from_its_own_root(store):
    """F2 day rule: root_20230102 also holds day 20230101 and its chain rows; day 20230101 comes from root_20230101"""
    full_run(store)
    d0 = DAYS[0]
    assert same_part(store.live_day(d0) / 'X1.ALPHA', store.root_days(d0) / ('day=%s' % d0) / 'X1.ALPHA')
    rel = 'X1_FLOWX/carry/FLOWX/%s.npz' % d0
    assert sha_file(store.work / rel) == sha_file(store.root(d0) / 'chain_state' / rel)


def test_known_nothing_deleted_old_kept(store):
    """N7, F10: every old part lies beside its day as <part>.aside_<stamp>, every other old file is in the old folder"""
    old_parts = {(d, p): part_files(store.live_day(d) / p) for d in DAYS for p in ('X1.ALPHA', 'BAND.X1.ALPHA')}
    old_files = [store.work / ('X1_FLOWX/carry/FLOWX/%s.npz' % d) for d in DAYS] + [store.fu / EX / IN_WINDOW]
    old_shas = {sha_file(p) for p in old_files}
    full_run(store)
    for (day, part), files in old_parts.items():
        asides = [p for p in store.live_day(day).iterdir() if p.name.startswith(part + '.aside_')]
        assert len(asides) == 1, (day, part, asides)
        assert STAMP.match(asides[0].name.split('.aside_')[1])
        assert part_files(asides[0]) == files
    kept = {sha_file(p) for p in store.old.rglob('*') if p.is_file()}
    assert old_shas <= kept


def test_known_receipt_columns_types_and_verdicts(store):
    """output_row: the 13 columns, int64 bytes, one stamp; parts SWAPPED or SAME, BASE SAME, no row REFUSED"""
    full_run(store)
    table = pq.ParquetFile(store.out).read()
    assert table.schema.names == OUT_COLUMNS
    for name in OUT_COLUMNS:
        want = 'int64' if name in ('old_bytes', 'new_bytes') else 'string'
        assert str(table.schema.field(name).type) == want, name
    rows = table.to_pylist()
    assert len({r['stamp'] for r in rows}) == 1 and STAMP.match(rows[0]['stamp'])
    parts = {(r['day'], Path(r['path']).name): r for r in rows if r['place'] == 'lab_part'}
    for day in DAYS:
        assert parts[(day, 'BASE')]['verdict'] == 'SAME'
        assert parts[(day, 'BASE')]['aside'] in ('', None)
        assert parts[(day, 'X1.ALPHA')]['verdict'] == 'SWAPPED'
        assert parts[(day, 'BAND.X1.ALPHA')]['verdict'] == 'SWAPPED'
    assert {r['verdict'] for r in rows if r['place'] != 'disk'} <= DONE
    assert rows == sorted(rows, key=lambda r: (r['day'], r['place'], r['path']))


def test_known_window_and_second_names(store):
    """F4, F12: a repaired file outside the next build's window is LEFT_OUT_OF_WINDOW and unchanged; the hard link of a
    replaced file under --second-names gets SECOND_NAME_OLD_BYTES and keeps the old bytes"""
    old_out = sha_file(store.fu / EX / OUT_WINDOW)
    old_link = sha_file(store.wl / IN_WINDOW)
    rows = full_run(store)
    assert sha_file(store.fu / EX / OUT_WINDOW) == old_out
    assert sha_file(store.year / 'build_raw' / EX / OUT_WINDOW) == old_out
    left = [r for r in rows if r['path'].endswith(OUT_WINDOW)]
    assert left and all(r['verdict'] == 'LEFT_OUT_OF_WINDOW' for r in left)
    assert sha_file(store.wl / IN_WINDOW) == old_link
    second = [r for r in rows if r['path'] == str(store.wl / IN_WINDOW)]
    assert len(second) == 1 and second[0]['check'] == 'SECOND_NAME_OLD_BYTES'
    feed = [r for r in rows if r['place'] == 'feed_file' and r['path'] == str(store.fu / EX / IN_WINDOW)]
    assert len(feed) == 1 and feed[0]['verdict'] == 'SWAPPED' and feed[0]['day'] == '20230103'
    assert [r for r in rows if r['place'] == 'union' and r['verdict'] == 'SWAPPED']
    assert [r for r in rows if r['place'] == 'build_raw' and r['path'].endswith(IN_WINDOW)]


def test_known_dry_plans_and_changes_nothing(store):
    """F9: --dry runs every check, writes PLANNED rows and one disk row per disk, changes nothing"""
    before = store.snapshot()
    rc, rows = store.run(dry=True)
    assert rc == 0
    assert store.snapshot() == before
    assert not store.hourly.exists()
    assert not [r for r in rows if r['verdict'] in ('SWAPPED', 'REFUSED')]
    planned = {(r['day'], Path(r['path']).name) for r in rows if r['verdict'] == 'PLANNED' and r['place'] == 'lab_part'}
    assert planned == {(d, p) for d in DAYS for p in ('X1.ALPHA', 'BAND.X1.ALPHA')}
    disk = [r for r in rows if r['place'] == 'disk']
    assert len(disk) == 1 and disk[0]['path'] == mount_of(store.base)
    assert disk[0]['new_bytes'] > 0
    free = shutil.disk_usage(store.base).free
    assert abs(disk[0]['old_bytes'] - free) < 0.05 * free + 50_000_000


def test_known_same_answer_twice(tmp_path):
    """N5: the same inputs give the same rows; only the stamp differs"""
    got = []
    for name in ('a', 'b'):
        s = Store(tmp_path / name)
        rc, rows = s.run(dry=True)
        assert rc == 0
        got.append(sorted((r['day'], r['place'], r['path'].replace(str(s.base), ''), r['verdict'],
                           r['new_sha256'], r['new_bytes']) for r in rows if r['place'] != 'disk'))
    assert got[0] == got[1]


def test_known_day_folder_as_a_link(tmp_path):
    """F11: day=D as a link is resolved once; parts are swapped inside the real folder, the link stays, the receipt path
    is the real folder and link names the link"""
    s = Store(tmp_path, day_link=True)
    day = DAYS[-1]
    link = s.lab / ('day=%s' % day)
    rows = full_run(s)
    assert link.is_symlink() and os.path.realpath(link) == str(s.link_target)
    assert same_part(s.link_target / 'X1.ALPHA', s.root_days(day) / ('day=%s' % day) / 'X1.ALPHA')
    assert [p for p in s.link_target.iterdir() if p.name.startswith('X1.ALPHA.aside_')]
    mine = [r for r in rows if r['place'] == 'lab_part' and r['day'] == day]
    assert mine and all(r['path'].startswith(str(s.link_target) + os.sep) for r in mine)
    assert all(r['link'] == str(link) for r in mine)
    other = [r for r in rows if r['place'] == 'lab_part' and r['day'] != day]
    assert all(r['link'] in ('', None) for r in other)


# ---------------------------------------------------------------- planted faults: refusals before any change

def test_planted_gap_in_row(store):
    """F1: a gap in the days"""
    store.write_row([DAYS[0], DAYS[2]])
    refuse(store)


def test_planted_shuffled_row_is_a_gap(store):
    """chance_line: a shuffled row file is a gap and is REFUSED"""
    store.write_row([DAYS[1], DAYS[0], DAYS[2]])
    refuse(store)


def test_planted_day_not_accepted(store):
    """F1, decisions: a day with another word, or with no verdict line, is not ACCEPTED"""
    store.write_verdicts({DAYS[0]: 'ACCEPTED', DAYS[1]: 'REJECTED'})
    rows = refuse(store, DAYS[1], DAYS[2])
    assert rows


def test_planted_row_ends_before_newest_built_day(store):
    """F1, example 2: the exact words"""
    store.write_row(DAYS[:2])
    refuse(store, 'the row ends at %s, the newest built day is %s' % (DAYS[1], DAYS[2]))


def test_planted_root_without_chain_state(store):
    """F2, decisions: the exact words"""
    shutil.rmtree(store.root(DAYS[1]) / 'chain_state')
    refuse(store, 'root of %s has no chain_state/CHAIN_STATE.tsv' % DAYS[1])


def test_planted_root_without_a_live_part(store):
    """F2: the root misses a part the live day holds"""
    shutil.rmtree(store.root_days(DAYS[0]) / ('day=%s' % DAYS[0]) / 'BASE')
    refuse(store, DAYS[0], 'BASE')


def test_planted_root_without_receipt(store):
    """F2: the root has no RECEIPT.parquet"""
    (store.root(DAYS[1]) / 'RECEIPT.parquet').unlink()
    refuse(store, DAYS[1], 'RECEIPT.parquet')


def test_planted_work_file_missing_from_chain_state(store):
    """F2, ruling 1 decision 10: a file the live WORK holds for day D that the root CHAIN_STATE.tsv does not list"""
    store.put(store.work / 'X1_FLOWX' / ('day=%s' % DAYS[1]) / ('SEAL_X1_%s_FLOWX.tsv' % DAYS[1]), b'live only\n')
    refuse(store, 'SEAL_X1_%s_FLOWX.tsv' % DAYS[1])


def test_planted_input_sha16_will_not_match(store):
    """F3: a new index.json names an input by a sha16 that is not the part standing there after the swap"""
    pdir = store.root_days(DAYS[1]) / ('day=%s' % DAYS[1])
    shutil.rmtree(pdir / 'BAND.X1.ALPHA')
    (pdir / '.lock_BAND.X1.ALPHA').unlink()
    write_part(pdir, 'BAND.X1.ALPHA', DAYS[1], 'new', {'%s/X1.ALPHA' % DAYS[1]: '0123456789abcdef'})
    refuse(store, 'BAND.X1.ALPHA')


def test_planted_later_day_names_a_swapped_part(store):
    """F3: a stored day after the row names a part the stop swaps"""
    later = store.lab / ('day=%s' % LATER)
    old = sha16_file(store.live_day(DAYS[-1]) / 'X1.ALPHA' / 'index.json')
    shutil.rmtree(later / 'BAND.X1.ALPHA')
    (later / '.lock_BAND.X1.ALPHA').unlink()
    write_part(later, 'BAND.X1.ALPHA', LATER, 'old', {'%s/X1.ALPHA' % DAYS[-1]: old})
    refuse(store, LATER)


def test_planted_two_days_name_other_bytes_for_one_file(store):
    """F4: two roots name other bytes for one feed file"""
    rfu = store.root(DAYS[1]) / 'fu'
    data = b'another new btc 0103'
    store.put(rfu / EX / IN_WINDOW, data)
    store.write_receipt(DAYS[1], [receipt_row(DAYS[1], IN_WINDOW, data, rfu)])
    for fd in ('20230103',):
        store.put(rfu / ('UNION_%s_%s.tsv' % (fd, fd)), b'venue\tname\troot\tbytes\tmtime_ns\n')
        store.put(rfu / ('UNION_%s_%s.from.txt' % (fd, fd)), b'x\n')
    refuse(store, IN_WINDOW)


def test_planted_missing_union_table(store):
    """F5, ruling 1 decision 7: a swapped file day with no UNION table in the root"""
    (store.root(DAYS[-1]) / 'fu' / 'UNION_20230103_20230103.tsv').unlink()
    refuse(store, 'UNION_20230103_20230103')


def test_planted_room_short_names_the_disk(store):
    """F6: room below the floor on the disk the copies land on, the disk named"""
    refuse(store, mount_of(store.base), min_free_gb=10 ** 9)


def test_planted_hourly_lock_present(store):
    """F7: the hourly move lock is already there; the tool never removes a lock it did not make"""
    store.hourly.mkdir()
    before = store.snapshot()
    rc, rows = store.run()
    assert rc == 2 and store.hourly.is_dir()
    assert all('hourly move running (%s)' % store.hourly in r['reason'] for r in rows if r['verdict'] == 'REFUSED')
    assert store.snapshot() == before


def test_planted_part_lock_held(store):
    """F7: a part lock of a row day held by another process"""
    with held_flock(store.live_day(DAYS[1]) / '.lock_X1.ALPHA'):
        refuse(store, 'X1.ALPHA')


def test_planted_rawroll_lock_held(store):
    """F7: RAWROLL.lock not obtainable"""
    with held_flock(store.year / 'build_raw' / 'RAWROLL.lock'):
        refuse(store, 'RAWROLL.lock')


def test_planted_busy_lock_held(store, tmp_path):
    """F7: a nightly build lock given by --busy-lock is held (by flock, or as a mkdir lock folder)"""
    lock = tmp_path / 'nightly.lock'
    with held_flock(lock):
        refuse(store, str(lock), busy=[lock])
    folder = tmp_path / 'prep.lock'
    folder.mkdir()
    refuse(store, str(folder), busy=[folder])
    assert folder.is_dir()


def test_planted_example3_every_reason_listed(store):
    """F8, example 3: two faults on two days, both reasons on every REFUSED row"""
    shutil.rmtree(store.root(DAYS[0]) / 'chain_state')
    (store.root(DAYS[2]) / 'RECEIPT.parquet').unlink()
    refuse(store, 'root of %s has no chain_state/CHAIN_STATE.tsv' % DAYS[0], 'RECEIPT.parquet')


def test_planted_rename_failure_puts_every_old_file_back(store, monkeypatch):
    """F10: a failure in the middle of the renames puts every old file back with its old sha256"""
    before = store.snapshot()
    calls = {'n': 0, 'failed': False}
    real_replace, real_rename = os.replace, os.rename

    def failing(real):
        """fail the third rename of the stop, once"""
        def go(src, dst, *a, **kw):
            calls['n'] += 1
            if calls['n'] == 3 and not calls['failed']:
                calls['failed'] = True
                raise OSError(5, 'planted rename failure', str(dst))
            return real(src, dst, *a, **kw)
        return go

    monkeypatch.setattr(os, 'replace', failing(real_replace))
    monkeypatch.setattr(os, 'rename', failing(real_rename))
    rc, rows = store.run()
    monkeypatch.undo()
    assert calls['failed'], 'the stop made at least three renames'
    assert rc == 2 and [r for r in rows if r['verdict'] == 'REFUSED']
    assert store.snapshot() == before
    assert not [p for p in store.lab.rglob('*') if '.aside_' in p.name]


# ---------------------------------------------------------------- properties

FAULTS = {
    'gap': lambda s: s.write_row([DAYS[0], DAYS[2]]),
    'verdict': lambda s: s.write_verdicts({DAYS[0]: 'ACCEPTED', DAYS[1]: 'ACCEPTED', DAYS[2]: 'HELD'}),
    'short': lambda s: s.write_row(DAYS[:2]),
    'chain': lambda s: shutil.rmtree(s.root(DAYS[1]) / 'chain_state'),
    'receipt': lambda s: (s.root(DAYS[0]) / 'RECEIPT.parquet').unlink(),
    'union': lambda s: (s.root(DAYS[2]) / 'fu' / 'UNION_20230103_20230103.tsv').unlink(),
    'hourly': lambda s: s.hourly.mkdir(),
}


@settings(max_examples=8, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(st.sets(st.sampled_from(sorted(FAULTS)), min_size=1, max_size=3), st.booleans())
def test_property_any_fault_refuses_and_changes_nothing(faults, dry):
    """F8: any set of planted faults, real run or --dry, is REFUSED on every row day and changes nothing"""
    with tempfile.TemporaryDirectory() as tmp:
        s = Store(tmp)
        for name in sorted(faults):
            FAULTS[name](s)
        before = s.snapshot()
        rc, rows = s.run(dry=dry)
        assert rc == 2
        days = set(s.rowfile.read_text().split()[0::2])
        assert {r['day'] for r in rows if r['verdict'] == 'REFUSED'} == days
        assert s.snapshot() == before


@settings(max_examples=4, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(st.binary(min_size=1, max_size=4096))
def test_property_swap_is_a_byte_copy(data):
    """F10: whatever bytes a root's chain file holds, the live file after the stop holds exactly those bytes"""
    with tempfile.TemporaryDirectory() as tmp:
        s = Store(tmp)
        day = DAYS[1]
        rel = 'X1_FLOWX/carry/FLOWX/%s.npz' % day
        s.put(s.root(day) / 'chain_state' / rel, data)
        cs = s.root(day) / 'chain_state' / 'CHAIN_STATE.tsv'
        lines = [ln.split('\t') for ln in cs.read_text().splitlines()]
        for cells in lines[1:]:
            if cells[0] == day and cells[1] == rel:
                cells[2], cells[3] = str(len(data)), hashlib.sha256(data).hexdigest()
        cs.write_text('\n'.join('\t'.join(c) for c in lines) + '\n')
        full_run(s)
        assert (s.work / rel).read_bytes() == data


# ---------------------------------------------------------------- recount by separate code

def test_recount_receipt_shas_and_bytes(store):
    """the receipt's new sha256 and bytes, recounted from the files the rows name; old ones from the kept copies"""
    rows = full_run(store)
    checked = 0
    for r in rows:
        if r['verdict'] not in ('SWAPPED', 'SAME') or r['place'] in ('disk', 'marker', 'built'):
            continue
        p = Path(r['path'])
        if r['place'] == 'lab_part':
            assert r['new_bytes'] == sum(b for _, _, b in part_files(p)), r
            if r['verdict'] == 'SWAPPED':
                assert r['old_bytes'] == sum(b for _, _, b in part_files(r['aside'])), r
        elif p.is_file():
            assert r['new_sha256'] == sha_file(p) and r['new_bytes'] == p.stat().st_size, r
            if r['verdict'] == 'SWAPPED' and r['aside']:
                assert r['old_sha256'] == sha_file(r['aside']), r
        if r['verdict'] == 'SAME':
            assert r['old_sha256'] == r['new_sha256'] and r['aside'] in ('', None), r
        checked += 1
    parts = [r for r in rows if r['place'] == 'lab_part']
    assert len(parts) == len(DAYS) * len(PARTS)
    chain = [r for r in rows if r['place'] == 'chain_state']
    assert sorted(r['path'] for r in chain) == sorted(
        str(store.work / rel) for d in DAYS for rel in ('X1_FLOWX/carry/FLOWX/%s.npz' % d,
                                                        'X1_FLOWX/day=%s/MANIFEST_X1_%s_FLOWX.tsv' % (d, d)))
    assert checked >= len(parts) + len(chain)


# ---------------------------------------------------------------- speed

def test_speed_planted_stop_and_dry_under_limits(tmp_path):
    """N1 scaled to the planted store: a dry run under 30 s and a full stop under 60 s"""
    s = Store(tmp_path / 'a')
    t0 = time.monotonic()
    rc, _ = s.run(dry=True)
    assert rc == 0 and time.monotonic() - t0 < 30
    t0 = time.monotonic()
    full_run(s)
    assert time.monotonic() - t0 < 60


def test_known_main_runs_with_argv(store):
    """L6: the command line is read; a missing required argument is refused before anything"""
    assert call_tool(['--row', str(store.rowfile)]) not in (0, None)
    assert not store.out.exists()
