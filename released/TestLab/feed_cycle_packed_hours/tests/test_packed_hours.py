"""New tests of feed_cycle_packed_hours: a sealed hour that only the sealed-day tar holds is counted as packed, not as bad.

Where each expectation comes from (nothing here is the tester's own rule):
- the four cases of a sealed hour, the two printed lines, Examples 1 to 3: the request (ASK.md);
- the old edition beside the new one, the real names planted as tiny files, its three equalities: ruling 1
  (testlab/rulings/feed_cycle_packed_hours_1.md);
- all other printed words: "as today", today being the old edition, sha256 7948c9e09f713caa.
The 6 old tests are in test_feed_v2_cycle_v1.py. The separate count is packed_by_names() below.
No test gives a program the real --src or --dst.
"""
import contextlib
import functools
import hashlib
import io
import os
import re
import runpy
import shutil
import sys
import tarfile
import time
import types
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

DSK = Path('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts')
SRC = Path(__file__).resolve().parent.parent / 'src'
sys.dont_write_bytecode = True  # nothing is written in the DSK folder
sys.path.insert(0, str(SRC))
sys.path.append(str(DSK))
import feed_v2_cycle_v1 as cy  # noqa: E402

# DSK/scripts holds a file of the same name: without this the tests would pass on the old file, with no code here
assert Path(str(cy.__file__)).resolve().parent == SRC, 'not the file of src/: %s' % cy.__file__

OLD_SHA = '7948c9e09f713caa'
REAL_SEALED = Path('${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed')  # real_sample
REAL_ARCHIVE = Path('/Volumes/SEAGATE8/volat_archive/feed_v2')

H = '2026102010'
HOUR_TAR = 'feed_v2_sealed_hour=2026102010.tar'
DAY_TAR = 'feed_v2_sealed_day=20261020.tar'
REC = '.sha256.tsv'
PACKED_1 = 'SEALED PACKED 1 hours: in the sealed-day tar'


# ---------- running the two editions ----------

@functools.cache
def old_edition() -> types.ModuleType:
    """The edition before this change, found by its hash so that it is still found after the swap. Run from its text."""
    for p in sorted(DSK.glob('feed_v2_cycle_v1.py*')):
        if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest().startswith(OLD_SHA):
            mod = types.ModuleType('old_feed_v2_cycle')
            mod.__file__ = str(p)
            path = list(sys.path)
            try:
                exec(compile(p.read_text(), str(p), 'exec'), vars(mod))
            finally:
                sys.path[:] = path  # its own first lines put the DSK folder in front
            return mod
    raise AssertionError('no file feed_v2_cycle_v1.py* in %s has a sha256 that starts with %s' % (DSK, OLD_SHA))


def run(mod: types.ModuleType, src: Path, dst: Path, *more: str) -> list[str]:
    """One pass: its printed lines. The exit code is 0 at the end of every pass, also when copies are bad."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = mod.main(['--src', str(src), '--dst', str(dst), *more])
    assert rc == 0
    return out.getvalue().splitlines()


def counts(lines: list[str]) -> tuple[int, int]:
    """(packed hours, bad copies) as printed; packed is 0 when its line is not there."""
    ends = [m for x in lines if (m := re.fullmatch(r'CYCLE END bad copies (\d+) purge rc 0', x))]
    assert len(ends) == 1 and lines[-1] == ends[0][0], lines[-3:]
    packed = [x for x in lines if 'PACKED' in x]
    if not packed:
        return 0, int(ends[0][1])
    m = re.fullmatch(r'SEALED PACKED ([1-9]\d*) hours: in the sealed-day tar', packed[0])
    assert len(packed) == 1 and m, packed
    return int(m[1]), int(ends[0][1])


# ---------- the separate count: names only, no code of the program ----------

def packed_by_names(sealed: list[str], archive: list[str]) -> set[str]:
    """Hours with a SEALED_H.ok, no hour tar, and the hour receipt, the day tar and the day receipt there."""
    kinds: dict[tuple[str, bool], set[str]] = {}
    for n in archive:
        m = re.fullmatch(r'feed_v2_sealed_(hour|day)=(\d+)\.tar(\.sha256\.tsv)?', n)
        if m:
            kinds.setdefault((m[1], m[3] is not None), set()).add(m[2])
    hours = {m[1] for n in sealed if (m := re.fullmatch(r'SEALED_(\d{10})\.ok', n))}
    left = (hours & kinds.get(('hour', True), set())) - kinds.get(('hour', False), set())
    days = kinds.get(('day', False), set()) & kinds.get(('day', True), set())
    return {h for h in left if h[:8] in days}


# ---------- planted folders ----------

def put(p: Path, b: bytes) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b)


def make_old(root: Path) -> None:
    """Every file last changed two hours ago, the SEALED marks too (--sealed-day asks for 60 quiet minutes)."""
    t = int(time.time()) - 7200
    for p in root.rglob('*'):
        if p.is_file():
            os.utime(p, (t, t))


def seal(src: Path, hour: str, mark: bool = True) -> None:
    day = src / 'sealed' / ('day=' + hour[:8])
    put(day / 'trade' / ('hour=%s.parquet' % hour[8:]), ('sealed %s ' % hour).encode() * 9)
    if mark:
        put(day / ('SEALED_%s.ok' % hour), b'ok\n')


def live(src: Path, hour: str) -> None:
    for fn in ('trade.r1.arrow', 'trade.r1.fsync.tsv'):
        put(src / 'live' / ('hour=' + hour) / fn, ('%s %s ' % (fn, hour)).encode() * 9)


def day_copy(src: Path, dst: Path, day: str) -> None:
    """The sealed-day tar and its receipt, made by the copy program as the request says."""
    with contextlib.redirect_stdout(io.StringIO()) as out:
        rc = cy.cp.main(['--src', str(src), '--dst', str(dst), '--day', day, '--sealed-day'])
    assert rc == 0, out.getvalue()


@pytest.fixture
def first(tmp_path: Path) -> tuple[Path, Path]:
    """The folder of the request's Examples after its first pass: the hour tar and its receipt are there."""
    src, dst = tmp_path / 'feed_v2', tmp_path / 'sea'
    seal(src, H)
    seal(src, '2026102011', mark=False)
    live(src, H)
    live(src, '2026102011')
    make_old(src)
    run(cy, src, dst, '--no-purge')
    assert (dst / HOUR_TAR).is_file() and (dst / (HOUR_TAR + REC)).is_file()
    return src, dst


def plant_names(root: Path, sealed: list[tuple[str, str]], archive: list[str]) -> tuple[Path, Path]:
    """Names as tiny files: (day folder, SEALED_H.ok) on the Mac side, names in the archive; an empty live folder."""
    src, dst = root / 'feed_v2', root / 'sea'
    (src / 'live').mkdir(parents=True)
    dst.mkdir()
    for folder in {d for d, _ in sealed}:
        (src / 'sealed' / folder).mkdir(parents=True)
    for folder, n in sealed:
        (src / 'sealed' / folder / n).write_bytes(b'ok\n')
    for n in archive:
        (dst / n).write_bytes(b'x')
    return src, dst


def digest(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def tree(d: Path) -> dict[str, str]:
    return {str(p.relative_to(d)): digest(p) if p.is_file() else 'dir' for p in d.rglob('*')}


def what_is_held(d: Path) -> dict[str, object]:
    """Every file under a folder: a tar by its members, a receipt by its member lines, any other file by its bytes."""
    held: dict[str, object] = {}
    for p in sorted(d.rglob('*')):
        n = str(p.relative_to(d))
        if p.suffix == '.tar':
            with tarfile.open(p) as t:
                rows = {}
                for m in t.getmembers():
                    f = t.extractfile(m)
                    assert f is not None
                    rows[m.name] = hashlib.sha256(f.read()).hexdigest()
            held[n] = rows
        elif n.endswith(REC):
            held[n] = [x for x in p.read_text().splitlines() if not x.startswith('#')]
        else:
            held[n] = digest(p) if p.is_file() else 'dir'
    return held


# ---------- known answers: the request's examples ----------

def test_known_example_1_packed_hour(first):
    src, dst = first
    day_copy(src, dst, '2026-10-20')
    (dst / HOUR_TAR).unlink()
    before, mac = tree(dst), tree(src)
    for _ in range(2):  # a second pass over the same folders says the same
        lines = run(cy, src, dst, '--no-purge')
        assert lines == [PACKED_1, 'CYCLE END bad copies 0 purge rc 0']
        assert 'COPY' not in lines[0]
        assert tree(dst) == before and tree(src) == mac
    # the edition of today, on the same folders
    assert run(old_edition(), src, dst, '--no-purge') == [
        'SEALED COPY ' + H, 'REFUSED EXISTS: %s (never written over)' % (dst / HOUR_TAR), 'CYCLE END bad copies 1 purge rc 0']


def test_known_example_3_hour_without_tar_and_receipt_is_copied(first):
    src, dst = first
    day_copy(src, dst, '2026-10-20')
    members = what_is_held(dst)[HOUR_TAR]
    (dst / HOUR_TAR).unlink()
    (dst / (HOUR_TAR + REC)).unlink()
    lines = run(cy, src, dst, '--no-purge')
    assert len(lines) == 3
    assert lines[0] == 'SEALED COPY ' + H
    assert lines[1].startswith('GOOD 2 EQUAL 2026102010 hours 1 bytes ')  # the parquet of the hour and its mark
    assert lines[2] == 'CYCLE END bad copies 0 purge rc 0'
    assert what_is_held(dst)[HOUR_TAR] == members
    assert run(cy, src, dst, '--no-purge') == ['CYCLE END bad copies 0 purge rc 0']


def test_known_hour_tar_there_gives_nothing(tmp_path):
    """Row 1 of the request's table: whatever else is there or missing."""
    for k, rest in enumerate(([], [HOUR_TAR + REC], [DAY_TAR, DAY_TAR + REC], [HOUR_TAR + REC, DAY_TAR, DAY_TAR + REC])):
        src, dst = plant_names(tmp_path / str(k), [('day=20261020', 'SEALED_2026102010.ok')], [HOUR_TAR, *rest])
        assert run(cy, src, dst, '--no-purge') == ['CYCLE END bad copies 0 purge rc 0'], rest


def test_known_no_sealed_folder_and_an_archive_folder_still_to_be_made(tmp_path):
    (tmp_path / 'feed_v2' / 'live').mkdir(parents=True)
    dst = tmp_path / 'new' / 'sea'
    assert run(cy, tmp_path / 'feed_v2', dst, '--no-purge') == ['CYCLE END bad copies 0 purge rc 0']
    assert list(dst.iterdir()) == []


def test_known_the_command_itself(tmp_path, monkeypatch, capsys):
    src, dst = plant_names(tmp_path, [('day=20261020', 'SEALED_2026102010.ok')], [HOUR_TAR + REC, DAY_TAR, DAY_TAR + REC])
    monkeypatch.setattr(sys, 'argv', ['feed_v2_cycle_v1.py', '--src', str(src), '--dst', str(dst), '--no-purge'])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(str(cy.__file__), run_name='__main__')
    assert e.value.code == 0
    assert capsys.readouterr().out == PACKED_1 + '\nCYCLE END bad copies 0 purge rc 0\n'


# ---------- planted: what must still be flagged ----------

@pytest.mark.parametrize('there', [[], [DAY_TAR], [DAY_TAR + REC],
                                   ['feed_v2_sealed_day=20261019.tar', 'feed_v2_sealed_day=20261019.tar' + REC]],
                         ids=['no day pair', 'day tar only', 'day receipt only', 'the pair of another day'])
def test_planted_example_2_a_receipt_alone_stays_bad(first, there):
    """Example 2 and row 3 of the table: one or both of the day pair missing."""
    src, dst = first
    (dst / HOUR_TAR).unlink()
    for n in there:
        (dst / n).write_bytes(b'x')
    before = tree(dst)
    want = ['SEALED COPY ' + H, 'REFUSED EXISTS: %s (never written over)' % (dst / HOUR_TAR), 'CYCLE END bad copies 1 purge rc 0']
    assert run(cy, src, dst, '--no-purge') == want
    assert run(old_edition(), src, dst, '--no-purge') == want
    assert tree(dst) == before


def test_planted_bad_hour_is_seen_beside_packed_hours(tmp_path):
    """The request's reason: a real bad copy must be noticed. Two packed hours on one day, one bad on the next."""
    bad = 'feed_v2_sealed_hour=2026102103.tar'
    src, dst = plant_names(tmp_path, [('day=20261020', 'SEALED_2026102010.ok'), ('day=20261020', 'SEALED_2026102011.ok'),
                                      ('day=20261021', 'SEALED_2026102103.ok')],
                           [HOUR_TAR + REC, 'feed_v2_sealed_hour=2026102011.tar' + REC, bad + REC, DAY_TAR, DAY_TAR + REC])
    assert run(cy, src, dst, '--no-purge') == [
        'SEALED COPY 2026102103', 'REFUSED EXISTS: %s (never written over)' % (dst / bad),
        'SEALED PACKED 2 hours: in the sealed-day tar', 'CYCLE END bad copies 1 purge rc 0']


@pytest.mark.parametrize('left_out', ['--src', '--dst'])
def test_planted_missing_argument_exits_2(tmp_path, capsys, left_out):
    argv = [x for k in ('--src', '--dst') if k != left_out for x in (k, str(tmp_path))]
    with pytest.raises(SystemExit) as e:
        cy.main(argv)
    assert e.value.code == 2
    assert capsys.readouterr().err.endswith('error: the following arguments are required: %s\n' % left_out)


# ---------- recount: the whole pass, old edition beside new ----------

def masked(lines: list[str], root: Path) -> list[str]:
    """Out: the scratch folder, the time of a removal, the first signs of a tar's hash."""
    out = []
    for x in lines:
        x = re.sub(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', 'UTC', x.replace(str(root), 'ROOT'))
        out.append(re.sub(r'sha16 [0-9a-f]{16}', 'sha16 X', x))
    return out


def test_recount_whole_pass_with_purges_equals_the_old_edition(tmp_path):
    """Live hours, second copy, sealed days and both purges as today, on planted folders. Counted by hand:

    day 20: hours 10 and 11 packed. day 21: hour 08 whole, hour 09 a receipt alone and no day pair yet.
    Pass 1: old 3 bad; new 2 packed and 1 bad. It also makes the day tar of day 21, and day 20 leaves the Mac (both BUILT
    marks are there). Pass 2: hour 09 of day 21 is now packed: old 1 bad; new 1 packed and 0 bad.
    """
    start = tmp_path / 'start'
    src, dst = start / 'feed_v2', start / 'sea'
    for h in ('2026102010', '2026102011', '2026102108', '2026102109'):
        seal(src, h)
    for h in ('2026102010', '2026102108'):
        live(src, h)
    make_old(src)
    run(old_edition(), src, dst, '--no-purge')
    day_copy(src, dst, '2026-10-20')
    for h in ('2026102010', '2026102011', '2026102109'):
        (dst / ('feed_v2_sealed_hour=%s.tar' % h)).unlink()
    live(src, '2026102112')  # a live hour still to be copied
    make_old(src)
    for d in ('20261020', '20261021'):
        put(start / 'built' / ('BUILT_%s.ok' % d), b'ok\n')

    said, held = {}, {}
    for name, mod in (('old', old_edition()), ('new', cy)):
        root = tmp_path / name
        shutil.copytree(start, root)
        for k in (1, 2):
            lines = run(mod, root / 'feed_v2', root / 'sea', '--second', str(root / 'wd'), '--marks', str(root / 'built'))
            said[name, k] = masked(lines, root)
            held[name, k] = what_is_held(root)
    assert [counts(said[x]) for x in (('old', 1), ('new', 1), ('old', 2), ('new', 2))] == [(0, 3), (2, 1), (0, 1), (1, 0)]

    for k, packed in ((1, ('2026102010', '2026102011')), (2, ('2026102109',))):
        tries = [x for h in packed for x in (
            'SEALED COPY ' + h, 'REFUSED EXISTS: ROOT/sea/feed_v2_sealed_hour=%s.tar (never written over)' % h)]
        old, new = said['old', k], said['new', k]
        assert [x for x in old[:-1] if x not in tries] == [x for x in new[:-1] if 'PACKED' not in x]
        assert len(old) - len(new) == len(tries) - 1
        assert held['old', k] == held['new', k]
    # the pass did what the test is for: the new line stands between the sealed and the live hours, and things left the Mac
    one = said['new', 1]
    assert one[one.index('LIVE COPY 2026102112') - 1] == 'SEALED PACKED 2 hours: in the sealed-day tar'
    assert one.index('SEALED COPY 2026102109') < one.index('LIVE COPY 2026102112')
    assert 'SEALED DAY COPY 20261021 rc 0' in one
    left = held['new', 1]
    assert 'feed_v2/sealed/day=20261020' not in left and 'feed_v2/sealed/day=20261021' in left
    assert 'feed_v2/live/hour=2026102108' not in left and 'feed_v2/live/hour=2026102010' in left
    assert 'wd/feed_v2_sealed_hour=2026102108.tar' in left


# ---------- a rule that always holds ----------

DAYS = ('20261020', '20261021')
HERE_OR_NOT = st.tuples(st.booleans(), st.booleans())


@settings(max_examples=40, deadline=None)
@given(hours=st.dictionaries(st.tuples(st.sampled_from(DAYS), st.integers(0, 23)), HERE_OR_NOT, max_size=8),
       pairs=st.tuples(HERE_OR_NOT, HERE_OR_NOT))
def test_property_every_hour_goes_by_the_table(tmp_path_factory, hours, pairs):
    """Any hours of two days, any of the four files there or not: the request's table, row by row, in order."""
    archive = []
    for (day, hh), there in hours.items():
        archive += [n for n, yes in zip(('feed_v2_sealed_hour=%s%02d.tar' % (day, hh),
                                         'feed_v2_sealed_hour=%s%02d.tar%s' % (day, hh, REC)), there, strict=True) if yes]
    for day, there in zip(DAYS, pairs, strict=True):
        archive += [n for n, yes in zip(('feed_v2_sealed_day=%s.tar' % day, 'feed_v2_sealed_day=%s.tar%s' % (day, REC)),
                                        there, strict=True) if yes]
    sealed = [('day=' + day, 'SEALED_%s%02d.ok' % (day, hh)) for day, hh in hours]
    src, dst = plant_names(tmp_path_factory.mktemp('p'), sealed, archive)

    want, bad, packed, new_files = [], 0, 0, []
    for (day, hh), (tar, rec) in sorted(hours.items()):
        h = '%s%02d' % (day, hh)
        name = 'feed_v2_sealed_hour=%s.tar' % h
        if tar:
            continue
        if not rec:
            want += ['SEALED COPY ' + h, 'GOOD 1 EQUAL %s hours 1' % h]
            new_files += [name, name + REC]
        elif pairs[DAYS.index(day)] == (True, True):
            packed += 1
        else:
            want += ['SEALED COPY ' + h, 'REFUSED EXISTS: %s (never written over)' % (dst / name)]
            bad += 1
    if packed:
        want.append('SEALED PACKED %d hours: in the sealed-day tar' % packed)
    want.append('CYCLE END bad copies %d purge rc 0' % bad)
    got = run(cy, src, dst, '--no-purge')
    assert [x.split(' bytes ')[0] for x in got] == want
    assert packed == len(packed_by_names([n for _, n in sealed], archive))
    assert sorted(os.listdir(dst)) == sorted(archive + new_files)
    assert counts(run(cy, src, dst, '--no-purge')) == (packed, bad)


# ---------- speed ----------

def test_speed_packed_hours_are_only_looked_for(tmp_path, monkeypatch):
    """The request's speed budget: a few checks whether a file exists, no reading. 10 days of 24 packed hours.

    At most four looks an hour: its tar, as today, and three more. The bar of 20 s is for 240 hours of looks, far under a
    second on any disk of the lab, so it only catches a pass that hangs or repeats its work.
    """
    days = ['202610%02d' % d for d in range(10, 20)]
    hours = ['%s%02d' % (d, h) for d in days for h in range(24)]
    archive = ['feed_v2_sealed_hour=%s.tar%s' % (h, REC) for h in hours]
    archive += ['feed_v2_sealed_day=%s.tar%s' % (d, end) for d in days for end in ('', REC)]
    src, dst = plant_names(tmp_path, [('day=' + h[:8], 'SEALED_%s.ok' % h) for h in hours], archive)
    looks: list[str] = []

    def look(real):
        def f(p):
            if str(p).startswith(str(dst) + os.sep):
                looks.append(str(p))
            return real(p)
        return f

    def never(*a, **k):
        raise AssertionError('a tar was opened or copied for a packed hour')
    for name in ('copy', 'readback', 'verdict', 'sha_file', 'sha_stream'):
        monkeypatch.setattr(cy.cp, name, never)
    monkeypatch.setattr(tarfile, 'open', never)
    monkeypatch.setattr(os.path, 'exists', look(os.path.exists))
    monkeypatch.setattr(os.path, 'isfile', look(os.path.isfile))
    t0 = time.perf_counter()
    lines = run(cy, src, dst, '--no-purge')
    secs = time.perf_counter() - t0
    assert lines == ['SEALED PACKED 240 hours: in the sealed-day tar', 'CYCLE END bad copies 0 purge rc 0']
    assert 240 <= len(looks) <= 4 * 240
    assert secs < 20, secs


# ---------- the real names ----------

def test_real_names_give_the_old_number_split_in_packed_and_bad(tmp_path):
    """Ruling 1, tester4 point 4. The real folders are only listed, once; no file there is opened and no program gets them."""
    sealed = [(d.name, n) for d in sorted(REAL_SEALED.glob('day=*')) for n in sorted(os.listdir(d))
              if n.startswith('SEALED_') and n.endswith('.ok')]
    archive = sorted(os.listdir(REAL_ARCHIVE))
    assert sealed, 'no SEALED mark to be read under %s' % REAL_SEALED
    assert any(n.startswith('feed_v2_sealed_hour=') for n in archive), 'no sealed hour to be read in %s' % REAL_ARCHIVE
    by_names = packed_by_names([n for _, n in sealed], archive)
    got, left = {}, {}
    for name, mod in (('old', old_edition()), ('new', cy)):
        src, dst = plant_names(tmp_path / name, sealed, archive)
        got[name] = counts(run(mod, src, dst, '--no-purge'))
        left[name] = sorted(os.listdir(dst))
    (no_packed, old_bad), (packed, new_bad) = got['old'], got['new']
    print('real names: %d marks, old bad %d, new bad %d, packed %d, packed by names %d' % (
        len(sealed), old_bad, new_bad, packed, len(by_names)))
    assert no_packed == 0
    assert new_bad + packed == old_bad
    assert packed == len(by_names)  # may be 0 once the packed days have left the Mac (ruling 1 point 5c)
    assert left['old'] == left['new']
