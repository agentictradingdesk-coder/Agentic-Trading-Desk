"""T2 tests of layer0_selftest_events, written before the code: the stage, its refusals, and the five changed self-tests on their own.

Real store: ${HOME_DIR}/volat_release/Metric_Production/layer0/LAYER0_V1_2_4 (read only). The whole self-test with its planted delays is
in test_real_layer0_selftest_events.py. Every expected value comes from ASK.md, rulings 1 and 2, or the contract in answers.toml.
"""

import ast
import re
import shutil
import tempfile
import time
from pathlib import Path

import pytest
from helpers_lse import (BASE, KEYS, OPENS, PROGRAM, SEAL_LINE, WAIT_LINE, call, finish, gate_of, line_for, lines_of, plant_wrong, seconds_of,
                         sha16, small_home, stage_cli, start, tree)
from hypothesis import given, settings
from hypothesis import strategies as st

STAGE_LIMIT_S = 300  # design, Speed budget
SHORT = 12  # a small wait_limit_s (s), so that a wait that runs out is seen within a test; any whole number from 1 is allowed
SLOW_EXIT = 6  # s between the first pool's work and its end: more than the second pool's fixed 3 s (ruling 2, point 4)
FIVE = 'o12|o15|o17go|o18sealed|o18noseal'
GATED = 'o17go|o18sealed|o18noseal'


@pytest.fixture(scope='module')
def base_text():
    return (BASE / PROGRAM).read_text(encoding='utf-8')


@pytest.fixture(scope='module')
def cases(tmp_path_factory):
    """the changed self-tests alone, on two real editions, their planted wrong programs and the base: all started together"""
    t = tmp_path_factory.mktemp('cases')
    stage_cli(BASE, t / 'ed')
    stage_cli(BASE, t / 'short', SHORT)
    wrong = {'no_wait': ('ed', 'o17go'), 'no_gate': ('ed', 'o17go'), 'stops_sealed': ('ed', 'o18sealed'),
             'goes_on_unsealed': ('short', 'o18noseal'), 'silent': ('short', 'o17go'), 'engine_late': ('short', 'o12|o15')}
    programs = {w: plant_wrong(t / home, w) for w, (home, _) in wrong.items()}
    jobs = {w: start(t / home, t / f'{w}.txt', only=only, program=programs[w]) for w, (home, only) in wrong.items()}
    jobs['right'] = start(t / 'ed', t / 'right.txt', only=FIVE)
    jobs['slow_exit'] = start(t / 'ed', t / 'slow_exit.txt', only=GATED, slow_exit=SLOW_EXIT)
    jobs['base_slow_exit'] = start(BASE, t / 'base_slow_exit.txt', only='o17go|o18sealed', slow_exit=SLOW_EXIT)
    yield finish(jobs, 200)
    shutil.rmtree(t, ignore_errors=True)


def base_name(text, key):
    """the whole name of a changed test, read from the base's program run (its slow-exit control prints every name)"""
    return line_for(text, key)[1]


# ---------------------------------------------------------------------------------------------------------------- the stage
def test_known_stage_changes_two_files_only(tmp_path, base_text):
    home = small_home(tmp_path / 'home')
    before = tree(home)
    code, said = call('stage', '--base', home, '--edition', tmp_path / 'ed', '--wait-limit-s', 7)
    assert code == 0, said
    after = tree(tmp_path / 'ed')
    assert tree(home) == before
    assert sorted(after) == sorted(before)
    assert {k for k in after if after[k] != before[k]} == {PROGRAM, 'VENDOR.tsv'}
    new = (tmp_path / 'ed' / PROGRAM).read_text(encoding='utf-8')
    cut = base_text.rindex('\n', 0, base_text.index(OPENS)) + 1
    assert base_text[:cut].count('\n') == 3926  # ASK.md, Never recompute: lines 1 to 3926
    assert new[:cut] == base_text[:cut]
    assert sorted(p.name for p in tmp_path.iterdir()) == ['ed', 'home']  # nothing unfinished is left beside the edition


def test_known_staged_line(tmp_path):
    home = small_home(tmp_path / 'home')
    _, said = call('stage', '--base', home, '--edition', tmp_path / 'ed', '--wait-limit-s', 7)
    line = next(x for x in said.splitlines() if x.startswith('STAGED'))
    new = (tmp_path / 'ed' / PROGRAM).read_bytes()
    old16 = sha16((home / PROGRAM).read_bytes())
    want = {'program': PROGRAM, 'base_sha16': old16, 'edition_sha16': sha16(new), 'vendor_sha16': old16, 'bytes': len(new), 'files': 4, 'wait_limit_s': 7}
    for field, value in want.items():
        assert re.search(rf'\b{field}\W+{re.escape(str(value))}(?![\w.])', line), (field, value, line)
    for field in ('base_dir', 'edition_dir', 'changes', 'copy_s', 'change_s', 'total_s'):
        assert re.search(rf'\b{field}\b', line), (field, line)


def test_known_wait_limit_is_600_when_left_out(tmp_path):
    home = small_home(tmp_path / 'home')
    texts = {}
    for name, more in (('none', []), ('same', ['--wait-limit-s', '600']), ('other', ['--wait-limit-s', '601'])):
        assert call('stage', '--base', home, '--edition', tmp_path / name, *more)[0] == 0
        texts[name] = tree(tmp_path / name)
    assert texts['none'] == texts['same']
    assert texts['none'][PROGRAM] != texts['other'][PROGRAM]


def test_known_empty_folder_and_an_older_program_beside_are_fine(tmp_path):
    older = str(Path(PROGRAM).with_name('run_day_v47.py'))
    home = small_home(tmp_path / 'home', more={older: b'print(1)\n'})
    (tmp_path / 'ed').mkdir()
    code, said = call('stage', '--base', home, '--edition', tmp_path / 'ed')
    assert code == 0, said
    assert (tmp_path / 'ed' / older).read_bytes() == b'print(1)\n'


def test_recount_vendor_row(tmp_path):
    """the new row worked out here from the base's row and the changed file; every other byte of VENDOR.tsv stays (design, step 8)"""
    home = small_home(tmp_path / 'home')
    assert call('stage', '--base', home, '--edition', tmp_path / 'ed')[0] == 0
    data = (tmp_path / 'ed' / PROGRAM).read_bytes()
    want = []
    for line in (home / 'VENDOR.tsv').read_bytes().split(b'\n'):
        cells = line.split(b'\t')
        if cells[0] == PROGRAM.encode():
            cells[3:5] = [sha16(data).encode(), str(len(data)).encode()]
        want.append(b'\t'.join(cells))
    assert (tmp_path / 'ed' / 'VENDOR.tsv').read_bytes() == b'\n'.join(want)


@settings(max_examples=12, deadline=None)
@given(limit=st.integers(min_value=1, max_value=10**6))
def test_property_any_wait_limit(limit):
    with tempfile.TemporaryDirectory() as tmp:
        home = small_home(Path(tmp, 'home'))
        for name in ('a', 'b'):
            code, said = call('stage', '--base', home, '--edition', Path(tmp, name), '--wait-limit-s', limit)
            assert code == 0, said
        assert tree(Path(tmp, 'a')) == tree(Path(tmp, 'b'))  # the same input gives the same edition
        new, old = (Path(tmp, x, PROGRAM).read_text(encoding='utf-8') for x in ('a', 'home'))
        ast.parse(new)
        assert new[: new.index(OPENS)] == old[: old.index(OPENS)]
        stand_in = new[new.index('FAKE_ENG8 = '): new.index('FAKE_FIRE8 = ')]
        assert re.search(rf'\b{limit}\b', stand_in)  # change F: the stand-in engine's own limit


ENGINE_LIMIT = '        if time.time() - t0 > 60:\n            print(\'FAIL L0B_SEAL'


def twice(text):
    """the stand-in engine written a second time, so that its places are there twice"""
    a, b = text.index('FAKE_ENG8 = '), text.index('FAKE_FIRE8 = ')
    return text[:b] + text[a:b] + text[b:]


def missing(text):
    assert text.count(ENGINE_LIMIT) == 1
    return text.replace(ENGINE_LIMIT, ENGINE_LIMIT.replace('60', '61'))


@pytest.mark.parametrize('case', ['missing', 'twice', 'two_rows', 'no_row', 'not_empty', 'inside', 'a_file', 'no_base', 'no_vendor',
                                  'limit_0', 'limit_minus', 'limit_half', 'limit_word', 'no_edition', 'no_base_arg', 'unknown_arg'])
def test_planted_refused_before_any_write(tmp_path, base_text, case):
    program = {'missing': missing, 'twice': twice}.get(case, str)(base_text).encode()
    more = {str(Path(PROGRAM).with_name('run_day_v49.py')): program} if case == 'two_rows' else None
    home, ed = small_home(tmp_path / 'home', program, more), tmp_path / 'ed'
    if case == 'no_row':
        rows = (home / 'VENDOR.tsv').read_text(encoding='utf-8').splitlines(keepends=True)
        (home / 'VENDOR.tsv').write_text(''.join(r for r in rows if not r.startswith(PROGRAM)), encoding='utf-8')
    elif case == 'not_empty':
        ed.mkdir()
        (ed / 'mine.txt').write_text('keep', encoding='utf-8')
    elif case == 'a_file':
        ed.write_text('keep', encoding='utf-8')
    elif case == 'inside':
        ed = home / 'tree' / 'ed'
    elif case == 'no_vendor':
        (home / 'VENDOR.tsv').unlink()
    argv = {'--base': tmp_path / 'nowhere' if case == 'no_base' else home, '--edition': ed}
    argv.update({'limit_0': {'--wait-limit-s': 0}, 'limit_minus': {'--wait-limit-s': -5}, 'limit_half': {'--wait-limit-s': 1.5},
                 'limit_word': {'--wait-limit-s': 'long'}, 'unknown_arg': {'--install': 'yes'}}.get(case, {}))
    argv.pop({'no_edition': '--edition', 'no_base_arg': '--base'}.get(case, ''), None)
    before, folders = tree(tmp_path), sorted(p for p in tmp_path.rglob('*') if p.is_dir())
    code, said = call('stage', *[x for pair in argv.items() for x in pair])
    assert code == 2, (code, said)
    assert 'REFUSED' in said
    assert len(said.split('REFUSED', 1)[1].strip()) > 5  # the reason
    assert tree(tmp_path) == before
    assert sorted(p for p in tmp_path.rglob('*') if p.is_dir()) == folders


def test_speed_stage_of_the_real_home(tmp_path):
    t0 = time.monotonic()
    said = stage_cli(BASE, tmp_path / 'ed')
    secs = time.monotonic() - t0
    print(f'one stage of the real home: {secs:.1f} s; {said.strip()}')
    assert secs < STAGE_LIMIT_S


# ------------------------------------------------------------------------------------------------ the five changed self-tests
@pytest.mark.parametrize('key', list(KEYS))
def test_known_changed_test_passes_on_the_right_program(cases, key):
    passed, name = line_for(cases['right'][1], key)
    assert passed, (name, cases['right'][1][-2500:])
    assert name == base_name(cases['base_slow_exit'][1], key)


def test_known_go_is_written_after_its_event(cases):
    text = cases['right'][1]
    assert gate_of(text, 'e17')[0] >= 2.0  # GO 2 s after the wait line (design, meaning 3); the gate's clock starts just before that line
    assert gate_of(text, 'e17')[2] and gate_of(text, 'e18s')[2]
    _, limit, there = gate_of(text, 'e18n')
    assert (limit, there) == ('600', False)  # no GO is written; wait_limit_s is the gate limit (design, step 6)


@pytest.mark.parametrize('key', ['e17', 'e18s', 'e18n'])
def test_known_first_pool_slow_to_exit(cases, key):
    """ruling 2, change H: the second pool may not seal or end before the program has seen the first one end"""
    passed, name = line_for(cases['slow_exit'][1], key)
    assert passed, (name, cases['slow_exit'][1][-2500:])


def test_planted_slow_exit_fails_the_base(cases):
    """the control: the same plant does fail tests of the unchanged base, so the case above shows something"""
    code, text, _ = cases['base_slow_exit']
    assert code is not None and 'RUN o17go took' in text and 'RUN o18sealed took' in text
    assert [k for k in ('e17', 'e18s') if not line_for(text, k)[0]]


@pytest.mark.parametrize(('wrong', 'key'), [('no_wait', 'e17'), ('no_gate', 'e17'), ('stops_sealed', 'e18s'), ('goes_on_unsealed', 'e18n'),
                                            ('engine_late', 'e12'), ('engine_late', 'e15')])
def test_planted_wrong_program_fails_its_test(cases, wrong, key):
    code, text, _ = cases[wrong]
    assert code is not None, text[-2500:]
    passed, name = line_for(text, key)
    assert not passed, name
    assert name.startswith(base_name(cases['base_slow_exit'][1], key))


@pytest.mark.parametrize(('wrong', 'key', 'event'), [('no_gate', 'e17', WAIT_LINE), ('silent', 'e17', WAIT_LINE), ('stops_sealed', 'e18s', SEAL_LINE),
                                                     ('engine_late', 'e12', 'engine'), ('engine_late', 'e15', 'engine')])
def test_planted_missing_event_is_named(cases, wrong, key, event):
    """the event that never came stands after the test's name on its FAIL line (answers.toml, output_row)"""
    passed, name = line_for(cases[wrong][1], key)
    whole = base_name(cases['base_slow_exit'][1], key)
    assert not passed and name.startswith(whole)
    assert event in name[len(whole):], name


def test_planted_silent_gate_waits_the_whole_limit_then_ends(cases):
    """while the run goes on the full wait_limit_s stands; then the test ends its own run, not the gate's 7200 s (ruling 1, point 4)"""
    secs = seconds_of(cases['silent'][1], 'e17')
    assert SHORT <= secs < 200, secs


def test_planted_ended_run_fails_at_once(cases):
    for wrong, key in (('no_gate', 'e17'), ('stops_sealed', 'e18s')):
        assert seconds_of(cases[wrong][1], key) < 200, wrong  # far under the 600 s of this edition


def test_recount_names_of_the_gate_part(cases):
    """every test of editions 8 to 22 is still there, in the base's order, also when one fails (a longer FAIL line keeps its name first)"""
    base = [n for _, n in lines_of(cases['base_slow_exit'][1])]
    for k in ('right', 'no_wait', 'silent', 'engine_late'):
        mine = [n for _, n in lines_of(cases[k][1])]
        assert len(mine) == len(base), k
        assert all(m.startswith(b) for m, b in zip(mine, base, strict=True)), k
