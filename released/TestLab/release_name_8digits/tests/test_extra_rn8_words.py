"""T3 extra tests of release_name_8digits: the exact words of every line it prints, the folder in the way, the changes as pure text, and how the
released lse_stage.py is loaded.

Sources: answers.toml (command, receipt_fields), ARCHITECTURE.md 6.2 (10 places), 6.5 (every refusal and fault) and 8.3 (the import).
"""

import io
import os
import re
import runpy
import sys
import types
from pathlib import Path

import pytest
import release_name_8digits as tool
import rn8_changes
import rn8_stage
from helpers_rn8 import PROGRAM, call, every_path, put, sha16, small_home, tree

NOT_ONE = 'run_day rows of VENDOR.tsv fit the changes, not exactly one. '
NO_ROW = 'no file, or not a row of 7 columns'


@pytest.fixture
def place(tmp_path):
    """the temp folder without links in its path, as the tool prints it"""
    return tmp_path.resolve()


def refused(base, edition):
    """one staging that must be refused -> its words, after a look that nothing was written beside the base"""
    before = every_path(Path(base).parent)
    code, said = call('stage', '--base', base, '--edition', edition)
    assert code == 2, said
    assert every_path(Path(base).parent) == before
    return said


# ------------------------------------------------------------------------------------------------------------ the printed lines
def test_extra_staged_line_word_for_word(place, monkeypatch):
    """every field in the contract's order, on relative paths, a planted clock, and a home_sha16 cell that is no text"""
    home = small_home(place / 'home')
    old16 = sha16((home / PROGRAM).read_bytes())
    vendor = (home / 'VENDOR.tsv').read_bytes()
    assert vendor.count(old16.encode()) == 1
    (home / 'VENDOR.tsv').write_bytes(vendor.replace(old16.encode(), b'ab\xffcd'))
    clock = iter([1000.0, 1001.23456789, 1003.98765432, 1010.11111111])  # start, changed, copied, done
    monkeypatch.setattr(rn8_stage, 'time', types.SimpleNamespace(monotonic=lambda: next(clock)))
    monkeypatch.chdir(place)
    code, said = call('stage', '--base', 'home', '--edition', 'ed')
    new = (place / 'ed' / PROGRAM).read_bytes()
    assert code == 0
    assert said == (f'STAGED base_dir={home} edition_dir={place}/ed program={PROGRAM} base_sha16={old16} edition_sha16={sha16(new)} '
                    f'vendor_sha16=ab\ufffdcd bytes={len(new)} changes=10 files=4 copy_s=2.753 change_s=1.235 total_s=10.111\n')


def test_extra_folder_refusals_word_for_word(place):
    home = small_home(place / 'home')
    put(place / 'bare/x.txt', b'x')
    put(place / 'full/x.txt', b'x')
    ed = place / 'ed'
    assert refused(place / 'none', ed) == f'REFUSED --base {place}/none is not a folder\n'
    assert refused(place / 'bare', ed) == f'REFUSED --base {place}/bare has no VENDOR.tsv\n'
    assert refused(home, home / 'ed') == f'REFUSED --edition {home}/ed lies inside the base\n'
    assert refused(home, place / 'full') == f'REFUSED --edition {place}/full is not an empty folder\n'
    assert refused(home, place / 'no/ed') == f'REFUSED --edition {place}/no/ed: the folder it goes into is not there\n'


@pytest.mark.parametrize('kind', ['folder', 'file'])
def test_extra_unfinished_folder_in_the_way(place, kind):
    """ARCHITECTURE.md 6.5: refused, and what is in the way is left alone"""
    home = small_home(place / 'home')
    half = place / f'ed.half_{os.getpid()}'
    put(half / 'mine.txt' if kind == 'folder' else half, b'keep')
    before = tree(place)
    assert refused(home, place / 'ed') == f'REFUSED {half} is in the way\n'
    assert tree(place) == before


def test_extra_two_places_missing_are_both_named(place):
    home = small_home(place / 'home')
    text = (home / PROGRAM).read_text(encoding='utf-8')
    first, second = "RELEASE_NAME_RE = re.compile(r'^y[0-9]{11}$')", 'release_day: a second time removes nothing and says nothing'
    assert text.count(first) == text.count(second) == 1
    (home / PROGRAM).write_text(text.replace(first, 'X = 1').replace(second, 'other words'), encoding='utf-8')
    assert refused(home, place / 'ed') == f"REFUSED 0 {NOT_ONE}{PROGRAM}: '{first}' is there 0 times | '{second}' is there 0 times\n"


def test_extra_two_rows_that_fit(place):
    other = str(Path(PROGRAM).with_name('run_day_v49.py'))
    home = small_home(place / 'home')
    small_home(home, more={other: (home / PROGRAM).read_bytes()})
    assert refused(home, place / 'ed') == f'REFUSED 2 {NOT_ONE}\n'


def with_bad_rows(home, columns):
    """two run_day rows that do not fit, before the good one, whose row gets this number of columns"""
    put(home / 'old/run_day_v2.py', b'\xff\xfe')
    bad = b'x\xff/run_day_v1.py\ta\tb\tc\t1\td\te\n' + b'old/run_day_v2.py\ta\tb\tc\t2\td\te\n'
    rows = (home / 'VENDOR.tsv').read_bytes().splitlines(keepends=True)
    out = []
    for row in rows:
        if row.startswith(PROGRAM.encode() + b'\t'):
            cells = [*row.rstrip(b'\n').split(b'\t'), b'more'][:columns]
            row = bad + b'\t'.join(cells) + b'\n'
        out.append(row)
    (home / 'VENDOR.tsv').write_bytes(b''.join(out))


def test_extra_rows_that_do_not_fit_are_passed_over(place):
    """a run_day row without its file, and one whose file is not UTF-8, stand before the one that fits"""
    home = small_home(place / 'home')
    with_bad_rows(home, 7)
    code, said = call('stage', '--base', home, '--edition', place / 'ed')
    assert code == 0, said
    assert f' program={PROGRAM} ' in said and ' files=5 ' in said
    changed = {k for k, v in tree(place / 'ed').items() if v != tree(home)[k]}
    assert changed == {PROGRAM, 'VENDOR.tsv'}


@pytest.mark.parametrize('columns', [6, 8])
def test_extra_every_row_that_does_not_fit_is_named(place, columns):
    home = small_home(place / 'home')
    with_bad_rows(home, columns)
    assert refused(home, place / 'ed') == (f'REFUSED 0 {NOT_ONE}x\ufffd/run_day_v1.py: {NO_ROW} || old/run_day_v2.py: not UTF-8 text || '
                                           f'{PROGRAM}: {NO_ROW}\n')


def test_extra_wrong_arguments_word_for_word(place):
    home = small_home(place / 'home')
    good = ['stage', '--base', home, '--edition', place / 'ed']
    need = 'REFUSED the following arguments are required: '
    assert call() == (2, need + 'do\n')
    assert call('stage') == (2, need + '--base, --edition\n')
    assert call(*good, '--install', 'yes') == (2, 'REFUSED unrecognized arguments: --install yes\n')
    assert call('stage', '--bas', home, '--edition', place / 'ed') == (2, need + '--base\n')  # no shortened names
    code, said = call('--hel')
    assert code == 2 and said.startswith('REFUSED ')
    assert not (place / 'ed').exists()


def test_extra_help_texts(monkeypatch):
    monkeypatch.setenv('COLUMNS', '300')
    monkeypatch.setenv('NO_COLOR', '1')
    code, said = call('--help')
    assert code == 0 and said.startswith('usage: release_name_8digits [-h]')
    assert re.search(r'^ +stage +copy BASE_DIR into EDITION_DIR with the changed run name check$', said, re.M), said
    code, said = call('stage', '--help')
    assert code == 0 and said.startswith('usage: release_name_8digits stage [-h] --base BASE --edition EDITION\n')
    assert re.search(r'^ +--base BASE +a layer 0 home; only read$', said, re.M), said
    assert re.search(r'^ +--edition EDITION +a new or empty folder$', said, re.M), said


class CountedOut(io.StringIO):
    """a stand-in for stdout that counts how often it is told to write out at once"""

    flushes = 0

    def flush(self):
        self.flushes += 1


@pytest.mark.parametrize('word', ['STAGED', 'REFUSED', 'FAILED', 'REFUSED the'])
def test_extra_each_line_is_written_out_at_once(place, monkeypatch, word):
    home = small_home(place / 'home')
    argv = ['stage', '--base', str(home), '--edition', str(home if word == 'REFUSED' else place / 'ed')]
    if word == 'FAILED':
        monkeypatch.setattr(rn8_stage, 'LSE_SRC', place / 'gone')
    out = CountedOut()
    monkeypatch.setattr(sys, 'stdout', out)
    if word == 'REFUSED the':
        with pytest.raises(SystemExit) as end:
            tool.main(['stage'])
        assert end.value.code == 2
    else:
        assert tool.main(argv) == {'STAGED': 0, 'REFUSED': 2, 'FAILED': 3}[word]
    assert out.getvalue().startswith(word + ' ')
    assert out.flushes == 1


def test_extra_run_as_the_main_program(place, monkeypatch, capsys):
    monkeypatch.setattr(sys, 'argv', ['x', 'stage', '--base', str(place / 'none'), '--edition', str(place / 'ed')])
    with pytest.raises(SystemExit) as end:
        runpy.run_path(str(tool.__file__), run_name='__main__')
    assert end.value.code == 2
    assert capsys.readouterr().out == f'REFUSED --base {place}/none is not a folder\n'


# ------------------------------------------------------------------------------------------------------------ a fault on the way
def test_extra_fault_at_the_last_step(place, monkeypatch):
    """another program fills EDITION_DIR while the copy is made: FAILED, its file stays, the unfinished copy is gone"""
    home = small_home(place / 'home')
    lse = rn8_stage.load_lse()
    real_copy = lse.copy_writable

    def copy_and_fill(base, half):
        put(place / 'ed/theirs.txt', b'keep')
        return real_copy(base, half)

    monkeypatch.setattr(lse, 'copy_writable', copy_and_fill)
    code, said = call('stage', '--base', home, '--edition', place / 'ed')
    assert code == 3 and said.startswith('FAILED OSError: '), said
    assert sorted(p.name for p in place.iterdir()) == ['ed', 'home']
    assert every_path(place / 'ed') == {'theirs.txt'}


# ------------------------------------------------------------------------------------------------------- the released lse_stage.py
@pytest.fixture
def no_lse_loaded():
    """lse_stage and lse_changes not loaded yet; what was loaded before comes back afterwards"""
    names = ('lse_stage', 'lse_changes')
    held = {n: sys.modules.pop(n) for n in names if n in sys.modules}
    yield
    for n in names:
        sys.modules.pop(n, None)
    sys.modules.update(held)


def plant_lse(folder, word):
    """a stand-in release that notes how it was loaded"""
    put(folder / 'lse_changes.py', b'')
    put(folder / 'lse_stage.py', f'import sys\nimport lse_changes\nWORD, FIRST, NO_FILES = {word!r}, sys.path[0], sys.dont_write_bytecode\n'.encode())


@pytest.mark.usefixtures('no_lse_loaded')
@pytest.mark.parametrize('keep', [True, False])
def test_extra_the_release_is_loaded_and_nothing_is_written_there(place, monkeypatch, keep):
    """the release wins over a module of the same name elsewhere; the path and the setting are as before afterwards"""
    plant_lse(place / 'release', 'release')
    plant_lse(place / 'other', 'other')
    before = [str(place / 'other'), *sys.path]
    monkeypatch.setattr(sys, 'path', list(before))
    monkeypatch.setattr(sys, 'dont_write_bytecode', keep)
    monkeypatch.setattr(rn8_stage, 'LSE_SRC', place / 'release')
    mod = rn8_stage.load_lse()
    assert (mod.WORD, mod.FIRST, mod.NO_FILES) == ('release', str(place / 'release'), True)
    assert sys.path == before
    assert sys.dont_write_bytecode is keep
    assert every_path(place / 'release') == {'lse_changes.py', 'lse_stage.py'}


@pytest.mark.usefixtures('no_lse_loaded')
def test_extra_a_release_that_cannot_be_read(place, monkeypatch):
    """a fault while it loads: FAILED, no edition, and the path is as before"""
    home = small_home(place / 'home')
    put(place / 'release/lse_stage.py', b"raise OSError('planted')\n")
    monkeypatch.setattr(rn8_stage, 'LSE_SRC', place / 'release')
    before = list(sys.path)
    assert call('stage', '--base', home, '--edition', place / 'ed') == (3, 'FAILED OSError: planted\n')
    assert sys.path == before and not (place / 'ed').exists()


def test_extra_no_release_there(place, monkeypatch):
    """the name asked for is compared as text too, because this disk finds a file name in any case"""
    asked = []

    class Noted(type(Path())):
        def __truediv__(self, key):
            asked.append(key)
            return super().__truediv__(key)

    home = small_home(place / 'home')
    monkeypatch.setattr(rn8_stage, 'LSE_SRC', Noted(place / 'gone'))
    code, said = call('stage', '--base', home, '--edition', place / 'ed')
    assert (code, said) == (3, f'FAILED FileNotFoundError: {place}/gone/lse_stage.py is not there\n')
    assert asked == ['lse_stage.py']
    assert sorted(p.name for p in place.iterdir()) == ['home']


# ------------------------------------------------------------------------------------------------------------ the changes as text
def changed(monkeypatch, changes, text):
    monkeypatch.setattr(rn8_changes, 'CHANGES', changes)
    return rn8_changes.apply(text)


def test_extra_apply_puts_every_place_in(monkeypatch):
    """the list in another order than the text, a place at the very start, two places side by side, one at the end"""
    changes = [('three', '3'), ('one', '111111'), ('two', ''), ('end', 'END.')]
    assert changed(monkeypatch, changes, 'onetwo three four end') == ('111111 3 four END.', [])
    assert changed(monkeypatch, changes[:2], 'a one b three c') == ('a 111111 b 3 c', [])
    assert changed(monkeypatch, [('aa', 'b')], 'aaa') == ('ba', [])  # the first place from the left


def test_extra_apply_names_every_misfit(monkeypatch):
    """a misfit gives no text at all; its words are cut at 90 signs, the spaces around them left out"""
    long = '  ' + 'abcdefghij' * 10 + '\n'
    changes = [(long, 'x'), ('twice', 'y'), ('fits', 'z')]
    want = ["'" + 'abcdefghij' * 9 + "' is there 0 times", "'twice' is there 2 times"]
    assert changed(monkeypatch, changes, 'twice fits twice') == ('', want)


def test_extra_apply_refuses_places_that_overlap(monkeypatch):
    long = 'cd' + ' ' + 'abcdefghij' * 10 + ' '
    changes = [('XYcd', 'x'), (long, 'y')]
    assert changed(monkeypatch, changes, 'XY' + long) == ('', ["two places overlap at '" + long[:90] + "'"])
