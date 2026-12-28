"""T2 tests of release_name_8digits, written before the code: the stage, its refusals, and the edition's functions on planted trees.

Every expected value comes from ASK.md (Examples 1 to 3, the design's Meanings decided), rulings 1 and 2, the contract in answers.toml, or
decisions.toml. The real home and the real work_DB2 are in test_real_release_name_8digits.py. What was removed is always read from the
disk, not from the function's own answer (answers.toml, measure). Chance line: N/A (answers.toml).
"""

import ast
import datetime
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest
from helpers_rn8 import (BASE, ENDS, OPENS, PROGRAM, SWEEP_LINE, WRONG_PATTERNS, base_module, call, edition_module, every_path, load, plant_day,
                         plant_text, put, sha16, small_edition, small_home, stage, stage_lse, tree, under, widened_sweep, wrong_pattern, year_days)
from hypothesis import example, given, settings
from hypothesis import strategies as st

LIMIT_S = 300  # design, Speed budget: one release_day() call, and one staging
DAY, NAME = '20261218', 'y20274663261218'  # ASK.md, Example 1


def base_text():
    return (BASE / PROGRAM).read_text(encoding='utf-8')


# ---------------------------------------------------------------------------------------------------------------- the stage
def test_known_stage_changes_two_files_only(tmp_path):
    home = small_home(tmp_path / 'home')
    before = tree(home)
    stage(home, tmp_path / 'ed')
    after = tree(tmp_path / 'ed')
    assert tree(home) == before
    assert sorted(after) == sorted(before)
    assert {k for k in after if after[k] != before[k]} == {PROGRAM, 'VENDOR.tsv'}
    assert sorted(p.name for p in tmp_path.iterdir()) == ['ed', 'home']  # nothing unfinished is left beside the edition


def test_known_staged_line(tmp_path):
    """the fields of answers.toml, receipt_fields; the row of this base holds another sha16, which is printed and not refused"""
    home = small_home(tmp_path / 'home')
    old16 = sha16((home / PROGRAM).read_bytes())
    vendor = (home / 'VENDOR.tsv').read_text(encoding='utf-8')
    assert vendor.count(old16) == 1
    (home / 'VENDOR.tsv').write_text(vendor.replace(old16, 'f' * 16), encoding='utf-8')
    line = stage(home, tmp_path / 'ed')
    new = (tmp_path / 'ed' / PROGRAM).read_bytes()
    want = {'base_dir': home, 'edition_dir': tmp_path / 'ed', 'program': PROGRAM, 'base_sha16': old16, 'edition_sha16': sha16(new),
            'vendor_sha16': 'f' * 16, 'bytes': len(new), 'files': 4}
    for field, value in want.items():
        assert f' {field}={value} ' in line + ' ', (field, value, line)
    assert int(re.findall(r' changes=(\d+)(?!\S)', line)[0]) >= 2  # the name line, and at least one place in the self-test
    for field in ('copy_s', 'change_s', 'total_s'):
        assert 0 <= float(re.findall(rf' {field}=(\S+)', line)[0]) < LIMIT_S, (field, line)


def test_known_the_command_as_a_program(tmp_path):
    """the one command of the contract, as a child process: exit codes 0 and 2"""
    import release_name_8digits as tool

    home = small_home(tmp_path / 'home')
    cmd = [sys.executable, '-B', str(tool.__file__), 'stage', '--base', str(home), '--edition', str(tmp_path / 'ed')]
    first = subprocess.run(cmd, capture_output=True, text=True, timeout=LIMIT_S, check=False)
    assert first.returncode == 0 and first.stdout.startswith('STAGED '), first.stdout + first.stderr
    second = subprocess.run(cmd, capture_output=True, text=True, timeout=LIMIT_S, check=False)  # now EDITION_DIR is not empty
    assert second.returncode == 2 and 'REFUSED' in second.stdout + second.stderr


def test_known_same_base_same_edition(tmp_path):
    home = small_home(tmp_path / 'home')
    (tmp_path / 'b').mkdir()  # new, or there and empty: both are allowed
    stage(home, tmp_path / 'a')
    stage(home, tmp_path / 'b')
    assert tree(tmp_path / 'a') == tree(tmp_path / 'b')


def test_known_program_is_found_by_its_row(tmp_path):
    """another run_day number, and an older run_day file beside it that holds no place to change"""
    other, older = (str(Path(PROGRAM).with_name(f'run_day_v{n}.py')) for n in (51, 47))
    home = small_home(tmp_path / 'home', more={older: b'print(1)\n'}, rel=other)
    line = stage(home, tmp_path / 'ed')
    assert f' program={other} ' in line
    assert (tmp_path / 'ed' / older).read_bytes() == b'print(1)\n'
    assert (tmp_path / 'ed' / other).read_bytes() != (home / other).read_bytes()


def test_known_read_only_base(tmp_path):
    """a release folder is read-only; its edition is made all the same"""
    home = small_home(tmp_path / 'home')
    paths = [home, *home.rglob('*')]
    for p in paths:
        p.chmod(0o555 if p.is_dir() else 0o444)
    try:
        stage(home, tmp_path / 'ed')
    finally:
        for p in paths:
            p.chmod(0o755 if p.is_dir() else 0o644)
    assert tree(tmp_path / 'ed')[PROGRAM] != tree(home)[PROGRAM]


def test_known_both_orders_give_the_same_bytes(tmp_path):
    """ruling 2: this tool and the released layer0_selftest_events, one after the other, in both orders"""
    home = small_home(tmp_path / 'home')
    stage(home, tmp_path / 'mine')
    stage_lse(tmp_path / 'mine', tmp_path / 'mine_first')
    stage_lse(home, tmp_path / 'theirs')
    stage(tmp_path / 'theirs', tmp_path / 'theirs_first')
    one, two = tree(tmp_path / 'mine_first'), tree(tmp_path / 'theirs_first')
    assert one == two
    assert len({one[PROGRAM], *(tree(tmp_path / k)[PROGRAM] for k in ('home', 'mine', 'theirs'))}) == 4  # each tool did change the file


def test_recount_vendor_row(tmp_path):
    """the new row worked out here from the base's row and the changed file; every other byte of VENDOR.tsv stays"""
    home = small_home(tmp_path / 'home')
    stage(home, tmp_path / 'ed')
    data = (tmp_path / 'ed' / PROGRAM).read_bytes()
    want = []
    for line in (home / 'VENDOR.tsv').read_bytes().split(b'\n'):
        cells = line.split(b'\t')
        if cells[0] == PROGRAM.encode():
            cells[3:5] = [sha16(data).encode(), str(len(data)).encode()]
        want.append(b'\t'.join(cells))
    assert (tmp_path / 'ed' / 'VENDOR.tsv').read_bytes() == b'\n'.join(want)


def code_of(text):
    """the program without its comments and function texts, the run name's pattern and the body of selftest_cut20 left out -> one text a
    statement of the file"""
    out = []
    for node in ast.parse(text).body:
        for f in ast.walk(node):
            if isinstance(f, ast.FunctionDef | ast.ClassDef) and ast.get_docstring(f, clean=False) is not None:
                f.body = f.body[1:] or [ast.Pass()]
        if isinstance(node, ast.FunctionDef) and node.name == 'selftest_cut20':
            node.body = [ast.Pass()]
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == 'RELEASE_NAME_RE':
            node.value = ast.Constant(None)
        out.append(ast.dump(node))
    return out


def test_recount_only_the_name_and_the_self_test_change():
    """ruling 2, point 3: one line of behaviour; release_day(), release_sweep() and everything else of the program stay the same"""
    old, new = base_text(), (small_edition()[1] / PROGRAM).read_text(encoding='utf-8')
    assert code_of(new) == code_of(old)
    assert new.count(SWEEP_LINE) == old.count(SWEEP_LINE) == 1
    assert new.startswith(old[: old.index(OPENS)].rstrip('\n') + '\n')  # lines 1 to 2729; a comment may stand above the name line
    assert new[new.index(ENDS):] == old[old.index(ENDS):]  # from the part after selftest_cut20 to the end


# ------------------------------------------------------------------------------------------------------------ the refusals
def twice(text):
    """the part that holds every place to change, written a second time"""
    a, b = text.index(OPENS), text.index(ENDS)
    return text[:b] + text[a:b] + text[b:]


def no_name_line(text):
    """the behaviour line is another one already"""
    return wrong_pattern('any_length')(text)


def no_self_test(text):
    """the behaviour line is there, the self-test that must change too is not"""
    a, b = text.index('def selftest_cut20():'), text.index(ENDS)
    return text[:a] + 'def selftest_cut20():\n    return []\n\n\n' + text[b:]


@pytest.mark.parametrize('case', ['twice', 'no_name_line', 'no_self_test', 'already_changed', 'two_rows', 'no_row', 'row_without_file', 'not_empty',
                                  'inside', 'the_base', 'a_file', 'no_parent', 'no_base', 'base_a_file', 'no_vendor', 'no_edition_arg', 'no_base_arg',
                                  'unknown_arg', 'no_command', 'other_command'])
def test_planted_refused_before_any_write(tmp_path, case):
    """every case of the contract's exit 2 (answers.toml, command); nothing is written"""
    changed = {'twice': twice, 'no_name_line': no_name_line, 'no_self_test': no_self_test}.get(case, str)(base_text()).encode()
    if case == 'already_changed':
        changed = (small_edition()[1] / PROGRAM).read_bytes()
    more = {str(Path(PROGRAM).with_name('run_day_v49.py')): changed} if case == 'two_rows' else None
    home, ed = small_home(tmp_path / 'home', changed, more), tmp_path / 'ed'
    if case == 'no_row':
        rows = (home / 'VENDOR.tsv').read_text(encoding='utf-8').splitlines(keepends=True)
        (home / 'VENDOR.tsv').write_text(''.join(r for r in rows if not r.startswith(PROGRAM)), encoding='utf-8')
    elif case == 'row_without_file':
        (home / PROGRAM).unlink()
    elif case == 'not_empty':
        put(ed / 'mine.txt', b'keep')
    elif case == 'a_file':
        ed.write_text('keep', encoding='utf-8')
    elif case == 'no_vendor':
        (home / 'VENDOR.tsv').unlink()
    ed = {'inside': home / 'tree/ed', 'the_base': home, 'no_parent': tmp_path / 'not/there'}.get(case, ed)
    base = {'no_base': tmp_path / 'nowhere', 'base_a_file': home / 'layer0.sh'}.get(case, home)
    argv = ['stage', '--base', base, '--edition', ed]
    argv = {'no_edition_arg': argv[:3], 'no_base_arg': ['stage', *argv[3:]], 'unknown_arg': [*argv, '--install', 'yes'], 'no_command': [],
            'other_command': ['install', *argv[1:]]}.get(case, argv)
    files, paths = tree(tmp_path), every_path(tmp_path)
    code, said = call(*argv)
    assert code == 2, (code, said)
    assert 'REFUSED' in said
    assert len(said.split('REFUSED', 1)[1].strip()) > 5  # the reason
    assert (tree(tmp_path), every_path(tmp_path)) == (files, paths)


def test_planted_fault_while_copying(tmp_path):
    """a file of the base that cannot be read: exit 3, FAILED, and no edition or unfinished copy is left"""
    home = small_home(tmp_path / 'home')
    locked = home / 'tree/a/b.tsv'
    locked.chmod(0)
    try:
        code, said = call('stage', '--base', home, '--edition', tmp_path / 'ed')
    finally:
        locked.chmod(0o644)
    assert code == 3, (code, said)
    assert 'FAILED' in said and 'STAGED' not in said
    assert [p.name for p in tmp_path.iterdir()] == ['home']


# ------------------------------------------------------------------------------------------- release_paths() and release_day()
def released(root, day, name):
    """release_day() of the edition on a planted tree -> (its answer, what is gone from the disk, what it said)"""
    said, before = [], every_path(root)
    got = edition_module().release_day(said.append, str(root / 'S'), day, name)
    return got, before - every_path(root), said


@pytest.mark.parametrize(('day', 'name'), [(DAY, NAME), ('20251021', 'y12345251021'), ('20270103', 'y00000007270103'), ('20240229', 'y99999240229')])
def test_known_three_folders_removed(tmp_path, day, name):
    """Examples 1 and 2 (ruling 1: 5-digit job numbers still work), then a day and a job number of each length that no example names"""
    folders = plant_day(tmp_path, day, name)
    inside = under(tmp_path, folders)
    assert edition_module().release_paths(str(tmp_path / 'S'), day, name) == folders
    got, gone, said = released(tmp_path, day, name)
    assert got == (3, 300)  # 100 bytes of the cache and 200 of the first links_ folder; the hard-linked pack is held elsewhere too
    assert gone == inside and len(gone) > 3
    assert said == []
    stay = {f'Y/l0b/{day}_r1/A1_{name}.tsv.gz', f'S/work_DB2/drivers_{name}/r2_l0b/{day}/A1.tsv.gz', f'packs/{day}_{name}.npz',
            f'S/work_DB2/{day}_{name}/pickles/lvfill/K/{day}.pkl.gz'}
    assert stay <= every_path(tmp_path)
    assert released(tmp_path, day, name) == ((0, 0), set(), [])  # a second time there is nothing


def test_known_example_2_holds_in_the_base_too(tmp_path):
    """the control: the base removes the 5-digit day and finds nothing for the 8-digit one, which is the fault of the request"""
    five, eight = plant_day(tmp_path, '20251021', 'y12345251021'), plant_day(tmp_path, DAY, NAME)
    root = str(tmp_path / 'S')
    assert base_module().release_paths(root, '20251021', 'y12345251021') == five
    assert base_module().release_paths(root, DAY, NAME) == []
    assert edition_module().release_paths(root, DAY, NAME) == eight


def test_known_example_3_another_day(tmp_path):
    """20261217 with the name of 18 Dec: an empty list and nothing removed, also when folders of that very name are there"""
    plant_day(tmp_path, DAY, NAME)
    put(tmp_path / f'S/work_DB2/20261217_{NAME}/links_A1_20274663_r2/p.npz', b'p')
    assert edition_module().release_paths(str(tmp_path / 'S'), '20261217', NAME) == []
    assert released(tmp_path, '20261217', NAME) == ((0, 0), set(), [])


def test_known_order_and_what_is_no_folder_to_remove(tmp_path):
    """first the cache, then the links_ folders by name; a file called links_, another folder and a missing cache give no row"""
    folders = plant_day(tmp_path, DAY, NAME, members=('Z3', 'A1', 'COIN_C1'))
    place = tmp_path / f'S/work_DB2/{DAY}_{NAME}'
    put(place / 'links_a_file', b'x')
    put(place / 'my_links_A1/x', b'x')
    put(place / 'linksA1/x', b'x')
    root = str(tmp_path / 'S')
    assert edition_module().release_paths(root, DAY, NAME) == [folders[0], folders[2], folders[3], folders[1]]
    Path(folders[0]).rename(tmp_path / 'away')
    assert edition_module().release_paths(root, DAY, NAME) == [folders[2], folders[3], folders[1]]
    assert edition_module().release_paths(str(tmp_path / 'none'), DAY, NAME) == []


@pytest.mark.parametrize('digits', [1, 2, 3, 4, 6, 7, 9, 10, 11, 12])
def test_planted_other_job_number_lengths(tmp_path, digits):
    """design, meaning 2: exactly 5 or 8 digits; a 9-digit test run stays, although its folders are there"""
    name = 'y' + '797124675123'[:digits] + DAY[2:]
    plant_day(tmp_path, DAY, name)
    assert edition_module().release_paths(str(tmp_path / 'S'), DAY, name) == []
    assert released(tmp_path, DAY, name) == ((0, 0), set(), [])


@pytest.mark.parametrize('name', ['x20274663261218', 'Y20274663261218', '20274663261218', 'yy20274663261218', 'y2027466a261218', 'y20274663261218 ',
                                  'y20274663261218\n', ' y20274663261218', 'y-0274663261218', 'y2027466\u0663261218', 'y20274663_261218', ''])
def test_planted_names_of_another_form(tmp_path, name):
    """answers.toml, input: y, a job number of digits 0 to 9, and the 6-digit day, nothing before, between or after"""
    plant_day(tmp_path, DAY, name)
    assert edition_module().release_paths(str(tmp_path / 'S'), DAY, name) == []
    assert released(tmp_path, DAY, name) == ((0, 0), set(), [])


@settings(max_examples=60, deadline=None)
@given(job=st.text('0123456789', min_size=1, max_size=12), day=st.dates(datetime.date(2020, 1, 1), datetime.date(2035, 12, 31)), off=st.integers(-1, 1))
@example(job='20274663', day=datetime.date(2026, 12, 18), off=-1)
@example(job='12345678', day=datetime.date(2030, 1, 1), off=0)
def test_property_accepted_only_with_5_or_8_digits_of_that_day(job, day, off):
    """for any job number and day, with folders there for the name and the day asked"""
    name, asked = f'y{job}{day:%y%m%d}', f'{day + datetime.timedelta(days=off):%Y%m%d}'
    with tempfile.TemporaryDirectory() as tmp:
        folders = plant_day(Path(tmp), asked, name)
        before, inside = every_path(tmp), under(tmp, folders)
        fits = len(job) in (5, 8) and off == 0
        got = edition_module().release_day(print, f'{tmp}/S', asked, name)
        assert got == ((3, 300) if fits else (0, 0))
        assert before - every_path(tmp) == (inside if fits else set())


@pytest.mark.parametrize('where', ['cache', 'work_XDAY', 'judge_scratch', 'links', 'day_folder'])
def test_planted_links_are_never_followed(tmp_path, where):
    """each folder on the way to what may be removed, replaced by a link to a folder outside that holds the same: nothing behind it goes"""
    folders = plant_day(tmp_path, DAY, NAME)
    cache, work = Path(folders[0]), tmp_path / 'S/work_DB2'
    place = {'cache': cache, 'work_XDAY': cache.parent, 'judge_scratch': cache.parent.parent, 'links': Path(folders[1]), 'day_folder': work / f'{DAY}_{NAME}'}[where]
    place.rename(tmp_path / 'outside')
    place.symlink_to(tmp_path / 'outside')
    held = tree(tmp_path / 'outside')
    left = [f for f in folders if Path(f) != place and place not in Path(f).parents]
    assert edition_module().release_paths(str(tmp_path / 'S'), DAY, NAME) == left
    got, gone, said = released(tmp_path, DAY, NAME)
    assert got[0] == len(left) == {'links': 2, 'day_folder': 1}.get(where, 2)
    assert said == []
    assert held and tree(tmp_path / 'outside') == held
    assert place.is_symlink() and not [p for p in gone if p.startswith('outside')]


def test_planted_link_inside_a_removed_folder(tmp_path):
    """the link goes with the folder it is in; the file it points at stays"""
    folders = plant_day(tmp_path, DAY, NAME)
    put(tmp_path / 'outside/keep.pkl', b'o' * 30)
    (Path(folders[0]) / 'to_outside').symlink_to(tmp_path / 'outside')
    assert released(tmp_path, DAY, NAME)[0][0] == 3
    assert (tmp_path / 'outside/keep.pkl').read_bytes() == b'o' * 30


def test_recount_bytes_held_only_there(tmp_path):
    """files of many sizes, some with a second name outside and some with both names inside one folder: the bytes of one-link files, recounted"""
    folders = plant_day(tmp_path, DAY, NAME, members=('A1', 'C1', 'D2', 'E3'))
    for i in range(40):
        p = Path(folders[i % 5]) / f'sub{i % 3}/f{i}.bin'
        put(p, b'z' * (i * 137 + 1))
        if i % 4 == 1:
            (tmp_path / 'second').mkdir(exist_ok=True)
            os.link(p, tmp_path / f'second/{i}')
        elif i % 4 == 2:
            os.link(p, p.with_suffix('.twin'))
    sizes = [f.stat().st_size for d in folders for f in Path(d).rglob('*') if f.is_file() and f.stat().st_nlink == 1]
    assert len(sizes) > 10
    got, _, _ = released(tmp_path, DAY, NAME)
    assert got == (5, sum(sizes))
    assert not [d for d in folders if os.path.lexists(d)]


def test_known_sweep_sees_5_digit_names_only(tmp_path):
    """design, meanings 3 and 4: a PASS row with an 8-digit name, every folder of it still there after the sweep"""
    eight = plant_day(tmp_path, DAY, NAME)
    five, failed = plant_day(tmp_path, '20251021', 'y12345251021'), plant_day(tmp_path, '20251022', 'y12345251022')
    year_days(tmp_path, [('20251021', 'PASS', 'y12345251021'), ('20251022', 'FAIL', 'y12345251022'), (DAY, 'PASS', NAME)])
    before, inside, said = every_path(tmp_path), under(tmp_path, five), []
    assert edition_module().release_sweep(said.append, str(tmp_path / 'S'), str(tmp_path / 'Y')) == (1, 3, 300)
    assert before - every_path(tmp_path) == inside
    assert all(Path(p).is_dir() for p in eight + failed)
    assert said == []
    assert released(tmp_path, DAY, NAME)[0] == (3, 300)  # the same day, when the job asks for it by name


# --------------------------------------------------------------------------------------------------- the edition's own self-test
def test_known_self_test_part_passes_with_the_lines_of_the_base():
    """ruling 2, point 2: the 8-digit cases stand inside the lines there are"""
    base, mine = base_module().selftest_cut20(), edition_module().selftest_cut20()
    assert len(mine) == len(base) > 0
    assert [n for n, good in mine if not good] == []
    assert any('2 PASS rows, 3 folders' in n and '300 bytes' in n for n, _ in mine)


@pytest.mark.parametrize('wrong', [*WRONG_PATTERNS, 'widened_sweep'])
def test_planted_wrong_program_fails_the_self_test(tmp_path, wrong):
    """ruling 2, the tester's points (the old pattern, any length); decisions.toml (6 and 7 digits are planted too); design, meaning 4"""
    home = plant_text(small_edition()[1], tmp_path / 'wrong', widened_sweep if wrong == 'widened_sweep' else wrong_pattern(wrong))
    lines = load(home).selftest_cut20()
    assert len(lines) == len(base_module().selftest_cut20())
    assert [n for n, good in lines if not good]


# ------------------------------------------------------------------------------------------------------------------- the times
def test_speed_release_day_of_one_day(tmp_path):
    """one call on a day with the 19 folders of the design, 100 files in each"""
    folders = plant_day(tmp_path, DAY, NAME, members=[f'M{i:02d}' for i in range(18)])
    for d in folders:
        for i in range(100):
            put(Path(d) / f'{i}.npz', b'x' * 1000)
    t0 = time.monotonic()
    got = edition_module().release_day(print, str(tmp_path / 'S'), DAY, NAME)
    secs = time.monotonic() - t0
    print(f'one release_day() call, 19 folders: {secs:.2f} s')
    assert got[0] == 19
    assert secs < LIMIT_S


def test_speed_stage_of_the_real_home(tmp_path):
    t0 = time.monotonic()
    line = stage(BASE, tmp_path / 'ed')
    secs = time.monotonic() - t0
    print(f'one stage of the real home: {secs:.1f} s; {line}')
    assert secs < LIMIT_S
