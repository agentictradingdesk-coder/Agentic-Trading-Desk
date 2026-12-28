"""T3 extra tests of old_day_part_swap_v1_1 (tester, 15 Dec 2026, after the ruling 9 dispute): the six planted faults
that survived the reopened T3, each pinned by the receipt field the contract names.
"""
from pathlib import Path
from types import SimpleNamespace

import pyarrow as pa
import pyarrow.parquet as pq
import row_swap
import rs_after
import rs_plan
import rs_read

D = '20230103'
NAME = 'trades_BTCUSDT_2023-01-03.csv.gz'


def test_extra_busy_lock_defaults_to_an_empty_list():
    """F12 locks: with no --busy-lock the call holds an empty list of busy locks, never None"""
    argv = []
    for name in ('--row', '--verdicts', '--old', '--lab-days', '--work', '--built', '--feed-union', '--year-root',
                 '--stream-windows', '--second-names', '--pack-maker', '--hourly-lock', '--out'):
        argv += [name, 'x']
    assert row_swap.parse_args(argv).busy_lock == []


def test_extra_after_check_failure_text(tmp_path, monkeypatch):
    """F13 ruling 7 d2e: a failed check of M after the make names 'year ready check of M after the make rc N: tsv'"""
    def fake_call(_ctx, verb, _day, tag):
        """make passes, every check returns rc 3"""
        return (0, tmp_path / 'make.tsv') if verb == 'make' else (3, tmp_path / (tag + '.tsv'))
    monkeypatch.setattr(rs_after, 'ready_call', fake_call)
    monkeypatch.setattr(rs_after, 'ready_missing_new', lambda *_a: [])
    ctx = SimpleNamespace(days=[D], args=SimpleNamespace(year_root=str(tmp_path)), items=[])
    rs_after.ready_after(ctx)
    want = 'year ready check of %s after the make rc 3: %s' % (D, tmp_path / ('after_check_' + D + '.tsv'))
    assert ctx.items[1].check == want


def test_extra_root_part_row_carries_its_bytes(tmp_path):
    """F4, F6: the lab_part row of a root part carries the part's bytes (index.json 5 + data 7 = 12)"""
    root = tmp_path / 'root'
    part = root / 'lab_days' / ('day=%s' % D) / 'X1.ALPHA'
    part.mkdir(parents=True)
    (part / 'index.json').write_bytes(b'abcde')
    (part / 'data.bin').write_bytes(b'1234567')
    ctx = rs_plan.Ctx(SimpleNamespace(work=str(tmp_path / 'work')), 's')
    ctx.roots, ctx.real, ctx.links = {D: root}, {D: tmp_path / 'live'}, {}
    rs_plan.check_root(ctx, D)
    rows = [it for it in ctx.items if it.place == 'lab_part']
    assert len(rows) == 1
    assert rows[0].size == 12
    assert rows[0].dst == tmp_path / 'live' / 'X1.ALPHA'


def test_extra_left_as_stored_row_link_and_note(tmp_path):
    """ruling 6 decision 2: a part left as stored has link '' when the day has none, and the note names COMPARE_D.tsv"""
    pdir = tmp_path / 'X1.BETA'
    pdir.mkdir()
    (pdir / 'index.json').write_bytes(b'{}')
    ctx = rs_plan.Ctx(SimpleNamespace(), 's')
    ctx.links = {}
    rs_plan.left_as_stored(ctx, D, pdir, 'does not list it')
    it = ctx.items[-1]
    assert it.link == ''
    assert it.note == 'live part X1.BETA left as stored: the root COMPARE_%s.tsv does not list it' % D
    assert it.verdict == 'LEFT_AS_STORED'


def test_extra_build_raw_row_rel(tmp_path):
    """F8: a swapped feed file with a build_raw copy adds a build_raw row whose rel is build_raw/<venue>/<name>"""
    root = tmp_path / 'root'
    src = root / 'fu' / 'binance' / NAME
    src.parent.mkdir(parents=True)
    src.write_bytes(b'new feed')
    raw = tmp_path / 'year' / 'build_raw' / 'binance' / NAME
    raw.parent.mkdir(parents=True)
    raw.write_bytes(b'old feed')
    row = {'row_kind': 'input', 'exchange': 'binance', 'kind': 'trades', 'symbol': 'BTCUSDT',
           'file_day': '2023-01-03', 'source_root': '', 'sha256': 'f' * 64, 'bytes': 8}
    schema = pa.schema([(c, pa.int64() if c == 'bytes' else pa.string()) for c in rs_read.RECEIPT_COLUMNS])
    pq.write_table(pa.Table.from_pylist([row], schema=schema), root / 'RECEIPT.parquet')
    win = tmp_path / 'W.tsv'
    win.write_text('venue\tstream\theld_back\nbinance\ttrades\t2\n')
    args = SimpleNamespace(feed_union=str(tmp_path / 'fu'), year_root=str(tmp_path / 'year'), stream_windows=str(win))
    ctx = rs_plan.Ctx(args, 's')
    ctx.days, ctx.roots = [D], {D: root}
    assert rs_plan.pick_feed_files(ctx) == {D}
    raws = [it for it in ctx.items if it.place == 'build_raw']
    assert len(raws) == 1
    assert raws[0].rel == 'build_raw/binance/' + NAME
    assert Path(raws[0].dst) == raw
