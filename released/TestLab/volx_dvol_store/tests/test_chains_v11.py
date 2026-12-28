"""T2 tests of volx_dvol_store (chains_v11.py), written before the code (tester2, 23 Dec 2026).

Sources: SCOPE.md, ASK.md (request, design, ruling 1), answers.toml claims and measure, ARCHITECTURE.md F1-F9.
The independent answer is chains_v10 itself (the release file, loaded read only): every call without --dvol-store,
and every chain without VOLX with it, must print the same --dry text as v10, chains_v11.py in place of chains_v10.py.
Every call runs on a temporary world: a temp runner (job_claims and LANE/IN), a temp claims folder, temp chain roots
(PLAN.json of 3 parts on two days) and a temp lab_days (BASE built on those days). The real runner is never used.
Both editions get the same world through their module names ch, state_dir, LD and sealed (CA003 vars(mod)[...]).
"""
import atexit
import contextlib
import importlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from types import ModuleType
from typing import Any, Optional

import pytest
from hypothesis import given, settings, HealthCheck
from hypothesis import strategies as st

sys.dont_write_bytecode = True   # the release folder of chains_v10 is read only

V10_FILE = ('${HOME_DIR}/volat_release/Daily_Build/daily_chain/DAILY_CHAIN_V1_0_2/tree/team/LAYERS/scripts/'
            'producers_v6/chains_v10.py')
REAL_STORE = '/Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit'   # real_sample (B5), the nightly's store
CHAINS = ['BOOKX', 'COST', 'FLOWX', 'LIQX', 'POSX', 'RETX', 'VOLX']
COMBOS = ['BOOKXCOST', 'COMBO4', 'COMBO3', 'POSX1']
ALL = CHAINS + COMBOS
VOLX_CHAINS = ['VOLX', 'COMBO3', 'COMBO4']
OTHER_CHAINS = [p for p in ALL if p not in VOLX_CHAINS]
DAYS = [20260401, 20261222]     # 20260401: before v10's S-1 (20260514), so the ENDS chains file too
CMDS = ['plan', 'file_a', 'file_b']
LANES = ['Q_V%d' % k for k in range(1, 22)]
_WORLD: dict[str, str] = {}


def world() -> dict[str, str]:
    """Build the shared temp world once: runner, claims, chain roots, lab_days, one store folder."""
    if _WORLD:
        return _WORLD
    root = tempfile.mkdtemp(prefix='vds_t2_')
    atexit.register(shutil.rmtree, root, True)
    runner = os.path.join(root, 'runner')
    os.makedirs(os.path.join(runner, 'job_claims'))
    for ln in LANES:
        os.makedirs(os.path.join(runner, ln, 'IN'))
    for p in ALL:
        for d in DAYS:
            day = os.path.join(root, 'X1_%s' % p, 'tmp_split', 'day=%d' % d)
            os.makedirs(day)
            with open(os.path.join(day, 'PLAN.json'), 'w') as f:
                json.dump({'parts': ['1', '2', '3']}, f)
    for d in DAYS:
        os.makedirs(os.path.join(root, 'lab_days', 'day=%d' % d, 'BASE'))
        with open(os.path.join(root, 'lab_days', 'day=%d' % d, 'BASE', 'index.json'), 'w') as f:
            f.write('{}')
    os.makedirs(os.path.join(root, 'claims'))
    os.makedirs(os.path.join(root, 'dvol_store'))
    _WORLD.update(root=root, runner=runner, claims=os.path.join(root, 'claims'),
                  lab_days=os.path.join(root, 'lab_days'), store=os.path.join(root, 'dvol_store'))
    return _WORLD


def place(mod: ModuleType, w: dict[str, str]) -> ModuleType:
    """Point a chains module at the temp world (same names in v10 and v11)."""
    vars(mod)['ch'] = lambda P: os.path.join(w['root'], 'X1_%s' % P)
    vars(mod)['state_dir'] = lambda P: w['claims']
    vars(mod)['LD'] = w['lab_days']
    vars(mod)['sealed'] = lambda: False
    return mod


def v11(w: Optional[dict[str, str]] = None) -> ModuleType:
    """A fresh chains_v11 (reloaded, so no global stays from an earlier call); fails while there is no code."""
    try:
        import chains_v11   # noqa: PLC0415  (tests/conftest.py puts src/ on the path)
    except ImportError as e:
        pytest.fail('no chains_v11 yet: %s' % e)
    return place(importlib.reload(chains_v11), w or world())


def v10(w: Optional[dict[str, str]] = None) -> ModuleType:
    """A fresh chains_v10 from the release file, the independent answer."""
    spec = importlib.util.spec_from_file_location('chains_v10_ref', V10_FILE)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return place(mod, w or world())


def run(mod: ModuleType, argv: list[str]) -> tuple[Any, str, str]:
    """Run mod.main() on argv in this process: (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    old = sys.argv
    sys.argv = ['chains'] + argv
    code: Any = 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            mod.main()
    except SystemExit as e:
        code = 0 if e.code is None else e.code
        if isinstance(e.code, str):
            err.write(e.code)
            code = 1
    finally:
        sys.argv = old
    return code, out.getvalue(), err.getvalue()


def call(cmd: str, P: str, d: int, extra: Optional[list[str]] = None) -> list[str]:
    """The argv of one --dry filing on the temp runner."""
    return [cmd, P, str(d), str(d), '--runner', world()['runner'], '--dry'] + (extra or [])


def as_v10(text: str) -> str:
    """v11 text with the trap's own file name put back to v10's."""
    return text.replace('chains_v11.py', 'chains_v10.py')


def strip_dvol(text: str, path: str) -> str:
    """Take out exactly the additions ruled for a VOLX chain (design steps 3-5): what is left must be v10's text."""
    t = text.replace('[ -d %s ] || { echo "DVOL STORE MISSING %s: stop"; exit 8; }\n' % (path, path), '')
    t = t.replace('echo "DVOL STORE %s"\n' % path, '')
    t = t.replace(' --stores deribit_dvol=%s' % path, '')
    t = t.replace(' --dvol-store %s' % path, '')
    return as_v10(t)


def jobs(out: str) -> list[str]:
    """The job texts of a --dry output (each after its DRY <lane> <tag> line)."""
    return re.split(r'^DRY \S+ \S+\n', out, flags=re.M)[1:]


def first_addon_call(job: str) -> int:
    """Index of the first line that runs addon_day_v3 (the shasum line only hashes it)."""
    pos = 0
    for ln in job.split('\n'):
        if 'addon_day_v3.py' in ln and not ln.startswith('shasum'):
            return pos
        pos += len(ln) + 1
    return -1


def trap_calls(job: str) -> list[str]:
    """The re-calls of the job's trap line."""
    m = re.search(r"^trap '(.*)' EXIT$", job, flags=re.M)
    return [c for c in m.group(1).split('; ')] if m else []


def check_volx_job(job: str, path: str, light: bool = False) -> None:
    """Ruling 1 point 3 and design steps 3-5 on one job text of a VOLX chain."""
    stores = '--stores deribit_dvol=%s' % path
    chk = '[ -d %s ] || { echo "DVOL STORE MISSING %s: stop"; exit 8; }' % (path, path)
    echo = 'echo "DVOL STORE %s"' % path
    lines = job.split('\n')
    a_lines = [ln for ln in lines if ln.startswith('A="')]
    k = first_addon_call(job)
    assert k >= 0, 'no addon_day call in the job'
    call_line = job[k:].split('\n', 1)[0]
    if light:
        assert stores in call_line, 'the addon_day call of body() lacks %s' % stores
    else:
        assert len(a_lines) == 1 and stores in a_lines[0], 'the A= line lacks %s' % stores
        assert '$A' in call_line, 'the addon_day call does not use $A'
    assert chk in lines, 'no store check line with exit 8'
    assert echo in lines, 'no DVOL STORE echo line'
    assert job.index(chk) < k and job.index(echo) < k, 'store lines after the first addon_day call'
    assert '--stores dvol=' not in job, 'key dvol in place of deribit_dvol'
    for c in trap_calls(job):
        assert '--dvol-store %s' % path in c, 'trap re-call without --dvol-store: %s' % c


# ---------------------------------------------------------------- known answers


def test_known_combo3_plan_a_b_hold_the_store():
    """Ruling 1 point 3 (design proof a): COMBO3 plan, file_a, file_b with a store folder."""
    m = v11()
    s = world()['store']
    for cmd in CMDS:
        code, out, err = run(m, call(cmd, 'COMBO3', DAYS[0], ['--dvol-store', s]))
        assert code == 0, err
        js = jobs(out)
        assert js, 'no job printed for COMBO3 %s' % cmd
        for j in js:
            check_volx_job(j, s)


def test_known_combo4_and_volx_hold_the_store():
    """Design proof (b): COMBO4 and VOLX, every stage."""
    m = v11()
    s = world()['store']
    for P in ('COMBO4', 'VOLX'):
        for cmd in CMDS:
            code, out, err = run(m, call(cmd, P, DAYS[0], ['--dvol-store', s]))
            assert code == 0, err
            js = jobs(out)
            assert js, 'no job printed for %s %s' % (P, cmd)
            for j in js:
                check_volx_job(j, s)


def test_known_combo3_file_a_counts():
    """Measure (2): per a job, the store in the A= line once, one check, one echo, every re-call with the store."""
    m = v11()
    s = world()['store']
    code, out, _ = run(m, call('file_a', 'COMBO3', DAYS[1], ['--dvol-store', s]))
    js = jobs(out)
    assert code == 0 and len(js) == 3, 'COMBO3 has 3 parts planned on the day'
    for j in js:
        a = [ln for ln in j.split('\n') if ln.startswith('A="')][0]
        assert a.count('--stores deribit_dvol=%s' % s) == 1
        assert j.count('echo "DVOL STORE %s"' % s) == 1
        assert j.count('exit 8; }') == 1
        calls = trap_calls(j)
        assert len(calls) == 2, 'COMBO3 refills itself and files its b'
        assert sum('--dvol-store %s' % s not in c for c in calls) == 0


def test_known_light_volx_block_holds_the_store_in_the_call():
    """Design step 3: launch of VOLX as a light chain (body()) gets the store in the addon_day call itself."""
    m = v11()
    s = world()['store']
    argv = ['launch', '--only', 'VOLX', '--split', '', '--from', '20260401', '--to', '20260405', '--block', '5',
            '--runner', world()['runner'], '--dry', '--dvol-store', s]
    code, out, err = run(m, argv)
    assert code == 0, err
    js = jobs(out)
    assert len(js) == 1
    check_volx_job(js[0], s, light=True)


def test_known_no_store_is_v10_text_every_chain():
    """Claim 1 (design proof d): without --dvol-store, every chain and stage prints v10's text."""
    a, b = v11(), v10()
    for P in ALL:
        for cmd in CMDS:
            for d in DAYS:
                c1, o1, e1 = run(a, call(cmd, P, d))
                c0, o0, e0 = run(b, call(cmd, P, d))
                assert (c1, as_v10(o1)) == (c0, o0), '%s %s %d differs from v10' % (cmd, P, d)


def test_known_no_store_launch_is_v10_text():
    """Claim 1 for launch: light blocks and split plans."""
    a, b = v11(), v10()
    for extra in (['--only', 'VOLX,LIQX,RETX', '--split', '', '--from', '20260401', '--to', '20260412'],
                  ['--only', 'COMBO3,COMBO4,BOOKX', '--split', 'COMBO3,COMBO4,BOOKX', '--from', '20260401', '--to', '20260402']):
        argv = ['launch', '--runner', world()['runner'], '--dry'] + extra
        assert as_v10(run(a, argv)[1]) == run(b, argv)[1] != ''


def test_known_other_chains_with_store_are_v10_text():
    """Design proof (c), F6: a chain without VOLX gets v10's text with the store given."""
    a, b = v11(), v10()
    s = world()['store']
    for P in OTHER_CHAINS:
        for cmd in CMDS:
            for d in DAYS:
                c1, o1, _ = run(a, call(cmd, P, d, ['--dvol-store', s]))
                c0, o0, _ = run(b, call(cmd, P, d))
                assert (c1, as_v10(o1)) == (c0, o0), '%s %s %d with the store differs from v10' % (cmd, P, d)


def test_known_filed_job_writes_the_store_line_into_run_log():
    """The DVOL STORE echo stands after the job's exec into run.log, so the job log names the store (example 2)."""
    m = v11()
    with tempfile.TemporaryDirectory() as t:
        os.makedirs(os.path.join(t, 'job_claims'))
        for ln in LANES:
            os.makedirs(os.path.join(t, ln, 'IN'))
        s = world()['store']
        code, out, err = run(m, ['plan', 'COMBO3', '20261222', '20261222', '--runner', t, '--dvol-store', s])
        assert code == 0, err
        files = [os.path.join(t, 'Q_V12', 'IN', x) for x in os.listdir(os.path.join(t, 'Q_V12', 'IN'))]
        assert len(files) == 1 and files[0].endswith('.job.sh')
        with open(files[0]) as f:
            txt = f.read()
        assert 0 <= txt.index('exec > "$RC/run.log" 2>&1') < txt.index('echo "DVOL STORE %s"' % s)
        assert len(os.listdir(os.path.join(t, 'job_claims'))) == 1


def test_known_v10_tests_on_v11():
    """test_chains_v10.py C1, C2, C3, C5 run on v11 (C3 with v11's own name; C4 is a diff of v10 against v8)."""
    m = v11()
    with tempfile.TemporaryDirectory() as t:
        os.makedirs(os.path.join(t, 'job_claims'))
        os.makedirs(os.path.join(t, 'Q_V9', 'IN'))
        n = m.file_job(t, 'Q_V9', 'p1a_TEST_20261027_1', 'echo hello\n', mem=4000, minutes=15)
        jf = [os.path.join(t, 'Q_V9', 'IN', x) for x in os.listdir(os.path.join(t, 'Q_V9', 'IN')) if x.endswith('.job.sh')][0]
        with open(jf) as f:
            txt = f.read()
    assert 'taskpolicy' not in txt and 'LAYERS_BG' not in txt                                         # C1
    assert txt.startswith('# JOB %d_judge_PRODUCERS_p1a_TEST_20261027_1\n' % n)                       # C2
    assert '\nset -u\nJ=%d; export J;' % n in txt and '# MEM_MB: 4000' in txt
    tr = m.trap(['file_a COMBO3 20261027 20261027 --parts 13 --cap 2'])                                # C3, one argument as v10
    assert '/producers_v6/chains_v11.py file_a COMBO3' in tr and 'chains_v10' not in tr and 'chains_v8' not in tr
    assert m.AGG.startswith('export VOLAT_AGGTRADES=${DATA_DRIVE}/feed_union_y26/aggtrades_um:'      # C5
                            '/Volumes/Expansion/volat_archive/aggtrades_um:/Volumes/SEAGATE8/volat_archive/aggtrades_um_dl_20261020')


def test_known_constants_unchanged():
    """Never recompute: the producer pins and v10's constants are copied unchanged."""
    a, b = v11(), v10()
    for name in ('CHAINS', 'COMBO', 'POOL', 'QUOTA', 'A_MEM', 'B_MEM', 'SWITCH', 'ENDS', 'SELF', 'SEEDED', 'SRC',
                 'SELLER', 'FX', 'RUNNER', 'MEM_BUDGET', 'POSX1_RANGE', 'POSX1_SELLER', 'AGG', 'GUARD', 'SEED', 'BLOCK'):
        assert getattr(a, name) == getattr(b, name), name


# ---------------------------------------------------------------- planted faults


def _fresh_runner(t: str) -> str:
    os.makedirs(os.path.join(t, 'job_claims'))
    for ln in LANES:
        os.makedirs(os.path.join(t, ln, 'IN'))
    return t


def _filed(t: str, claims: str) -> list[str]:
    got = os.listdir(os.path.join(t, 'job_claims')) + os.listdir(claims)
    for ln in LANES:
        got += os.listdir(os.path.join(t, ln, 'IN'))
    return got


@pytest.mark.parametrize('cmd', ['plan', 'file_a', 'file_b', 'launch'])
def test_planted_missing_store_refused_nothing_filed(cmd):
    """Example 3, F7: a store that does not exist: exit 2, nothing filed, no claim, the message names PATH."""
    with tempfile.TemporaryDirectory() as t:
        w = dict(world())
        w['claims'] = os.path.join(t, 'claims')
        os.makedirs(w['claims'])
        r = _fresh_runner(os.path.join(t, 'runner'))
        m = v11(w)
        bad = os.path.join(world()['root'], 'deribit_typo')
        argv = ([cmd, 'COMBO3', '20261222', '20261222'] if cmd != 'launch' else
                ['launch', '--only', 'VOLX', '--split', '', '--from', '20260401', '--to', '20260402'])
        code, out, err = run(m, argv + ['--runner', r, '--dvol-store', bad])
        assert code == 2
        assert bad in out + err
        assert _filed(r, w['claims']) == []
        assert 'FILED' not in out and 'DRY' not in out


@pytest.mark.parametrize('kind', ['file', 'relative', 'unsafe'])
def test_planted_store_not_a_plain_folder_refused(kind):
    """F7, F8 (D7): a file, a relative path, a path with a shell character: exit 2, nothing printed as a job."""
    root = world()['root']
    if kind == 'file':
        bad = os.path.join(root, 'a_file')
        with open(bad, 'w') as f:
            f.write('')
    elif kind == 'relative':
        bad = 'dvol_store'
    else:
        bad = os.path.join(root, 'x;y')
        os.makedirs(bad, exist_ok=True)
    code, out, err = run(v11(), call('plan', 'VOLX', DAYS[0], ['--dvol-store', bad]))
    assert code == 2
    assert bad in out + err
    assert 'DRY' not in out


def test_planted_non_volx_chain_bad_store_refused():
    """D9: the filing check runs for any chain when --dvol-store is given."""
    bad = os.path.join(world()['root'], 'no_such_store')
    code, out, err = run(v11(), call('plan', 'LIQX', DAYS[0], ['--dvol-store', bad]))
    assert code == 2 and bad in out + err and 'DRY' not in out


def test_planted_store_gone_at_run_time_stops_with_8():
    """Design step 4: the job's own check stops with exit 8 and names PATH when the store went after filing."""
    with tempfile.TemporaryDirectory() as t:
        s = os.path.join(t, 'store')
        os.makedirs(s)
        code, out, err = run(v11(), call('file_b', 'COMBO3', DAYS[0], ['--dvol-store', s]))
        assert code == 0, err
        line = [ln for ln in jobs(out)[0].split('\n') if ln.startswith('[ -d %s ]' % s)][0]
        ok = subprocess.run(['bash', '-c', line + '\necho went on'], capture_output=True, text=True)
        assert ok.returncode == 0 and 'went on' in ok.stdout
        os.rmdir(s)
        gone = subprocess.run(['bash', '-c', line + '\necho went on'], capture_output=True, text=True)
        assert gone.returncode == 8
        assert 'DVOL STORE MISSING %s: stop' % s in gone.stdout and 'went on' not in gone.stdout


def test_planted_v10_text_fails_the_volx_counts():
    """The pass is not empty: v10's COMBO3 text fails check_volx_job (chance_line of the card)."""
    s = world()['store']
    _, out, _ = run(v10(), call('file_a', 'COMBO3', DAYS[0]))
    js = jobs(out)
    assert js
    for j in js:
        with pytest.raises(AssertionError):
            check_volx_job(j, s)
    run(v11(), call('file_a', 'COMBO3', DAYS[0], ['--dvol-store', s]))   # the test fails while there is no code


def test_planted_no_default_store():
    """F1, D3: no default PATH: VOLX texts without the argument hold no store and no DVOL line."""
    code, out, _ = run(v11(), call('file_a', 'COMBO3', DAYS[0]))
    assert code == 0 and jobs(out)
    assert '--stores' not in out and 'DVOL STORE' not in out and '--dvol-store' not in out


# ---------------------------------------------------------------- recount by separate code


def test_recount_volx_text_is_v10_plus_the_ruled_lines_only():
    """Taking out exactly the ruled additions from a VOLX chain's text gives v10's text, byte for byte."""
    a, b = v11(), v10()
    s = world()['store']
    for P in VOLX_CHAINS:
        for cmd in CMDS:
            for d in DAYS:
                c1, o1, _ = run(a, call(cmd, P, d, ['--dvol-store', s]))
                c0, o0, _ = run(b, call(cmd, P, d))
                assert (c1, strip_dvol(o1, s)) == (c0, o0), '%s %s %d' % (cmd, P, d)


def test_recount_jobs_lanes_and_tags_as_v10():
    """The DRY lines (lane, tag) and the number of trap re-calls are v10's for every call with the store."""
    a, b = v11(), v10()
    s = world()['store']
    for P in ALL:
        for cmd in CMDS:
            o1 = run(a, call(cmd, P, DAYS[0], ['--dvol-store', s]))[1]
            o0 = run(b, call(cmd, P, DAYS[0]))[1]
            assert re.findall(r'^DRY .*$', o1, flags=re.M) == re.findall(r'^DRY .*$', o0, flags=re.M)
            assert [len(trap_calls(j)) for j in jobs(o1)] == [len(trap_calls(j)) for j in jobs(o0)]


# ---------------------------------------------------------------- properties


SAFE = st.text(alphabet='abcdefghijklmnopqrstuvwxyz0123456789_.-', min_size=1, max_size=12).filter(
    lambda x: x not in ('.', '..'))


@settings(max_examples=40, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(P=st.sampled_from(ALL), cmd=st.sampled_from(CMDS), d=st.sampled_from(DAYS), name=SAFE)
def test_property_any_store_any_chain(P, cmd, d, name):
    """Any safe store folder: VOLX chains are v10 plus the ruled lines; other chains are v10's text."""
    s = os.path.join(world()['root'], 'stores', name)
    os.makedirs(s, exist_ok=True)
    c1, o1, e1 = run(v11(), call(cmd, P, d, ['--dvol-store', s]))
    c0, o0, _ = run(v10(), call(cmd, P, d))
    assert c1 == c0, e1
    if P in VOLX_CHAINS:
        assert strip_dvol(o1, s) == o0
        for j in jobs(o1):
            check_volx_job(j, s)
    else:
        assert as_v10(o1) == o0


@settings(max_examples=25, deadline=None)
@given(P=st.sampled_from(ALL), cmd=st.sampled_from(CMDS), d=st.sampled_from(DAYS))
def test_property_without_store_equal_v10(P, cmd, d):
    """No --dvol-store: v11 prints v10's text, and the same text twice (N5)."""
    m = v11()
    o1 = run(m, call(cmd, P, d))[1]
    assert as_v10(o1) == run(v10(), call(cmd, P, d))[1]
    assert run(m, call(cmd, P, d))[1] == o1


@settings(max_examples=25, deadline=None)
@given(name=SAFE)
def test_property_missing_store_always_refused(name):
    """Any path that does not exist: exit 2 and PATH named, for a VOLX and a non-VOLX chain."""
    bad = os.path.join(world()['root'], 'absent', name)
    for P in ('COMBO3', 'BOOKXCOST'):
        code, out, err = run(v11(), call('file_a', P, DAYS[0], ['--dvol-store', bad]))
        assert code == 2 and bad in out + err and 'DRY' not in out


# ---------------------------------------------------------------- speed


def test_speed_one_dry_combo3_file_a_under_1s():
    """Design speed budget: one --dry filing of COMBO3 file_a for one day under 1 s."""
    m = v11()
    t0 = time.perf_counter()
    code, out, _ = run(m, call('file_a', 'COMBO3', DAYS[1], ['--dvol-store', world()['store']]))
    secs = time.perf_counter() - t0
    print('one dry COMBO3 file_a: %.3f s' % secs)
    assert code == 0 and jobs(out) and secs < 1.0


def test_speed_dry_plan_as_a_command_under_1s():
    """The whole command (interpreter start included): plan COMBO3 --dry under 1 s."""
    m = v11()
    t0 = time.perf_counter()
    p = subprocess.run([sys.executable, '-B', str(m.__file__), 'plan', 'COMBO3', '20261222', '20261222',
                        '--runner', world()['runner'], '--dry', '--dvol-store', world()['store']],
                       capture_output=True, text=True, timeout=60)
    secs = time.perf_counter() - t0
    print('plan COMBO3 --dry as a command: %.3f s' % secs)
    assert p.returncode == 0, p.stderr
    assert 'echo "DVOL STORE %s"' % world()['store'] in p.stdout
    assert secs < 1.0


def test_speed_every_call_under_60s():
    """Every chain, stage and day, with and without the store, both editions: under 60 s."""
    a, b = v11(), v10()
    s = world()['store']
    t0 = time.perf_counter()
    for P in ALL:
        for cmd in CMDS:
            for d in DAYS:
                run(a, call(cmd, P, d))
                run(a, call(cmd, P, d, ['--dvol-store', s]))
                run(b, call(cmd, P, d))
    secs = time.perf_counter() - t0
    print('every call: %.2f s' % secs)
    assert secs < 60.0


# ---------------------------------------------------------------- real store (REAL GATE)


def test_real_store_combo3_example_1():
    """Ruling 1 point 3 on the real SEAGATE8 store: COMBO3 plan, file_a, file_b hold its path as ruled."""
    m = v11()
    for cmd in CMDS:
        code, out, err = run(m, call(cmd, 'COMBO3', DAYS[1], ['--dvol-store', REAL_STORE]))
        assert code == 0, err
        js = jobs(out)
        assert js
        for j in js:
            check_volx_job(j, REAL_STORE)
            assert '--stores deribit_dvol=/Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit' in j
            assert 'echo "DVOL STORE /Volumes/SEAGATE8/volat_archive/seller_dl_20261020/deribit"' in j


def test_real_store_is_seen_as_a_folder_as_a_command():
    """The whole command on the real store (its listing is refused to the lab, isdir is the tool's one read):
    plan COMBO3 --dry exits 0 and names the SEAGATE8 path in the store, the check and the echo."""
    m = v11()
    p = subprocess.run([sys.executable, '-B', str(m.__file__), 'plan', 'COMBO3', '20261222', '20261222',
                        '--runner', world()['runner'], '--dry', '--dvol-store', REAL_STORE],
                       capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr
    js = jobs(p.stdout)
    assert len(js) == 1
    check_volx_job(js[0], REAL_STORE)
