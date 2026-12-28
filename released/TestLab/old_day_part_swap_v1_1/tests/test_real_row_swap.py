"""Real tests of old_day_part_swap_v1_1 (tester, 15 Dec 2026): the tool on the real rebuild roots
(${DATA_DRIVE}/judge_scratch/drt_row/root_D, the real sample's store) and the live stores, read only.

Only --dry runs that must refuse (ARCHITECTURE.md section 15: real tests run --dry or refusals and never write into the
live stores). On 15 Dec 2026 the roots exist up to root_20261210 while the live lab ends at a later built day, so a row
ending at 20261210 must be REFUSED with the words of example 2. The newest built day is recounted here by separate code
(the highest day=D in lab_days with BUILT_D.ok). The out, old and hourly lock paths are scratch; --second-names is an
empty scratch folder and --pack-maker a do-nothing script, because a refused dry run reaches neither.
"""
import os
from pathlib import Path

import pyarrow.parquet as pq
from helpers_rs import call_tool

ROW_DIR = Path('${DATA_DRIVE}/judge_scratch/drt_row')
LAB = Path('${HOME_DIR}/volat_store/lab_days')
WORK = Path('${DATA_DRIVE}/judge_scratch/work_P1')
BUILT = Path('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built')
FEED_UNION = Path('${DATA_DRIVE}/feed_union_y26')
YEAR = Path('${DATA_DRIVE}/volat_year_20250910')
RELEASE = Path('${HOME_DIR}/volat_release')
WINDOWS_TAIL = ('tree', 'team', 'LAYERS', 'scripts', 'raw_v2', 'STREAM_WINDOWS_V2.tsv')


def stream_windows():
    """the nightly's STREAM_WINDOWS_V2.tsv in the layer0 install, found at run time"""
    found = sorted(RELEASE.glob('layer0/current/' + '/'.join(WINDOWS_TAIL)))
    found += sorted(RELEASE.glob('*/layer0/current/' + '/'.join(WINDOWS_TAIL)))
    assert found, 'no STREAM_WINDOWS_V2.tsv under %s' % RELEASE
    return found[0]


def newest_built_day():
    """recount: the highest day=D in the live lab_days that has BUILT_D.ok"""
    days = [p.name[4:] for p in LAB.iterdir() if p.name.startswith('day=') and len(p.name) == 12]
    return max(d for d in days if (BUILT / ('BUILT_%s.ok' % d)).is_file())


def day_state(day):
    """names and mtimes of the live day folder's entries (cheap proof that nothing changed)"""
    d = LAB / ('day=%s' % day)
    return sorted((p.name, p.lstat().st_mtime_ns) for p in d.iterdir())


def run_real(tmp_path, days):
    """a --dry run of a row of real days from their real roots; returns (exit code, receipt rows)"""
    row = tmp_path / 'ROW.tsv'
    row.write_text(''.join('%s\t%s\n' % (d, ROW_DIR / ('root_%s' % d)) for d in days))
    verdicts = tmp_path / 'VERDICTS.tsv'
    verdicts.write_text(''.join('%s\tACCEPTED\n' % d for d in days))
    wl = tmp_path / 'wl_feedday'
    wl.mkdir()
    maker = tmp_path / 'pack_maker.py'
    maker.write_text('"""does nothing"""\n')
    out = tmp_path / 'RECEIPT.parquet'
    hourly = tmp_path / '.hourly_move.lock'
    argv = ['--row', str(row), '--verdicts', str(verdicts), '--old', str(tmp_path / 'old'), '--lab-days', str(LAB),
            '--work', str(WORK), '--built', str(BUILT), '--feed-union', str(FEED_UNION), '--year-root', str(YEAR),
            '--stream-windows', str(stream_windows()), '--second-names', str(wl), '--pack-maker', str(maker),
            '--hourly-lock', str(hourly), '--dry', '--out', str(out)]
    rc = call_tool(argv)
    assert not hourly.exists()
    return rc, pq.ParquetFile(out).read().to_pylist()


def test_real_one_day_row_before_newest_built_day_refused(tmp_path):
    """F1, example 2 on real data: the row [20261210] from root_20261210 ends before the newest built day"""
    newest = newest_built_day()
    assert newest > '20261210'
    before = day_state('20261210')
    rc, rows = run_real(tmp_path, ['20261210'])
    assert rc == 2
    refused = [r for r in rows if r['verdict'] == 'REFUSED']
    assert [r['day'] for r in refused] == ['20261210']
    assert 'the row ends at 20261210, the newest built day is %s' % newest in refused[0]['reason']
    assert not [r for r in rows if r['verdict'] in ('SWAPPED', 'PLANNED')]
    assert day_state('20261210') == before


def test_real_day_edge_row_across_month_end_is_no_gap(tmp_path):
    """the day edge on real days: 20261130 and 20261201 are consecutive UTC days (the month ends between them), so
    the row has no gap; it is REFUSED only because it ends before the newest built day, one row per day"""
    newest = newest_built_day()
    before = [day_state(d) for d in ('20261130', '20261201')]
    rc, rows = run_real(tmp_path, ['20261130', '20261201'])
    assert rc == 2
    refused = [r for r in rows if r['verdict'] == 'REFUSED']
    assert sorted(r['day'] for r in refused) == ['20261130', '20261201']
    for r in refused:
        assert 'the row ends at 20261201, the newest built day is %s' % newest in r['reason']
        assert 'gap' not in r['reason'].lower()
    assert [day_state(d) for d in ('20261130', '20261201')] == before
    assert os.path.isdir(ROW_DIR / 'root_20261130' / 'lab_days' / 'day=20261130')
