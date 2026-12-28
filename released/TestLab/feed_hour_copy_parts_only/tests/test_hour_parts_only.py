"""New tests of feed_hour_copy_parts_only: the hour tar holds the live parts of its hour and nothing else.

Where each expectation comes from (nothing here is the tester's own rule):
- members, counts, exit codes: the request's Examples 1 to 3 and its Output table (ASK.md);
- an empty live folder is refused, the old-against-new comparison, the real hour, no bar of seconds on it: ruling 1
  (testlab/rulings/feed_hour_copy_parts_only_1.md);
- the printed words: "same words and codes as today", today being the old program, sha256 69afb2b7f47f3c3d.
The 20 old tests are in test_copy_feed_v2_day_v1.py. The separate count is tar_rows(), receipt_rows() and live_rows() below.
"""
import collections
import contextlib
import datetime
import functools
import hashlib
import io
import os
import re
import runpy
import shutil
import subprocess
import sys
import tarfile
import time
import types
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

H = '2026102222'
NOW = '2026102223'
TAR = 'feed_v2_hour=2026102222.tar'
REC = TAR + '.sha256.tsv'
LIVE_2 = ['live/hour=2026102222/trade.r1.arrow', 'live/hour=2026102222/trade.r1.fsync.tsv']
SEALED_22 = 'sealed/day=20261022/trade/hour=22.parquet'
UTC = datetime.timezone.utc

# the old program: found by its hash, so it is still found when it is kept beside the new one under a dated name
OLD_FOLDER = Path('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts')
OLD_SHA = '69afb2b7f47f3c3d'
# ruling 1 points 5: the recorder's live folder (real_sample) and the archive that holds the old receipts
REAL_LIVE = Path('${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/live')
REAL_ARCHIVE = Path('/Volumes/SEAGATE8/volat_archive/feed_v2')


# ---------- running the two programs ----------

def new_program() -> types.ModuleType:
    import copy_feed_v2_day_v1
    return copy_feed_v2_day_v1


@functools.cache
def old_program() -> types.ModuleType:
    """The program as it was before this change. Run from its text, so nothing is written in the DSK folder."""
    for p in sorted(OLD_FOLDER.glob('copy_feed_v2_day*')):
        if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest().startswith(OLD_SHA):
            mod = types.ModuleType('old_copy_feed_v2_day')
            exec(compile(p.read_text(), str(p), 'exec'), vars(mod))
            return mod
    raise AssertionError('no file copy_feed_v2_day* in %s has a sha256 that starts with %s' % (OLD_FOLDER, OLD_SHA))


def call(mod: types.ModuleType, *a: str) -> tuple[int, str, str]:
    """main() of one of the programs: exit code, stdout, stderr."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = mod.main(list(a))
        except SystemExit as e:
            rc = e.code
    assert isinstance(rc, int), rc
    return rc, out.getvalue(), err.getvalue()


def hour_args(src: Path, dst: Path, hour: str = H, now: str = NOW) -> list[str]:
    return ['--src', str(src), '--dst', str(dst), '--hour', hour, '--now-hour', now]


# ---------- the separate count ----------

def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_of(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        while block := f.read(4 << 20):
            h.update(block)
    return h.hexdigest()


def tar_rows(p: Path) -> dict[str, tuple[int, str]]:
    """name -> (bytes, sha256), from one pass over the tar as a stream."""
    rows: dict[str, tuple[int, str]] = {}
    with tarfile.open(p, 'r|') as t:
        for m in t:
            assert m.isreg(), m.name
            assert m.name not in rows, 'twice in the tar: ' + m.name
            f = t.extractfile(m)
            assert f is not None
            h, n = hashlib.sha256(), 0
            while block := f.read(4 << 20):
                h.update(block)
                n += len(block)
            rows[m.name] = (n, h.hexdigest())
    return rows


def receipt_rows(p: Path) -> tuple[str, dict[str, tuple[int, str]], str]:
    """first line, name -> (bytes, sha256), the tar's sha256; the shape of the contract's output_row is asserted."""
    lines = p.read_text().split('\n')
    assert lines[-1] == '', 'the last line has an end'
    first, body, last = lines[0], lines[1:-2], lines[-2]
    assert first.startswith('# ')
    word, tar_sha = last.split('\t')
    assert word == '# tar_sha256'
    rows = {}
    for line in body:
        name, size, digest = line.split('\t')
        assert name not in rows, 'twice in the receipt: ' + name
        rows[name] = (int(size), digest)
    return first, rows, tar_sha


def live_rows(src: Path, hour: str) -> dict[str, tuple[int, str]]:
    """What the hour tar must hold: every file directly in live/hour=H."""
    d = src / 'live' / ('hour=' + hour)
    return {'live/hour=%s/%s' % (hour, p.name): (p.stat().st_size, sha_of(p)) for p in d.iterdir() if p.is_file()}


def listing(d: Path) -> list[str]:
    return sorted(p.name for p in d.iterdir())


def tree(d: Path) -> dict[str, str]:
    return {str(p.relative_to(d)): sha_of(p) if p.is_file() else 'dir' for p in d.rglob('*')}


# ---------- planted folders ----------

def put(p: Path, b: bytes) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b)


def make_old(root: Path) -> None:
    """Every file last changed two hours ago (--sealed-day asks for 60 quiet minutes)."""
    t = time.time() - 7200
    for p in root.rglob('*'):
        if p.is_file():
            os.utime(p, (t, t))


def plant(root: Path) -> Path:
    """The folder of the request's Examples, with two more live hours, health, marks and state."""
    for h in (H, '2026102223', '2026102300'):
        put(root / 'live' / ('hour=' + h) / 'trade.r1.arrow', ('arrow %s ' % h).encode() * 300)
        put(root / 'live' / ('hour=' + h) / 'trade.r1.fsync.tsv', ('row %s\n' % h).encode())
    day = root / 'sealed' / 'day=20261022'
    put(day / 'trade' / 'hour=22.parquet', b'sealed 22 ' * 30)
    put(day / 'trade' / 'hour=23.parquet', b'sealed 23 ' * 31)
    put(day / 'MANIFEST.tsv', b'm\n')
    put(day / 'SEALED_2026102222.ok', b'ok\n')
    put(root / 'sealed' / 'day=20261023' / 'trade' / 'hour=00.parquet', b'x')
    for d in ('2026-10-22', '2026-10-23'):
        put(root / 'health' / ('health_%s.jsonl' % d), ('{"d":"%s"}\n' % d).encode())
        put(root / 'marks' / ('marks_%s.tsv' % d), ('GAP\t%s\n' % d).encode())
    put(root / 'state' / 'last_ids.json', b'{}')
    make_old(root)
    return root


def empty_live(root: Path, hour: str = H) -> None:
    for p in (root / 'live' / ('hour=' + hour)).iterdir():
        p.unlink()


@pytest.fixture
def feed(tmp_path: Path) -> Path:
    return plant(tmp_path / 'feed_v2')


@pytest.fixture
def out(tmp_path: Path) -> Path:
    d = tmp_path / 'sea'
    d.mkdir()
    return d


def write_old_tar(src: Path, dst: Path) -> dict[str, tuple[int, str]]:
    """An hour tar as the old edition made it: the two live files and the sealed file, with its own receipt."""
    rows = {}
    with tarfile.open(dst / TAR, 'w', format=tarfile.PAX_FORMAT) as t:
        for n in [*LIVE_2, SEALED_22]:
            t.add(src / n, arcname=n, recursive=False)
            rows[n] = ((src / n).stat().st_size, sha_of(src / n))
    body = ''.join('%s\t%d\t%s\n' % (n, size, digest) for n, (size, digest) in rows.items())
    (dst / REC).write_text('# copy_feed_v2_day_v1 %s src %s hours 1 utc 2026-10-22T23:20:00Z\n%s# tar_sha256\t%s\n' % (
        H, src, body, sha_of(dst / TAR)))
    return rows


# ---------- known answers ----------

def test_known_example_1_two_members_and_the_exact_words(feed, out):
    t0 = datetime.datetime.now(UTC).replace(microsecond=0)
    rc, text, _ = call(new_program(), *hour_args(feed, out))
    t1 = datetime.datetime.now(UTC)
    tar = out / TAR
    total = sum((feed / n).stat().st_size for n in LIVE_2)
    assert (rc, text) == (0, 'GOOD 2 EQUAL 2026102222 hours 1 bytes %d tar %s sha16 %s\n' % (total, tar, sha_of(tar)[:16]))
    assert listing(out) == [TAR, REC]
    assert list(tar_rows(tar)) == LIVE_2
    first, rows, tar_sha = receipt_rows(out / REC)
    assert list(rows) == LIVE_2
    assert tar_sha == sha_of(tar)
    head = '# copy_feed_v2_day_v1 2026102222 src %s hours 1 utc ' % feed
    assert first.startswith(head)
    written = datetime.datetime.strptime(first[len(head):], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=UTC)
    assert t0 <= written <= t1
    rc, text, _ = call(new_program(), '--dst', str(out), '--hour', H, '--verdict')
    assert (rc, text) == (0, 'GOOD 2 EQUAL 2026102222 tar %s sha16 %s\n' % (tar, sha_of(tar)[:16]))


def test_known_example_2_old_tar_stays_good_and_sealed_hour_is_as_today(feed, out):
    rc, text, _ = call(old_program(), *hour_args(feed, out))
    assert (rc, text[:12]) == (0, 'GOOD 3 EQUAL')
    before = tree(out)
    rc, text, _ = call(new_program(), '--dst', str(out), '--hour', H, '--verdict')
    assert (rc, text) == (0, 'GOOD 3 EQUAL 2026102222 tar %s sha16 %s\n' % (out / TAR, sha_of(out / TAR)[:16]))
    assert tree(out) == before
    rc, text, _ = call(new_program(), *hour_args(feed, out), '--sealed-only')
    assert (rc, text[:12]) == (0, 'GOOD 3 EQUAL')
    assert sorted(tar_rows(out / 'feed_v2_sealed_hour=2026102222.tar')) == [
        'sealed/day=20261022/MANIFEST.tsv', 'sealed/day=20261022/SEALED_2026102222.ok', SEALED_22]


def test_known_verdict_on_a_hand_made_old_tar_of_three_members(feed, out):
    rows = write_old_tar(feed, out)
    assert tar_rows(out / TAR) == rows
    shutil.rmtree(feed)  # a verdict needs the tar and its receipt, nothing of the recorder
    rc, text, _ = call(new_program(), '--dst', str(out), '--hour', H, '--verdict')
    assert (rc, text) == (0, 'GOOD 3 EQUAL 2026102222 tar %s sha16 %s\n' % (out / TAR, sha_of(out / TAR)[:16]))


def test_known_same_members_with_and_without_a_sealed_file(feed, tmp_path):
    got = []
    for name in ('with', 'without'):
        dst = tmp_path / name
        dst.mkdir()
        if name == 'without':
            shutil.rmtree(feed / 'sealed')
        rc, text, _ = call(new_program(), *hour_args(feed, dst))
        assert (rc, text[:12]) == (0, 'GOOD 2 EQUAL')
        got.append((tar_rows(dst / TAR), receipt_rows(dst / REC)[1]))
    assert got[0] == got[1]
    assert list(got[0][0]) == LIVE_2


def test_known_first_hour_of_a_day_takes_its_own_files_only(feed, out):
    # 00 is the first hour of the next day; a folder with a longer name is not an hour
    put(feed / 'live' / 'hour=2026102300_aside' / 'trade.r1.arrow', b'not an hour')
    put(feed / 'live' / 'hour=2026102300' / 'inner' / 'deep.arrow', b'not directly in the folder')
    rc, text, _ = call(new_program(), *hour_args(feed, out, hour='2026102300', now='2026102301'))
    assert (rc, text[:37]) == (0, 'GOOD 2 EQUAL 2026102300 hours 1 bytes')
    assert list(tar_rows(out / 'feed_v2_hour=2026102300.tar')) == [
        'live/hour=2026102300/trade.r1.arrow', 'live/hour=2026102300/trade.r1.fsync.tsv']


def test_known_room_is_asked_for_the_live_bytes_only(feed, out, monkeypatch):
    # room for the live files x 1.1, far too little for the sealed file as well: good; one byte under: refused
    c = new_program()
    put(feed / SEALED_22, b'z' * 1_000_000)
    total = sum((feed / n).stat().st_size for n in LIVE_2)
    usage = collections.namedtuple('usage', 'total used free')
    enough = -(-total * 11 // 10)  # total x 1.1, rounded up
    monkeypatch.setattr(c.shutil, 'disk_usage', lambda p: usage(10 ** 9, 0, enough - 1))
    assert call(c, *hour_args(feed, out))[:2] == (
        6, 'REFUSED NO ROOM: %d bytes free on %s, need %d x 1.1\n' % (enough - 1, out, total))
    assert listing(out) == []
    monkeypatch.setattr(c.shutil, 'disk_usage', lambda p: usage(10 ** 9, 0, enough + 1))
    assert call(c, *hour_args(feed, out))[0] == 0


def test_known_functions_the_cycle_and_the_purges_call_by_position(feed, out, capsys):
    c = new_program()
    assert c.names(str(out), '2026-10-22', H, False, False) == (str(out / TAR), str(out / REC))
    assert c.copy(str(feed), str(out), '2026-10-22', NOW, H, False, False) == 0
    assert c.verdict(str(out), '2026-10-22', H, False, False) == 0
    assert c.sha_file(str(out / TAR)) == sha_of(out / TAR)
    assert [x[:12] for x in capsys.readouterr().out.splitlines()] == ['GOOD 2 EQUAL'] * 2


def test_known_the_command_itself(feed, out):
    file = new_program().__file__
    assert file is not None
    env = {**os.environ, 'MUTANT_UNDER_TEST': ''}
    p = subprocess.run([sys.executable, '-B', file, *hour_args(feed, out)], capture_output=True, text=True, env=env, check=False)
    assert (p.returncode, p.stdout[:12]) == (0, 'GOOD 2 EQUAL'), p.stderr
    assert listing(out) == [TAR, REC]


def test_known_exit_code_leaves_through_sys_exit(feed, out, monkeypatch):
    file = new_program().__file__
    assert file is not None
    monkeypatch.setattr(sys, 'argv', [file, *hour_args(feed, out, now=H)])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(file, run_name='__main__')
    assert e.value.code == 3


# ---------- planted wrong inputs ----------

def test_planted_example_3_open_hour_writes_nothing(feed, out):
    assert call(new_program(), *hour_args(feed, out, now=H))[:2] == (
        3, 'REFUSED OPEN: 2026102222 is not closed (now hour 2026102222)\n')
    assert listing(out) == []


def test_planted_open_hour_by_the_utc_clock(feed, out):
    """Without --now-hour the hour now is the UTC one: this hour is open, the hour before is closed."""
    def stamp(back: int) -> str:
        return (datetime.datetime.now(UTC) - datetime.timedelta(hours=back)).strftime('%Y%m%d%H')
    c = new_program()
    for _ in range(3):  # again only if the clock passes a full hour between the two looks at it
        this, before = stamp(0), stamp(1)
        for h in (this, before):
            put(feed / 'live' / ('hour=' + h) / 'trade.r1.arrow', b'a')
        rc, text, _ = call(c, '--src', str(feed), '--dst', str(out), '--hour', this)
        if stamp(0) == this:
            break
    else:
        pytest.fail('the clock never stayed inside one hour')
    assert (rc, text) == (3, 'REFUSED OPEN: %s is not closed (now hour %s)\n' % (this, this))
    assert listing(out) == []
    rc, text, _ = call(c, '--src', str(feed), '--dst', str(out), '--hour', before)
    assert (rc, text[:12]) == (0, 'GOOD 1 EQUAL')


@pytest.mark.parametrize('sealed', [True, False], ids=['sealed file there', 'no sealed file'])
@pytest.mark.parametrize('kind', ['no folder', 'empty folder', 'only a folder in it'])
def test_planted_hour_without_a_live_file_is_refused(feed, out, kind, sealed):
    """Ruling 1 point 1: REFUSED NO HOURS, exit 3, the text as today, nothing written, sealed file or not."""
    empty_live(feed)
    folder = feed / 'live' / ('hour=' + H)
    if kind == 'no folder':
        folder.rmdir()
    if kind == 'only a folder in it':
        put(folder / 'inner' / 'trade.r1.arrow', b'not directly in the hour')
    if not sealed:
        shutil.rmtree(feed / 'sealed')
    before = tree(feed)
    assert call(new_program(), *hour_args(feed, out))[:2] == (
        3, 'REFUSED NO HOURS: no live/hour=2026102222 under %s\n' % feed)
    assert listing(out) == []
    assert tree(feed) == before


def test_planted_empty_hour_stands_between_open_and_exists(feed, out):
    """ARCHITECTURE D11: after the check that the hour is closed, before the check for a tar that is there."""
    empty_live(feed)
    assert call(new_program(), *hour_args(feed, out, now=H))[1][:13] == 'REFUSED OPEN:'
    (out / TAR).write_bytes(b'old')
    rc, text, _ = call(new_program(), *hour_args(feed, out))
    assert (rc, text[:17]) == (3, 'REFUSED NO HOURS:')
    assert listing(out) == [TAR]
    assert (out / TAR).read_bytes() == b'old'


@pytest.mark.parametrize('there', [TAR, REC])
def test_planted_tar_or_receipt_there_is_never_written_over(feed, out, there):
    (out / there).write_bytes(b'old')
    assert call(new_program(), *hour_args(feed, out))[:2] == (
        4, 'REFUSED EXISTS: %s (never written over)\n' % (out / TAR))
    assert listing(out) == [there]
    assert (out / there).read_bytes() == b'old'


def test_planted_tar_that_appears_while_copying_is_kept(feed, out, monkeypatch):
    c = new_program()
    real = c.sha_file

    def other_copy_first(p):
        (out / TAR).write_bytes(b'other')
        return real(p)
    monkeypatch.setattr(c, 'sha_file', other_copy_first)
    rc, text, _ = call(c, *hour_args(feed, out))
    assert (rc, text[:20]) == (4, 'REFUSED EXISTS late:')
    assert (out / TAR).read_bytes() == b'other'
    assert not (out / REC).exists()
    kept = [n for n in listing(out) if re.fullmatch(re.escape(TAR) + r'\.tmp_\d+', n)]
    assert len(kept) == 1
    assert tar_rows(out / kept[0]) == live_rows(feed, H)


def test_planted_live_file_that_grows_while_copied_is_bad(feed, out, monkeypatch):
    c = new_program()
    real, seen = c.sha_file, []

    def growing(p):
        h = real(p)
        if str(p).endswith('trade.r1.arrow') and not seen:
            seen.append(p)
            with open(p, 'ab') as f:
                f.write(b'one row more')
        return h
    monkeypatch.setattr(c, 'sha_file', growing)
    rc, text, _ = call(c, *hour_args(feed, out))
    assert rc == 5
    left = listing(out)
    assert len(left) == 1
    assert re.fullmatch(re.escape(TAR) + r'\.tmp_\d+', left[0])
    assert text == 'BAD 1 of 2 differ, first %s; kept aside as %s\n' % (LIVE_2[0], out / left[0])


def test_planted_damage_in_an_old_tar_is_bad(feed, out):
    write_old_tar(feed, out)
    b = bytearray((out / TAR).read_bytes())
    at = bytes(b).index((feed / SEALED_22).read_bytes())
    b[at] ^= 0xFF
    (out / TAR).write_bytes(bytes(b))
    # two differences: the sealed member, and the sha256 of the tar itself
    assert call(new_program(), '--dst', str(out), '--hour', H, '--verdict')[:2] == (
        5, 'BAD 2 differ, first %s\n' % SEALED_22)


def test_planted_verdict_without_a_receipt_is_bad(feed, out):
    write_old_tar(feed, out)
    (out / REC).unlink()
    assert call(new_program(), '--dst', str(out), '--hour', H, '--verdict')[:2] == (
        5, 'BAD missing %s or its receipt\n' % (out / TAR))


# ---------- the copies that do not change: the old program beside the new one ----------

def nothing(root: Path) -> None:
    """The planted folder as it is."""


def no_live_files_at_all(root: Path) -> None:
    for h in (H, '2026102223'):
        empty_live(root, h)


def no_live_folder(root: Path) -> None:
    shutil.rmtree(root / 'live')


def no_ok_file(root: Path) -> None:
    (root / 'sealed' / 'day=20261022' / 'SEALED_2026102222.ok').unlink()


def just_changed(root: Path) -> None:
    os.utime(root / SEALED_22)


DAY = ['--day', '2026-10-22', '--now-hour', '2026102301']
HOUR = ['--hour', H, '--now-hour', NOW]
# members by hand. day: 4 live + 4 sealed + health, marks, state = 11. sealed day: 2 parquet + MANIFEST + ok = 4.
# sealed hour: 1 parquet + MANIFEST + ok = 3. A day whose live folders are empty: 11 - 4 = 7.
UNCHANGED = {
    'day': (nothing, DAY, 0, 'GOOD 11 EQUAL 2026-10-22 hours 2'),
    'day, empty live folders': (no_live_files_at_all, DAY, 0, 'GOOD 7 EQUAL 2026-10-22 hours 2'),
    'day, no live folder': (no_live_folder, DAY, 3, 'REFUSED NO HOURS: no live/hour=20261022HH under'),
    'day, open': (nothing, ['--day', '2026-10-22', '--now-hour', NOW], 3, 'REFUSED OPEN: 2026-10-22 is not closed'),
    'sealed hour': (nothing, [*HOUR, '--sealed-only'], 0, 'GOOD 3 EQUAL 2026102222 hours 1'),
    'sealed hour, empty live folder': (no_live_files_at_all, [*HOUR, '--sealed-only'], 0, 'GOOD 3 EQUAL 2026102222'),
    'sealed hour, no live folder': (no_live_folder, [*HOUR, '--sealed-only'], 0, 'GOOD 3 EQUAL 2026102222'),
    'sealed hour, no ok file': (no_ok_file, [*HOUR, '--sealed-only'], 3, 'REFUSED NOT SEALED: no SEALED_2026102222.ok'),
    'sealed day': (nothing, [*DAY, '--sealed-day'], 0, 'GOOD 4 EQUAL 2026-10-22 hours 1'),
    'sealed day, no live folder': (no_live_folder, [*DAY, '--sealed-day'], 0, 'GOOD 4 EQUAL 2026-10-22 hours 1'),
    'sealed day, no ok file': (no_ok_file, [*DAY, '--sealed-day'], 3, 'REFUSED NOT SEALED: no SEALED_20261022HH.ok'),
    'sealed day, just changed': (just_changed, [*DAY, '--sealed-day'], 3, 'REFUSED CHANGING: ' + SEALED_22),
    'missing hour': (nothing, ['--hour', '2026102210', '--now-hour', NOW], 3, 'REFUSED NO HOURS: no live/hour=2026102210'),
}


@pytest.mark.parametrize('case', UNCHANGED)
def test_recount_other_copies_equal_the_old_program(feed, tmp_path, case):
    """Ruling 1, tester3 point 2: the same members as the old program on the same planted folder, and the same words."""
    change, argv, want_rc, want_text = UNCHANGED[case]
    change(feed)
    got = []
    for name, mod in (('new', new_program()), ('old', old_program())):
        dst = tmp_path / name
        dst.mkdir()
        rc, text, _ = call(mod, '--src', str(feed), '--dst', str(dst), *argv)
        assert (rc, text[:len(want_text)]) == (want_rc, want_text), name
        files = listing(dst)
        assert len(files) == (2 if rc == 0 else 0), name
        tars = {n: list(tar_rows(dst / n).items()) for n in files if n.endswith('.tar')}
        recs = {}
        for n in files:
            if n.endswith('.tsv'):
                first, rows, tar_sha = receipt_rows(dst / n)
                assert tar_sha == sha_of(dst / n.removesuffix('.sha256.tsv'))
                recs[n] = (first.rsplit(' utc ', 1)[0], list(rows.items()))
        # masked: the target folder and the first 16 signs of the tar's hash
        text = re.sub(r'sha16 [0-9a-f]{16}$', 'sha16 X', text.replace(str(dst), 'DST').rstrip('\n'))
        got.append((rc, text, files, tars, recs))
    assert got[0] == got[1]


def test_recount_hour_tar_differs_from_the_old_one_by_the_sealed_lines_only(feed, tmp_path):
    rows = []
    for name, mod in (('new', new_program()), ('old', old_program())):
        dst = tmp_path / name
        dst.mkdir()
        assert call(mod, *hour_args(feed, dst))[0] == 0
        in_receipt = receipt_rows(dst / REC)[1]
        assert tar_rows(dst / TAR) == in_receipt
        rows.append(in_receipt)
    new, old = rows
    assert new == {n: v for n, v in old.items() if n.startswith('live/')}
    assert sorted(set(old) - set(new)) == [SEALED_22]


def test_recount_wide_hour_by_separate_code(feed, out):
    """17 streams as the recorder has them, a second part after a restart, an empty file, one of more than 1 MB."""
    d = feed / 'live' / ('hour=' + H)
    for k in range(17):
        put(d / ('stream%02d.r1.arrow' % k), bytes([k]) * (1000 * k))  # stream00 is an empty file
        put(d / ('stream%02d.r1.fsync.tsv' % k), b'%d\n' % k)
        put(feed / 'sealed' / 'day=20261022' / ('stream%02d' % k) / 'hour=22.parquet', b's' * k)
    put(d / 'stream03.r2.arrow', bytes(range(256)) * 10_000)  # 2,560,000 bytes
    put(d / 'stream03.r2.fsync.tsv', b'r2\n')
    before = tree(feed)
    rc, text, _ = call(new_program(), *hour_args(feed, out))
    want = live_rows(feed, H)
    assert len(want) == 2 + 34 + 2
    assert (rc, text[:13]) == (0, 'GOOD 38 EQUAL')
    assert tar_rows(out / TAR) == want
    assert receipt_rows(out / REC)[1] == want
    assert receipt_rows(out / REC)[2] == sha_of(out / TAR)
    assert tree(feed) == before


# ---------- rules that always hold ----------

FILE = st.from_regex(r'[a-z_]{1,8}\.r[1-9]\.(arrow|fsync\.tsv)', fullmatch=True)
FILES = st.dictionaries(FILE, st.binary(max_size=1500), max_size=6)


@settings(max_examples=30, deadline=None)
@given(live=st.dictionaries(st.integers(0, 47), FILES, min_size=1, max_size=4),
       sealed=st.dictionaries(st.integers(0, 47), st.binary(max_size=200), max_size=4), data=st.data())
def test_property_members_are_the_live_files_of_the_hour(tmp_path_factory, live, sealed, data):
    """Any hours on two days, any files, sealed or not: exactly live/hour=H, or a refusal when it holds no file."""
    root = tmp_path_factory.mktemp('p')
    src, dst = root / 'feed_v2', root / 'sea'
    dst.mkdir()
    start = datetime.datetime(2026, 10, 22, tzinfo=UTC)

    def stamp(k: int) -> str:
        return (start + datetime.timedelta(hours=k)).strftime('%Y%m%d%H')
    for k, files in live.items():
        (src / 'live' / ('hour=' + stamp(k))).mkdir(parents=True)
        for name, body in files.items():
            put(src / 'live' / ('hour=' + stamp(k)) / name, body)
    for k, body in sealed.items():
        put(src / 'sealed' / ('day=' + stamp(k)[:8]) / 'trade' / ('hour=%s.parquet' % stamp(k)[8:]), body)
    k = data.draw(st.sampled_from(sorted(live)))
    rc, text, _ = call(new_program(), *hour_args(src, dst, hour=stamp(k), now=stamp(k + 1)))
    if not live[k]:
        assert (rc, text[:17], listing(dst)) == (3, 'REFUSED NO HOURS:', [])
        return
    want = {'live/hour=%s/%s' % (stamp(k), n): (len(b), sha(b)) for n, b in live[k].items()}
    tar = dst / ('feed_v2_hour=%s.tar' % stamp(k))
    assert (rc, text.split(' EQUAL')[0]) == (0, 'GOOD %d' % len(want))
    assert tar_rows(tar) == want
    assert receipt_rows(Path(str(tar) + '.sha256.tsv'))[1] == want
    assert call(new_program(), '--dst', str(dst), '--hour', stamp(k), '--verdict')[0] == 0


# ---------- speed ----------

SPY: dict[str, list[str] | None] = {'seen': None}


def spy(event: str, a: tuple) -> None:
    seen = SPY['seen']
    if seen is not None and event in ('open', 'os.listdir', 'os.scandir') and a and isinstance(a[0], (str, bytes, os.PathLike)):
        seen.append(os.fsdecode(a[0]))


@functools.cache
def spy_on() -> bool:
    """Python tells the spy of every file opened and every folder listed. It cannot be taken off, only told to rest."""
    sys.addaudithook(spy)
    return True


def opened_under(folder: Path, *argv: str) -> tuple[int, int]:
    """The exit code, and how many times a file or folder under this folder was opened."""
    c = new_program()
    assert spy_on()
    seen: list[str] = []
    SPY['seen'] = seen
    try:
        rc = call(c, *argv)[0]
    finally:
        SPY['seen'] = None
    return rc, sum(1 for p in seen if Path(p) == folder or folder in Path(p).parents)


def test_speed_hour_copy_opens_nothing_under_sealed(feed, out):
    """Ruling 1, tester3 point 4: no file under sealed/ is opened. The design's step 2: the folder is not walked.

    The bar of 20 s is for planted files of about 7 MB, read five times and written once: under a second on any disk
    of the lab, so 20 s only catches a copy that hangs or repeats its work. The real hour has no bar (ruling 1).
    """
    for k in range(17):
        put(feed / 'live' / ('hour=' + H) / ('stream%02d.r1.arrow' % k), os.urandom(400_000))
        put(feed / 'sealed' / 'day=20261022' / ('stream%02d' % k) / 'hour=22.parquet', os.urandom(50_000))
    t0 = time.perf_counter()
    rc, opens = opened_under(feed / 'sealed', *hour_args(feed, out))
    secs = time.perf_counter() - t0
    assert (rc, opens) == (0, 0)
    assert secs < 20, secs
    # the spy does see: the live files in this copy, and the sealed files in the sealed-hour copy
    other = out / 'other'
    other.mkdir()
    assert opened_under(feed / 'live', *hour_args(feed, other))[1] >= 19
    assert opened_under(feed / 'sealed', *hour_args(feed, out), '--sealed-only')[1] >= 20


# ---------- the real hour ----------

def newest_real_hour() -> str:
    """Ruling 1, tester3 point 3: before this UTC hour, quiet for 10 minutes, with an old receipt on the archive."""
    now = datetime.datetime.now(UTC).strftime('%Y%m%d%H')
    why = []
    for d in sorted(REAL_LIVE.glob('hour=' + '[0-9]' * 10), reverse=True):
        hour = d.name.removeprefix('hour=')
        files = [p for p in d.iterdir() if p.is_file()]
        if hour >= now:
            why.append('%s: not before the UTC hour %s' % (hour, now))
        elif not files:
            why.append('%s: holds no file' % hour)
        elif time.time() - max(p.stat().st_mtime for p in files) < 600:
            why.append('%s: a file changed in the last 10 minutes' % hour)
        elif not (REAL_ARCHIVE / ('feed_v2_hour=%s.tar.sha256.tsv' % hour)).is_file():
            why.append('%s: no old receipt to be read in %s' % (hour, REAL_ARCHIVE))
        else:
            return hour
    pytest.fail('no real hour fits: ' + ('; '.join(why) or 'no hour folder to be read in %s' % REAL_LIVE))


def test_real_closed_hour_equals_the_live_lines_of_its_old_receipt(tmp_path):
    """The request's Accepted when 1, on the recorder's own files. The tar of some GB is deleted whatever happens."""
    c = new_program()
    hour = newest_real_hour()
    name = 'feed_v2_hour=%s.tar' % hour
    old = receipt_rows(REAL_ARCHIVE / (name + '.sha256.tsv'))[1]
    old_live = {n: v for n, v in old.items() if n.startswith('live/')}
    dst = tmp_path / 'copy'
    dst.mkdir()
    try:
        t0 = time.perf_counter()
        rc, text, err = call(c, '--src', str(REAL_LIVE.parent), '--dst', str(dst), '--hour', hour)
        secs = time.perf_counter() - t0
        assert rc == 0, text + err
        print('real hour %s: %d members, %d bytes, %.1f s, %d sealed lines in the old receipt' % (
            hour, len(old_live), (dst / name).stat().st_size, secs, len(old) - len(old_live)))
        assert listing(dst) == [name, name + '.sha256.tsv']
        _, new, tar_sha = receipt_rows(dst / (name + '.sha256.tsv'))
        assert len(new) > 0
        assert new == old_live
        assert all(n.startswith('sealed/') for n in set(old) - set(new))
        assert text.startswith('GOOD %d EQUAL %s hours 1 bytes ' % (len(new), hour))
        assert tar_rows(dst / name) == new
        assert live_rows(REAL_LIVE.parent, hour) == new
        assert sha_of(dst / name) == tar_sha
    finally:
        for p in dst.iterdir():
            if p.is_file():
                p.unlink()
