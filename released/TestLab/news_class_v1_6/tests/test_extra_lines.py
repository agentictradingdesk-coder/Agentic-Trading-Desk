"""news_class_v1_6 T3 extra tests (TESTER, 9 Dec 2026): the lines k check named as run by no test.

Sources: answers.toml command and exit codes 0 / 2 / 3 (src docstring l.11-12, ASK.md Accepted when), ruling
testlab/rulings/news_class_v1_6_2.md point 8 (--out inside a sealed store refused), ruling news_class_v1_6_3 point 1 (R12),
ARCHITECTURE.md (V1_5 modules loaded with importlib from --code, V1_6's write_table put into nc_l4_store for this process).
The run path is tested with a planted V1_5 code folder in tmp_path whose history_run_v1 writes one real row of day 20260217
through nc_l4_store.write_table, so the test sees that V1_6's writer is the one that writes.
"""
import os
import runpy
import sys

import pytest

from test_news_class_v1_6 import COLS, args, ncv, planted, run_main

MODS = ('nc_l0_base', 'nc_l1_settings', 'nc_l2_inputs', 'nc_l3_classify', 'nc_l4_store', 'adapters_v1', 'history_run_v1')

STORE = '''
def write_table(path, cols, rows, delimiter=','):
    raise AssertionError('V1_5 writer used')
'''

HR = '''
import json, os
import nc_l4_store
ROWS = json.loads(os.environ['NCV16_ROWS'])
COLS = json.loads(os.environ['NCV16_COLS'])
def days(first, last):
    return [str(d) for d in range(int(first), int(last) + 1)]
def chunk_job(c):
    ds, a = c
    if os.environ.get('NCV16_FAIL'):
        raise FileNotFoundError(2, 'gone', os.path.join(a['packs'], 'missing.zip'))
    per = []
    for d in ds:
        nc_l4_store.write_table(os.path.join(a['out'], 'day=' + d, 'class.csv'), COLS, ROWS)
        per.append([d, 'MADE', len(ROWS)])
    return per, ['src_a'], 'class_x', 'rules_y', 'coins_z'
def code_sha16():
    return 'abcd1234abcd1234'
def rosters(folder):
    return [20251001, 20251101]
def write_whole(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)
'''


@pytest.fixture
def fake_code(tmp_path, monkeypatch):
    """a planted V1_5 code folder (the seven module files) and the input folders; sys.path and sys.modules restored after"""
    code = tmp_path / 'code'
    code.mkdir()
    for m in MODS:
        (code / (m + '.py')).write_text({'nc_l4_store': STORE, 'history_run_v1': HR}.get(m, ''), encoding='utf-8')
    for d in ('packs', 'for_root', 'rosters'):
        (tmp_path / d).mkdir()
    row = planted('a title\nwith a line feed')
    import json
    monkeypatch.setenv('NCV16_ROWS', json.dumps([row]))
    monkeypatch.setenv('NCV16_COLS', json.dumps(COLS))
    monkeypatch.setattr(sys, 'path', list(sys.path))
    for m in MODS:
        monkeypatch.delitem(sys.modules, m, raising=False)
    yield tmp_path
    for m in MODS:
        sys.modules.pop(m, None)


def fake_args(base, first='20260216', last='20260217', workers='2'):
    """the command on the planted folders"""
    return ['--code', str(base / 'code'), '--first', first, '--last', last, '--out', str(base / 'out'),
            '--packs', str(base / 'packs'), '--for-root', str(base / 'for_root'), '--rosters', str(base / 'rosters'),
            '--calendar', 'V3', '--workers', workers]


def test_extra_run_path_writes_with_v16_writer_and_receipt(fake_code, capsys):
    """exit 0: every day written by V1_6's write_table (the '\\n' in the title became a space), receipt with V1_5's keys"""
    import json
    assert run_main(fake_args(fake_code)) == 0
    for d in ('20260216', '20260217'):
        p = fake_code / 'out' / ('day=' + d) / 'class.csv'
        text = p.read_text(encoding='utf-8')
        assert text.count('\n') == 2
        assert 'a title with a line feed' in text
    rp = fake_code / 'out' / 'receipts' / 'HISTORY_RUN_20260216_20260217_class_x.json'
    rec = json.loads(rp.read_text(encoding='utf-8'))
    assert rec['days'] == 2 and rec['made'] == 2 and rec['stopped'] == 0 and rec['rows'] == 2
    assert rec['workers'] == 2 and rec['first_roster_used_before'] == 20251001
    assert rec['class_name'] == 'class_x' and rec['rules_sha'] == 'rules_y' and rec['coins_sha'] == 'coins_z'
    assert rec['tool'] == 'history_run_v1.py' and rec['tool_sha16'] == 'abcd1234abcd1234'
    assert rec['calendar'] == 'V3' and rec['calendar_sources'] == ['src_a']
    assert rec['first'] == '20260216' and rec['last'] == '20260217'
    assert [r[0] for r in rec['per_day']] == ['20260216', '20260217']
    assert 'END receipt %s' % rp in capsys.readouterr().out


def test_extra_one_worker_one_chunk(fake_code):
    """--workers 1 over two days: one chunk, the receipt says workers 1"""
    import json
    assert run_main(fake_args(fake_code, workers='1')) == 0
    rp = fake_code / 'out' / 'receipts' / 'HISTORY_RUN_20260216_20260217_class_x.json'
    assert json.loads(rp.read_text(encoding='utf-8'))['workers'] == 1


def test_extra_workers_capped_by_days(fake_code):
    """--workers 4 over one day: one chunk (never more chunks than days)"""
    import json
    assert run_main(fake_args(fake_code, first='20260217', workers='4')) == 0
    rp = fake_code / 'out' / 'receipts' / 'HISTORY_RUN_20260217_20260217_class_x.json'
    rec = json.loads(rp.read_text(encoding='utf-8'))
    assert rec['workers'] == 1 and rec['days'] == 1


def test_extra_unreadable_input_exit_3(fake_code, monkeypatch, capsys):
    """an OSError in the run: exit 3, stderr names the file, no receipt"""
    monkeypatch.setenv('NCV16_FAIL', '1')
    assert run_main(fake_args(fake_code)) == 3
    err = capsys.readouterr().err
    assert err.startswith('CANNOT READ: ') and 'missing.zip' in err
    assert not (fake_code / 'out' / 'receipts').exists()


def test_extra_missing_module_file_exit_3(fake_code, capsys):
    """a V1_5 module file missing from --code: exit 3 naming it"""
    (fake_code / 'code' / 'nc_l3_classify.py').unlink()
    assert run_main(fake_args(fake_code)) == 3
    assert 'nc_l3_classify.py does not exist' in capsys.readouterr().err
    assert not (fake_code / 'out').exists()


def test_extra_all_module_files_present_is_none(fake_code):
    """missing_input gives None when every folder and module file is there"""
    o = ncv().parse_args(fake_args(fake_code))
    assert ncv().missing_input(o) is None


@pytest.mark.parametrize('first,last', [('20261340', '20261340'), ('20260230', '20260230'), ('20260217', 'x')])
def test_extra_bad_day_refused(tmp_path, capsys, first, last):
    """a day that is not YYYYMMDD: exit 2, nothing written"""
    out = str(tmp_path / 'out')
    assert run_main(args(out, first=first, last=last)) == 2
    assert 'is not YYYYMMDD' in capsys.readouterr().err
    assert not os.path.exists(out)


def test_extra_first_after_last_refused(tmp_path, capsys):
    """--first after --last: exit 2"""
    out = str(tmp_path / 'out')
    assert run_main(args(out, first='20260218', last='20260217')) == 2
    assert '--first 20260218 is after --last 20260217' in capsys.readouterr().err
    assert not os.path.exists(out)


def test_extra_first_equal_last_not_refused_by_order(tmp_path):
    """--first equal to --last is not an order refusal"""
    o = ncv().parse_args(args(str(tmp_path / 'out')))
    assert ncv().refuse_args(o) is None


def test_extra_out_below_store_with_sealed_days_refused(tmp_path, capsys):
    """--out in a folder whose parent holds sealed/day=...: exit 2 (ruling 2 point 8)"""
    (tmp_path / 'store' / 'sealed' / 'day=20260217').mkdir(parents=True)
    out = str(tmp_path / 'store' / 'remade' / 'out')
    assert run_main(args(out)) == 2
    assert 'inside a sealed store' in capsys.readouterr().err
    assert not os.path.exists(out)


def test_extra_sealed_folder_without_days_not_refused(tmp_path):
    """a 'sealed' folder above with no day= folders is not a sealed store"""
    (tmp_path / 'store' / 'sealed' / 'notes').mkdir(parents=True)
    o = ncv().parse_args(args(str(tmp_path / 'store' / 'remade' / 'out')))
    assert ncv().refuse_args(o) is None


def test_extra_run_as_main(tmp_path, monkeypatch, capsys):
    """the file run as __main__ exits through sys.exit(main()) with main's code (a refused day: 2)"""
    out = str(tmp_path / 'out')
    monkeypatch.setattr(sys, 'argv', ['news_class_v1_6'] + args(out, first='20260601'))
    with pytest.raises(SystemExit) as e:
        runpy.run_path(ncv().__file__, run_name='__main__')
    assert e.value.code == 2
    assert 'R12' in capsys.readouterr().err
