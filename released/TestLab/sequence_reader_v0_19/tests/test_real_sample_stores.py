"""T2: the tool run on the real_sample stores themselves (the keeper's card real_sample), window W053.

real_sample:
${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/SEQREADER_V0_19/R3_W053_SOL_2025-10-15_LEGS.parquet
${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/SEQREADER_V0_19/R3_W053_SOL_2025-10-15_TEXT2.parquet
${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/SEQREADER_V0_19/R3_W053_SOL_2025-10-15_LEGS3.parquet
${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/SEQREADER_V0_19/R3_W053_SOL_2025-10-15_TEXT3.parquet
"""
from pathlib import Path

import pyarrow.parquet as pq
import pytest

from test_sequence_reader_v0_19 import EX1, one, recount_leg, line_disagreements, run_tool, schema, RECOUNTED

DIR = '${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/SEQREADER_V0_19/'
REAL = {
    'LEGS': DIR + 'R3_W053_SOL_2025-10-15_LEGS.parquet',
    'TEXT2': DIR + 'R3_W053_SOL_2025-10-15_TEXT2.parquet',
    'LEGS3': DIR + 'R3_W053_SOL_2025-10-15_LEGS3.parquet',
    'TEXT3': DIR + 'R3_W053_SOL_2025-10-15_TEXT3.parquet',
}


def rows(p, cols=None):
    return pq.ParquetFile(str(p)).read(columns=cols).to_pylist()


@pytest.fixture(scope='module')
def w053(tmp_path_factory):
    run = run_tool(*EX1, tmp_path_factory.mktemp('w053'))
    assert run['code'] == 0, run['out'][-2000:]
    return run


def test_real_sample_w053_tables_equal_cell_by_cell(w053):
    for name, path in REAL.items():
        want = rows(path)
        got = rows(one(w053['dir'], name))
        assert len(got) == len(want), name
        for c in want[0]:
            if c in ('tool', 'def_hash'):
                continue
            assert [g.get(c) for g in got] == [w[c] for w in want], f'{name} {c}'


def test_real_sample_w053_schema_as_stored(w053):
    for name in ('LEGS3', 'TEXT3'):
        want, got = schema(REAL[name]), schema(one(w053['dir'], name))
        for c, typ in want.items():
            assert got.get(c) == typ, f'{name} {c}: {got.get(c)} vs stored {typ}'


def test_real_sample_w053_recount_and_lines(w053):
    l3 = rows(one(w053['dir'], 'LEGS3'))
    for leg, got in zip(rows(REAL['LEGS']), l3):
        want = recount_leg(leg)
        assert all(got[c] in want[c] for c in RECOUNTED), leg['leg']
    t3 = sorted(rows(one(w053['dir'], 'TEXT3')), key=lambda r: r['line'])
    lines = [r['text'] for r in t3 if r['kind'] == 'leg']
    assert len(lines) == len(l3)
    for r, line in zip(l3, lines):
        assert line_disagreements(line, r) == []
    assert Path(REAL['LEGS3']).is_file()
