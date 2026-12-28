"""T2 tests of release_name_8digits on the real stores: the released layer 0 home, its whole self-test, and the real work_DB2 folder names.

Real stores (real_sample), none of them changed:
${HOME_DIR}/volat_release/Metric_Production/layer0/LAYER0_V1_2_4/tree/team/LAYERS/scripts/onecmd_v1/run_day_v48.py
${HOME_DIR}/volat_release/Metric_Production/layer0/LAYER0_V1_2_4/VENDOR.tsv
${DATA_DRIVE}/judge_scratch/work_DB2 (listed through release_paths() only, never release_day(): design, meaning 5)
No stored day is read (real_days: no). Never run while layer 0 builds (ARCHITECTURE.md 3.3).
"""

import functools
import os
import re

from helpers_rn8 import BASE, LSE, PROGRAM, WORK_DB2, finish, load, plant_text, scratch, stage, stage_lse, start_selftest, tree, verdicts, wrong_pattern

DAY, NAME = '20261218', 'y20274663261218'  # ASK.md, Example 1 and design, meaning 5
TIMING = ('edition 12 (O)', 'edition 15 (Y)', 'edition 17 (G)', 'edition 18 (L1)')  # the tests layer0_selftest_events exists for: they can
#   fail under load in LAYER0_V1_2_4 itself, with or without this tool's change (its ASK.md)


@functools.lru_cache(maxsize=None)
def homes():
    """the real home staged once by each tool, then by the other one"""
    t = scratch('rn8_real_')
    before = tree(BASE)
    stage(BASE, t / 'ed')
    stage_lse(t / 'ed', t / 'both')
    stage_lse(BASE, t / 'theirs')
    stage(t / 'theirs', t / 'both2')
    return t, before


@functools.lru_cache(maxsize=None)
def runs():
    """whole self-tests as layer0.sh runs them: first the two wrong patterns, then the edition, then the base and the edition of both tools"""
    t, _ = homes()
    for w in ('old', 'any_length'):
        plant_text(t / 'ed', t / w, wrong_pattern(w))
    got = finish({w: start_selftest(t / w, t / f'{w}.txt') for w in ('old', 'any_length')}, 200)
    got.update(finish({'mine': start_selftest(t / 'ed', t / 'mine.txt')}, 250))
    got.update(finish({'base': start_selftest(BASE, t / 'base.txt'), 'both': start_selftest(t / 'both', t / 'both.txt')}, 250))
    print(f'load {os.getloadavg()}; ' + ' '.join(f'{k}: code {v[0]}, {v[2]:.0f} s' for k, v in got.items()))
    return got


def summed(text):
    """the last SELFTEST line -> (verdict, passed, of)"""
    return re.findall(r'^SELFTEST (PASS|FAIL) (\d+) of (\d+)', text, re.M)[-1]


def test_real_stage_changes_two_files():
    t, before = homes()
    assert LSE.is_file()
    assert tree(BASE) == before  # the release is not touched
    after = tree(t / 'ed')
    assert sorted(after) == sorted(before)
    assert {k for k in before if before[k] != after[k]} == {PROGRAM, 'VENDOR.tsv'}


def test_real_both_orders_give_the_same_bytes():
    """ruling 2: the two tools on the real home, in both orders"""
    t, _ = homes()
    for rel in (PROGRAM, 'VENDOR.tsv'):
        assert (t / 'both' / rel).read_bytes() == (t / 'both2' / rel).read_bytes(), rel
        assert (t / 'both' / rel).read_bytes() not in ((t / 'ed' / rel).read_bytes(), (t / 'theirs' / rel).read_bytes()), rel
    assert tree(t / 'both') == tree(t / 'both2')


def listed(day, name):
    """this test's own listing of what may be removed of one run, links left out"""
    cache = WORK_DB2 / f'drivers_{name}/judge_scratch/work_XDAY/cache'
    out = [str(cache)] if cache.is_dir() and not any(p.is_symlink() for p in (cache, cache.parent, cache.parent.parent)) else []
    place = WORK_DB2 / f'{day}_{name}'
    if place.is_dir() and not place.is_symlink():
        with os.scandir(place) as rows:
            out += sorted(r.path for r in rows if r.name.startswith('links_') and r.is_dir(follow_symlinks=False))
    return out


def test_real_release_paths_of_the_built_day():
    """design, meaning 5: 19 paths for 18 Dec, the cache and 18 links_ folders; if they are gone, the newest built day, counted here"""
    mod = load(homes()[0] / 'ed')
    day, name = DAY, NAME
    if not listed(day, name):
        found = [re.fullmatch(r'([0-9]{8})_(y[0-9]{8}([0-9]{6}))', n) for n in os.listdir(WORK_DB2)]
        day, name = max((m[1], m[2]) for m in found if m and m[1][2:] == m[3] and listed(m[1], m[2]))
    want = listed(day, name)
    got = mod.release_paths(str(WORK_DB2.parent), day, name)
    print(f'{day} {name}: {len(got)} paths')
    assert got == want and len(want) > 0
    if day == DAY:
        assert len(got) == 19 and sum('/links_' in p for p in got) == 18


def test_real_every_run_folder_of_work_db2():
    """every run folder there is: the paths of this test's own listing for job numbers of 5 and 8 digits, an empty list for any other name"""
    mod = load(homes()[0] / 'ed')
    seen = {'taken': 0, 'left': 0}
    for n in sorted(os.listdir(WORK_DB2)):
        m = re.fullmatch(r'([0-9]{8})_(.+)', n)
        if not m:
            continue
        day, name = m[1], m[2]
        fits = re.fullmatch(r'y([0-9]{5}|[0-9]{8})' + day[2:], name) is not None
        assert mod.release_paths(str(WORK_DB2.parent), day, name) == (listed(day, name) if fits else []), n
        seen['taken' if fits else 'left'] += 1
    print(f'run folders in work_DB2: {seen}')
    assert sum(seen.values()) > 0


def test_real_whole_selftest_passes():
    """all PASS, and as many lines as the base prints: 117 in LAYER0_V1_2_4 (ruling 2, point 2)"""
    got = runs()
    base = verdicts(got['base'][1])
    assert summed(got['base'][1])[2] == '117'
    code, text, _ = got['both']
    assert [n for ok, n in verdicts(text) if not ok] == []
    assert (code, summed(text)) == (0, ('PASS', '117', '117'))
    assert len(verdicts(text)) == len(base)
    code, text, _ = got['mine']
    assert summed(text)[2] == '117' and len(verdicts(text)) == len(base)
    failed = [n for ok, n in verdicts(text) if not ok]
    assert [n for n in failed if not n.startswith(TIMING)] == []
    assert code == (1 if failed else 0)
    print(f'timing tests that failed under load without layer0_selftest_events: {[n[:60] for n in failed]}')


def test_real_wrong_patterns_fail_the_whole_selftest():
    """ruling 2, the tester's points: the exit code layer0.sh line 116 reads is not 0, and a FAIL line is printed"""
    for wrong in ('old', 'any_length'):
        code, text, _ = runs()[wrong]
        assert code not in (0, None), (wrong, text[-1500:])
        failed = [n for ok, n in verdicts(text) if not ok]
        assert failed and all(n.startswith('release_') for n in failed), (wrong, failed, text[-1500:])
