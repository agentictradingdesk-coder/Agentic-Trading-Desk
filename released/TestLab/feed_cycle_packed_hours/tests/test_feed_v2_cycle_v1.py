# Tests for feed_v2_cycle_v1.py (DSK, 22 Oct 2026, PAPER F258).
# The 6 old tests, brought over with only their path lines changed (ruling 1, tester4 points 1 and 2).
import os, sys, time
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), 'src')
sys.dont_write_bytecode = True  # nothing is written in the DSK folder
sys.path.insert(0, SRC)
sys.path.append('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts')
import feed_v2_cycle_v1 as cy  # noqa: E402

# DSK/scripts holds a file of the same name: without this the tests would pass on the old file, with no code here
assert os.path.realpath(os.path.dirname(str(cy.__file__))) == os.path.realpath(SRC), 'not the file of src/: %s' % cy.__file__


@pytest.fixture
def root(tmp_path):
    src = tmp_path / 'feed_v2'
    old = time.time() - 7200
    for h in ('2026102010', '2026102011'):
        d = src / 'live' / ('hour=' + h)
        d.mkdir(parents=True)
        for fn in ('trade.r1.arrow', 'trade.r1.fsync.tsv'):
            (d / fn).write_bytes(os.urandom(300))
            os.utime(d / fn, (old, old))
        s = src / 'sealed' / 'day=20261020' / 'trade'
        s.mkdir(parents=True, exist_ok=True)
        (s / ('hour=%s.parquet' % h[8:])).write_bytes(os.urandom(100))
    (src / 'sealed' / 'day=20261020' / 'SEALED_2026102010.ok').write_text('ok\n')
    dst = tmp_path / 'sea'
    return src, dst


def test_1_copies_sealed_with_ok_and_quiet_live(root):
    src, dst = root
    cy.main(['--src', str(src), '--dst', str(dst), '--no-purge'])
    names = sorted(os.listdir(dst))
    assert 'feed_v2_sealed_hour=2026102010.tar' in names
    assert 'feed_v2_sealed_hour=2026102011.tar' not in names  # no .ok yet
    assert 'feed_v2_hour=2026102010.tar' in names and 'feed_v2_hour=2026102011.tar' in names


def test_2_live_hour_with_recent_write_waits(root):
    src, dst = root
    (src / 'live' / 'hour=2026102011' / 'trade.r1.fsync.tsv').write_text('fresh\n')
    cy.main(['--src', str(src), '--dst', str(dst), '--no-purge'])
    assert 'feed_v2_hour=2026102011.tar' not in os.listdir(dst)


def test_3_second_pass_copies_nothing_again(root, capsys):
    src, dst = root
    cy.main(['--src', str(src), '--dst', str(dst), '--no-purge'])
    capsys.readouterr()
    cy.main(['--src', str(src), '--dst', str(dst), '--no-purge'])
    out = capsys.readouterr().out
    assert 'COPY' not in out


def test_4_purge_removes_old_hour_with_both_copies(root):
    src, dst = root
    cy.main(['--src', str(src), '--dst', str(dst)])  # hours of 2026-10-20 are far older than 12 h now
    assert not (src / 'live' / 'hour=2026102010').exists()
    assert (src / 'live' / 'hour=2026102011').exists()  # no sealed copy: kept


def test_5_second_copy_of_sealed_tars(root):
    src, dst = root
    wd = dst.parent / 'wd'
    cy.main(['--src', str(src), '--dst', str(dst), '--no-purge', '--second', str(wd)])
    assert (wd / 'feed_v2_sealed_hour=2026102010.tar').exists()
    assert (wd / 'feed_v2_sealed_hour=2026102010.tar.sha256.tsv').exists()


def test_6_sealed_day_copy_due_from_d_plus_1_03z():
    import feed_v2_cycle_v1 as fc
    assert not fc.day_copy_due('20261118', '2026111823')
    assert not fc.day_copy_due('20261118', '2026111901')
    assert not fc.day_copy_due('20261118', '2026111902')
    assert fc.day_copy_due('20261118', '2026111903')
    assert fc.day_copy_due('20261118', '2026111913')
    assert fc.day_copy_due('20261117', '2026111900')
