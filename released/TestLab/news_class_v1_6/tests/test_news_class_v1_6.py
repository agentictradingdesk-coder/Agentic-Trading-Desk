"""news_class_v1_6 T2 tests (TESTER, 9 Dec 2026): the writer that never lets '\r' or '\n' end a class.csv row.

Sources: ASK.md (Accepted when, Examples 1-3, Correction), decisions.toml / ruling testlab/rulings/news_class_v1_6_2.md
(points 1-8), answers.toml (command, claims), ARCHITECTURE.md (F1-F7, N1, N5; write_table keeps V1_5's signature, section 7.2).
The planted rows copy a real row of the sealed history store (day 20260217, a clean control day of ASK.md Example 3):
its 24 real columns, the INT_COLS as int, the rest text as V1_5 writes them (REAL DATA, ALWAYS).
"""
import csv
import json
import os
import re
import subprocess
import time

import pyarrow.csv as pacsv
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st


def ncv():
    """the tool module, imported when a test needs it (src/ is on the path by the keeper's conftest)"""
    import news_class_v1_6
    return news_class_v1_6

HIST = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY'
CLS = 'class_r805d1aa7_cdc523713'
CODE = '${HOME_DIR}/volat_release/Live/news_class/LIVE_NEWS_CLASS_V1_5/code'
PACKS = '${HOME_DIR}/volat_store/news_class_v1/packs/news_v4'
S_PYTHON ='/Library/Frameworks/Python.framework/Versions/3.11/bin/python3'   # news_class.sh l.36 via SETTINGS_MAC_MINI.env
# V1_5 nc_l0_base l.19-22
COLS = ['item_id', 'row', 'coin', 'stream', 'kind', 'level', 'rule', 'match', 'quality', 'cluster_id', 'n_sources', 'spread_min',
        'source', 'source_kind', 'family', 'trust', 'published_utc', 'known_at_utc', 'time_rule', 'first_poll_after_start', 'title',
        'url', 'rules_sha', 'roster_sha']
INT_COLS = ('row', 'kind', 'n_sources', 'published_utc', 'known_at_utc', 'first_poll_after_start')


def day_csv(day):
    """the sealed class.csv of a history day (read only)"""
    return os.path.join(HIST, 'sealed', 'day=%d' % day, CLS, 'class.csv')


def real_rows(day, n=None):
    """rows of a sealed day as V1_5 read_class_csv gives them (INT_COLS int, spread_min float or ''), first n"""
    out = []
    with open(day_csv(day), encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            for c in INT_COLS:
                r[c] = int(r[c])
            r['spread_min'] = '' if r['spread_min'] == '' else float(r['spread_min'])
            out.append(r)
            if n is not None and len(out) >= n:
                break
    return out


def v15_write_table(path, cols, rows, delimiter=','):
    """the reference: V1_5 nc_l4_store.write_table l.13-24 (csv.writer, lineterminator '\\n'), written again here"""
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=delimiter, lineterminator='\n')
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    return path


def spaced(v):
    """recount of the clean step by other code: every CR and LF one space (ruling 2 points 1-2)"""
    return re.sub('[\r\n]', ' ', v) if isinstance(v, str) else v


def planted(title, second=None, col='source'):
    """one real row of day 20260217 with a planted title and, if given, a planted second text column"""
    r = dict(real_rows(20260217, 1)[0])
    r['title'] = title
    if second is not None:
        r[col] = second
    return r


def read_back_python(path, delimiter):
    """the data rows Python's csv reads back"""
    with open(path, encoding='utf-8', newline='') as f:
        rows = list(csv.reader(f, delimiter=delimiter))
    return rows[0], rows[1:]


def read_back_pyarrow(path, delimiter, newlines):
    """the table pyarrow read_csv reads back, every column as text"""
    opts = pacsv.ConvertOptions(column_types={c: 'string' for c in COLS}, strings_can_be_null=False, include_columns=COLS)
    with pacsv.open_csv(path, parse_options=pacsv.ParseOptions(delimiter=delimiter, newlines_in_values=newlines),
                        convert_options=opts) as rd:
        return rd.read_all()


def run_main(argv):
    """the tool's main(argv) in this process: its exit code (0 / 2 / 3)"""
    try:
        rc = ncv().main(argv)
    except SystemExit as e:
        rc = e.code
    return 0 if rc is None else rc


def args(out, first='20260217', last=None, code=CODE, packs=None, rosters=None, workers='1'):
    """the command's arguments (answers.toml command). The packs default to a folder that does not exist, so a refusal the tool
    misses ends in exit 3 and never reads a day (R12) or writes a class.csv"""
    return ['--code', code, '--first', first, '--last', last or first, '--out', out,
            '--packs', packs or out.rstrip('/') + '_no_packs',
            '--for-root', '${HOME_DIR}/volat_store/news_class_v1/frozen_root/volat-agent/forensics',
            '--rosters', rosters or os.path.join(os.path.dirname(CODE), 'tests', 'fixtures', 'roster'),
            '--calendar', 'V3', '--workers', workers]


# ---- known answers -------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize('raw, want', [('a\rb', 'a b'), ('a\nb', 'a b'), ('a\r\nb', 'a  b'), ('\r', ' '), ('\n\n', '  '),
                                       ('Supreme Court approves Texas voting map\rand parents', 'Supreme Court approves Texas voting map and parents')])
def test_known_clean_value(raw, want):
    """F1, ruling 2 points 1-2: each CR and each LF one space, CR LF two spaces (ASK Example 1's title)"""
    assert ncv().clean_value(raw) == want


@pytest.mark.parametrize('v', [0, 52523, 1765000000000000, 1.5, None, b'a\rb'])
def test_known_non_str_untouched(v):
    """F2, ruling 2 point 3: a non-str value is returned unchanged, the same object"""
    assert ncv().clean_value(v) is v


def test_known_clean_str_same_object():
    """F2, design Steps 1: a str without CR or LF is returned as the same object"""
    s = ''.join(['nbcnews', '.com'])
    assert ncv().clean_value(s) is s


def test_known_clean_row():
    """F1-F2, ruling 2 point 3: every str value of a row cleaned, ints kept"""
    r = planted('a\rb', 'x\ny')
    out = ncv().clean_row([r[c] for c in COLS])
    assert out[COLS.index('title')] == 'a b' and out[COLS.index('source')] == 'x y'
    assert out[COLS.index('known_at_utc')] == r['known_at_utc'] and isinstance(out[COLS.index('row')], int)
    assert len(out) == 24


@pytest.mark.parametrize('delim', [',', '\t'])
@pytest.mark.parametrize('bad', ['\r', '\n', '\r\n'])
def test_known_round_trip_title(tmp_path, delim, bad):
    """ASK Accepted when, ruling 2 points 1-2: a planted title with CR, LF, CR LF, written with ',' and tab, reads back through
    Python's csv and pyarrow (newlines_in_values False and True) as one row of 24 columns, the char(s) as spaces"""
    p = str(tmp_path / 'class.csv')
    title = 'Supreme Court approves Texas voting map%sand parents against school iPads: Morning Rundown' % bad
    ncv().write_table(p, COLS, [planted(title)], delim)
    head, rows = read_back_python(p, delim)
    assert head == COLS and len(rows) == 1 and len(rows[0]) == 24
    assert rows[0][COLS.index('title')] == title.replace('\r', ' ').replace('\n', ' ')
    for nl in (False, True):
        t = read_back_pyarrow(p, delim, nl)
        assert t.num_rows == 1 and t.num_columns == 24
        assert t.column('title')[0].as_py() == spaced(title)


@pytest.mark.parametrize('delim', [',', '\t'])
@pytest.mark.parametrize('col', ['source', 'url', 'item_id'])
def test_known_round_trip_second_column(tmp_path, delim, col):
    """design Generic, ruling 2 point 3: CR and LF in a second text column, beside one in the title"""
    p = str(tmp_path / 'class.csv')
    ncv().write_table(p, COLS, [planted('t\r1', 'a\r\nb\nc\rd', col)], delim)
    _, rows = read_back_python(p, delim)
    assert len(rows) == 1 and len(rows[0]) == 24
    assert rows[0][COLS.index(col)] == 'a  b c d' and rows[0][COLS.index('title')] == 't 1'
    for nl in (False, True):
        t = read_back_pyarrow(p, delim, nl)
        assert t.num_rows == 1 and t.column(col)[0].as_py() == 'a  b c d'


def test_known_line_count(tmp_path):
    """ASK Output: one line per row: the file holds 1 + rows lines, each ending in '\\n', and no CR anywhere"""
    p = str(tmp_path / 'class.csv')
    rows = [planted('x\ry'), planted('x\ny'), planted('x\r\ny', 'q\rq'), planted('clean')]
    ncv().write_table(p, COLS, rows)
    with open(p, 'rb') as f:
        b = f.read()
    assert b.count(b'\n') == 5 and b'\r' not in b and b.endswith(b'\n')


# ---- planted inputs (refusals, F6-F7) -----------------------------------------------------------------------------------

def test_planted_day_after_cutoff_refused(tmp_path, capsys):
    """F6, R12: a day on or after 20260601 refused, exit 2, nothing written"""
    out = tmp_path / 'out'
    assert run_main(args(str(out), first='20260601')) == 2
    assert not out.exists() or not any(out.iterdir())
    assert '20260601' in capsys.readouterr().err


def test_planted_out_inside_code_refused(tmp_path):
    """F6, ruling 2 point 8: --out inside the --code folder refused with exit 2 before any read (a code folder with no module:
    a tool that reads first would exit 3)"""
    code = tmp_path / 'code'
    code.mkdir()
    out = code / 'out'
    assert run_main(args(str(out), code=str(code))) == 2
    assert not out.exists()


def test_planted_out_inside_sealed_store_refused(tmp_path):
    """F6, ruling 2 point 8: --out inside the sealed history store refused with exit 2 before any read (packs missing, so a tool
    that read first would exit 3); nothing made in the store"""
    out = os.path.join(HIST, 'sealed', 'day=20260217', 'tester_refusal_probe')
    assert run_main(args(out, packs=str(tmp_path / 'no_packs'))) == 2
    assert not os.path.exists(out)


def test_planted_too_many_workers_refused(tmp_path):
    """ARCHITECTURE N4 and 6.5: --workers above 4 refused, exit 2, nothing written"""
    out = tmp_path / 'out'
    assert run_main(args(str(out), workers='5')) == 2
    assert not out.exists() or not any(out.iterdir())


def test_planted_unknown_argument_refused(tmp_path):
    """ARCHITECTURE section 10: an unknown argument refused (argparse, exit 2)"""
    assert run_main(args(str(tmp_path / 'out')) + ['--nonsense', 'x']) == 2


def test_planted_missing_code_folder(tmp_path, capsys):
    """F7, ARCHITECTURE 5.1: a --code folder that does not exist gives exit 3 naming it"""
    gone = str(tmp_path / 'no_code_here')
    assert run_main(args(str(tmp_path / 'out'), code=gone, packs=PACKS)) == 3
    assert gone in capsys.readouterr().err


def test_planted_missing_rosters(tmp_path, capsys):
    """F7, ARCHITECTURE 5.1: a --rosters folder that does not exist gives exit 3 naming it, no class.csv written"""
    gone = str(tmp_path / 'no_rosters_here')
    out = tmp_path / 'out'
    assert run_main(args(str(out), rosters=gone, packs=PACKS)) == 3
    assert gone in capsys.readouterr().err
    assert not list(out.rglob('class.csv')) if out.exists() else True


def test_planted_failed_write_keeps_final(tmp_path):
    """F3, ASK output_row: a failed write (a row missing a column) leaves the final path as it was"""
    p = tmp_path / 'class.csv'
    p.write_bytes(b'before\n')
    bad = planted('x')
    del bad['url']
    with pytest.raises(KeyError):
        ncv().write_table(str(p), COLS, [planted('ok'), bad])
    assert p.read_bytes() == b'before\n'


# ---- cut-off ------------------------------------------------------------------------------------------------------------

def test_cutoff_last_day_after(tmp_path):
    """R12: a range whose last day is 20260601 is refused, exit 2, nothing written"""
    out = tmp_path / 'out'
    assert run_main(args(str(out), first='20260530', last='20260601')) == 2
    assert not out.exists() or not any(out.iterdir())


def test_cutoff_day_before_allowed(tmp_path, capsys):
    """R12: day 20260531 is not refused for its date: with the packs missing it exits 3 naming them, never 2"""
    gone = str(tmp_path / 'no_packs')
    rc = run_main(args(str(tmp_path / 'out'), first='20260531', packs=gone))
    assert rc == 3 and gone in capsys.readouterr().err


# ---- recount by separate code ---------------------------------------------------------------------------------------------

def test_recount_clean_rows_byte_identical(tmp_path):
    """F2, ruling 2 point 4: 2,000 real clean rows of day 20260217 written by V1_6 and by V1_5's writer give the same bytes"""
    rows = real_rows(20260217, 2000)
    a, b = str(tmp_path / 'v16.csv'), str(tmp_path / 'v15.csv')
    ncv().write_table(a, COLS, rows)
    v15_write_table(b, COLS, rows)
    with open(a, 'rb') as fa, open(b, 'rb') as fb:
        assert fa.read() == fb.read()


@pytest.mark.parametrize('delim', [',', '\t'])
def test_recount_planted_bytes(tmp_path, delim):
    """F1-F3: planted rows written by V1_6 equal V1_5's writer on rows cleaned here by a regex (separate code)"""
    rows = [planted('a\rb'), planted('a\nb', 'c\r\nd', 'url'), planted('plain, "quoted"\r'), planted('clean')]
    a, b = str(tmp_path / 'v16.csv'), str(tmp_path / 'ref.csv')
    ncv().write_table(a, COLS, rows, delim)
    v15_write_table(b, COLS, [{c: spaced(r[c]) for c in COLS} for r in rows], delim)
    with open(a, 'rb') as fa, open(b, 'rb') as fb:
        assert fa.read() == fb.read()


def test_recount_same_bytes_twice(tmp_path):
    """N5: the same rows written twice give the same bytes"""
    rows = [planted('a\rb')] + real_rows(20260217, 300)
    a, b = str(tmp_path / 'a.csv'), str(tmp_path / 'b.csv')
    ncv().write_table(a, COLS, rows)
    ncv().write_table(b, COLS, rows)
    with open(a, 'rb') as fa, open(b, 'rb') as fb:
        assert fa.read() == fb.read()


# ---- random inputs (hypothesis) -------------------------------------------------------------------------------------------

TEXT = st.text(alphabet=st.sampled_from(list('ab ,"\t\r\n;xé')), max_size=30)


@settings(max_examples=200, deadline=None)
@given(TEXT)
def test_property_clean_value(s):
    """F1: no CR or LF left, same length, every other character in place"""
    out = ncv().clean_value(s)
    assert '\r' not in out and '\n' not in out and len(out) == len(s)
    assert all(o == (' ' if c in '\r\n' else c) for o, c in zip(out, s))


@settings(max_examples=60, deadline=None)
@given(st.lists(st.tuples(TEXT, TEXT, st.integers(min_value=0, max_value=2 ** 62)), min_size=1, max_size=5),
       st.sampled_from([',', '\t']))
def test_property_round_trip(tmp_path_factory, items, delim):
    """F1-F3: any rows with text in title and source and any int known_at_utc read back through Python's csv as exactly that many
    rows of 24 columns, each value the cleaned value"""
    p = str(tmp_path_factory.mktemp('prop') / 'class.csv')
    rows = []
    for title, source, k in items:
        r = planted(title, source)
        r['known_at_utc'] = k
        rows.append(r)
    ncv().write_table(p, COLS, rows, delim)
    _, back = read_back_python(p, delim)
    assert len(back) == len(rows) and all(len(b) == 24 for b in back)
    for b, r in zip(back, rows):
        assert b[COLS.index('title')] == spaced(r['title']) and b[COLS.index('source')] == spaced(r['source'])
        assert b[COLS.index('known_at_utc')] == str(r['known_at_utc'])


# ---- speed ----------------------------------------------------------------------------------------------------------------

def broken_day_rows(day):
    """the rows of a sealed breaking day as Python's csv reads them today (text values; short rows padded with '')"""
    with open(day_csv(day), encoding='utf-8', newline='') as f:
        rd = csv.reader(f)
        next(rd)
        return [dict(zip(COLS, r + [''] * (24 - len(r)))) for r in rd]


def test_speed_write_day_20251205(tmp_path):
    """N1, design Speed budget: writing day 20251205 (52,524 rows read today) with V1_6 takes at most 10 % more than V1_5's
    writer (best of 3, time.perf_counter)"""
    rows = broken_day_rows(20251205)
    assert len(rows) > 52000

    def best(fn, name):
        ts = []
        for i in range(3):
            t0 = time.perf_counter()
            fn(str(tmp_path / ('%s_%d.csv' % (name, i))), COLS, rows)
            ts.append(time.perf_counter() - t0)
        return min(ts)

    t15 = best(v15_write_table, 'v15')
    t16 = best(ncv().write_table, 'v16')
    assert t16 <= 1.10 * t15, 'V1_6 %.3f s, V1_5 %.3f s' % (t16, t15)


# ---- the service's Python (decision 6) -------------------------------------------------------------------------------------

def test_planted_round_trip_service_python(tmp_path):
    """ruling 2 point 6: the planted round trip written under the service's S_PYTHON (3.11) also reads back as one row of 24
    columns through the lab's Python csv and pyarrow"""
    p = str(tmp_path / 'class.csv')
    rows = [planted('a\rb', 'c\nd'), planted('e\r\nf')]
    rj = str(tmp_path / 'rows.json')
    with open(rj, 'w', encoding='utf-8') as f:
        json.dump(rows, f)
    prog = ('import json, sys; sys.path.insert(0, sys.argv[1]); import news_class_v1_6 as m; '
            'rows = json.load(open(sys.argv[2], encoding="utf-8")); m.write_table(sys.argv[3], json.loads(sys.argv[4]), rows)')
    src = os.path.dirname(os.path.abspath(ncv().__file__))
    r = subprocess.run([S_PYTHON, '-B', '-c', prog, src, rj, p, json.dumps(COLS)], capture_output=True, text=True, timeout=120,
                       check=False)
    assert r.returncode == 0, r.stderr
    head, back = read_back_python(p, ',')
    assert head == COLS and len(back) == 2 and all(len(b) == 24 for b in back)
    assert back[0][COLS.index('title')] == 'a b' and back[1][COLS.index('title')] == 'e  f'
    for nl in (False, True):
        assert read_back_pyarrow(p, ',', nl).num_rows == 2
