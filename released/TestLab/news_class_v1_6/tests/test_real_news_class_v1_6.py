"""news_class_v1_6 T2 real tests (TESTER, 9 Dec 2026): the real sealed history store and real re-made days.

Sources: ASK.md (Examples 1-3 and their facts table, Correction, Accepted when), ruling testlab/rulings/news_class_v1_6_2.md
(points 4, 5, 7, 8), answers.toml (command, claims, real_days), ARCHITECTURE.md (F4, F5, 5.3, design Speed budget, Generic).
Rosters: every stored history receipt (NEWS_CLASS_HISTORY/receipts/HISTORY_RUN_*.json) says first_roster_used_before 20261005,
and the roster_sha of day 20260217's rows (71e672da69e1c8ee) is the sha16 of the release's tests/fixtures/roster/ROSTER_20261005.csv:
the sealed days were made with a rosters folder whose first roster is ROSTER_20261005. The tests copy that one real file into a
scratch rosters folder so V1_5's roster_in_force picks it for every history day, as it did.
V1_5's history run stops a day inside 23:20-00:15 UTC (history_run_v1.py l.47-49): these tests are run outside that window.
"""
import calendar
import csv
import hashlib
import io
import json
import os
import random
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import pyarrow.csv as pacsv
import pytest

HIST = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY'
CLS = 'class_r805d1aa7_cdc523713'
HOME15 = '${HOME_DIR}/volat_release/Live/news_class/LIVE_NEWS_CLASS_V1_5'
PACKS = '${HOME_DIR}/volat_store/news_class_v1/packs/news_v4'
FOR_ROOT = '${HOME_DIR}/volat_store/news_class_v1/frozen_root/volat-agent/forensics'
COLS = ['item_id', 'row', 'coin', 'stream', 'kind', 'level', 'rule', 'match', 'quality', 'cluster_id', 'n_sources', 'spread_min',
        'source', 'source_kind', 'family', 'trust', 'published_utc', 'known_at_utc', 'time_rule', 'first_poll_after_start', 'title',
        'url', 'rules_sha', 'roster_sha']
INT_COLS = ('row', 'kind', 'n_sources', 'published_utc', 'known_at_utc', 'first_poll_after_start')
# ASK.md Examples facts table and Correction (TESTLAB's counts, message 20261209T022857Z_labowner_5c371d)
BREAKING = {20251205: 52523, 20251227: 22756, 20260109: 50371, 20260209: 50715}
QUOTED = {20251107: 54366, 20251218: 52983, 20260223: 45072, 20260320: 47221}
CONTROL = (20260217, 49200, 'a4f30fa041280363')   # ASK Example 3
US = 1_000_000


def sealed(day, name):
    """a file of a sealed history day (read only)"""
    return os.path.join(HIST, 'sealed', 'day=%d' % day, CLS, name)


def manifest(path):
    """a MANIFEST.json as a dict"""
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def sha16_file(p):
    """V1_5 nc_l0_base.sha16_file l.45-47, written again: sha256 of the bytes, first 16 hex"""
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def all_days():
    """the days of the sealed history store, as stored"""
    return sorted(int(n[4:]) for n in os.listdir(os.path.join(HIST, 'sealed')) if n.startswith('day='))


def clean_days():
    """the 108 clean days: the store's 116 days less the 8 of ASK.md Data it reads"""
    return [d for d in all_days() if d not in BREAKING and d not in QUOTED]


def seeded_clean_day():
    """design Generic: one clean day not in the examples, picked with a fixed seed"""
    return random.Random(20261209).choice([d for d in clean_days() if d != CONTROL[0]])


def read_rows(path):
    """the rows of a class.csv that reads whole: INT_COLS int (non-str values), every other value the text as stored"""
    out = []
    with open(path, encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            for c in INT_COLS:
                r[c] = int(r[c])
            out.append(r)
    return out


def python_rows(path):
    """(header, data rows) as Python's csv reads them"""
    with open(path, encoding='utf-8', newline='') as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def pyarrow_rows(path, newlines):
    """the rows pyarrow reads, every column as text (it raises on a row of the wrong column count)"""
    opts = pacsv.ConvertOptions(column_types={c: 'string' for c in COLS}, strings_can_be_null=False, include_columns=COLS)
    with pacsv.open_csv(path, parse_options=pacsv.ParseOptions(newlines_in_values=newlines), convert_options=opts) as rd:
        return rd.read_all().num_rows


def tool():
    """the tool module (imported here, so a missing src fails the test, not the collection of the other tests)"""
    import news_class_v1_6
    return news_class_v1_6


# ---- the writer on every sealed day -----------------------------------------------------------------------------------------

def test_real_writer_keeps_all_108_clean_days(tmp_path):
    """ruling 2 point 4, ASK Example 3: each of the 108 clean days, its stored rows written by V1_6's write_table, gives the
    class_csv_sha16 of its MANIFEST.json (day 20260217: a4f30fa041280363, 49200 rows)"""
    days = clean_days()
    assert len(days) == 108 and CONTROL[0] in days
    w = tool().write_table
    bad = []
    for d in days:
        m = manifest(sealed(d, 'MANIFEST.json'))
        rows = read_rows(sealed(d, 'class.csv'))
        p = str(tmp_path / 'class.csv')
        w(p, COLS, rows)
        if len(rows) != m['rows'] or sha16_file(p) != m['class_csv_sha16']:
            bad.append((d, len(rows), m['rows'], sha16_file(p), m['class_csv_sha16']))
        if d == CONTROL[0]:
            assert (len(rows), sha16_file(p)) == CONTROL[1:]
    assert not bad, bad


@pytest.mark.parametrize('day', sorted(QUOTED))
def test_real_writer_quoted_days(tmp_path, day):
    """ruling 2 point 5, ASK Correction: a quoted day's stored rows written by V1_6 read whole (csv rows = MANIFEST rows, 24 columns,
    pyarrow the same), each '\\r' of a title now one space, every other value unchanged"""
    m = manifest(sealed(day, 'MANIFEST.json'))
    assert m['rows'] == QUOTED[day]
    rows = read_rows(sealed(day, 'class.csv'))
    assert len(rows) == QUOTED[day]
    p = str(tmp_path / 'class.csv')
    tool().write_table(p, COLS, rows)
    head, back = python_rows(p)
    assert head == COLS and len(back) == QUOTED[day] and all(len(b) == 24 for b in back)
    changed = 0
    for b, r in zip(back, rows):
        want = [str(r[c]).replace('\r', ' ').replace('\n', ' ') for c in COLS]
        assert b == want
        changed += b != [str(r[c]) for c in COLS]
    assert changed >= 1
    for nl in (False, True):
        assert pyarrow_rows(p, nl) == QUOTED[day]


# ---- days re-made by the tool's one command ----------------------------------------------------------------------------------

def remake(src, base, rosters, day):
    """the answers.toml command for one day (--workers 1), waited for; (day, exit code, out folder), its output in log_<day>.txt"""
    out = os.path.join(base, 'out_%d' % day)
    cmd = [sys.executable, '-B', src, '--code', os.path.join(HOME15, 'code'), '--first', str(day), '--last', str(day),
           '--out', out, '--packs', PACKS, '--for-root', FOR_ROOT, '--rosters', rosters, '--calendar', 'V3', '--workers', '1']
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800, check=False)
    with open(os.path.join(base, 'log_%d.txt' % day), 'w', encoding='utf-8') as f:
        f.write(r.stdout + r.stderr)
    return day, r.returncode, out


def run_days(base, rosters, days):
    """re-make each day in its own OUT folder, at most 4 at a time (N4); {day: (exit code, out folder)} and the wall seconds"""
    src = tool().__file__
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=4) as ex:
        got = list(ex.map(lambda d: remake(src, base, rosters, d), days))
    return {d: (rc, out) for d, rc, out in got}, time.perf_counter() - t0


@pytest.fixture(scope='module')
def remade(tmp_path_factory):
    """the 4 breaking days and day 20260217 (timed together), then the seeded clean day, re-made in scratch"""
    base = str(tmp_path_factory.mktemp('remake'))
    ros = os.path.join(base, 'rosters')
    os.makedirs(ros)
    shutil.copy2(os.path.join(HOME15, 'tests', 'fixtures', 'roster', 'ROSTER_20261005.csv'), ros)
    res, secs = run_days(base, ros, list(BREAKING) + [CONTROL[0]])
    res2, _ = run_days(base, ros, [seeded_clean_day()])
    res.update(res2)
    return dict(base=base, res=res, seconds=secs)


def made(remade, day, name):
    """a file the tool wrote for a re-made day (asserting exit 0 first)"""
    rc, out = remade['res'][day]
    with open(os.path.join(remade['base'], 'log_%d.txt' % day), encoding='utf-8') as f:
        log = f.read()
    assert rc == 0, log[-2000:]
    return os.path.join(out, 'sealed', 'day=%d' % day, CLS, name)


@pytest.mark.parametrize('day', sorted(BREAKING))
def test_real_breaking_day_reads_whole(remade, day):
    """ASK Examples 1-2, Accepted when: a breaking day re-made gives Python csv rows = MANIFEST rows (52,523; 22,756; 50,371; 50,715),
    every row 24 columns, pyarrow reads it whole (newlines_in_values False and True), no CR left"""
    p = made(remade, day, 'class.csv')
    m = manifest(made(remade, day, 'MANIFEST.json'))
    assert m['rows'] == BREAKING[day] and m['class_csv_sha16'] == sha16_file(p)
    head, back = python_rows(p)
    assert head == COLS and len(back) == BREAKING[day] and all(len(b) == 24 for b in back)
    for nl in (False, True):
        assert pyarrow_rows(p, nl) == BREAKING[day]
    with open(p, 'rb') as f:
        assert b'\r' not in f.read()


@pytest.mark.parametrize('day', sorted(BREAKING))
def test_real_breaking_day_only_cr_changed(remade, day):
    """ruling 2 points 1, 4 and 7 (classifier unchanged): the re-made file is the stored V1_5 file with each '\\r' one space,
    byte for byte (the stored '\\r' sits unquoted in a title, ASK Correction), so every other column equals V1_5 row for row"""
    with open(made(remade, day, 'class.csv'), 'rb') as f:
        new = f.read()
    with open(sealed(day, 'class.csv'), 'rb') as f:
        old = f.read()
    assert old.count(b'\r') >= 1
    assert new == old.replace(b'\r', b' ')


def test_real_control_day_20260217(remade):
    """ASK Example 3, ruling 2 point 4: day 20260217 re-made is byte-identical to V1_5: class_csv_sha16 a4f30fa041280363, 49,200 rows"""
    p = made(remade, CONTROL[0], 'class.csv')
    m = manifest(made(remade, CONTROL[0], 'MANIFEST.json'))
    assert (m['rows'], m['class_csv_sha16'], sha16_file(p)) == (CONTROL[1], CONTROL[2], CONTROL[2])
    with open(p, 'rb') as f, open(sealed(CONTROL[0], 'class.csv'), 'rb') as g:
        assert f.read() == g.read()


def test_real_seeded_clean_day(remade):
    """design Generic, ruling 2 point 4: the seeded clean day re-made keeps the rows and class_csv_sha16 of its stored MANIFEST.json"""
    d = seeded_clean_day()
    want = manifest(sealed(d, 'MANIFEST.json'))
    m = manifest(made(remade, d, 'MANIFEST.json'))
    assert (m['rows'], m['class_csv_sha16']) == (want['rows'], want['class_csv_sha16'])
    assert sha16_file(made(remade, d, 'class.csv')) == want['class_csv_sha16']


@pytest.mark.parametrize('day', [CONTROL[0], 20251205])
def test_real_day_edge(remade, day):
    """ARCHITECTURE 5.3, answers.toml real_days: a history day D holds the rows known in [d0, d0 + 86400 s) on known_at_utc
    (integer microseconds UTC), as V1_5 cuts it: every re-made row inside it, the same rows as stored, and rows near both edges"""
    rows = read_rows(made(remade, day, 'class.csv'))
    d0 = calendar.timegm(time.strptime(str(day), '%Y%m%d'))
    k = [r['known_at_utc'] for r in rows]
    assert all(d0 * US <= x < (d0 + 86400) * US for x in k)
    assert min(k) < (d0 + 3600) * US and max(k) >= (d0 + 82800) * US
    with open(sealed(day, 'class.csv'), 'rb') as f:
        old = f.read().replace(b'\r', b' ').decode('utf-8')
    stored = [r['item_id'] for r in csv.DictReader(io.StringIO(old, newline=''))]
    assert [r['item_id'] for r in rows] == stored


def test_real_receipt_and_place(remade):
    """F4, ruling 2 point 8, answers.toml receipt_fields: the history receipt at OUT/receipts/HISTORY_RUN_D_D_<class>.json says
    the day MADE with MANIFEST rows and first_roster_used_before 20261005, as the stored receipts do; the output sits only under
    OUT/sealed/day=D/<class name>/ and OUT/receipts/"""
    for day in list(BREAKING) + [CONTROL[0]]:
        rc, out = remade['res'][day]
        assert rc == 0
        rp = os.path.join(out, 'receipts', 'HISTORY_RUN_%d_%d_%s.json' % (day, day, CLS))
        rec = manifest(rp)
        rows = manifest(made(remade, day, 'MANIFEST.json'))['rows']
        assert rec['first_roster_used_before'] == 20261005 and rec['class_name'] == CLS
        assert [list(x)[:3] for x in rec['per_day']] == [[day, 'MADE', rows]]
        assert sorted(os.listdir(out)) == ['receipts', 'sealed']
        assert sorted(os.listdir(os.path.join(out, 'sealed'))) == ['day=%d' % day]
        assert sorted(os.listdir(os.path.dirname(made(remade, day, 'class.csv')))) == ['MANIFEST.json', 'class.csv']


def test_real_speed_five_days(remade):
    """design Speed budget, ARCHITECTURE N1: the 4 breaking days plus one clean day (20260217) re-made in under 300 s"""
    assert remade['seconds'] < 300, remade['seconds']
