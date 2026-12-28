"""T3 extra tests for the planted faults that survived the first T3 check (news_class_v1_6, 2026-12-09).

Each test calls the imported module (import news_class_v1_6), never runpy, so the planted-fault run maps it.
Sources: contract command line (exit 2 on a refused argument before any read, --out inside a sealed store refused:
ruling news_class_v1_6_2 point 8) and answers.toml receipt_fields (the history receipt as V1_5's history_run_v1 writes it).
"""
import json
import os

import pytest

import news_class_v1_6 as nc

DAY = '20260217'


def _argv(tmp_path, out, drop=None):
    """a full command line with every path under tmp_path; drop leaves one argument out"""
    args = {'--code': str(tmp_path / 'code'), '--first': DAY, '--last': DAY, '--out': str(out),
            '--packs': str(tmp_path / 'packs'), '--for-root': str(tmp_path / 'for_root'),
            '--rosters': str(tmp_path / 'rosters'), '--calendar': 'V3', '--workers': '1'}
    argv = []
    for k, v in args.items():
        if k != drop:
            argv += [k, v]
    return argv


def test_extra_out_under_a_sealed_folder_name_is_refused(tmp_path, capsys):
    """ruling news_class_v1_6_2 point 8: a path part named 'sealed' is a sealed store, even with no day= folder in it yet"""
    out = tmp_path / 'sealed' / 'out'
    assert nc.main(_argv(tmp_path, out)) == 2
    assert 'sealed store' in capsys.readouterr().err
    assert not out.exists()


@pytest.mark.parametrize('drop', ['--rosters', '--for-root', '--code'])
def test_extra_missing_path_argument_exits_2(tmp_path, drop):
    """parse_args docstring and contract: a missing argument exits 2 (argparse), before any read"""
    with pytest.raises(SystemExit) as e:
        nc.main(_argv(tmp_path, tmp_path / 'out', drop=drop))
    assert e.value.code == 2


class FakeHistoryRun:
    """stands in for V1_5's history_run_v1: records what run_days hands to each chunk"""

    def __init__(self, days, statuses):
        self._days = days
        self._statuses = statuses
        self.seen = []
        self.written = {}

    def days(self, first, last):
        return list(self._days)

    def chunk_job(self, c):
        ds, a = c
        self.seen.append(dict(a))
        rows = [[d, self._statuses[d], 10] for d in ds]
        return rows, ['cal_a'], 'class_x', 'rules_x', 'coins_x'

    def code_sha16(self):
        return 'sha16code'

    def rosters(self, folder):
        return ['20251006', '20251013']

    def write_whole(self, p, text):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(text)
        self.written[p] = text


def _opts(tmp_path, workers):
    return nc.parse_args(_argv(tmp_path, tmp_path / 'out')[:-2] + ['--workers', str(workers)])


def test_extra_run_days_hands_every_path_and_counts_stopped(tmp_path):
    """receipt_fields: made, stopped, rows, seconds as history_run_v1 writes them; every path argument reaches the chunk"""
    statuses = {'20251010': 'MADE', '20251011': 'STOPPED_QUIET_WINDOW', '20251012': 'UP TO DATE'}
    hr = FakeHistoryRun(sorted(statuses), statuses)
    o = _opts(tmp_path, 2)
    p = nc.run_days(hr, o)
    assert hr.seen, 'no chunk was run'
    for a in hr.seen:
        assert a == dict(out=o.out, packs=o.packs, for_root=o.for_root, rosters=o.rosters, calendar=o.calendar)
    rec = json.loads(hr.written[p])
    assert rec['days'] == 3
    assert rec['made'] == 1
    assert rec['stopped'] == 1
    assert rec['rows'] == 30
    assert rec['workers'] == 2
    assert isinstance(rec['seconds'], float)
    assert rec['first_roster_used_before'] == '20251006'
    assert p == os.path.join(o.out, 'receipts', 'HISTORY_RUN_%s_%s_class_x.json' % (DAY, DAY))


def test_extra_run_days_two_stopped_days(tmp_path):
    """the stopped count is one per STOPPED_QUIET_WINDOW day, not a multiple"""
    statuses = {'20251010': 'STOPPED_QUIET_WINDOW', '20251011': 'STOPPED_QUIET_WINDOW', '20251012': 'MADE'}
    hr = FakeHistoryRun(sorted(statuses), statuses)
    rec = json.loads(hr.written[nc.run_days(hr, _opts(tmp_path, 1))])
    assert rec['stopped'] == 2
    assert rec['made'] == 1
