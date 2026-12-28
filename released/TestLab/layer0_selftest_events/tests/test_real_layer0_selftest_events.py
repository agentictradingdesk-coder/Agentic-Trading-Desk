"""T2 tests of layer0_selftest_events on the real released home: the whole self-test, the planted delays, and Example 3 with its code 4.

Real store: ${HOME_DIR}/volat_release/Metric_Production/layer0/LAYER0_V1_2_4 (read only). No stored day is read (real_days: no).
Never run between 07:00Z and that day's SELFTEST PASS 117 of 117 (design, Speed budget).

A delay of 10 s before each of the self-test's about 370 stand-in starts (counted on the base, 19 Dec 2026) takes over an hour in one line.
So the runs are dealt out to shards that go side by side: every run gets its delay in exactly one shard (test_real_delay_reaches_every_run),
and a test counts as passed only where its own runs were made with the delay. A delay is sleep, so the shards do not press on each other.
"""

import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest
from helpers_lse import BASE, KEYS, OPENS, PROGRAM, call, finish, line_for, lines_of, plant_wrong, sha16, stage_cli, start, tree, writable

ASKED, OTHER = 10, 3  # s before each stand-in program: the request's Example 2, and one value the request does not name
LIMIT_S = 800  # the keeper gives the real tests 900 s in all
V8 = ['o12|o14.*', 'o15|o15_.*', 'o15f|o16.*', 'o17(go|_.*)|o18sealed', 'o17(stop|none)|o18noseal', 'o18go|o22go', 'o18bad.*', 'o22bad.*']
V8.append('(?!' + '|'.join(f'(?:{p})$' for p in V8) + ').*')  # every other run of editions 8 to 22
FLOW = ['out_f', 'out_(p|1|a1|cp)', 'out_(sl|v4|l0|x|s|n)', 'out_(k|pe|mt|ms|ar|fa)', 'out_(pc|ex|ey|lm)']
FLOW.append('(?!' + '|'.join(f'(?:{p})$' for p in FLOW) + ').*')  # every other run of the full test's part
PARTS = ('flow', 'year', 'v8', 'v9', 'real')
DAY = '20260209'  # a Monday, so its roster file carries its own name; only the planted year below knows it


def example_3(edition, root):
    """a copy of the edition with the planted wrong program, released in itself, and planted settings -> the job's command, its log"""
    home = root / 'home_ex3'
    shutil.copytree(edition, home)
    for p in [home, *home.rglob('*')]:
        p.chmod(p.stat().st_mode | 0o200)
    row_was = [sha16((home / PROGRAM).read_bytes()), str((home / PROGRAM).stat().st_size)]
    plant_wrong(home, 'no_wait', PROGRAM)
    row_now = [sha16((home / PROGRAM).read_bytes()), str((home / PROGRAM).stat().st_size)]
    vendor = (home / 'VENDOR.tsv').read_text(encoding='utf-8')
    assert vendor.count('\t'.join(row_was)) == 1
    writable(home / 'VENDOR.tsv')
    (home / 'VENDOR.tsv').write_text(vendor.replace('\t'.join(row_was), '\t'.join(row_now)), encoding='utf-8')
    subprocess.run([sys.executable, '-B', str(home / 'bin/home_v1.py'), 'release', 'PLANTED_EX3'], check=True, capture_output=True, timeout=120)
    keys = ('YEAR_ROOT', 'SELLER', 'ROSTERS', 'LAB_DAYS', 'L0_STAGE', 'SCRATCH', 'RUNS', 'TMP', 'FOR_ROOT', 'TEST_ROOT')
    for k in keys:
        (root / 'job' / k).mkdir(parents=True)
    (root / 'job/YEAR_ROOT/packs').mkdir()
    (root / 'job/YEAR_ROOT/YEAR_DAYS.tsv').write_text(f'x\t{DAY}\tr1\tPASS\tx\n', encoding='utf-8')
    (root / f'job/ROSTERS/ROSTER_{DAY}.csv').write_text('coin\n', encoding='utf-8')
    text = f'PYTHON={sys.executable}\n' + ''.join(f'{k}={root / "job" / k}\n' for k in keys)
    (root / 'job/settings.txt').write_text(text, encoding='utf-8')
    log = root / 'job/RUNS/y_20991/JOB20991.log'
    return ['/bin/bash', str(home / 'layer0.sh'), 'remake', str(root / 'job/settings.txt'), '20991', DAY, 'r9', 'test-noaside'], log


@pytest.fixture(scope='module')
def real(tmp_path_factory):
    """one stage of the real home, then every run of its self-test side by side"""
    t = tmp_path_factory.mktemp('real')
    got = {'before': tree(BASE), 'said': stage_cli(BASE, t / 'ed'), 'base': tree(BASE), 'edition': tree(t / 'ed'), 'load': os.getloadavg()}
    got['texts'] = [(p / PROGRAM).read_bytes() for p in (BASE, t / 'ed')]
    whole = {'whole_base': BASE, 'whole': t / 'ed'}
    jobs = {k: start(h, t / f'{k}.txt', script=[sys.executable, '-B', str(h / PROGRAM), '--selftest']) for k, h in whole.items()}
    stage_cli(BASE, t / 'ed60', 60)  # under this wrong program a stand-in engine sits out wait_limit_s once: 60 s here, not 600 s
    job, log = example_3(t / 'ed60', t)
    jobs['ex3'] = start(t / 'home_ex3', t / 'ex3.txt', script=job)
    for s in (ASKED, OTHER):
        for part in PARTS:
            for i, held in enumerate({'v8': V8, 'flow': FLOW}.get(part, ['.*']) if s == ASKED else ['.*']):
                only = held if part == 'v8' else '.*'
                jobs[f'{s}_{part}_{i}'] = start(t / 'ed', t / f'{s}_{part}_{i}.txt', part, s, only, held)
    jobs['base_late'] = start(BASE, t / 'base_late.txt', 'v8', ASKED, 'o12|o17go', '.*')
    t0 = time.monotonic()
    got['jobs'] = finish(jobs, LIMIT_S)
    got['ex3_log'] = log.read_text(encoding='utf-8', errors='replace') if log.is_file() else ''
    print(f'load {got["load"]}; all jobs {time.monotonic() - t0:.0f} s; ' + ' '.join(f'{k}:{v[2]:.0f}s' for k, v in got['jobs'].items()))
    yield got
    shutil.rmtree(t, ignore_errors=True)


def names_of_base(real):
    return [n for _, n in lines_of(real['jobs']['whole_base'][1])]


def shards(real, delay):
    return {k: v for k, v in real['jobs'].items() if k.startswith(f'{delay}_')}


def test_real_stage_changes_two_files(real):
    assert real['base'] == real['before']  # the release is not touched
    assert sorted(real['edition']) == sorted(real['base'])
    assert {k for k in real['base'] if real['base'][k] != real['edition'][k]} == {PROGRAM, 'VENDOR.tsv'}
    old, new = real['texts']
    cut = old.rindex(b'\n', 0, old.index(OPENS.encode())) + 1
    assert old[:cut] == new[:cut]


def test_real_whole_selftest_passes(real):
    """Example 1: the file's own --selftest: every test of the base, in its order, all PASS, n recounted from the lines"""
    code, text, secs = real['jobs']['whole']
    base = names_of_base(real)
    print(f'whole self-test: edition {secs:.0f} s, base {real["jobs"]["whole_base"][2]:.0f} s, load {real["load"]}')
    assert [n for ok, n in lines_of(text) if not ok] == []
    assert [n for _, n in lines_of(text)] == base
    last = re.findall(r'^SELFTEST (PASS|FAIL) (\d+) of (\d+)', text, re.M)[-1]
    summed = re.findall(r'^SELFTEST (?:PASS|FAIL) \d+ of (\d+)', real['jobs']['whole_base'][1], re.M)[-1]
    assert (code, last) == (0, ('PASS', summed, summed))
    assert summed == '117'  # ASK.md, Example 1


@pytest.mark.parametrize('delay', [ASKED, OTHER])
def test_real_delay_before_each_stand_in(real, delay):
    """Example 2: each test passes where its own runs were late; together the shards hold every test of the base's self-test"""
    passed, seen = set(), set()
    for k, (code, text, secs) in shards(real, delay).items():
        assert code == 0, (k, code, secs, text[-2500:])
        rows = lines_of(text)
        seen |= {n for _, n in rows}
        passed |= {n for ok, n in rows if ok}
        if '_v8_' not in k or delay == OTHER:  # here every run is made, so nothing may fail
            assert [n for ok, n in rows if not ok] == [], k
    base = set(names_of_base(real))
    assert base - passed == set(), sorted(n[:90] for n in base - passed)
    assert seen >= base


def test_real_delay_reaches_every_run(real):
    """every run got the delay in exactly one shard, and the delays were really slept"""
    for part, pats in (('v8', V8), ('flow', FLOW)):
        runs = set()
        for i in range(len(pats)):
            text = real['jobs'][f'{ASKED}_{part}_{i}'][1]
            runs |= set(re.findall(r'^RUN (\S+) took', text, re.M))
            assert int(re.findall(r'^STARTS \d+ DELAYED (\d+)', text, re.M)[-1]) > 0, (part, i)
        assert len(runs) > 20
        counts = [re.findall(r'^STARTS (\d+) DELAYED (\d+)', real['jobs'][f'{ASKED}_{part}_{i}'][1], re.M)[-1] for i in range(len(pats))]
        if part == 'flow':  # all its starts but the two plan captures of edition 3, which are no run of the program
            assert 0 <= int(counts[0][0]) - sum(int(late) for _, late in counts) <= 2, counts
        for r in runs:
            assert sum(bool(re.fullmatch(p, r)) for p in pats) == 1, r
    for k in ('year', 'v9', 'real'):
        starts, late = re.findall(r'^STARTS (\d+) DELAYED (\d+)', real['jobs'][f'{ASKED}_{k}_0'][1], re.M)[-1]
        assert starts == late and int(late) > 0, k
    for key, i in (('o12', 0), ('o15', 1), ('o17go', 3), ('o18sealed', 3), ('o18noseal', 4)):
        took = float(re.findall(rf'^RUN {key} took ([0-9.]+)', real['jobs'][f'{ASKED}_v8_{i}'][1], re.M)[-1])
        assert took >= 3 * ASKED, (key, took)  # at least the plan and the first pool, then the second pool or the engine


def test_real_same_delay_fails_the_base(real):
    """the control: the unchanged base fails under the same delay, so the passes above come from the change"""
    code, text, _ = real['jobs']['base_late']
    assert code is not None
    assert not line_for(text, 'e17')[0] and not line_for(text, 'e12')[0]


def test_real_example_3_job_ends_with_code_4(real):
    """ruling 1 points 1 to 3, ruling 2 point 6: edition 17 FAILS, SELFTEST FAIL, and the code 4 comes from the self-test's own line"""
    code, text, _ = real['jobs']['ex3']
    log = real['ex3_log']
    assert code == 4, (code, text[-1500:], log[-1500:])
    assert 'units of run_day_v48: FAIL' in log.splitlines()[-1]
    assert re.findall(r'^SELFTEST (PASS|FAIL) ', log, re.M)[-1] == 'FAIL'
    assert not line_for(log, 'e17')[0]
    rows = lines_of(log)
    print(f'Example 3: {sum(not ok for ok, _ in rows)} of {len(rows)} tests failed (information only, ruling 1)')


def test_real_refused_inside_the_release():
    """an edition inside the real home is refused and the home stays as it is"""
    before = sorted(BASE.iterdir())
    code, said = call('stage', '--base', BASE, '--edition', Path(BASE, 'new_edition'))
    assert code == 2 and 'REFUSED' in said
    assert sorted(BASE.iterdir()) == before
    assert set(KEYS) == {'e12', 'e15', 'e17', 'e18s', 'e18n'}