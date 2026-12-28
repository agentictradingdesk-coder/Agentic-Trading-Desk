"""T3 extras: the refusal lines and edges the T2 files do not reach. All on planted files.

Every expectation is today's behaviour, which ruling 1 orders to stay ("same words and codes as today").
"""
import collections
import os
import tarfile
import types
from pathlib import Path

import pytest
from test_hour_parts_only import (
    DAY,
    H,
    LIVE_2,
    NOW,
    REC,
    SEALED_22,
    TAR,
    call,
    hour_args,
    listing,
    new_program,
    plant,
    put,
    receipt_rows,
    sha_of,
    tar_rows,
)

SEALED_TAR = 'feed_v2_sealed_hour=2026102222.tar'
MANIFEST = 'sealed/day=20261022/MANIFEST.tsv'


@pytest.fixture
def feed(tmp_path: Path) -> Path:
    return plant(tmp_path / 'feed_v2')


@pytest.fixture
def out(tmp_path: Path) -> Path:
    d = tmp_path / 'sea'
    d.mkdir()
    return d


def verdict(out: Path) -> tuple[int, str]:
    return call(new_program(), '--dst', str(out), '--hour', H, '--verdict')[:2]


def rewrite_receipt(out: Path, body: list[str]) -> None:
    """A receipt with these member lines and the true sha256 of the tar that is there."""
    (out / REC).write_text('# by hand\n' + ''.join(x + '\n' for x in body) + '# tar_sha256\t%s\n' % sha_of(out / TAR))


def member_lines(out: Path) -> list[str]:
    return ['%s\t%d\t%s' % (n, size, digest) for n, (size, digest) in tar_rows(out / TAR).items()]


# ---------- arguments ----------

@pytest.mark.parametrize(('argv', 'words'), [
    (['--day', '2026-10-22', '--sealed-only'], 'error: --sealed-only needs --hour\n'),
    (['--hour', H, '--sealed-day'], 'error: --sealed-day needs --day\n'),
    (['--hour', H], 'error: --src is needed to copy\n'),
    ([], 'error: one of the arguments --day --hour is required\n'),
])
def test_extra_wrong_arguments_exit_2_with_their_words(out, argv, words):
    rc, text, err = call(new_program(), '--dst', str(out), *argv)
    assert (rc, text) == (2, '')
    assert err.endswith(words), err
    assert listing(out) == []


def test_extra_dst_is_required(feed):
    rc, _, err = call(new_program(), '--src', str(feed), '--hour', H)
    assert rc == 2
    assert err.endswith('error: the following arguments are required: --dst\n')


@pytest.mark.parametrize('argv', [['--hour', '2026102225'], ['--hour', '2026133222'], ['--day', '2026-10-32']])
def test_extra_an_hour_or_day_that_does_not_exist_raises(feed, out, argv):
    with pytest.raises(ValueError):
        call(new_program(), '--src', str(feed), '--dst', str(out), *argv)
    assert listing(out) == []


# ---------- verdict ----------

def test_extra_verdict_on_an_unreadable_tar(out):
    (out / TAR).write_bytes(b'this is no tar file ' * 100)
    rewrite_receipt(out, [])
    rc, text = verdict(out)
    assert rc == 5
    head = 'BAD unreadable %s: ' % (out / TAR)
    assert text.startswith(head)
    assert len(text) > len(head) + 1  # the reason follows


def test_extra_verdict_when_the_disk_gives_an_error(feed, out, monkeypatch):
    c = new_program()
    assert call(c, *hour_args(feed, out))[0] == 0

    def broken(tar, want):
        raise OSError('disk gone')
    monkeypatch.setattr(c, 'readback', broken)
    assert verdict(out) == (5, 'BAD unreadable %s: disk gone\n' % (out / TAR))


def test_extra_verdict_member_too_many_or_missing(feed, out):
    assert call(new_program(), *hour_args(feed, out))[0] == 0
    lines = member_lines(out)
    rewrite_receipt(out, lines[:1])
    assert verdict(out) == (5, 'BAD 1 differ, first %s\n' % LIVE_2[1])
    rewrite_receipt(out, [*lines, 'live/hour=2026102222/gone.r1.arrow\t1\t' + '0' * 64])
    assert verdict(out) == (5, 'BAD 1 differ, first live/hour=2026102222/gone.r1.arrow\n')


def test_extra_verdict_tar_hash_alone(feed, out):
    assert call(new_program(), *hour_args(feed, out))[0] == 0
    with open(out / TAR, 'ab') as f:
        f.write(b'\0')  # after the end of the tar: every member still reads back equal
    assert verdict(out) == (5, 'BAD 1 differ, first <tar sha256>\n')


def test_extra_verdict_receipt_without_the_tar_hash_is_bad(feed, out):
    assert call(new_program(), *hour_args(feed, out))[0] == 0
    (out / REC).write_text(''.join(x + '\n' for x in member_lines(out)))
    assert verdict(out) == (5, 'BAD 1 differ, first <tar sha256>\n')


def test_extra_verdict_passes_over_blank_and_comment_lines(feed, out):
    assert call(new_program(), *hour_args(feed, out))[0] == 0
    a, b = member_lines(out)
    rewrite_receipt(out, [a, '', '# a remark', b])
    rc, text = verdict(out)
    assert (rc, text[:12]) == (0, 'GOOD 2 EQUAL')


def test_extra_verdict_with_a_receipt_and_no_tar(feed, out):
    assert call(new_program(), *hour_args(feed, out))[0] == 0
    (out / TAR).unlink()
    assert verdict(out) == (5, 'BAD missing %s or its receipt\n' % (out / TAR))


def test_extra_verdict_of_a_sealed_day(feed, out):
    assert call(new_program(), '--src', str(feed), '--dst', str(out), *DAY, '--sealed-day')[0] == 0
    tar = out / 'feed_v2_sealed_day=20261022.tar'
    assert call(new_program(), '--dst', str(out), '--day', '2026-10-22', '--sealed-day', '--verdict')[:2] == (
        0, 'GOOD 4 EQUAL 2026-10-22 tar %s sha16 %s\n' % (tar, sha_of(tar)[:16]))


# ---------- which files ----------

def test_extra_members_of_a_sealed_day_and_which_file_is_an_ok(feed):
    day = feed / 'sealed' / 'day=20261022'
    put(day / 'SEALED_note.txt', b'no ok file')
    put(day / 'other.ok', b'no ok file')
    put(day / 'trade' / 'SEALED_2026102223.ok', b'not directly in the day')
    oks, mem = new_program().members(str(feed), '2026-10-22', sealed_day=True)
    d = 'sealed/day=20261022/'
    assert oks == [d + 'SEALED_2026102222.ok']
    assert mem == [d + n for n in ('MANIFEST.tsv', 'SEALED_2026102222.ok', 'SEALED_note.txt', 'other.ok',
                                   'trade/SEALED_2026102223.ok', 'trade/hour=22.parquet', 'trade/hour=23.parquet')]


def test_extra_members_of_a_sealed_hour_in_order_and_without_a_manifest(feed):
    day = feed / 'sealed' / 'day=20261022'
    put(day / 'book' / 'hour=22.parquet', b'b')
    ok = 'sealed/day=20261022/SEALED_2026102222.ok'
    book = 'sealed/day=20261022/book/hour=22.parquet'
    c = new_program()
    assert c.members(str(feed), '2026-10-22', H, sealed_only=True) == ([ok], [book, SEALED_22, MANIFEST, ok])
    (feed / MANIFEST).unlink()
    assert c.members(str(feed), '2026-10-22', H, sealed_only=True) == ([ok], [book, SEALED_22, ok])


def test_extra_calls_with_the_default_kind_are_the_whole_day(feed, out, capsys):
    c = new_program()
    hours, mem = c.members(str(feed), '2026-10-22')
    assert hours == ['hour=2026102222', 'hour=2026102223']
    assert len(mem) == 11
    tar = str(out / 'feed_v2_2026-10-22.tar')
    assert c.names(str(out), '2026-10-22') == (tar, tar + '.sha256.tsv')
    assert c.copy(str(feed), str(out), '2026-10-22', '2026102300') == 0  # the first hour after the day
    assert c.verdict(str(out), '2026-10-22') == 0
    assert [x[:13] for x in capsys.readouterr().out.splitlines()] == ['GOOD 11 EQUAL'] * 2


def test_extra_an_hour_still_to_come_is_open(feed, out):
    assert call(new_program(), *hour_args(feed, out, hour='2026102300', now=H))[:2] == (
        3, 'REFUSED OPEN: 2026102300 is not closed (now hour 2026102222)\n')


# ---------- edges of the limits ----------

@pytest.mark.parametrize(('age', 'want'), [(3600, 0), (3599, 3)])
def test_extra_sealed_day_needs_60_quiet_minutes(feed, out, monkeypatch, age, want):
    c = new_program()
    t = 1_792_800_000
    for p in feed.rglob('*'):
        if p.is_file():
            os.utime(p, (t, t))
    monkeypatch.setattr(c, 'time', types.SimpleNamespace(time=lambda: float(t + age)))
    rc, text, _ = call(c, '--src', str(feed), '--dst', str(out), *DAY, '--sealed-day')
    assert rc == want
    if want:
        assert text == 'REFUSED CHANGING: %s changed in the last 60 min\n' % MANIFEST
        assert listing(out) == []


def test_extra_room_is_asked_of_the_target_and_just_enough_is_enough(feed, out, monkeypatch):
    c = new_program()
    put(feed / LIVE_2[0], b'a' * 900)
    put(feed / LIVE_2[1], b'b' * 100)
    need = 1000 * 1.1
    asked = []
    usage = collections.namedtuple('usage', 'total used free')

    def disk(p):
        asked.append(p)
        return usage(10 ** 9, 0, need)
    monkeypatch.setattr(c.shutil, 'disk_usage', disk)
    assert call(c, *hour_args(feed, out))[0] == 0
    assert asked == [str(out)]


# ---------- what stands beside the copy ----------

@pytest.mark.parametrize('name', [TAR, REC])
def test_extra_a_tmp_file_that_is_there_is_never_written_over(feed, out, name):
    tmp = out / ('%s.tmp_%d' % (name, os.getpid()))
    tmp.write_bytes(b'old')
    with pytest.raises(FileExistsError):
        call(new_program(), *hour_args(feed, out))
    assert tmp.read_bytes() == b'old'
    assert not (out / TAR).exists()
    assert not (out / REC).exists()


def test_extra_a_receipt_that_appears_while_copying_is_kept(feed, out, monkeypatch):
    c = new_program()
    real = c.sha_file

    def other_receipt_first(p):
        (out / REC).write_bytes(b'other')
        return real(p)
    monkeypatch.setattr(c, 'sha_file', other_receipt_first)
    tmp = '%s.tmp_%d' % (out / TAR, os.getpid())
    assert call(c, *hour_args(feed, out))[:2] == (
        4, 'REFUSED EXISTS late: %s; copy kept as %s\n' % (out / TAR, tmp))
    assert (out / REC).read_bytes() == b'other'
    assert not (out / TAR).exists()
    assert listing(out) == sorted([REC, '%s.tmp_%d' % (TAR, os.getpid()), '%s.tmp_%d' % (REC, os.getpid())])


def test_extra_the_manifest_that_grows_is_stored_as_first_read(feed, out, monkeypatch):
    """The old test 20 hooks a read that never happens for a snapshot; here the growth is real, before the tar is made."""
    c = new_program()
    real = c.sha_file
    first = (feed / MANIFEST).read_bytes()

    def growing(p):
        with open(feed / MANIFEST, 'ab') as f:
            f.write(b'the next hour\n' * 100)
        return real(p)
    monkeypatch.setattr(c, 'sha_file', growing)
    rc, text, _ = call(c, *hour_args(feed, out), '--sealed-only')
    assert (rc, text[:12]) == (0, 'GOOD 3 EQUAL')
    assert (feed / MANIFEST).stat().st_size > len(first)
    with tarfile.open(out / SEALED_TAR) as t:
        f = t.extractfile(MANIFEST)
        assert f is not None
        assert f.read() == first
    assert receipt_rows(out / (SEALED_TAR + '.sha256.tsv'))[1] == tar_rows(out / SEALED_TAR)


def test_extra_the_tar_is_made_for_the_hour_asked_at_the_given_clock(feed, out):
    """The exact names in the target folder (the lab disk finds a name in any case, a listing does not)."""
    assert call(new_program(), *hour_args(feed, out, now=NOW))[0] == 0
    assert call(new_program(), *hour_args(feed, out, now=NOW), '--sealed-only')[0] == 0
    assert listing(out) == sorted([TAR, REC, SEALED_TAR, SEALED_TAR + '.sha256.tsv'])
