"""T3 extra tests for sequence_reader_v0_19: the branches the T2 runs on real windows never reached.

Rules from answers.toml output_row and command (dside, driver3, against_what most negative first, lead; a refused call
writes nothing and passes v0_18's exit code on). The run of v0_18 is replaced in process by a fake that copies the
builder's stored real W053 LEGS and TEXT2 (or writes nothing / a broken table), so no guard read is needed.
"""
import shutil
import subprocess
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import sequence_reader_v0_19 as tool

STORED = Path('${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/SEQREADER_V0_19')
W053 = 'R3_W053_SOL_2025-10-15'
CALL = ['read', 'SOL', '2025-10-15', '08:29', '-5', '24', '--out']
TAG = 'SOL_2025-10-15_0829'


# ---------------------------------------------------------------- pure rules
@pytest.mark.parametrize('side,pc,want', [(1, 0.0, 1), (-1, 9.0, -1), (0, 0.5, 1), (0, -0.5, -1), (0, 0.7, 1),
                                          (0, -3.2, -1), (0, 0.49, 0), (0, -0.49, 0), (0, 0.0, 0)])
def test_extra_dside_flat_leg_takes_sign_from_half_cost(side, pc, want):
    assert tool.dside_of(side, pc) == want


@pytest.mark.parametrize('own,mk,want', [
    (1.0, 0.0, ('own', '')), (0.0, 1.0, ('market', '')), (1.5, 1.2, ('own+market', '')), (1.2, 1.5, ('market+own', '')),
    (0.6, 0.4, ('together', '')), (0.9, 0.1, ('together', '')),
    (-0.6, -0.5, ('against', 'own+market')), (-0.5, -0.6, ('against', 'market+own')),
    (0.3, -1.5, ('against', 'market')), (-1.5, 0.3, ('against', 'own')), (-0.6, -0.4, ('against', 'own+market')),
    (0.4, 0.5, ('weak', '')), (-0.4, -0.5, ('weak', '')), (0.0, 0.0, ('weak', '')), (0.9, -0.9, ('weak', ''))])
def test_extra_driver3_every_kind(own, mk, want):
    assert tool.driver3(own, mk) == want


def test_extra_driver3_against_tie_names_both():
    drv, what = tool.driver3(-0.5, -0.5)
    assert drv == 'against' and what in ('own+market', 'market+own')


@pytest.mark.parametrize('b,s,want', [
    (1.0, 0.5, 'buyers'), (0.5, 0.0, 'buyers'), (0.5, 1.0, 'sellers'), (0.0, 0.5, 'sellers'),
    (1.2, 0.8, 'both'), (1.0, 0.51, 'both'), (1.0, 1.0, 'both'), (0.8, 1.2, 'both'),
    (0.9, 0.6, 'none'), (0.4, 0.4, 'none'), (0.4, 0.0, 'none'), (0.0, 0.0, 'none')])
def test_extra_lead_every_kind(b, s, want):
    assert tool.lead_of(b, s) == want


def test_extra_against_text_names_each_part_with_its_size():
    up = tool.drv3_text({'driver3': 'against', 'own_p': -0.6, 'mkt_p': -0.5, 'against_what': 'own+market'}, True)
    assert up == "rose against the coin's own sellers (0.6) and the other coins selling (0.5)"
    down = tool.drv3_text({'driver3': 'against', 'own_p': 0.3, 'mkt_p': -1.5, 'against_what': 'market'}, False)
    assert down == 'fell against the other coins buying (1.5)'


def test_extra_flat_leg_with_big_cost_gets_a_side():
    leg = {'side': 0, 'price_costs': -0.8, 'net_mean': 0.25, 'mkt_mean': -1.25, 'buy_mean': 0.2, 'sell_mean': 1.5}
    a = tool.added(leg)
    assert a['dside'] == -1
    assert (a['own_side'], a['mkt_side'], a['together']) == (-0.25, 1.25, 1.0)
    assert (a['buy_p'], a['sell_p'], a['own_p'], a['mkt_p'], a['tog_p']) == (0.2, 1.5, 1.3, 1.2, 2.5)
    assert (a['driver3'], a['against_what'], a['lead']) == ('own+market', '', 'sellers')


def test_extra_find_v018_gives_none_when_absent(monkeypatch):
    monkeypatch.setattr(tool, 'V018', 'no_such_folder_x9/no_such_tool.py')
    assert tool.find_v018() is None


# ---------------------------------------------------------------- main in process
def run_main(argv, capsys):
    code = tool.main(argv)
    err = capsys.readouterr().err
    return code, err


@pytest.mark.parametrize('bad', [
    ['read', 'SOL', '2025-10-15', '08:29', '-5', '24'],
    ['read', 'SOL', '2025-10-15', '08:29', '-5', '24', '--out', 'x', 'y'],
    ['look', 'SOL', '2025-10-15', '08:29', '-5', '24', '--out', 'OUT'],
    ['read', 'SOL', '2025-10-15', '08:29', '-5', '24', '--dir', 'OUT'],
    ['read', 'SOL', '2025-10-15', '08:29', 'a', '24', '--out', 'OUT'],
    ['read', 'SOL', '2025-10-15', '08:29', '-5', '2.5', '--out', 'OUT'],
    ['read', 'SOL', '2025-10-15', '08:29', '0', '24', '--out', 'OUT'],
    ['read', 'SOL', '2025-10-15', '08:29', '-5', '-1', '--out', 'OUT'],
    ['read', 'SOL', '2025-10-15', '08:29', '3', '24', '--out', 'OUT']])
def test_extra_bad_call_refused_with_usage(bad, tmp_path, capsys, monkeypatch):
    out = tmp_path / 'out'
    out.mkdir()
    called = []
    monkeypatch.setattr(tool.subprocess, 'run', lambda *a, **k: called.append(a))
    argv = [str(out) if x == 'OUT' else x for x in bad]
    code, err = run_main(argv, capsys)
    assert code == 2
    assert err == tool.USAGE
    assert called == [] and list(out.iterdir()) == []


def test_extra_parse_good_call():
    got = tool.parse(['read', 'ETH', '2026-01-02', '00:00', '-1', '0', '--out', 'rel_out'])
    assert got[:5] == ('ETH', '2026-01-02', '00:00', -1, 0)
    assert Path(got[5]).is_absolute() and got[5].endswith('rel_out')


def test_extra_v018_not_found_exit_3_nothing_written(tmp_path, capsys, monkeypatch):
    out = tmp_path / 'out'
    out.mkdir()
    monkeypatch.setattr(tool, 'find_v018', lambda: None)
    code, err = run_main(CALL + [str(out)], capsys)
    assert code == 3
    assert err == 'the lab tool sequence_reader_v0_18 was not found\n'
    assert list(out.iterdir()) == []


def fake_run(monkeypatch, code, stderr='', copy=None):
    seen = []

    def run(cmd, **kw):
        seen.append((cmd, kw))
        out = Path(cmd[-1])
        if copy:
            copy(out)
        return subprocess.CompletedProcess(cmd, code, stdout='', stderr=stderr)
    monkeypatch.setattr(tool, 'find_v018', lambda: '/x/sequence_reader_v0_18.py')
    monkeypatch.setattr(tool.subprocess, 'run', run)
    return seen


def test_extra_v018_refusal_code_passed_on_nothing_written(tmp_path, capsys, monkeypatch):
    out = tmp_path / 'out'
    out.mkdir()
    long_err = 'x' * 5000 + 'REFUSED: not allowed\n'
    seen = fake_run(monkeypatch, 2, long_err)
    code, err = run_main(CALL + [str(out)], capsys)
    assert code == 2
    assert err == long_err[-4000:]
    assert list(out.iterdir()) == []
    cmd, kw = seen[0]
    assert cmd == [sys.executable, '-I', '/x/sequence_reader_v0_18.py', 'read', 'SOL', '2025-10-15', '08:29', '-5', '24',
                   '--out', str(out)]
    assert kw.get('capture_output') is True and kw.get('text') is True and not kw.get('check')


def test_extra_v018_other_code_passed_on(tmp_path, capsys, monkeypatch):
    out = tmp_path / 'out'
    out.mkdir()
    fake_run(monkeypatch, 7, 'boom\n')
    code, err = run_main(CALL + [str(out)], capsys)
    assert code == 7 and err == 'boom\n'
    assert list(out.iterdir()) == []


def test_extra_v018_tables_missing_exit_3(tmp_path, capsys, monkeypatch):
    out = tmp_path / 'out'
    out.mkdir()
    fake_run(monkeypatch, 0)
    code, err = run_main(CALL + [str(out)], capsys)
    assert code == 3
    assert err == f'v0_18 table missing: {TAG}_LEGS.parquet\n'
    assert list(out.iterdir()) == []


def copy_w053(out, legs_drop=None, text2_missing=False):
    legs = pq.ParquetFile(str(STORED / f'{W053}_LEGS.parquet')).read()
    if legs_drop:
        legs = legs.drop_columns([legs_drop])
    pq.write_table(legs, str(out / f'{TAG}_LEGS.parquet'))
    if not text2_missing:
        shutil.copyfile(STORED / f'{W053}_TEXT2.parquet', out / f'{TAG}_TEXT2.parquet')


def test_extra_legs_lacking_a_column_exit_3(tmp_path, capsys, monkeypatch):
    out = tmp_path / 'out'
    out.mkdir()
    fake_run(monkeypatch, 0, copy=lambda o: copy_w053(o, legs_drop='mkt_mean'))
    code, err = run_main(CALL + [str(out)], capsys)
    assert code == 3
    assert err == f"{TAG}_LEGS.parquet lacks ['mkt_mean']\n"
    assert sorted(p.name for p in out.iterdir()) == [f'{TAG}_LEGS.parquet', f'{TAG}_TEXT2.parquet']


def test_extra_text2_missing_exit_3(tmp_path, capsys, monkeypatch):
    out = tmp_path / 'out'
    out.mkdir()
    fake_run(monkeypatch, 0, copy=lambda o: copy_w053(o, text2_missing=True))
    code, err = run_main(CALL + [str(out)], capsys)
    assert code == 3
    assert err == f'v0_18 table missing: {TAG}_TEXT2.parquet\n'
    assert sorted(p.name for p in out.iterdir()) == [f'{TAG}_LEGS.parquet']


def test_extra_stored_w053_in_process_equals_builder_files(tmp_path, capsys, monkeypatch):
    out = tmp_path / 'out'
    out.mkdir()
    fake_run(monkeypatch, 0, copy=copy_w053)
    code, err = run_main(CALL + [str(out)], capsys)
    assert code == 0 and err == ''
    for name in ('LEGS3', 'TEXT3'):
        got = pq.ParquetFile(str(out / f'{TAG}_{name}.parquet')).read().to_pylist()
        want = pq.ParquetFile(str(STORED / f'{W053}_{name}.parquet')).read().to_pylist()
        assert len(got) == len(want), name
        for c in want[0]:
            if c in ('tool', 'def_hash', 'line'):
                continue
            assert [g.get(c) for g in got] == [w[c] for w in want], f'{name} {c}'
    v018_hash = pq.ParquetFile(str(STORED / f'{W053}_TEXT2.parquet')).read(columns=['def_hash']).column(0)[0].as_py()
    for name in ('LEGS3', 'TEXT3'):
        t = pq.ParquetFile(str(out / f'{TAG}_{name}.parquet')).read().to_pylist()
        assert {r['tool'] for r in t} == {'sequence_reader_v0_19'}
        assert {r['def_hash'] for r in t} == {tool.def_hash_of(v018_hash)}
    t3 = pq.ParquetFile(str(out / f'{TAG}_TEXT3.parquet')).read().to_pylist()
    assert [r['line'] for r in t3] == list(range(len(t3)))
    assert [r['kind'] for r in t3] == ['header'] + ['leg'] * (len(t3) - 2) + ['important']


def test_extra_text3_against_leg_line(monkeypatch):
    """A whole leg line for an against leg, built from planted LEGS columns of the real schema."""
    legs = pq.ParquetFile(str(STORED / f'{W053}_LEGS.parquet')).read()
    row = legs.slice(0, 1).to_pylist()[0]
    row.update({'side': 1, 'price_costs': 2.0, 'range_costs': 2.0, 'buy_mean': 0.2, 'sell_mean': 0.9,
                'net_mean': -0.625, 'mkt_mean': -0.5, 'push_n': 0, 'thin_n': 0, 'setting': ''})
    tab = pa.Table.from_pylist([row], schema=legs.schema)
    _, rows = tool.legs3_table(tab, 'h')
    r = rows[0]
    assert (r['own_p'], r['mkt_p'], r['tog_p'], r['driver3'], r['against_what']) == (-0.7, -0.5, -1.2, 'against',
                                                                                     'own+market')
    line = tool.leg_line(r)
    assert "rose against the coin's own sellers (0.7) and the other coins selling (0.5)" in line
    assert 'sellers led 0.9 to 0.2' in line and line.startswith(f"{row['m_start']:+d}..{row['m_end']:+d} (")
    assert 'book: no takers push to answer' in line and 'book thin' not in line
