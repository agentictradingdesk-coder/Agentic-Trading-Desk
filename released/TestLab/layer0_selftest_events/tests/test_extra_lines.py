"""T3 extra tests of layer0_selftest_events: every refusal's exact words, a fault while copying, and the small functions on their own.

Planted homes only, with a short program text and a short list of changes; the real home is in the other two test files.
"""

import io
import os
import shutil
import sys
from types import SimpleNamespace

import layer0_selftest_events as tool
import lse_changes
import lse_stage
import pytest
from helpers_lse import sha16, small_home, tree

OPENS = lse_changes.OPENS
PROGRAM = 'tree/x/run_day_v7.py'
TEXT = f'first\n# {OPENS}\nalpha = 1\nbeta = 2\n'
PLANTED = [('beta = 2', 'beta = @WAIT_LIMIT_S@ + @WAIT_LIMIT_S@'), ('alpha = 1', 'alpha = 3')]  # not in the order of the text
CHANGED = f'first\n# {OPENS}\nalpha = 3\nbeta = 9 + 9\n'


class Out(io.StringIO):
    """a screen that counts how often it was flushed"""

    flushed = 0

    def flush(self):
        self.flushed += 1


def new_screen(monkeypatch):
    """put in place by the test itself: pytest sets its own stdout again after the fixtures"""
    screen = Out()
    monkeypatch.setattr(sys, 'stdout', screen)
    return screen


@pytest.fixture
def home(tmp_path, monkeypatch):
    """a small planted home whose run_day file fits a short list of changes"""
    monkeypatch.setattr(lse_changes, 'CHANGES', PLANTED)
    root = small_home(tmp_path.resolve() / 'home', b'old\n', {PROGRAM: TEXT.encode()})
    rows = (root / 'VENDOR.tsv').read_bytes().split(b'\n')
    (root / 'VENDOR.tsv').write_bytes(b'\n'.join(r for r in rows if b'run_day_v48' not in r))  # one run_day row: the planted one
    return root


def refused(base, edition, limit=9):
    with pytest.raises(lse_stage.RefusedError) as e:
        lse_stage.stage(base, edition, limit)
    return str(e.value)


# ---------------------------------------------------------------------------------------------------------------- the entry
@pytest.mark.parametrize(('argv', 'words'), [
    ([], 'the following arguments are required: do'),
    (['--hel'], 'the following arguments are required: do'),
    (['stage'], 'the following arguments are required: --base, --edition'),
    (['stage', '--base', 'b'], 'the following arguments are required: --edition'),
    (['stage', '--bas', 'b', '--edition', 'e'], 'the following arguments are required: --base'),
    (['stage', '--base', 'b', '--edition', 'e', '--wait-limit-s', '0'], '--wait-limit-s 0 is under 1'),
])
def test_known_argument_refusals(monkeypatch, argv, words):
    out = new_screen(monkeypatch)
    with pytest.raises(SystemExit) as e:
        tool.main(argv)
    assert (e.value.code, out.getvalue()) == (2, f'REFUSED {words}\n')
    assert out.flushed == 1


def test_known_arguments():
    a = tool.arguments(['stage', '--base', 'b', '--edition', 'e'])
    assert vars(a) == {'do': 'stage', 'base': 'b', 'edition': 'e', 'wait_limit_s': 600}
    assert tool.arguments(['stage', '--base', 'b', '--edition', 'e', '--wait-limit-s', '1']).wait_limit_s == 1


def test_known_help(monkeypatch):
    out = new_screen(monkeypatch)
    monkeypatch.setenv('COLUMNS', '200')
    for argv, words in ((['--help'], ['copy BASE_DIR into EDITION_DIR with the changed self-tests']),
                        (['stage', '--help'], ['a released layer 0 home; only read', 'a new or empty folder',
                                               'the longest wait for an event, whole seconds'])):
        with pytest.raises(SystemExit) as e:
            tool.main(argv)
        said = out.getvalue()
        assert e.value.code == 0
        assert said.startswith('usage: layer0_selftest_events ')
        for w in words:
            assert any(x.endswith('  ' + w) or x.strip() == w for x in said.splitlines()), (w, said)
        out.seek(0)
        out.truncate()


def test_known_main_prints_what_stage_gives(monkeypatch):
    out, asked = new_screen(monkeypatch), []

    def stage(*a):
        asked.append(a)
        return {'one': 1, 'two': 'x'}

    monkeypatch.setattr(lse_stage, 'stage', stage)
    monkeypatch.setattr(sys, 'argv', ['tool', 'stage', '--base', 'b', '--edition', 'e', '--wait-limit-s', '5'])
    assert tool.main() == 0
    assert asked == [('b', 'e', 5)]
    assert out.getvalue() == 'STAGED one=1 two=x\n'
    assert out.flushed == 1


@pytest.mark.parametrize(('fault', 'code', 'words'), [(lse_stage.RefusedError('why'), 2, 'REFUSED why\n'),
                                                      (PermissionError('no room'), 3, 'FAILED PermissionError: no room\n')])
def test_planted_fault_of_stage(monkeypatch, fault, code, words):
    out = new_screen(monkeypatch)

    def stage(*_):
        raise fault

    monkeypatch.setattr(lse_stage, 'stage', stage)
    assert tool.main(['stage', '--base', 'b', '--edition', 'e']) == code
    assert out.getvalue() == words
    assert out.flushed == 1


# ---------------------------------------------------------------------------------------------------------------- the stage
def test_known_sha16():
    assert lse_stage.sha16(b'abc') == 'ba7816bf8f01cfea'  # sha256 of abc, the published example (FIPS 180-2)


def test_planted_folder_refusals_word_for_word(home):
    t = home.parent
    (t / 'file').write_text('x', encoding='utf-8')
    (t / 'full').mkdir()
    (t / 'full/mine').write_text('x', encoding='utf-8')
    (t / 'empty').mkdir()
    before = tree(t)
    assert refused(t / 'none', t / 'ed') == f'--base {t}/none is not a folder'
    assert refused(t / 'empty', t / 'ed') == f'--base {t}/empty has no VENDOR.tsv'
    for inside in (home, home / 'ed', home / 'tree/x/ed'):
        assert refused(home, inside) == f'--edition {inside} lies inside the base'
    for taken in ('file', 'full'):
        assert refused(home, t / taken) == f'--edition {t}/{taken} is not an empty folder'
    assert refused(home, t / 'no/ed') == f'--edition {t}/no/ed: the folder it goes into is not there'
    assert tree(t) == before


def test_planted_unfinished_folder_in_the_way_is_kept(home):
    half = home.parent / f'ed.half_{os.getpid()}'
    half.mkdir()
    (half / 'mine').write_text('keep', encoding='utf-8')
    assert refused(home, home.parent / 'ed') == f'{half} is in the way'
    assert (half / 'mine').read_text(encoding='utf-8') == 'keep'
    assert not (home.parent / 'ed').exists()


def test_planted_rows_that_do_not_fit(home):
    """a comment row, a name with a byte that is no text, a row of 6 columns, a missing file and two misfits, all before the good row"""
    (home / 'tree/x/run_day_v5.py').write_bytes(b'nothing\n')
    (home / 'tree/x/run_day_v6.py').write_bytes(f'# {OPENS}\n\xff\n'.encode('latin-1'))
    (home / 'tree/x/run_day_v3.py').write_bytes(TEXT.encode())
    (home / '#x').mkdir()
    (home / '#x/run_day_v1.py').write_bytes(TEXT.encode())
    tail = b'\td\t0\t0\t1\texact\trole'
    good = PROGRAM.encode() + tail
    rows = [b'#x/run_day_v1.py' + tail, b'tree/\xff.py' + tail, b'tree/x/run_day_v3.py\td\t0\t0\t1\texact', b'tree/x/run_day_v4.py' + tail,
            b'tree/x/run_day_v5.py' + tail, b'tree/x/run_day_v6.py' + tail]
    assert lse_stage.find_program(home, [*rows, good], 9) == (6, TEXT.encode(), CHANGED.encode())
    why = ['tree/x/run_day_v3.py: no file, or not a row of 7 columns', 'tree/x/run_day_v4.py: no file, or not a row of 7 columns',
           f"tree/x/run_day_v5.py: the line '{OPENS}' is there 0 times",
           "tree/x/run_day_v6.py: 'beta = 2' is there 0 times | 'alpha = 1' is there 0 times"]
    for end, n in (([], 0), ([good, good], 2)):
        with pytest.raises(lse_stage.RefusedError) as e:
            lse_stage.find_program(home, [*rows, *end], 9)
        assert str(e.value) == f'{n} run_day rows of VENDOR.tsv fit the changes, not exactly one. ' + ' || '.join(why)


def test_planted_byte_that_is_no_text_in_the_program(home):
    data = TEXT.encode() + b'# \xff\n'
    (home / PROGRAM).write_bytes(data)
    _, old, new = lse_stage.find_program(home, (home / 'VENDOR.tsv').read_bytes().split(b'\n'), 9)
    assert old == data
    assert new.startswith(CHANGED.encode())


def test_known_row_of_stage(home, monkeypatch):
    """every field, with a planted clock: 0.51234 s for the changes, 2.25127 s for the copy, 3.12346 s in all"""
    rows = (home / 'VENDOR.tsv').read_bytes().split(b'\n')
    at = next(i for i, r in enumerate(rows) if r.startswith(PROGRAM.encode()))
    cells = rows[at].split(b'\t')
    cells[3] = b'ab\xff'
    rows[at] = b'\t'.join(cells)
    (home / 'VENDOR.tsv').write_bytes(b'\n'.join(rows))
    clock = iter([100.0, 100.51234, 102.76361, 103.12346])
    monkeypatch.setattr(lse_stage, 'time', SimpleNamespace(monotonic=lambda: next(clock)))
    ed = home.parent / 'ed'
    assert lse_stage.stage(str(home), str(ed), 9) == {
        'base_dir': str(home), 'edition_dir': str(ed), 'program': PROGRAM, 'base_sha16': sha16(TEXT.encode()), 'edition_sha16': sha16(CHANGED.encode()),
        'vendor_sha16': 'ab\ufffd', 'bytes': len(CHANGED), 'changes': 2, 'files': 5, 'wait_limit_s': 9, 'copy_s': 2.251, 'change_s': 0.512,
        'total_s': 3.123}
    cells[3:5] = [sha16(CHANGED.encode()).encode(), str(len(CHANGED)).encode()]
    rows[at] = b'\t'.join(cells)
    assert (ed / 'VENDOR.tsv').read_bytes() == b'\n'.join(rows)
    assert (ed / PROGRAM).read_text(encoding='utf-8') == CHANGED


def test_known_copy_can_be_written_and_links_stay_links(tmp_path):
    base, far = tmp_path / 'base', tmp_path / 'far'
    (base / 'a').mkdir(parents=True)
    far.write_text('far', encoding='utf-8')
    for f in ('one', 'a/two', 'a/three'):
        (base / f).write_text(f, encoding='utf-8')
        (base / f).chmod(0o444)
    (base / 'link').symlink_to(far)
    far.chmod(0o444)
    (base / 'a').chmod(0o555)
    half = tmp_path / 'half'
    try:
        assert lse_stage.copy_writable(base, half) == 4  # three files and the link
        assert (half / 'link').is_symlink()
        assert [(half / f).stat().st_mode & 0o777 for f in ('one', 'a/two', 'a/three', 'a')] == [0o644, 0o644, 0o644, 0o755]
        assert far.stat().st_mode & 0o777 == 0o444
        assert (base / 'a').stat().st_mode & 0o777 == 0o555
    finally:
        (base / 'a').chmod(0o755)


def test_planted_fault_while_copying_leaves_nothing(home, monkeypatch):
    """a file that cannot be read, in a read-only folder: FAILED, code 3, and no edition nor unfinished copy is left"""
    out = new_screen(monkeypatch)
    bad = home / 'tree/a/b.tsv'
    bad.chmod(0)
    bad.parent.chmod(0o555)
    try:
        code = tool.main(['stage', '--base', str(home), '--edition', str(home.parent / 'ed')])
    finally:
        bad.parent.chmod(0o755)
        bad.chmod(0o644)
    assert code == 3
    assert out.getvalue().startswith('FAILED Error: ')
    assert [p.name for p in home.parent.iterdir()] == ['home']


def test_known_unfinished_copy_is_opened_then_removed(tmp_path, monkeypatch):
    half = tmp_path / 'half'
    (half / 'a/b').mkdir(parents=True)
    (half / 'a/b/f').write_text('x', encoding='utf-8')
    folders = [half / 'a/b', half / 'a', half]
    for p in folders:
        p.chmod(0o555)
    seen = []
    with monkeypatch.context() as m:
        m.setattr(shutil, 'rmtree', lambda p: seen.append((p, [x.stat().st_mode & 0o777 for x in folders])))
        lse_stage.remove_unfinished(half)
    assert seen == [(half, [0o700] * 3)]
    lse_stage.remove_unfinished(half)
    assert not half.exists()


# -------------------------------------------------------------------------------------------------------------- the changes
def applied(monkeypatch, changes, text, limit=9):
    monkeypatch.setattr(lse_changes, 'CHANGES', changes)
    return lse_changes.apply(text, limit)


def test_known_changes_in_any_order(monkeypatch):
    assert applied(monkeypatch, PLANTED, TEXT) == (CHANGED, [])
    touching = [('alpha ', 'A'), ('= 1', 'B')]  # side by side is no overlap
    assert applied(monkeypatch, touching, TEXT) == (TEXT.replace('alpha = 1', 'AB'), [])


@pytest.mark.parametrize(('text', 'n'), [('alpha = 1\nbeta = 2\n', 0), (TEXT + OPENS, 2)])
def test_planted_opening_line_not_once(monkeypatch, text, n):
    assert applied(monkeypatch, PLANTED, text) == ('', [f"the line '{OPENS}' is there {n} times"])


def test_planted_places_that_do_not_fit(monkeypatch):
    long = 'x' * 95
    changes = [('first', ''), ('alpha = 1', ''), ('beta = 2', ''), (f'\n  {long}  \nmore', ''), (OPENS, '')]
    assert applied(monkeypatch, changes, TEXT + 'beta = 2\n') == ('', [
        "'first' is there 1 times, before the self-test part", "'beta = 2' is there 2 times", f"'{'x' * 90}' is there 0 times",
        f"'{OPENS}' is there 1 times, before the self-test part"])


@pytest.mark.parametrize(('second', 'shown'), [('= 1\n', '= 1'), ('= 1\nbeta = 2\n' + 'y' * 95, ('= 1\nbeta = 2\n' + 'y' * 95)[:90])])
def test_planted_places_that_overlap(monkeypatch, second, shown):
    text = TEXT + 'y' * 95
    assert applied(monkeypatch, [(' ' + second, ''), ('alpha = 1', '')], text) == ('', [f"two places overlap at '{shown}'"])


def test_known_line():
    assert lse_changes.line('edition 1', '[a, b]', 'm') == ("ok.append(('edition 1", "ok.append(heard([a, b], m, 'edition 1")
    assert lse_changes.line('edition 1', '[a]') == ("ok.append(('edition 1", "ok.append(heard([a], None, 'edition 1")
