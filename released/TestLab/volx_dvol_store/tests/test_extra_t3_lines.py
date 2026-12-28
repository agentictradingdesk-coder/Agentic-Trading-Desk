"""T3 extra tests of volx_dvol_store (chains_v11.py): the lines no T2 test ran (tester2, 23 Dec 2026).

Every test builds its own temp world (runner with Q_V1..Q_V21/IN and RUN, job_claims, claims folder, chain roots,
lab_days) and a freshly reloaded chains_v11 whose ch, state_dir, LD and sealed point at it (CA003 vars(mod)[...]).
The real runner, the real claims folder and /Volumes are never written: the tests of the original ch, state_dir and
sealed replace os.makedirs and os.path.isfile with recorders.
"""
import contextlib
import importlib
import io
import json
import os
import runpy
import sys
from types import ModuleType
from typing import Any

import pytest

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


def plan_day(w: dict[str, str], P: str, D: int, parts: list[str]) -> None:
    """A PLAN.json of P on day D and D's BASE built."""
    put(os.path.join(w['roots'], 'X1_%s' % P, 'tmp_split', 'day=%d' % D, 'PLAN.json'), json.dumps({'parts': parts}))
    put(os.path.join(w['lab_days'], 'day=%d' % D, 'BASE', 'index.json'))


def run(mod: ModuleType, argv: list[str]) -> tuple[Any, str, str]:
    """mod.main() on argv in this process: (exit code or SystemExit text, stdout, stderr)."""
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


def dry_lines(out: str) -> list[str]:
    """The DRY <lane> <tag> lines of an output."""
    return [ln for ln in out.split('\n') if ln.startswith('DRY ')]


# ---------------------------------------------------------------- the module's real names


def test_extra_ch_is_the_wdblack_chain_root():
    """ch(P): the chain's state root on WDBLACK, word for word."""
    m = fresh()
    assert m.ch('VOLX') == '${DATA_DRIVE}/judge_scratch/work_P1/X1_VOLX'
    assert m.ch('COMBO3') == '${DATA_DRIVE}/judge_scratch/work_P1/X1_COMBO3'


def test_extra_state_dir_makes_and_names_the_claims_folder(monkeypatch):
    """state_dir(P): makes the claims folder (exist_ok) and returns it, whatever the chain (nothing really made)."""
    m = fresh()
    made: list[tuple[str, bool]] = []
    monkeypatch.setattr(os, 'makedirs', lambda d, exist_ok=False: made.append((d, exist_ok)))
    assert m.state_dir('COMBO3') == '${DATA_DRIVE}/judge_scratch/work_P1/claims'
    assert m.state_dir('LIQX') == '${DATA_DRIVE}/judge_scratch/work_P1/claims'
    assert made == [('${DATA_DRIVE}/judge_scratch/work_P1/claims', True)] * 2


@pytest.mark.parametrize('there', [True, False])
def test_extra_sealed_asks_the_four_s1_seals(monkeypatch, there):
    """sealed(): True only when the S-1 SEAL of each COMBO4 group is in its chain root (the four exact paths)."""
    m = fresh()
    asked: list[str] = []

    def isfile(p: str) -> bool:
        asked.append(p)
        return there
    monkeypatch.setattr(os.path, 'isfile', isfile)
    assert m.sealed() is there
    root = '${DATA_DRIVE}/judge_scratch/work_P1/'
    want = [root + 'X1_BOOKXCOST/day=20260514/SEAL_X1_20260514_BOOKX.tsv',
            root + 'X1_BOOKXCOST/day=20260514/SEAL_X1_20260514_COST.tsv',
            root + 'X1_POSX/day=20260514/SEAL_X1_20260514_POSX.tsv',
            root + 'X1_VOLX/day=20260514/SEAL_X1_20260514_VOLX.tsv']
    assert asked == (want if there else want[:1])


# ---------------------------------------------------------------- body(): the first block seeds from RUN6


def test_extra_light_first_block_seeds_from_run6(tmp_path):
    """launch of a light VOLX chain from 20260310: the first block holds the RUN6 seed, the second none."""
    w = make_world(str(tmp_path))
    m = placed(w)
    code, out, err = run(m, ['launch', '--only', 'VOLX', '--split', '', '--from', '20260310', '--to', '20260311',
                             '--block', '1', '--runner', w['runner'], '--dry'])
    assert code == 0, err
    assert dry_lines(out) == ['DRY Q_V18 chain_VOLX_20260310', 'DRY Q_V18 chain_VOLX_20260311']
    first, second = out.split('DRY Q_V18 chain_VOLX_20260311\n')
    seed = ('echo "SEED from RUN6 20260309"; mkdir -p $CH/day=20260309\n'
            'cp -n $R6/day=20260309/MANIFEST_X1_20260309_VOLX.tsv $R6/day=20260309/VOLX.parquet $CH/day=20260309/\n')
    assert seed in first and 'SEED' not in second
    assert ('d=$(date -j -v-${k}d -f %Y%m%d 20260309 +%Y%m%d); [ -f $R6/stats/VOLX/$d.npz ] && '
            'cp -n $R6/stats/VOLX/$d.npz $CH/stats/VOLX/; done; fi\n') in first
    assert 'echo "seeded: $(ls $CH/carry/VOLX 2>/dev/null | wc -l) carry, $(ls $CH/stats/VOLX 2>/dev/null | wc -l) stats"\n' in first


# ---------------------------------------------------------------- file_job()


def test_extra_file_job_refuses_a_bad_word(tmp_path):
    """A refused word in the body: SystemExit 'refused: <word> in the body', nothing filed."""
    w = make_world(str(tmp_path))
    m = placed(w)
    with pytest.raises(SystemExit) as e:
        m.file_job(w['runner'], 'Q_V9', 'tag1', 'echo a\nrm -f x\n', dry=True)
    assert e.value.code == 'refused: rm in the body'
    assert os.listdir(os.path.join(w['runner'], 'job_claims')) == []


def test_extra_file_job_word_inside_the_store_is_no_command(tmp_path, capsys):
    """v11: a refused word inside the DVOL path is taken out before the check; elsewhere it is still refused."""
    w = make_world(str(tmp_path))
    m = placed(w)
    vars(m)['DVOL'] = '/x/rm/sleep_store'
    assert m.file_job(w['runner'], 'Q_V9', 'tag2', 'echo /x/rm/sleep_store\n', dry=True) == 0
    assert capsys.readouterr().out == 'DRY Q_V9 tag2\necho /x/rm/sleep_store\n\n'
    with pytest.raises(SystemExit) as e:
        m.file_job(w['runner'], 'Q_V9', 'tag3', 'echo /x/rm/sleep_store\nsleep 1\n', dry=True)
    assert e.value.code == 'refused: sleep in the body'


def test_extra_file_job_steps_over_a_taken_claim(tmp_path, monkeypatch, capsys):
    """A claim number taken between the listing and the open: the next number is used."""
    w = make_world(str(tmp_path))
    m = placed(w)
    jc = os.path.join(w['runner'], 'job_claims')
    put(os.path.join(jc, 'J18201.claim'), 'taken\n')
    real = os.listdir
    monkeypatch.setattr(os, 'listdir', lambda d: [] if d == jc else real(d))
    n = m.file_job(w['runner'], 'Q_V9', 'tag4', 'echo hi\n', mem=4000, minutes=15)
    assert n == 18202
    assert sorted(real(jc)) == ['J18201.claim', 'J18202.claim']
    with open(os.path.join(jc, 'J18201.claim')) as f:
        assert f.read() == 'taken\n'
    assert real(os.path.join(w['runner'], 'Q_V9', 'IN')) == ['18202_judge_PRODUCERS_tag4.job.sh']
    assert capsys.readouterr().out == 'FILED 18202 Q_V9 tag4\n'


def test_extra_file_job_refuses_an_existing_job_file(tmp_path):
    """The job file is already there: SystemExit 'exists: <path>', the old file kept."""
    w = make_world(str(tmp_path))
    m = placed(w)
    fin = os.path.join(w['runner'], 'Q_V9', 'IN', '18201_judge_PRODUCERS_tag5.job.sh')
    put(fin, 'old\n')
    with pytest.raises(SystemExit) as e:
        m.file_job(w['runner'], 'Q_V9', 'tag5', 'echo hi\n')
    assert e.value.code == 'exists: ' + fin
    with open(fin) as f:
        assert f.read() == 'old\n'


# ---------------------------------------------------------------- pending(), base_built(), mem_now()


def test_extra_pending_lists_jobs_and_a_missing_lane_is_empty(tmp_path):
    """pending(): the .job.sh names holding pat; a lane without IN gives []."""
    w = make_world(str(tmp_path))
    m = placed(w)
    d = os.path.join(w['runner'], 'Q_V12', 'IN')
    for n in ('1_judge_PRODUCERS_p1b_COMBO3_20261222.job.sh', '2_judge_PRODUCERS_p1a_COMBO3_20261222_1.job.sh',
              '.3.part', '4_p1b_COMBO3_x.txt'):
        put(os.path.join(d, n), '')
    assert m.pending(w['runner'], 'Q_V12', 'p1b_COMBO3_') == ['1_judge_PRODUCERS_p1b_COMBO3_20261222.job.sh']
    assert sorted(m.pending(w['runner'], 'Q_V12')) == ['1_judge_PRODUCERS_p1b_COMBO3_20261222.job.sh',
                                                        '2_judge_PRODUCERS_p1a_COMBO3_20261222_1.job.sh']
    assert m.pending(w['runner'], 'Q_NONE') == []
    assert m.pending(os.path.join(w['root'], 'no_runner'), 'Q_V12', 'p1b_') == []


def test_extra_base_built_split_day(tmp_path):
    """base_built(): BASE, or a BASE.<G> part with index.json; tmp_ and aside_ parts and empty parts do not count."""
    w = make_world(str(tmp_path))
    m = placed(w)
    ld = w['lab_days']
    assert m.base_built(20261201) is False                        # no day folder
    put(os.path.join(ld, 'day=20261202', 'BASE.G1', 'other.json'))
    assert m.base_built(20261202) is False                        # a part without index.json
    put(os.path.join(ld, 'day=20261203', 'BASE.G1.tmp_9', 'index.json'))
    put(os.path.join(ld, 'day=20261203', 'BASE.G2.aside_x', 'index.json'))
    put(os.path.join(ld, 'day=20261203', 'XBASE.G3', 'index.json'))
    assert m.base_built(20261203) is False
    put(os.path.join(ld, 'day=20261204', 'BASE.G1', 'index.json'))
    assert m.base_built(20261204) is True
    put(os.path.join(ld, 'day=20261205', 'BASE', 'index.json'))
    assert m.base_built(20261205) is True


def test_extra_mem_now_sums_the_a_jobs_in_flight(tmp_path):
    """mem_now(): MEM_MB of every p1a job in IN or RUN of a Q_ lane; 12,500 when the head has none."""
    w = make_world(str(tmp_path))
    m = placed(w)
    r = w['runner']
    put(os.path.join(r, 'Q_V8', 'IN', '1_judge_PRODUCERS_p1a_COMBO3_20261222_1.job.sh'),
        '# JOB x\n# QUEUE Q_V8\n# WRITES_MB: 200\n# MEM_MB: 7000\n# CORES: 2\n')
    put(os.path.join(r, 'Q_V9', 'RUN', '2_judge_PRODUCERS_p1a_VOLX_20261222_2.job.sh'), '# JOB y\n')
    put(os.path.join(r, 'Q_V9', 'IN', '3_judge_PRODUCERS_p1b_COMBO3_20261222.job.sh'), '# MEM_MB: 4400\n')
    put(os.path.join(r, 'Q_V9', 'IN', '4_judge_PRODUCERS_p1a_COMBO3_20261222_3.job.txt'), '# MEM_MB: 900\n')
    put(os.path.join(r, 'XQ_V1', 'IN', '5_judge_PRODUCERS_p1a_COMBO3_20261222_4.job.sh'), '# MEM_MB: 900\n')
    os.makedirs(os.path.join(r, 'Q_V10', 'IN', '6_judge_PRODUCERS_p1a_COMBO3_20261222_5.job.sh'))   # unreadable
    put(os.path.join(r, 'Q_V11', 'IN', '7_judge_PRODUCERS_p1a_COMBO3_20261222_6.job.sh'), 'x\n# MEM_MB: 300\n')
    put(os.path.join(r, 'loose_file'), '')
    assert m.mem_now(r) == 7000 + 12500 + 300
    assert m.mem_now(os.path.join(w['root'], 'no_runner')) == 0


# ---------------------------------------------------------------- posx1_waits() and FLOWX


def posx1_world(tmp: str) -> tuple[dict[str, str], ModuleType]:
    """POSX1 day 20260721 planned in 2 parts, base built, part 1 done."""
    w = make_world(tmp)
    m = placed(w)
    plan_day(w, 'POSX1', 20260721, ['1', '2'])
    put(os.path.join(w['roots'], 'X1_POSX1', 'tmp_split', 'day=20260721', 'parts', '1', 'PART.json'))
    return w, m


def test_extra_posx1_waits_on_an_open_part(tmp_path):
    """posx1_waits(): True while a part is neither done nor claimed; False once claimed."""
    w, m = posx1_world(str(tmp_path))
    assert m.posx1_waits(w['runner']) is True
    put(os.path.join(w['claims'], 'POSX1_20260721_2.a'), '')
    assert m.posx1_waits(w['runner']) is False


def test_extra_posx1_waits_not_without_base_or_plan(tmp_path):
    """posx1_waits(): a planned day whose base is not built, or a day outside POSX1_RANGE, does not wait."""
    w = make_world(str(tmp_path))
    m = placed(w)
    put(os.path.join(w['roots'], 'X1_POSX1', 'tmp_split', 'day=20260722', 'PLAN.json'), json.dumps({'parts': ['1']}))
    plan_day(w, 'POSX1', 20261020, ['1'])
    assert m.posx1_waits(w['runner']) is False


def test_extra_flowx_files_nothing_while_posx1_waits(tmp_path):
    """file_a FLOWX: POSX1 has a part waiting, so nothing is filed and the line says why."""
    w, m = posx1_world(str(tmp_path))
    plan_day(w, 'FLOWX', 20261222, ['1'])
    code, out, err = run(m, ['file_a', 'FLOWX', '20261222', '20261222', '--runner', w['runner'], '--dry'])
    assert code == 0, err
    assert out == 'file_a FLOWX: POSX1 has a part waiting: FLOWX files nothing\n'


# ---------------------------------------------------------------- _file_a(): holds, quotas, room, claims


def test_extra_file_a_held_chain(tmp_path):
    """A chain in HOLD files nothing."""
    w = make_world(str(tmp_path))
    m = placed(w)
    vars(m)['HOLD'] = {'LIQX'}
    plan_day(w, 'LIQX', 20261222, ['1'])
    code, out, _ = run(m, ['file_a', 'LIQX', '20261222', '20261222', '--runner', w['runner'], '--dry'])
    assert code == 0 and out == 'file_a LIQX: HELD (FLOWX last)\n'


def test_extra_file_a_quota_stops_the_pool(tmp_path):
    """--quota 1: one part filed of three, then 'pool full'; the trap carries --quota 1 and the store."""
    w = make_world(str(tmp_path))
    m = placed(w)
    plan_day(w, 'COMBO3', 20261222, ['1', '2', '3'])
    s = os.path.join(w['root'], 'store')
    os.makedirs(s)
    code, out, err = run(m, ['file_a', 'COMBO3', '20261222', '20261222', '--runner', w['runner'], '--dry',
                             '--quota', '1', '--dvol-store', s])
    assert code == 0, err
    assert dry_lines(out) == ['DRY Q_V8 p1a_COMBO3_20261222_1']
    assert out.endswith('file_a COMBO3: pool full (cap 2 a lane), 1 filed\n')
    assert ('chains_v11.py file_a COMBO3 20261222 20261222 --parts 13 --cap 2 --quota 1 --seller %s --dvol-store %s'
            % (m.SELLER, s)) in out


def test_extra_file_a_quota_already_in_flight(tmp_path):
    """--quota 1 with one COMBO3 a job running: nothing filed, the quota named."""
    w = make_world(str(tmp_path))
    m = placed(w)
    plan_day(w, 'COMBO3', 20261222, ['1'])
    put(os.path.join(w['runner'], 'Q_V9', 'RUN', '1_judge_PRODUCERS_p1a_COMBO3_20261221_1.job.sh'), '# MEM_MB: 10\n')
    code, out, _ = run(m, ['file_a', 'COMBO3', '20261222', '20261222', '--runner', w['runner'], '--dry', '--quota', '1'])
    assert code == 0 and out == 'file_a COMBO3: its quota 1 is in flight\n'


def test_extra_file_a_quota_counts_in_and_run(tmp_path):
    """The COMBO3 a jobs of every pool lane's IN and RUN count against the quota; other chains' do not."""
    w = make_world(str(tmp_path))
    m = placed(w)
    plan_day(w, 'COMBO3', 20261222, ['1', '2', '3'])
    put(os.path.join(w['runner'], 'Q_V9', 'RUN', '1_judge_PRODUCERS_p1a_COMBO3_20261221_1.job.sh'), '# MEM_MB: 10\n')
    put(os.path.join(w['runner'], 'Q_V10', 'IN', '2_judge_PRODUCERS_p1a_COMBO3_20261221_2.job.sh'), '# MEM_MB: 10\n')
    put(os.path.join(w['runner'], 'Q_V11', 'IN', '3_judge_PRODUCERS_p1a_VOLX_20261221_2.job.sh'), '# MEM_MB: 10\n')
    code, out, _ = run(m, ['file_a', 'COMBO3', '20261222', '20261222', '--runner', w['runner'], '--dry', '--quota', '3'])
    assert code == 0
    assert dry_lines(out) == ['DRY Q_V8 p1a_COMBO3_20261222_1']
    assert out.endswith('file_a COMBO3: pool full (cap 2 a lane), 1 filed\n')


def test_extra_file_a_memory_budget_blocks_later_days(tmp_path):
    """MEM_BUDGET: a part that does not fit blocks its day; a later day is not looked at; a day with no plan is skipped."""
    w = make_world(str(tmp_path))
    m = placed(w)
    vars(m)['MEM_BUDGET'] = 14300
    plan_day(w, 'COMBO3', 20261221, ['1', '2', '3'])
    plan_day(w, 'COMBO3', 20261222, ['1'])
    code, out, err = run(m, ['file_a', 'COMBO3', '20261220', '20261222', '--runner', w['runner'], '--dry'])
    assert code == 0, err
    assert dry_lines(out) == ['DRY Q_V8 p1a_COMBO3_20261221_1']
    assert out.endswith('file_a COMBO3: 1 filed\n')


def test_extra_file_a_memory_budget_counts_jobs_in_flight(tmp_path):
    """The budget starts from mem_now: an a job in flight with 80,000 MB leaves room for no 14,300 part."""
    w = make_world(str(tmp_path))
    m = placed(w)
    plan_day(w, 'COMBO3', 20261222, ['1', '3'])
    put(os.path.join(w['runner'], 'Q_V9', 'RUN', '1_judge_PRODUCERS_p1a_VOLX_20261221_1.job.sh'), '# MEM_MB: 79200\n')
    code, out, _ = run(m, ['file_a', 'COMBO3', '20261222', '20261222', '--runner', w['runner'], '--dry'])
    assert code == 0
    assert dry_lines(out) == ['DRY Q_V8 p1a_COMBO3_20261222_3']   # 79,200 + 10,800 = 90,000 fits; + 14,300 does not


def test_extra_file_a_skips_done_and_claimed_parts(tmp_path):
    """A part with PART.json and a part with a claim are skipped; the third is filed."""
    w = make_world(str(tmp_path))
    m = placed(w)
    plan_day(w, 'COMBO3', 20261222, ['1', '2', '3'])
    put(os.path.join(w['roots'], 'X1_COMBO3', 'tmp_split', 'day=20261222', 'parts', '1', 'PART.json'))
    put(os.path.join(w['claims'], 'COMBO3_20261222_2.a'), 'J1 Q_V8\n')
    code, out, _ = run(m, ['file_a', 'COMBO3', '20261222', '20261222', '--runner', w['runner'], '--dry'])
    assert code == 0
    assert dry_lines(out) == ['DRY Q_V8 p1a_COMBO3_20261222_3']
    assert out.endswith('file_a COMBO3: 1 filed\n')


def test_extra_file_a_no_free_lane(tmp_path):
    """Every pool lane at its cap: 'pool full', nothing filed."""
    w = make_world(str(tmp_path))
    m = placed(w)
    plan_day(w, 'COMBO3', 20261222, ['1'])
    for ln in m.POOL:
        put(os.path.join(w['runner'], ln, 'IN', '1_judge_PRODUCERS_other_%s.job.sh' % ln), '')
    code, out, _ = run(m, ['file_a', 'COMBO3', '20261222', '20261222', '--runner', w['runner'], '--dry', '--cap', '1'])
    assert code == 0 and out == 'file_a COMBO3: pool full (cap 1 a lane), 0 filed\n'


def test_extra_file_a_files_for_real_with_claim(tmp_path, capsys):
    """Not --dry: the claim holds 'J<n> <lane>', the job file is in the lane with its MEM_MB, the store in its A= line."""
    w = make_world(str(tmp_path))
    m = placed(w)
    plan_day(w, 'COMBO3', 20261222, ['1', '3'])
    s = os.path.join(w['root'], 'store')
    os.makedirs(s)
    code, out, err = run(m, ['file_a', 'COMBO3', '20261222', '20261222', '--runner', w['runner'], '--dvol-store', s])
    assert code == 0, err
    assert out == 'FILED 18201 Q_V8 p1a_COMBO3_20261222_1\nFILED 18202 Q_V9 p1a_COMBO3_20261222_3\nfile_a COMBO3: 2 filed\n'
    with open(os.path.join(w['claims'], 'COMBO3_20261222_1.a')) as f:
        assert f.read() == 'J18201 Q_V8\n'
    with open(os.path.join(w['claims'], 'COMBO3_20261222_3.a')) as f:
        assert f.read() == 'J18202 Q_V9\n'
    assert sorted(os.listdir(w['claims'])) == ['COMBO3_20261222_1.a', 'COMBO3_20261222_3.a', 'file_a.lock']
    assert os.listdir(os.path.join(w['runner'], 'Q_V8', 'IN')) == ['18201_judge_PRODUCERS_p1a_COMBO3_20261222_1.job.sh']
    with open(os.path.join(w['runner'], 'Q_V9', 'IN', '18202_judge_PRODUCERS_p1a_COMBO3_20261222_3.job.sh')) as f:
        txt = f.read()
    assert '# QUEUE Q_V9 (declared minutes: 15; P1 split)\n' in txt and '# MEM_MB: 10800\n' in txt
    assert '--stage a --day 20261222 --part 3 --from 20261222 --to 20261222 $A;' in txt
    assert ' --stores deribit_dvol=%s"\n' % s in txt
    assert sorted(os.listdir(os.path.join(w['runner'], 'job_claims'))) == ['J18201.claim', 'J18202.claim']


# ---------------------------------------------------------------- file_b()


def test_extra_file_b_waits_when_a_b_is_pending(tmp_path):
    """A b job of the chain already in its lane: nothing filed."""
    w = make_world(str(tmp_path))
    m = placed(w)
    put(os.path.join(w['runner'], 'Q_V12', 'IN', '1_judge_PRODUCERS_p1b_COMBO3_20261220.job.sh'), '')
    code, out, _ = run(m, ['file_b', 'COMBO3', '20261222', '20261222', '--runner', w['runner'], '--dry'])
    assert code == 0 and out == 'file_b COMBO3: a b job already waits in Q_V12\n'


def test_extra_file_b_starts_at_the_first_day_not_built(tmp_path):
    """A day with every group's part built is passed; the b job starts on the next day."""
    w = make_world(str(tmp_path))
    m = placed(w)
    for g in ('BOOKX', 'COST', 'VOLX'):
        put(os.path.join(w['lab_days'], 'day=20261221', 'X1.%s' % g, 'index.json'))
    put(os.path.join(w['lab_days'], 'day=20261222', 'X1.BOOKX', 'index.json'))
    code, out, _ = run(m, ['file_b', 'COMBO3', '20261221', '20261222', '--runner', w['runner'], '--dry'])
    assert code == 0
    assert dry_lines(out) == ['DRY Q_V12 p1b_COMBO3_20261222']
    assert '--stage b --b-max-days 0 --from 20261222 --to 20261222 $A;' in out
    assert 'for g in BOOKX COST VOLX; do for d in 20261222; do' in out


def test_extra_file_b_every_day_built(tmp_path):
    """Every day of the range built: nothing filed."""
    w = make_world(str(tmp_path))
    m = placed(w)
    for g in ('BOOKX', 'COST', 'VOLX'):
        put(os.path.join(w['lab_days'], 'day=20261222', 'X1.%s' % g, 'index.json'))
    code, out, _ = run(m, ['file_b', 'COMBO3', '20261222', '20261222', '--runner', w['runner'], '--dry'])
    assert code == 0 and out == 'file_b COMBO3: every day built\n'


# ---------------------------------------------------------------- main()


def test_extra_main_unknown_producer(tmp_path):
    """An unknown chain name: SystemExit 'unknown producer <P>', nothing filed."""
    w = make_world(str(tmp_path))
    m = placed(w)
    code, out, _ = run(m, ['plan', 'NOPE', '20261222', '20261222', '--runner', w['runner']])
    assert code == 'unknown producer NOPE' and out == ''
    assert os.listdir(os.path.join(w['runner'], 'job_claims')) == []


def test_extra_run_as_main_unknown_producer(monkeypatch):
    """TA024: the file run as __main__ reaches main(): an unknown chain stops before any filing."""
    import chains_v11   # noqa: PLC0415
    monkeypatch.setattr(sys, 'argv', ['chains_v11.py', 'file_b', 'NOPE', '20261222', '20261222'])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(str(chains_v11.__file__), run_name='__main__')
    assert e.value.code == 'unknown producer NOPE'
