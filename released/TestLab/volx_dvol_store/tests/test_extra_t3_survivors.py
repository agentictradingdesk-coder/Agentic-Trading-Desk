"""T3 extra tests of volx_dvol_store (chains_v11.py): the planted faults that survived the first T3 run (tester2, 23 Dec 2026).

Each test builds its own temp world (runner with Q_V1..Q_V21/IN and RUN, job_claims, claims folder, chain roots, lab_days)
and a freshly reloaded chains_v11 whose ch, state_dir and LD point at it (CA003 vars(mod)[...]). Nothing real is written.
"""
import contextlib
import importlib
import io
import json
import os
import sys
from types import ModuleType
from typing import Any

LANES = ['Q_V%d' % k for k in range(1, 22)]


def fresh() -> ModuleType:
    """A freshly reloaded chains_v11 (no global left from an earlier test)."""
    import chains_v11   # noqa: PLC0415  (tests/conftest.py puts src/ on the path)
    return importlib.reload(chains_v11)


def make_world(root: str) -> dict[str, str]:
    """A temp world under root: runner, claims, lab_days, the chain roots' folder."""
    runner = os.path.join(root, 'runner')
    os.makedirs(os.path.join(runner, 'job_claims'))
    for ln in LANES:
        os.makedirs(os.path.join(runner, ln, 'IN'))
        os.makedirs(os.path.join(runner, ln, 'RUN'))
    for sub in ('claims', 'lab_days', 'roots'):
        os.makedirs(os.path.join(root, sub))
    return {'root': root, 'runner': runner, 'claims': os.path.join(root, 'claims'),
            'lab_days': os.path.join(root, 'lab_days'), 'roots': os.path.join(root, 'roots')}


def placed(w: dict[str, str]) -> ModuleType:
    """A fresh chains_v11 pointed at the world w."""
    mod = fresh()
    vars(mod)['ch'] = lambda P: os.path.join(w['roots'], 'X1_%s' % P)
    vars(mod)['state_dir'] = lambda P: w['claims']
    vars(mod)['LD'] = w['lab_days']
    vars(mod)['sealed'] = lambda: False
    return mod


def put(path: str, text: str = '{}') -> None:
    """Write text into path, making its folder."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(text)


def run(mod: ModuleType, argv: list[str]) -> tuple[Any, str, str]:
    """mod.main() on argv in this process: (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    old = sys.argv
    sys.argv = ['chains_v11.py'] + argv
    code: Any = 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            mod.main()
    except SystemExit as e:
        code = 0 if e.code is None else e.code
    finally:
        sys.argv = old
    return code, out.getvalue(), err.getvalue()


def job_files(w: dict[str, str], lane: str) -> list[str]:
    """The texts of the .job.sh files filed in lane's IN."""
    d = os.path.join(w['runner'], lane, 'IN')
    out = []
    for x in sorted(os.listdir(d)):
        if x.endswith('.job.sh'):
            with open(os.path.join(d, x)) as f:
                out.append(f.read())
    return out


def test_extra_launch_light_job_declares_3800_mb_and_40_minutes(tmp_path):
    """launch of a light chain (no --cap-mb, not --dry): its block job declares MEM_MB 3800 and 40 minutes."""
    w = make_world(str(tmp_path))
    m = placed(w)
    code, out, _ = run(m, ['launch', '--only', 'LIQX', '--split', '', '--from', '20260311', '--to', '20260311',
                           '--runner', w['runner']])
    assert code == 0
    jobs = job_files(w, 'Q_V15')
    assert len(jobs) == 1, out
    assert '\n# MEM_MB: 3800\n' in jobs[0]
    assert '# QUEUE Q_V15 (declared minutes: 40; P1 split)\n' in jobs[0]


def test_extra_launch_with_cap_mb_declares_the_cap(tmp_path):
    """launch with --cap-mb 5000: the block job declares MEM_MB 5000 and runs under the guard at that cap."""
    w = make_world(str(tmp_path))
    m = placed(w)
    code, _, _ = run(m, ['launch', '--only', 'LIQX', '--split', '', '--from', '20260311', '--to', '20260311',
                         '--cap-mb', '5000', '--runner', w['runner']])
    assert code == 0
    jobs = job_files(w, 'Q_V15')
    assert len(jobs) == 1
    assert '\n# MEM_MB: 5000\n' in jobs[0]
    assert 'guard_rss_v2.py 5000 -- ' in jobs[0]


def test_extra_launch_without_only_takes_every_chain(tmp_path):
    """launch with no --only (its default): every chain of CHAINS is filed (dry), no COMBO, and nothing raises."""
    w = make_world(str(tmp_path))
    m = placed(w)
    code, out, _ = run(m, ['launch', '--dry', '--from', '20260311', '--to', '20260311', '--runner', w['runner']])
    assert code == 0
    tags = sorted(ln.split(' ')[2] for ln in out.split('\n') if ln.startswith('DRY '))
    assert tags == sorted(['p1plan_BOOKX_20260311', 'p1plan_COST_20260311', 'p1plan_FLOWX_20260311',
                           'chain_LIQX_20260311', 'chain_POSX_20260311', 'chain_RETX_20260311', 'chain_VOLX_20260311'])


def test_extra_file_a_light_part_declares_4000_mb(tmp_path):
    """file_a of a chain with no A_MEM row (VOLX), part 3 (not 1 or 2): its a job declares MEM_MB 4000."""
    w = make_world(str(tmp_path))
    m = placed(w)
    D = 20260401
    put(os.path.join(w['roots'], 'X1_VOLX', 'tmp_split', 'day=%d' % D, 'PLAN.json'), json.dumps({'parts': ['3']}))
    put(os.path.join(w['lab_days'], 'day=%d' % D, 'BASE', 'index.json'))
    code, out, _ = run(m, ['file_a', 'VOLX', str(D), str(D), '--runner', w['runner']])
    assert code == 0
    jobs = [j for ln in LANES for j in job_files(w, ln)]
    assert len(jobs) == 1, out
    assert '\n# MEM_MB: 4000\n' in jobs[0]


def test_extra_file_a_light_part_fits_the_budget_to_the_mb(tmp_path):
    """86,000 MB in flight + a 4,000 MB part = 90,000 = MEM_BUDGET: it still fits (only over the budget waits)."""
    w = make_world(str(tmp_path))
    m = placed(w)
    put(os.path.join(w['runner'], 'Q_V2', 'RUN', '1_judge_PRODUCERS_p1a_COMBO4_20260301_1.job.sh'), '# MEM_MB: 86000\n')
    D = 20260401
    put(os.path.join(w['roots'], 'X1_VOLX', 'tmp_split', 'day=%d' % D, 'PLAN.json'), json.dumps({'parts': ['3']}))
    put(os.path.join(w['lab_days'], 'day=%d' % D, 'BASE', 'index.json'))
    code, out, _ = run(m, ['file_a', 'VOLX', str(D), str(D), '--dry', '--runner', w['runner']])
    assert code == 0
    assert 'file_a VOLX: 1 filed' in out


def test_extra_refused_store_message_is_one_whole_line(tmp_path):
    """A relative --dvol-store: exit 2, stderr is exactly the one refusal line naming the path."""
    w = make_world(str(tmp_path))
    m = placed(w)
    code, out, err = run(m, ['plan', 'VOLX', '20260401', '20260401', '--dry', '--dvol-store', 'rel/dvol',
                             '--runner', w['runner']])
    assert code == 2
    assert out == ''
    assert err == 'refused: --dvol-store rel/dvol must be an absolute path of letters, digits and _ . / -\n'
