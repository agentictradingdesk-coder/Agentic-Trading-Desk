"""The 20 tests of the old program, brought over (ruling 1 of feed_hour_copy_parts_only, "tester3 (T2)", point 1).

Source: DSK/scripts/test_copy_feed_v2_day_v1.py. What is asserted is as it was, but for test 12, which changes as the
design says (The change, point 3): two members instead of three, and "GOOD 2 EQUAL" twice.
Two things about how they run differ: the program is the one in src/, and it is called by its main() inside the test
process, so that a missing program fails every test and a planted fault is seen. The new tests are in
test_hour_parts_only.py.
"""
import collections
import contextlib
import hashlib
import io
import os
import subprocess
import tarfile
from pathlib import Path

import pytest


def run(*a: str) -> "subprocess.CompletedProcess[str]":
    """The program's main() with these arguments: its exit code and what it printed."""
    import copy_feed_v2_day_v1 as c
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = c.main(list(a))
        except SystemExit as e:
            rc = e.code
    assert isinstance(rc, int), rc
    return subprocess.CompletedProcess(list(a), rc, out.getvalue(), err.getvalue())


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tar_names(p) -> list[str]:
    with tarfile.open(p) as t:
        return t.getnames()


@pytest.fixture
def src(tmp_path):
    r = tmp_path / 'feed_v2'
    for h in ('2026102222', '2026102223', '2026102300'):
        d = r / 'live' / ('hour=' + h)
        d.mkdir(parents=True)
        (d / 'trade.r1.arrow').write_bytes(os.urandom(5000) + h.encode())
        (d / 'trade.r1.fsync.tsv').write_text('row %s\n' % h)
    (r / 'health').mkdir()
    (r / 'health' / 'health_2026-10-22.jsonl').write_text('{"a":1}\n')
    (r / 'health' / 'health_2026-10-23.jsonl').write_text('{"a":2}\n')
    (r / 'state').mkdir()
    (r / 'state' / 'last_ids.json').write_text('{}')
    (r / 'marks').mkdir()
    (r / 'marks' / 'marks_2026-10-22.tsv').write_text('GAP\tBTC\t1\n')
    (r / 'marks' / 'marks_2026-10-23.tsv').write_text('GAP\tETH\t2\n')
    for hh in ('22', '23'):
        d = r / 'sealed' / 'day=20261022' / 'trade'
        d.mkdir(parents=True, exist_ok=True)
        (d / ('hour=%s.parquet' % hh)).write_bytes(os.urandom(300))
    (r / 'sealed' / 'day=20261022' / 'MANIFEST.tsv').write_text('m\n')
    (r / 'sealed' / 'day=20261023' / 'trade').mkdir(parents=True)
    (r / 'sealed' / 'day=20261023' / 'trade' / 'hour=00.parquet').write_bytes(b'x')
    return r


@pytest.fixture
def dst(tmp_path):
    d = tmp_path / 'sea'
    d.mkdir()
    return d


def args(src, dst, day='2026-10-22', now='2026102301'):
    return ['--src', str(src), '--dst', str(dst), '--day', day, '--now-hour', now]


def test_1_copies_only_that_day_and_reads_back(src, dst):
    p = run(*args(src, dst))
    assert p.returncode == 0, p.stdout + p.stderr
    tar = dst / 'feed_v2_2026-10-22.tar'
    assert tar.exists()
    names = sorted(tar_names(tar))
    assert names == sorted(['live/hour=2026102222/trade.r1.arrow', 'live/hour=2026102222/trade.r1.fsync.tsv',
                            'live/hour=2026102223/trade.r1.arrow', 'live/hour=2026102223/trade.r1.fsync.tsv',
                            'health/health_2026-10-22.jsonl', 'marks/marks_2026-10-22.tsv', 'state/last_ids.json',
                            'sealed/day=20261022/MANIFEST.tsv', 'sealed/day=20261022/trade/hour=22.parquet',
                            'sealed/day=20261022/trade/hour=23.parquet'])
    assert 'GOOD 10 EQUAL' in p.stdout


def test_2_member_bytes_equal_source(src, dst):
    run(*args(src, dst))
    with tarfile.open(dst / 'feed_v2_2026-10-22.tar') as t:
        for m in t.getmembers():
            f = t.extractfile(m)
            assert f is not None
            assert hashlib.sha256(f.read()).hexdigest() == sha(src / m.name)


def test_3_receipt_lists_every_member_and_tar_sha(src, dst):
    run(*args(src, dst))
    rows = (dst / 'feed_v2_2026-10-22.tar.sha256.tsv').read_text().splitlines()
    body = [r.split('\t') for r in rows if not r.startswith('#')]
    assert len(body) == 10
    for name, nbytes, h in body:
        assert h == sha(src / name) and int(nbytes) == os.path.getsize(src / name)
    assert ('# tar_sha256\t' + sha(dst / 'feed_v2_2026-10-22.tar')) in rows


def test_4_refuses_open_day(src, dst):
    # the current hour is inside the day: an hour may still be written
    p = run(*args(src, dst, day='2026-10-23', now='2026102300'))
    assert p.returncode == 3 and 'OPEN' in p.stdout
    assert not any(dst.iterdir())


def test_5_refuses_day_with_no_hours(src, dst):
    p = run(*args(src, dst, day='2026-10-20'))
    assert p.returncode == 3 and 'NO HOURS' in p.stdout
    assert not any(dst.iterdir())


def test_6_never_writes_over_existing_tar(src, dst):
    (dst / 'feed_v2_2026-10-22.tar').write_bytes(b'old')
    p = run(*args(src, dst))
    assert p.returncode == 4
    assert (dst / 'feed_v2_2026-10-22.tar').read_bytes() == b'old'


def test_7_verdict_detects_damage(src, dst):
    assert run(*args(src, dst)).returncode == 0
    v = run('--dst', str(dst), '--day', '2026-10-22', '--verdict')
    assert v.returncode == 0 and 'GOOD 10 EQUAL' in v.stdout
    t = dst / 'feed_v2_2026-10-22.tar'
    b = bytearray(t.read_bytes())
    b[600] ^= 0xFF  # inside the first member's data
    os.chmod(t, 0o644)
    t.write_bytes(bytes(b))
    v = run('--dst', str(dst), '--day', '2026-10-22', '--verdict')
    assert v.returncode == 5 and 'BAD' in v.stdout


def test_8_source_untouched(src, dst):
    before = {str(p): sha(p) for p in src.rglob('*') if p.is_file()}
    run(*args(src, dst))
    after = {str(p): sha(p) for p in src.rglob('*') if p.is_file()}
    assert before == after


def test_9_no_tmp_left_on_success(src, dst):
    run(*args(src, dst))
    assert sorted(p.name for p in dst.iterdir()) == ['feed_v2_2026-10-22.tar', 'feed_v2_2026-10-22.tar.sha256.tsv']


def test_10_file_changing_during_copy_is_bad(src, dst, monkeypatch):
    import copy_feed_v2_day_v1 as c
    real = c.sha_file
    hit = {'n': 0}

    def flaky(p):
        h = real(p)
        if p.endswith('hour=2026102223/trade.r1.arrow'):
            hit['n'] += 1
            if hit['n'] == 2:
                return '0' * 64  # the source read again after the tar differs
        return h
    monkeypatch.setattr(c, 'sha_file', flaky)
    rc = c.main(args(src, dst))
    assert rc == 5
    assert not (dst / 'feed_v2_2026-10-22.tar').exists()


def test_11_tar_read_back_differs_is_bad(src, dst, monkeypatch):
    import copy_feed_v2_day_v1 as c
    monkeypatch.setattr(c, 'sha_stream', lambda f: '0' * 64)  # every member read back from the tar differs
    rc = c.main(args(src, dst))
    assert rc == 5
    assert not (dst / 'feed_v2_2026-10-22.tar').exists()


def hargs(src, dst, hour='2026102222', now='2026102223'):
    return ['--src', str(src), '--dst', str(dst), '--hour', hour, '--now-hour', now]


def test_12_hour_copies_only_that_hour(src, dst):
    # CHANGED (design, The change, point 3): the sealed file of the hour is no longer a member
    p = run(*hargs(src, dst))
    assert p.returncode == 0, p.stdout + p.stderr
    t = dst / 'feed_v2_hour=2026102222.tar'
    assert sorted(tar_names(t)) == ['live/hour=2026102222/trade.r1.arrow', 'live/hour=2026102222/trade.r1.fsync.tsv']
    assert 'GOOD 2 EQUAL' in p.stdout
    v = run('--dst', str(dst), '--hour', '2026102222', '--verdict')
    assert v.returncode == 0 and 'GOOD 2 EQUAL' in v.stdout


def test_13_hour_refused_while_open(src, dst):
    p = run(*hargs(src, dst, hour='2026102223', now='2026102223'))
    assert p.returncode == 3 and 'OPEN' in p.stdout
    assert not any(dst.iterdir())


def test_14_hour_missing_refused(src, dst):
    p = run(*hargs(src, dst, hour='2026102210', now='2026102223'))
    assert p.returncode == 3 and 'NO HOURS' in p.stdout


def test_15_day_or_hour_not_both(src, dst):
    p = run('--src', str(src), '--dst', str(dst), '--day', '2026-10-22', '--hour', '2026102222')
    assert p.returncode == 2


def test_16_state_snapshot_may_change_while_copying(src, dst, monkeypatch):
    # state/last_ids.json is rewritten by the live feed: it is copied as one snapshot, never judged by a re-read
    import copy_feed_v2_day_v1 as c
    real = c.sha_file

    def moving(p):
        if p.endswith('state/last_ids.json'):
            Path(p).write_text('{"moved": %d}' % os.getpid())
        return real(p)
    monkeypatch.setattr(c, 'sha_file', moving)
    assert c.main(args(src, dst)) == 0
    assert 'state/last_ids.json' in tar_names(dst / 'feed_v2_2026-10-22.tar')


def test_17_refuses_when_target_lacks_room(src, dst, monkeypatch):
    import copy_feed_v2_day_v1 as c
    usage = collections.namedtuple('usage', 'total used free')
    monkeypatch.setattr(c.shutil, 'disk_usage', lambda p: usage(10 ** 6, 10 ** 6 - 100, 100))
    assert c.main(args(src, dst)) == 6
    assert not any(dst.iterdir())


def test_18_sealed_only_hour(src, dst):
    s = src / 'sealed' / 'day=20261022'
    (s / 'SEALED_2026102222.ok').write_text('ok\n')
    p = run(*hargs(src, dst), '--sealed-only')
    assert p.returncode == 0, p.stdout + p.stderr
    t = dst / 'feed_v2_sealed_hour=2026102222.tar'
    assert sorted(tar_names(t)) == ['sealed/day=20261022/MANIFEST.tsv', 'sealed/day=20261022/SEALED_2026102222.ok',
                                    'sealed/day=20261022/trade/hour=22.parquet']
    v = run('--dst', str(dst), '--hour', '2026102222', '--sealed-only', '--verdict')
    assert v.returncode == 0 and 'GOOD 3 EQUAL' in v.stdout


def test_19_sealed_only_needs_ok_marker(src, dst):
    p = run(*hargs(src, dst), '--sealed-only')
    assert p.returncode == 3 and 'NOT SEALED' in p.stdout
    assert not any(dst.iterdir())


def test_20_manifest_may_grow_while_copying(src, dst, monkeypatch):
    # the day MANIFEST gets the next hour's rows: copied as one snapshot, never judged by a re-read
    import copy_feed_v2_day_v1 as c
    (src / 'sealed' / 'day=20261022' / 'SEALED_2026102222.ok').write_text('ok\n')
    real = c.sha_file

    def growing(p):
        if p.endswith('MANIFEST.tsv'):
            with open(p, 'a') as f:
                f.write('more\n')
        return real(p)
    monkeypatch.setattr(c, 'sha_file', growing)
    assert c.main(hargs(src, dst) + ['--sealed-only']) == 0
