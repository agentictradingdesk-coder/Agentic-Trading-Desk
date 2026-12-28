"""The tool on the real stores: the proof hours of ruling 3 with their two small streams (the five streams are the judge's, V1).

Every run writes into its own empty folders under tmp_path. The live parts of these hours have left the Mac; their tars are in PROOF."""
import time
from pathlib import Path

import faa_world as W
import feed_avail_from_archive as tool
import pyarrow.parquet as pq

assert tool
REAL_ROOT = Path('${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2')
HELD = Path('${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/avail_rescue_20261212')
PROOF = Path('${DATA_DRIVE}/research/current/feed_avail_tar_proof_20261212')
STORE = Path('${DATA_DRIVE}/research/current/feed_avail')                             # real_sample: day=20261212 of it
SMALL = ['openInterest', 'forceOrder']


def real_run(folder, hour, held=False, streams=None):
    """(rows of AVAIL.tsv, rows of RUNS, out folder, what was printed)"""
    folder.mkdir()
    w = W.World.__new__(W.World)
    w.tmp, w.out, w.work, w.streams = folder, folder / 'out', folder / 'work', streams or SMALL
    w.root, w.tars, w.held = REAL_ROOT, PROOF, HELD
    code, said = W.call(w.argv(hours=[hour], held=held))
    assert code == 0, said
    return w, said


def test_real_hour_03_from_its_tar_equals_the_stored_side_files(tmp_path):
    """ruling 3 part A: the side files have the sha16 AVAIL.tsv already holds; made within the 1200 s of ruling 1 point 4"""
    stored = {}
    for line in (STORE / 'day=20261212/AVAIL.tsv').read_text().splitlines()[1:]:
        c = dict(zip(W.HEAD, line.split('\t'), strict=True))
        if c['hour'] == '2026121203' and c['file'] != '-':
            stored[c['stream']] = c
    begin = time.monotonic()
    w, said = real_run(tmp_path / 'a', '2026121203')
    assert time.monotonic() - begin < 1200
    rows = w.data_rows('2026121203')
    assert [r['stream'] for r in rows] == SMALL, said
    for r in rows:
        want = stored[r['stream']]
        for column in ('file', 'sha16', 'rows', 'keys_signed', 'keys_avail', 'keys_missing', 'keys_extra', 'signed_file', 'signed_sha16'):
            assert r[column] == want[column], (r['stream'], column)
    assert {(r['source'], r['result'], r['parts_unchecked']) for r in w.runs()} == {('tar', 'DONE', 0)}


def test_real_hour_14_held_and_tar_are_the_same(tmp_path):
    """ruling 1 point 3 and ruling 3 part A: two sources, every byte and every column but the write time equal"""
    one, _ = real_run(tmp_path / 'a', '2026121214', held=True)
    two, _ = real_run(tmp_path / 'b', '2026121214')
    assert {r['source'] for r in one.runs()} == {'held'} and {r['source'] for r in two.runs()} == {'tar'}
    rows = [[{k: v for k, v in r.items() if k != 'written_utc'} for r in w.data_rows()] for w in (one, two)]
    assert rows[0] == rows[1] and len([r for r in rows[0] if r['kind'] == 'main']) == 2
    for r in rows[0]:
        assert (one.out / r['file']).read_bytes() == (two.out / r['file']).read_bytes()
        assert (r['keys_missing'], r['keys_extra']) == ('0', '0')


def test_real_sample_schema_is_what_the_tool_writes(tmp_path):
    """the real_sample side file: same columns and types as a side file the tool makes"""
    w, said = real_run(tmp_path / 'a', '2026121203', streams=['openInterest'])
    rows = w.data_rows()
    assert len(rows) == 1, said
    real = pq.ParquetFile(STORE / 'day=20261212/openInterest/hour=00.avail.parquet').schema_arrow
    assert w.side(rows[0]).schema.equals(real)


def test_real_day_edge_hour_00_belongs_to_the_day_in_its_name(tmp_path):
    """hour 00 of 12 Dec needs hour 23 of 11 Dec. Their tars are not in PROOF but later ones are: RED, one row per stream, in the day of the 12th"""
    w, said = real_run(tmp_path / 'a', '2026121200')
    assert [r for r in w.rows('20261211') if r['hour'] == '2026121200'] == []
    rows = w.rows('20261212')
    assert [(r['stream'], r['hour'], r['file']) for r in rows if r['kind'] == 'main'] == [(s, '2026121200', '-') for s in SMALL]
    assert all(r['written_utc'].endswith('NO_LIVE_PARTS') for r in rows)
    assert [line for line in said.splitlines() if line.startswith('RED')]
