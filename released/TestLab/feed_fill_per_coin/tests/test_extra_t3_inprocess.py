"""feed_fill_per_coin T3 (tester2, 10 Dec 2026): the T2 claims run in-process (main(argv) of the imported module) on the
parent's planted worlds, so the line count and the planted faults see them: WAIT/LATE, FILL_BAD, FILL_SHORT, FILL_MISSING,
refusals, a rerun over an earlier fill, an empty day, an empty zip, and the small helpers' refusals."""
import json
import os
import runpy
import sys
import zipfile
from datetime import datetime, timezone

import pyarrow as pa
import pytest

import feed_fill_per_coin as tool
from test_feed_fill_per_coin import NEW, NOW, P, D, fdir, hour_path


def run(argv, capsys):
    try:
        rc = tool.main([str(a) for a in argv])
    except SystemExit as e:
        rc = e.code
    out = capsys.readouterr()
    return rc, out.out, out.err


def fill_argv(w, now=NOW):
    return ['fill', w['day'], '--out-root', w['out'], '--feed', w['feed'], '--refill-tool', w['tool'],
            '--settings', w['settings'], '--now', now]


def check_argv(w, now=NOW):
    return ['check', w['day'], '--out-root', w['out'], '--now', now]


def last(text):
    return text.strip().splitlines()[-1]


# ---------- arguments ----------
@pytest.mark.parametrize('day', ['2026111', '2026x116', '20261332'])
def test_extra_bad_day_refused(day, capsys, tmp_path):
    rc, _out, err = run(['check', day, '--out-root', tmp_path], capsys)
    assert rc == 2 and 'D must be' in err


def test_extra_bad_now_refused(capsys, tmp_path):
    rc, _out, err = run(['check', D, '--out-root', tmp_path, '--now', '16 Nov'], capsys)
    assert rc == 2 and '--now must be YYYY-MM-DDTHH:MMZ' in err


def test_extra_now_with_seconds_and_default(capsys, tmp_path):
    rc, out, _err = run(['check', D, '--out-root', tmp_path, '--now', '2026-11-16T09:00:30Z'], capsys)
    assert rc == 3 and out.strip() == 'FILL_MISSING %s' % D
    rc, out, _err = run(['check', D, '--out-root', tmp_path], capsys)
    assert rc == 3 and out.strip() == 'FILL_MISSING %s' % D


def test_extra_parse_now_value():
    assert tool.parse_now('2026-11-16T09:00Z') == datetime(2026, 11, 16, 9, 0, tzinfo=timezone.utc)
    assert tool.parse_now('2026-11-16T09:00:30Z') == datetime(2026, 11, 16, 9, 0, 30, tzinfo=timezone.utc)


def test_extra_main_as_script(capsys, tmp_path, monkeypatch):
    monkeypatch.setattr(sys, 'argv', [str(NEW), 'check', D, '--out-root', str(tmp_path), '--now', NOW])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(str(NEW), run_name='__main__')
    assert e.value.code == 3 and capsys.readouterr().out.strip() == 'FILL_MISSING %s' % D


# ---------- small helpers ----------
def test_extra_settings_skip_and_refuse(tmp_path):
    s = tmp_path / 's.env'
    s.write_text('# a note\n\nnot a pair\nexport REFILL_OUT="/x/y"\nCACHE_TRADES=\'/c\'\n')
    assert tool.read_settings(s) == {'REFILL_OUT': '/x/y', 'CACHE_TRADES': '/c'}
    s.write_text('REFILL_OUT=/x\n')
    with pytest.raises(tool.Refused, match='has no CACHE_TRADES'):
        tool.read_settings(s)


def test_extra_first_open_coin_shapes():
    assert tool.first_open_coin({'open': [['ETHUSDT', 'x']]}) == 'ETHUSDT'
    assert tool.first_open_coin({'open': [{'symbol': 'SOLUSDT'}]}) == 'SOLUSDT'
    assert tool.first_open_coin({'open': ['BTCUSDT']}) == 'BTCUSDT'
    assert tool.first_open_coin({'open': [[''], {'x': 1}]}) == 'unknown'
    assert tool.first_open_coin({'open': None}) == 'unknown'
    assert tool.first_open_coin({}) == 'unknown'


def test_extra_report_and_parts_refused(tmp_path):
    with pytest.raises(tool.Refused, match='wrote no report'):
        tool.read_report(str(tmp_path), D)
    with pytest.raises(tool.Refused, match='part missing'):
        tool.checked_parts(str(tmp_path), {'parts': [['a.parquet', '0' * 16]]})
    (tmp_path / 'b.parquet').write_bytes(b'abc')
    got = tool.sha16(tmp_path / 'b.parquet')
    with pytest.raises(tool.Refused, match='sha16'):
        tool.checked_parts(str(tmp_path), {'parts': [{'path': 'b.parquet', 'sha16': '0' * 16}]})
    assert tool.checked_parts(str(tmp_path), {'parts': [{'path': 'b.parquet', 'sha16': got}]}) == [
        os.path.join(str(tmp_path), 'b.parquet')]


def test_extra_plain_symbol_columns():
    col = pa.chunked_array([pa.array(['B', None, 'A', 'B'])])
    assert tool.used_symbols(col) == {'A', 'B'}
    codes = tool.symbol_codes(col, pa.array(['A', 'B']))
    assert codes.type == pa.int32() and codes.to_pylist() == [1, None, 0, 1]


def test_extra_pct_never_100_when_short():
    assert tool.pct_text(1999, 2000) == '99.9'
    assert tool.pct_text(19999, 20000) == '99.9'
    assert tool.pct_text(2000, 2000) == '100.0'
    assert tool.pct_text(1, 3) == '33.3'
    assert tool.pct_text(1, 2000) == '0.1'


def test_extra_hour_counts_empty():
    assert tool.hour_counts(pa.array([], pa.int64())) == {}


def test_extra_write_by_coin_refuses_null_group(tmp_path):
    tab = pa.table({'c': pa.array([None, None], pa.int32()), 't': pa.array([1, 2], pa.int64())})
    with pytest.raises(tool.Refused, match='has no single coin'):
        tool.write_by_coin(tab, str(tmp_path / 'k.parquet'))


def test_extra_empty_zip_reads_empty(tmp_path):
    z = tmp_path / 'X-trades-2026-11-16.zip'
    with zipfile.ZipFile(z, 'w') as f:
        f.writestr('X-trades-2026-11-16.csv', '')
    tab = tool.read_zip_ids(str(z))
    assert tab.num_rows == 0 and tab.schema.field('id').type == pa.int64() and tab.schema.field('time').type == pa.int64()


def test_extra_refill_full_nothing_taken():
    schema = pa.schema([('t', pa.int64())])
    out = tool.refill_full([], schema, pa.array([], pa.int64()))
    assert out.num_rows == 0 and out.schema == schema


def test_extra_remove_work_symlink(tmp_path):
    target = tmp_path / 'target'
    target.mkdir()
    (target / 'keep.txt').write_text('x')
    link = tmp_path / '.work'
    link.symlink_to(target)
    tool.remove_work(str(link))
    assert not os.path.lexists(link) and (target / 'keep.txt').read_text() == 'x'
    tool.remove_work(str(tmp_path / 'none'))


# ---------- whole runs, in-process ----------
def test_extra_fill_check_short_then_rerun(tmp_path, capsys):
    w = P.main_world(tmp_path / 'w')
    rc, out, err = run(fill_argv(w), capsys)
    assert rc == 0 and last(out).startswith('FILLED %s: ' % D)
    assert any(x.startswith('coin ETHUSDT rows ') for x in err.splitlines())
    rc, out, _err = run(check_argv(w), capsys)
    assert rc == 3 and out.strip().startswith('FILL_SHORT ')
    assert out.strip().endswith(' short_rows 2')
    first = (fdir(w) / ('FILLED_%s.ok' % D)).read_text()
    (fdir(w) / ('WAIT_%s.txt' % D)).write_text('old wait\n')
    rc, out, _err = run(fill_argv(w), capsys)          # a rerun over the earlier fill: same mark, no WAIT left
    assert rc == 0
    assert [x for x in (fdir(w) / ('FILLED_%s.ok' % D)).read_text().splitlines() if not x.startswith('#')] == [
        x for x in first.splitlines() if not x.startswith('#')]
    assert not (fdir(w) / ('WAIT_%s.txt' % D)).exists()


def test_extra_fill_ok_then_tampered(tmp_path, capsys):
    w = P.main_world(tmp_path / 'w', complete=True)
    assert run(fill_argv(w), capsys)[0] == 0
    rc, out, _err = run(check_argv(w), capsys)
    assert rc == 0 and out.strip() == 'B0 fill OK'
    hp = hour_path(w, 5)
    hp.write_bytes(hp.read_bytes() + b'x')
    rc, out, _err = run(check_argv(w), capsys)
    rel = 'feed/sealed/day=%s/trade/hour=05.parquet' % D
    assert rc == 3 and out.strip() == 'FILL_BAD %s %s sha16' % (D, rel)


def test_extra_work_symlink_replaced(tmp_path, capsys):
    w = P.main_world(tmp_path / 'w', complete=True)
    elsewhere = tmp_path / 'elsewhere'
    elsewhere.mkdir()
    (elsewhere / 'keep.txt').write_text('x')
    fdir(w).mkdir(parents=True)
    (fdir(w) / '.work').symlink_to(elsewhere)
    assert run(fill_argv(w), capsys)[0] == 0
    assert not os.path.lexists(fdir(w) / '.work') and (elsewhere / 'keep.txt').read_text() == 'x'


def test_extra_empty_day_no_parts_no_prev_hour(tmp_path, capsys):
    w = P.plant_world(tmp_path / 'w', D, {}, {}, {})
    prev = w['feed'] / 'sealed' / ('day=' + P.day_shift(D, -1)) / 'trade' / 'hour=23.parquet'
    prev.unlink()
    rc, out, _err = run(fill_argv(w), capsys)
    assert rc == 0 and last(out).startswith('FILLED %s: 0 rows added' % D)
    assert (fdir(w) / ('CAUGHT_%s.tsv' % D)).read_text().splitlines()[1:] == []
    assert not os.path.lexists(fdir(w) / 'feed' / 'sealed' / ('day=' + P.day_shift(D, -1)))
    rc, out, _err = run(check_argv(w), capsys)
    assert rc == 0 and out.strip() == 'B0 fill OK'


def test_extra_coin_with_empty_zip(tmp_path, capsys):
    w = P.plant_world(tmp_path / 'w', D, {}, {'ETHUSDT': []}, {})
    rc, _out, err = run(fill_argv(w), capsys)
    assert rc == 0 and any(x.startswith('coin ETHUSDT rows 0 ') for x in err.splitlines())
    assert (fdir(w) / ('CAUGHT_%s.tsv' % D)).read_text().splitlines()[1:] == []


def test_extra_refill_wait_then_late(tmp_path, capsys):
    w = P.plant_world(tmp_path / 'w', D, {}, {}, {}, rc=3, open_=[('SOLUSDT', 'x')])
    rc, _out, _err = run(fill_argv(w, '2026-11-16T09:07Z'), capsys)
    assert rc == 3
    assert (fdir(w) / ('WAIT_%s.txt' % D)).read_text() == (
        'WAIT %s: Binance trades zip of SOLUSDT not out at 2026-11-16T09:07Z\n' % D)
    nxt = P.day_shift(D, 1)
    rc, out, _err = run(check_argv(w, '%s-%s-%sT09:59Z' % (nxt[:4], nxt[4:6], nxt[6:])), capsys)
    assert rc == 0 and out.strip() == 'FILL_WAITING %s SOLUSDT expected %sT08:00Z' % (D, nxt)
    rc, out, _err = run(check_argv(w, '%s-%s-%sT10:00Z' % (nxt[:4], nxt[4:6], nxt[6:])), capsys)
    assert rc == 3 and out.strip() == 'DAY_LATE %s SOLUSDT' % D
    (fdir(w) / ('WAIT_%s.txt' % D)).write_text('something else\n')
    rc, out, _err = run(check_argv(w, '%s-%s-%sT10:00Z' % (nxt[:4], nxt[4:6], nxt[6:])), capsys)
    assert rc == 3 and out.strip() == 'DAY_LATE %s unknown' % D


def test_extra_refill_wait_without_report(tmp_path, capsys):
    w = P.plant_world(tmp_path / 'w', D, {}, {}, {}, rc=3)
    (w['root'] / 'stage' / ('REFILL_REPORT_%s.json' % D)).unlink()
    rc, _out, _err = run(fill_argv(w), capsys)
    assert rc == 3 and 'zip of unknown not out' in (fdir(w) / ('WAIT_%s.txt' % D)).read_text()


def test_extra_refill_other_rc_passed(tmp_path, capsys):
    w = P.plant_world(tmp_path / 'w', D, {}, {}, {}, rc=5, last_line='REFILL broke here')
    rc, _out, err = run(fill_argv(w), capsys)
    assert rc == 5 and err.strip() == 'feed_refill exit 5: REFILL broke here'
    assert not fdir(w).exists()


def test_extra_part_sha_refused(tmp_path, capsys):
    w = P.main_world(tmp_path / 'w')
    report = w['root'] / 'stage' / ('REFILL_REPORT_%s.json' % D)
    data = json.loads(report.read_text())
    data['parts'][0][1] = '0123456789abcdef'
    report.write_text(json.dumps(data))
    rc, _out, err = run(fill_argv(w), capsys)
    assert rc == 3 and err.startswith('REFUSED: feed_refill part ') and ' sha16 ' in err
    assert not fdir(w).exists()


def test_extra_missing_sealed_hour_refused(tmp_path, capsys):
    w = P.plant_world(tmp_path / 'w', D, {}, {}, {})
    (w['feed'] / 'sealed' / ('day=' + D) / 'trade' / 'hour=05.parquet').unlink()
    rc, _out, err = run(fill_argv(w), capsys)
    assert rc == 3 and err.startswith('REFUSED: sealed trade hour missing: ') and 'hour=05.parquet' in err


def test_extra_missing_zip_waits(tmp_path, capsys):
    w = P.main_world(tmp_path / 'w', drop_zip='ETHUSDT')
    rc, _out, _err = run(fill_argv(w, '2026-11-17T02:00Z'), capsys)
    assert rc == 3
    assert (fdir(w) / ('WAIT_%s.txt' % D)).read_text() == (
        'WAIT %s: Binance trades zip of ETHUSDT not out at 2026-11-17T02:00Z\n' % D)
    assert not (fdir(w) / ('FILLED_%s.ok' % D)).exists()
