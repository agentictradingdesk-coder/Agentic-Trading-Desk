"""hl_book_merge on the real stores (the card's real_sample and ASK.md Examples 1 to 3, Accepted when, Speed budget).

Probed 23 Dec 2026 at T2 (ruling 1 confirmed): BTC 20251016 stored 601 known of 1440 (t 1760572860 to 1760659200), day file
1440 known, one minute both know with another spread at t 1760608860; day files known: ZEC 20251122 1439, ETH and BTC 20251117 1189.
"""
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import pytest

import helpers_hbm as H

NUM = '${DATA_DRIVE}/playground/ONE_PLACE/numbers'
PINS = ('${DATA_DRIVE}/playground/ONE_PLACE/editions/DIM7_BOOK_V0_9_1/'
        'params/HLBOOK_INPUTS_V1.json')
DAYSDIR = '${DATA_DRIVE}/judge_scratch/work_LAYERS/playground/hl_book_seller_20261205/days'
HLMIN = '${DATA_DRIVE}/judge_scratch/work_LAYERS/playground/hl_minute_20261110'
HLPINS = '${HOME_DIR}/volat_release/Strategy/dim7_book/DIM7_BOOK_V0_9/params/HLMIN_INPUTS_V7.tsv'
DAYS16 = ['20251016', '20251017', '20251018', '20251019', '20251020', '20251021', '20251022', '20251117', '20251118',
          '20251119', '20251120', '20251121', '20251122', '20251123', '20251124', '20251125']
COINS = ['BTC', 'ETH', 'SOL', 'ZEC']


def real_args(out, coins, days):
    """The card's command for the given coins and days, out in a test folder."""
    return {'--stored-dir': NUM, '--stored-pins': PINS, '--days-dir': DAYSDIR, '--coins': ','.join(coins),
            '--hlmin-dir': HLMIN, '--hlmin-pins': HLPINS, '--hlmin-coins': 'HYPE', '--days': ','.join(days),
            '--out': str(out)}


def run_real(out, coins, days):
    """Run and time the tool on the real stores."""
    t0 = time.perf_counter()
    rc, so, se = H.run_tool(real_args(out, coins, days))
    return {'rc': rc, 'so': so, 'se': se, 'took': time.perf_counter() - t0, 'out': Path(out)}


@pytest.fixture(scope='module')
def ex2(tmp_path_factory):
    """Example 2: BTC, day 20251016."""
    return run_real(tmp_path_factory.mktemp('ex2') / 'out', ['BTC'], ['20251016'])


@pytest.fixture(scope='module')
def ex1(tmp_path_factory):
    """Example 1: BTC, day 20251017."""
    return run_real(tmp_path_factory.mktemp('ex1') / 'out', ['BTC'], ['20251017'])


@pytest.fixture(scope='module')
def full(tmp_path_factory):
    """The card's run: four coins, HYPE, the 16 days."""
    return run_real(tmp_path_factory.mktemp('full') / 'out', COINS, DAYS16)


def test_real_example_2_btc_20251016(ex2):
    """Example 2 and ruling 1: rows 1440, known_before 601, known_day_file 1440, rows_from_day_file 839, rows_equal_stored 601."""
    assert ex2['rc'] == 0, ex2['se']
    r = H.receipt_row(H.read_receipt(ex2['out']), 'BTC', '20251016')
    assert r['file'] == 'HLBOOK_BTC.parquet'
    assert (r['rows'], r['known_before'], r['known_day_file'], r['known_after']) == (1440, 601, 1440, 1440)
    assert (r['rows_from_day_file'], r['rows_equal_stored'], r['verdict']) == (839, 601, 'OK')


def test_real_example_2_conflict_minute_keeps_stored(ex2):
    """Example 2: the one minute both know with another spread (t 1760608860) keeps the stored row, whole."""
    st, sv = H.read_cols(Path(NUM) / 'HLBOOK_BTC.parquet')
    nt, nv = H.read_cols(ex2['out'] / 'HLBOOK_BTC.parquet')
    i = H.index_of(1760608860)
    assert int(st[i]) == 1760608860 and int(nt[i]) == 1760608860
    assert H.same_rows(nv[:, i:i + 1], sv[:, i:i + 1]).all()


def test_real_day_edge_midnight(ex2):
    """The guard's day edge: the minute ending 17 Oct 00:00 (t 1760659200) belongs to 16 Oct and follows the rule there;
    the minute ending 16 Oct 00:00 (t 1760572800) belongs to 15 Oct and stays the stored row."""
    _, sv = H.read_cols(Path(NUM) / 'HLBOOK_BTC.parquet')
    _, nv = H.read_cols(ex2['out'] / 'HLBOOK_BTC.parquet')
    _, dv = H.read_cols(Path(DAYSDIR) / 'HLBOOK_BTC_20251016.parquet')
    i = H.index_of(1760659200)
    src = sv[:, i:i + 1] if H.known_vec(sv[:, i:i + 1])[0] else dv[:, 1439:1440]
    assert H.same_rows(nv[:, i:i + 1], src).all()
    j = H.index_of(1760572800)
    assert H.same_rows(nv[:, j:j + 1], sv[:, j:j + 1]).all()


def test_real_recount_btc_20251016(ex2):
    """Accepted when: a separate count by other code gives the receipt numbers, and the rows follow the rule."""
    _, sv = H.read_cols(Path(NUM) / 'HLBOOK_BTC.parquet')
    _, nv = H.read_cols(ex2['out'] / 'HLBOOK_BTC.parquet')
    _, dv = H.read_cols(Path(DAYSDIR) / 'HLBOOK_BTC_20251016.parquet')
    counts, expect = H.recount_book(sv, {'20251016': dv}, ['20251016'], nv)
    r = H.receipt_row(H.read_receipt(ex2['out']), 'BTC', '20251016')
    assert {k: r[k] for k in counts['20251016']} == counts['20251016']
    assert H.same_rows(nv, expect).all()


def test_real_example_1_btc_20251017(ex1):
    """Example 1: known_before 0, all 1440 from the day file; ALL_OTHER rows 378720 all equal; 380,160 rows."""
    assert ex1['rc'] == 0, ex1['se']
    rows = H.read_receipt(ex1['out'])
    r = H.receipt_row(rows, 'BTC', '20251017')
    assert (r['rows'], r['known_before'], r['known_day_file'], r['known_after']) == (1440, 0, 1440, 1440)
    assert (r['rows_from_day_file'], r['rows_equal_stored'], r['verdict']) == (1440, 0, 'OK')
    o = H.receipt_row(rows, 'BTC', 'ALL_OTHER')
    assert (o['rows'], o['rows_equal_stored'], o['verdict']) == (378720, 378720, 'OK')
    assert pq.ParquetFile(ex1['out'] / 'HLBOOK_BTC.parquet').metadata.num_rows == 380160


def test_real_example_3_existing_folder_refused(tmp_path):
    """Example 3: out = ${DATA_DRIVE}/words_days/HLBOOK, which exists: refused, exit 2, nothing written there."""
    hb = Path('${DATA_DRIVE}/words_days/HLBOOK')
    before = sorted((p.name, p.stat().st_size, p.stat().st_mtime_ns) for p in hb.iterdir())
    rc, _, se = H.run_tool(real_args(hb, ['BTC'], ['20251016']))
    assert rc == 2
    assert 'exist' in se.lower()
    assert sorted((p.name, p.stat().st_size, p.stat().st_mtime_ns) for p in hb.iterdir()) == before


def test_real_accepted_known_after(full):
    """Accepted when: known_after per day at least 1440 (ZEC 22 Nov 1439), 17 Nov at least 1189; verdicts OK."""
    assert full['rc'] == 0, full['se']
    rows = H.read_receipt(full['out'])
    for c in COINS:
        for d in DAYS16:
            r = H.receipt_row(rows, c, d)
            need = 1189 if d == '20251117' else (1439 if (c, d) == ('ZEC', '20251122') else 1440)
            assert r['known_after'] >= need, (c, d, r)
            assert r['known_after'] >= r['known_before'] and r['verdict'] == 'OK', (c, d, r)
        o = H.receipt_row(rows, c, 'ALL_OTHER')
        assert o['rows'] == 380160 - 16 * 1440 and o['rows_equal_stored'] == o['rows'] and o['verdict'] == 'OK'


def test_real_accepted_rows_and_outside_equal(full):
    """Accepted when: four new books of 380,160 rows, the stored schema, every row outside the 16 days equal to the stored."""
    inside = np.zeros(H.NROWS, bool)
    for d in DAYS16:
        r0 = H.index_of(H.day_ts(d)[0])
        inside[r0:r0 + 1440] = True
    for c in COINS:
        old = pq.ParquetFile(Path(NUM) / ('HLBOOK_%s.parquet' % c))
        new = pq.ParquetFile(full['out'] / ('HLBOOK_%s.parquet' % c))
        assert new.schema_arrow.remove_metadata().equals(old.schema_arrow.remove_metadata())
        assert new.metadata.num_rows == 380160
        _, sv = H.read_cols(Path(NUM) / ('HLBOOK_%s.parquet' % c))
        _, nv = H.read_cols(full['out'] / ('HLBOOK_%s.parquet' % c))
        assert H.same_rows(nv[:, ~inside], sv[:, ~inside]).all(), c


def test_real_recount_all_coins(full):
    """Accepted when: a separate count by other code gives the same receipt numbers, each coin and day; rows by the rule;
    ZEC 22 Nov's one unknown day-file minute keeps the stored row."""
    rows = H.read_receipt(full['out'])
    for c in COINS:
        _, sv = H.read_cols(Path(NUM) / ('HLBOOK_%s.parquet' % c))
        _, nv = H.read_cols(full['out'] / ('HLBOOK_%s.parquet' % c))
        dfs = {d: H.read_cols(Path(DAYSDIR) / ('HLBOOK_%s_%s.parquet' % (c, d)))[1] for d in DAYS16}
        counts, expect = H.recount_book(sv, dfs, DAYS16, nv)
        assert H.same_rows(nv, expect).all(), c
        for d in DAYS16:
            r = H.receipt_row(rows, c, d)
            assert {k: r[k] for k in counts[d]} == counts[d], (c, d)
    r = H.receipt_row(rows, 'ZEC', '20251122')
    assert r['known_day_file'] == 1439
    r = H.receipt_row(rows, 'ETH', '20251117')
    assert r['known_day_file'] == 1189


def test_real_accepted_pins(full):
    """Accepted when: PINS.json matches the new files' sha256, bytes, rows, first_t, last_t."""
    pins = json.loads((full['out'] / 'PINS.json').read_text())['files']
    for c in COINS:
        b = (full['out'] / ('HLBOOK_%s.parquet' % c)).read_bytes()
        e = pins['HLBOOK_%s.parquet' % c]
        assert e['sha256'] == hashlib.sha256(b).hexdigest() and e['bytes'] == len(b)
        assert (e['rows'], e['first_t'], e['last_t']) == (380160, 1757462460, 1780272000)


def test_real_accepted_hype(full):
    """Accepted when, HYPE: every pinned file outside the 16 days byte equal; known_after at least the day file's count
    (1440; 17 Nov 1333); HLMIN_INPUTS.tsv names every pinned HYPE file with the sha16 of the bytes written."""
    pins = [ln.split('\t')[0] for ln in Path(HLPINS).read_text().split('\n') if ln.startswith('HLMIN_HYPE_')]
    assert len(pins) == 273
    touched = set(DAYS16)
    got = {}
    for ln in (full['out'] / 'HLMIN' / 'HLMIN_INPUTS.tsv').read_text().split('\n')[1:]:
        if ln and not ln.startswith('#'):
            f, h = ln.split('\t')[:2]
            got[f] = h
    assert set(got) == set(pins)
    for f in pins:
        new = (full['out'] / 'HLMIN' / 'HYPE' / f).read_bytes()
        assert got[f] == hashlib.sha256(new).hexdigest()[:16], f
        if f[11:19] not in touched:
            assert new == (Path(HLMIN) / 'HYPE' / f).read_bytes(), f
    rows = H.read_receipt(full['out'])
    for d in DAYS16:
        r = H.receipt_row(rows, 'HYPE', d)
        assert r['known_after'] >= r['known_day_file'] and r['known_after'] >= (1333 if d == '20251117' else 1440), (d, r)


def test_real_stored_files_unchanged(full):
    """Not its job: the stored books still equal their pins after the run."""
    pins = json.loads(Path(PINS).read_text())['files']
    for c in COINS:
        b = (Path(NUM) / ('HLBOOK_%s.parquet' % c)).read_bytes()
        assert hashlib.sha256(b).hexdigest() == pins['HLBOOK_%s.parquet' % c]['sha256'], c


def test_speed_real_full_run(full):
    """N1, Speed budget: the full run (four coins, HYPE, 16 days) under 60 s."""
    assert full['rc'] == 0, full['se']
    assert full['took'] < 60.0, full['took']
