"""T2 tests for sequence_reader_v0_19, written from the ask, the design, rulings 1-3 and answers.toml, before any code.

Every test runs the tool as the contract's command (or its file in process) on real windows: the tool reads the lab's
stores only through the lab tool sequence_reader_v0_18 and guard_v9g. Each run writes into its own pytest tmp folder.
"""
import contextlib
import datetime as dt
import io
import os
import random
import re
import runpy
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

PY = '${HOME_DIR}/volat_lab/envs/patterns/bin/python'
REQ = Path('${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207')
STORED = REQ / 'SEQREADER_V0_19'
EXAMPLE_CD = {('SOL', '2025-10-15'), ('ZEC', '2026-03-18')}
COINS = ('BTC', 'ETH', 'SOL', 'HYPE', 'ZEC')
SEED = 20261209
BATCH_LIMIT_S = 300.0          # design Speed budget: the lab run of about 23 windows, 5 workers, limit 300 s
WORKERS = 5
RX_DATE = re.compile(r'(?<!\d)(19|20)\d{2}-?(0[1-9]|1[0-2])-?(0[1-9]|[12]\d|3[01])(?!\d)')
RX_SUM = re.compile(r'([+-]?\d+\.\d) \+ ([+-]?\d+\.\d) = ([+-]?\d+\.\d)')
DRIVERS = {'own', 'market', 'own+market', 'market+own', 'together', 'against', 'weak', 'flat'}
LEADS = {'buyers', 'sellers', 'both', 'none'}
ADDED = ('dside', 'own_side', 'mkt_side', 'together', 'buy_p', 'sell_p', 'own_p', 'mkt_p', 'tog_p', 'driver3',
         'against_what', 'lead')
RECOUNTED = ('dside', 'own_p', 'mkt_p', 'tog_p', 'driver3', 'against_what', 'lead')


def tool_home():
    """The first parent of this test file that holds src/ (works in the lab and in the keeper's copies)."""
    for p in Path(__file__).resolve().parents:
        if (p / 'src').is_dir() or (p / 'answers.toml').is_file():
            return p
    raise AssertionError('no tool home above the test file')


def tool_file():
    return tool_home() / 'src' / 'sequence_reader_v0_19.py'


def v018_file():
    for p in Path(__file__).resolve().parents:
        f = p / 'testlab' / 'tools' / 'sequence_reader_v0_18' / 'src' / 'sequence_reader_v0_18.py'
        if f.is_file():
            return f
    return Path('${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/sequence_reader_v0_18/src/sequence_reader_v0_18.py')


def rows(path, cols=None):
    return pq.ParquetFile(str(path)).read(columns=cols).to_pylist()


def schema(path):
    s = pq.ParquetFile(str(path)).schema_arrow
    return {f.name: str(f.type) for f in s}


def one(folder, name):
    got = sorted(Path(folder).glob(f'*_{name}.parquet'))
    assert len(got) == 1, f'{name}: expected one file in {folder}, found {[g.name for g in got]}'
    return got[0]


def mutation_run():
    """True only in the keeper's planted-fault copy (ruling 6)."""
    return os.environ.get('KEEPER_MUTATION') == '1'


def skip_in_mutation():
    if mutation_run():
        pytest.skip('normal run only: needs the full batch in a child process')


def run_in_process(coin, day, hhmm, lo, hi, out):
    """Under KEEPER_MUTATION only: tool.main(argv) in this process, stdout and stderr caught (ruling 6 item 1)."""
    import sequence_reader_v0_19 as tool
    buf = io.StringIO()
    t = time.perf_counter()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            code = tool.main(['read', coin, day, hhmm, str(lo), str(hi), '--out', str(out)])
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    return {'code': 0 if code is None else code, 'out': buf.getvalue(), 'dir': out,
            'secs': time.perf_counter() - t, 'call': (coin, day, hhmm, lo, hi)}


def run_tool(coin, day, hhmm, lo, hi, out):
    """Run the contract's command; the tool file must exist (a missing script would also exit 2)."""
    f = tool_file()
    assert f.is_file(), f'no tool at {f}'
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    if mutation_run():
        return run_in_process(coin, day, hhmm, lo, hi, out)
    t = time.perf_counter()
    p = subprocess.run([PY, '-I', str(f), 'read', coin, day, hhmm, str(lo), str(hi), '--out', str(out)],
                       capture_output=True, text=True, timeout=900, check=False)
    return {'code': p.returncode, 'out': p.stdout + p.stderr, 'dir': out, 'secs': time.perf_counter() - t,
            'call': (coin, day, hhmm, lo, hi)}


def call_of_t0(t0, lo, hi, coin):
    """DAY is the day of minute 0 (the minute ending at t0, guard edge: ending 00:00 is the day before)."""
    end = dt.datetime.fromtimestamp(t0, dt.timezone.utc)
    day = dt.datetime.fromtimestamp(t0 - 1, dt.timezone.utc).strftime('%Y-%m-%d')
    return coin, day, end.strftime('%H:%M'), lo, hi


# ---------------------------------------------------------------- my own recount (from the ask's Output, not the code)
def r1(x):
    return round(x, 1)


def recount_leg(leg):
    side, pc = leg['side'], leg['price_costs']
    if side != 0:
        dside = int(side)
    elif abs(pc) >= 0.5:
        dside = 1 if pc > 0 else -1
    else:
        dside = 0
    buy_p, sell_p = r1(leg['buy_mean']), r1(leg['sell_mean'])
    own_p = r1((buy_p - sell_p) * dside)
    mkt_p = r1(leg['mkt_mean'] * dside)
    tog_p = r1(own_p + mkt_p)
    parts = [('own', own_p), ('market', mkt_p)]
    against_what = ''
    if dside == 0:
        driver = {'flat'}
    else:
        big = [p for p in parts if p[1] >= 1]
        if len(big) == 2:
            if own_p == mkt_p:
                driver = {'own+market', 'market+own'}
            else:
                driver = {'+'.join(n for n, _ in sorted(big, key=lambda p: -p[1]))}
        elif len(big) == 1:
            driver = {big[0][0]}
        elif tog_p >= 1:
            driver = {'together'}
        elif tog_p <= -1:
            driver = {'against'}
        else:
            driver = {'weak'}
    if driver == {'against'}:
        neg = sorted([p for p in parts if p[1] < 0], key=lambda p: p[1])
        if len(neg) == 2 and neg[0][1] == neg[1][1]:
            against_what = {'own+market', 'market+own'}
        else:
            against_what = {'+'.join(n for n, _ in neg)}
    else:
        against_what = {''}
    hi_, lo_ = max(buy_p, sell_p), min(buy_p, sell_p)
    if hi_ >= 0.5 and hi_ >= 2 * lo_:
        lead = 'buyers' if buy_p > sell_p else 'sellers'
    elif hi_ >= 1 and lo_ > hi_ / 2:
        lead = 'both'
    else:
        lead = 'none'
    return {'dside': {dside}, 'own_p': {own_p}, 'mkt_p': {mkt_p}, 'tog_p': {tog_p}, 'driver3': driver,
            'against_what': against_what, 'lead': {lead}, 'buy_p': {buy_p}, 'sell_p': {sell_p}}


def line_disagreements(line, leg3):
    """Words and sums of one TEXT3 leg line against its own printed numbers -> list of faults."""
    bad = []
    for a, b, c in RX_SUM.findall(line):
        if r1(float(a) + float(b)) != float(c):
            bad.append(f'sum {a} + {b} = {c}')
    if leg3['driver3'] == 'together':
        sums = RX_SUM.findall(line)
        if not any(float(a) == leg3['own_p'] and float(b) == leg3['mkt_p'] and float(c) == leg3['tog_p']
                   for a, b, c in sums):
            bad.append('together without own_p + mkt_p = tog_p')
    led = re.findall(r'(buyers|sellers) led (\d+\.\d) to (\d+\.\d)', line)
    if leg3['lead'] in ('buyers', 'sellers'):
        want = (leg3['lead'], leg3['buy_p'], leg3['sell_p']) if leg3['lead'] == 'buyers' else \
            (leg3['lead'], leg3['sell_p'], leg3['buy_p'])
        if not any(w == want[0] and float(x) == want[1] and float(y) == want[2] for w, x, y in led):
            bad.append(f'lead {leg3["lead"]} not said with its printed sides')
    else:
        if led:
            bad.append(f'lead {leg3["lead"]} but line says {led}')
    if leg3['lead'] in ('buyers', 'sellers', 'both') and 'no side led' in line:
        bad.append('no side led beside a lead')
    return bad


# ---------------------------------------------------------------- windows
def stored_windows():
    """R3 windows of the builder's stored LEGS3: (name, coin, day-of-file, path)."""
    out = []
    for p in sorted(STORED.glob('R3_W*_LEGS3.parquet')):
        m = re.match(r'R3_(W\d+)_([A-Z]+)_(\d{4}-\d{2}-\d{2})_LEGS3\.parquet$', p.name)
        if m:
            out.append((m.group(1), m.group(2), m.group(3), p))
    return out


def recount_windows():
    """10 seeded windows: every coin once, none on an example coin-day, coin-days the builder ran."""
    cds = sorted({(c, d) for _, c, d, _ in stored_windows() if (c, d) not in EXAMPLE_CD})
    rnd = random.Random(SEED)
    pick = []
    for c in COINS:
        mine = [cd for cd in cds if cd[0] == c]
        assert mine, f'no stored coin-day for {c}'
        pick.append(rnd.choice(mine))
    rest = [cd for cd in cds if cd not in pick]
    pick += rnd.sample(rest, 10 - len(pick))
    wins = []
    for c, d in pick:
        m = rnd.randrange(60, 22 * 60)
        wins.append((c, d, f'{m // 60:02d}:{m % 60:02d}', -5, 24))
    return wins


def builder_windows():
    """3 seeded R3 windows besides the two examples, called at their own t0, LO and HI."""
    rnd = random.Random(SEED + 1)
    allw = [w for w in stored_windows() if w[0] not in ('W053', 'W100')]
    out = []
    for name, coin, _, p in rnd.sample(allw, 3) + [w for w in stored_windows() if w[0] in ('W053', 'W100')]:
        r = rows(p, ['t0', 'm_start', 'm_end'])
        out.append((name, p, call_of_t0(r[0]['t0'], min(x['m_start'] for x in r), max(x['m_end'] for x in r), coin)))
    return out


EX1 = ('SOL', '2025-10-15', '08:29', -5, 24)
EX2 = ('ZEC', '2026-03-18', '17:36', -5, 24)
EDGE = ('SOL', '2025-10-15', '23:35', -5, 25)      # minute 25 ends at 2025-10-16 00:00: the day before by the guard edge


@pytest.fixture(scope='session')
def batch(tmp_path_factory):
    base = tmp_path_factory.mktemp('runs')
    jobs = {'ex1': EX1, 'ex2': EX2, 'edge': EDGE}
    if mutation_run():
        t = time.perf_counter()
        res = {k: run_tool(*w, base / k) for k, w in jobs.items()}
        res['_wall'] = time.perf_counter() - t
        res['_n'] = len(jobs)
        return res
    for i, w in enumerate(recount_windows()):
        jobs[f'rc{i}'] = w
    for name, _, call in builder_windows():
        jobs[f'b_{name}'] = call
    t = time.perf_counter()
    with ThreadPoolExecutor(WORKERS) as ex:
        futs = {k: ex.submit(run_tool, *w, base / k) for k, w in jobs.items()}
        res = {k: f.result() for k, f in futs.items()}
    res['_wall'] = time.perf_counter() - t
    res['_n'] = len(jobs)
    return res


def ok(run):
    assert run['code'] == 0, f'{run["call"]} exit {run["code"]}: {run["out"][-2000:]}'
    return run


def legs3(run):
    return rows(one(ok(run)['dir'], 'LEGS3'))


def text3_legs(run):
    t = sorted(rows(one(ok(run)['dir'], 'TEXT3')), key=lambda r: r['line'])
    return [r['text'] for r in t if r['kind'] == 'leg']


def all_runs(batch):
    return [v for k, v in batch.items() if not k.startswith('_')]


# ---------------------------------------------------------------- known answers (ask Examples 1 and 2, rulings 1-3)
def test_known_example1_w053_leg3(batch):
    leg = legs3(batch['ex1'])[3]
    assert (leg['leg'], leg['side'], leg['m_start'], leg['m_end']) == (3, 1, 1, 4)
    assert round(leg['price_costs'], 3) == 3.944
    assert (round(leg['buy_mean'], 4), round(leg['sell_mean'], 4), round(leg['mkt_mean'], 4)) == (1.0417, 0.375, 0.875)
    assert leg['dside'] == 1
    assert round(leg['own_side'], 3) == 0.667 and round(leg['own_side'], 1) == 0.7     # exact own push would print 0.7
    assert (leg['buy_p'], leg['sell_p'], leg['own_p'], leg['mkt_p'], leg['tog_p']) == (1.0, 0.4, 0.6, 0.9, 1.5)
    assert leg['driver3'] == 'together' and leg['against_what'] == '' and leg['lead'] == 'buyers'


def test_known_example1_w053_text_line(batch):
    line = text3_legs(batch['ex1'])[3]
    assert line.startswith("+1..+4 (4 min) UP leg +3.9 costs, range 3.9: driven by the coin's own buyers and the other "
                           "coins buying together (0.6 + 0.9 = 1.5); buyers led 1.0 to 0.4; buyers clear 1.0 (")
    assert '; sellers small 0.4 (takers 0.4); other coins small buying 0.9' in line


def test_known_example2_w100_leg3_edge(batch):
    leg = legs3(batch['ex2'])[3]
    assert (leg['leg'], leg['side'], leg['m_start'], leg['m_end']) == (3, -1, 4, 10)
    assert round(leg['price_costs'], 3) == -6.762
    assert leg['dside'] == -1
    assert round(leg['together'], 3) == 0.982 and leg['together'] < 1                    # exact together under 1
    assert leg['together'] == leg['own_side'] + leg['mkt_side']
    assert (leg['buy_p'], leg['sell_p'], leg['own_p'], leg['mkt_p'], leg['tog_p']) == (0.2, 1.1, 0.9, 0.1, 1.0)
    assert leg['driver3'] == 'together' and leg['lead'] == 'sellers'


def test_known_example2_w100_text_lines(batch):
    lines = text3_legs(batch['ex2'])
    assert lines[3].startswith("+4..+10 (7 min) DOWN leg -6.8 costs, range 6.8: driven by the coin's own sellers and the "
                               "other coins selling together (0.9 + 0.1 = 1.0); sellers led 1.1 to 0.2")
    assert 'no clear net push' not in lines[3]
    assert lines[0].startswith('-5..-5 (1 min) FLAT +0.4 costs, range 0.4: no clear direction')
    assert 'buyers led 1.3 to 0.0' in lines[0]


def test_known_example2_w100_leg0_flat(batch):
    leg = legs3(batch['ex2'])[0]
    assert (leg['leg'], leg['side'], leg['m_start'], leg['m_end']) == (0, 0, -5, -5)
    assert round(leg['price_costs'], 2) == 0.43 and abs(leg['price_costs']) < 0.5
    assert leg['dside'] == 0 and leg['driver3'] == 'flat' and leg['lead'] == 'buyers'
    assert (leg['buy_p'], leg['sell_p']) == (1.3, 0.0)


def test_known_files_and_record_columns(batch):
    for run in all_runs(batch):
        ok(run)
        for name, key in (('LEGS3', 'leg'), ('TEXT3', 'line')):
            r = rows(one(run['dir'], name))
            assert r, f'{name} empty for {run["call"]}'
            sch = schema(one(run['dir'], name))
            assert sch['t0'] == 'int64'
            for c in ('coin', 't0', 'tool', 'def_hash', key):
                assert c in sch, f'{name} lacks {c}'
            keys = [(x['coin'], x['t0'], x[key]) for x in r]
            assert len(set(keys)) == len(keys)
            assert {x['coin'] for x in r} == {run['call'][0]}
        coin, day, hhmm = run['call'][:3]
        t0 = int(dt.datetime.strptime(f'{day} {hhmm}', '%Y-%m-%d %H:%M').replace(tzinfo=dt.timezone.utc).timestamp())
        assert {x['t0'] for x in rows(one(run['dir'], 'LEGS3'), ['t0'])} == {t0}


def test_known_legs3_keeps_legs_and_types(batch):
    for run in all_runs(batch):
        legs = rows(one(ok(run)['dir'], 'LEGS'))
        l3 = legs3(run)
        assert len(l3) == len(legs)
        s_legs, s3 = schema(one(run['dir'], 'LEGS')), schema(one(run['dir'], 'LEGS3'))
        for c, typ in s_legs.items():
            if c in ('tool', 'def_hash'):
                continue
            assert s3.get(c) == typ, f'LEGS column {c} changed type'
            assert [x[c] for x in l3] == [x[c] for x in legs], f'LEGS column {c} changed'
        assert s3['dside'] == 'int64'
        for c in ('own_side', 'mkt_side', 'together', 'buy_p', 'sell_p', 'own_p', 'mkt_p', 'tog_p'):
            assert s3[c] == 'double', c
        for c in ('driver3', 'against_what', 'lead'):
            assert s3[c] in ('string', 'large_string'), c


def test_known_text3_keeps_text2_lines(batch):
    for run in all_runs(batch):
        t2 = [r['text'] for r in rows(one(ok(run)['dir'], 'TEXT2'), ['text'])]
        t3 = sorted(rows(one(run['dir'], 'TEXT3')), key=lambda r: r['line'])
        n_legs = len(rows(one(run['dir'], 'LEGS'), ['leg']))
        assert [r['kind'] for r in t3].count('leg') == n_legs == len(t2) - 2
        assert [r['text'] for r in t3 if r['kind'] == 'header'] == [t2[0]]
        assert [r['text'] for r in t3 if r['kind'] == 'important'] == [t2[-1]]
        legs_t3 = [r['text'] for r in t3 if r['kind'] == 'leg']
        for a, b in zip(legs_t3, t2[1:-1]):
            assert a.split(': ', 1)[0] == b.split(': ', 1)[0]


def test_known_in_process_main_example1(tmp_path, monkeypatch):
    """The tool file run in process as __main__ (so its lines are counted) gives example 1's leg 3."""
    import sequence_reader_v0_19 as tool
    monkeypatch.setattr(sys, 'argv', [tool.__file__, 'read', *EX1[:3], str(EX1[3]), str(EX1[4]), '--out', str(tmp_path)])
    code = 0
    try:
        runpy.run_path(tool.__file__, run_name='__main__')
    except SystemExit as e:
        code = e.code or 0
    assert code == 0
    leg = rows(one(tmp_path, 'LEGS3'))[3]
    assert (leg['own_p'], leg['mkt_p'], leg['tog_p'], leg['driver3'], leg['lead']) == (0.6, 0.9, 1.5, 'together', 'buyers')


# ---------------------------------------------------------------- planted: wrong calls refused, nothing written
def refused(call, tmp_path):
    run = run_tool(*call, tmp_path / 'out')
    assert run['code'] == 2, f'exit {run["code"]}: {run["out"][-1500:]}'
    assert not RX_DATE.search(run['out']), 'the refusal text holds a date'
    assert list((tmp_path / 'out').iterdir()) == [], 'a refused call wrote files'
    return run


def test_planted_day_not_allowed_example3(tmp_path):
    run = refused(('ETH', '2026-04-15', '12:00', -5, 24), tmp_path)
    assert 'REFUSED' in run['out']


def test_planted_coin_not_in_guard(tmp_path):
    refused(('DOGE', '2025-10-15', '08:29', -5, 24), tmp_path)


def test_planted_writes_nothing_under_requester(batch):
    skip_in_mutation()
    since = min(time.time() - batch['_wall'] - 5, time.time())
    hits = []
    for folder in (STORED, REQ / 'CASES', REQ):
        for p in folder.iterdir():
            if p.is_file() and 'V0_19' in p.name.upper() and p.stat().st_mtime >= since:
                hits.append(p.name)
    assert hits == [], f'files written under the requester folder during the run: {hits[:5]}'


# ---------------------------------------------------------------- properties (hypothesis over every leg the runs made)
@pytest.fixture(scope='session')
def made_legs(batch):
    skip_in_mutation()
    out = []
    for run in all_runs(batch):
        l3, lines = legs3(run), text3_legs(run)
        out += [(r, line) for r, line in zip(l3, lines)]
    assert len(out) >= 30
    return out


@settings(max_examples=200, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(st.data())
def test_property_printed_numbers_follow_rounding(made_legs, data):
    r, _ = data.draw(st.sampled_from(made_legs))
    assert r['buy_p'] == round(r['buy_mean'], 1) and r['sell_p'] == round(r['sell_mean'], 1)
    assert r['own_p'] == round((r['buy_p'] - r['sell_p']) * r['dside'], 1)
    assert r['mkt_p'] == round(r['mkt_mean'] * r['dside'], 1)
    assert r['tog_p'] == round(r['own_p'] + r['mkt_p'], 1)
    assert r['own_side'] == r['net_mean'] * r['dside'] and r['mkt_side'] == r['mkt_mean'] * r['dside']
    assert r['together'] == r['own_side'] + r['mkt_side']


@settings(max_examples=200, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(st.data())
def test_property_words_in_their_sets(made_legs, data):
    r, line = data.draw(st.sampled_from(made_legs))
    assert r['driver3'] in DRIVERS and r['lead'] in LEADS
    assert (r['driver3'] == 'flat') == (r['dside'] == 0)
    assert r['dside'] in (-1, 0, 1)
    if r['side'] != 0:
        assert r['dside'] == r['side']
    if r['driver3'] != 'against':
        assert r['against_what'] == ''
    else:
        assert r['against_what'] in ('own', 'market', 'own+market', 'market+own')


@settings(max_examples=200, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(st.data())
def test_property_line_agrees_with_its_numbers(made_legs, data):
    r, line = data.draw(st.sampled_from(made_legs))
    assert line_disagreements(line, r) == []


# ---------------------------------------------------------------- recount by my own code
def test_recount_ten_seeded_windows_zero_differences(batch):
    skip_in_mutation()
    diffs, n = [], 0
    for k in sorted(x for x in batch if x.startswith('rc')):
        run = batch[k]
        legs = rows(one(ok(run)['dir'], 'LEGS'))
        for leg, got in zip(legs, legs3(run)):
            want = recount_leg(leg)
            for c in RECOUNTED:
                n += 1
                if got[c] not in want[c]:
                    diffs.append((run['call'], leg['leg'], c, got[c], sorted(want[c], key=str)))
    assert n > 0
    assert diffs == [], f'{len(diffs)} differences of {n}: {diffs[:5]}'


def test_recount_every_leg_line_agrees(batch):
    skip_in_mutation()
    bad = []
    for run in all_runs(batch):
        for r, line in zip(legs3(run), text3_legs(run)):
            for b in line_disagreements(line, r):
                bad.append((run['call'], r['leg'], b))
    assert bad == [], f'{len(bad)} disagreements: {bad[:5]}'


def test_recount_examples_by_my_code(batch):
    skip_in_mutation()
    for k in ('ex1', 'ex2'):
        run = batch[k]
        for leg, got in zip(rows(one(ok(run)['dir'], 'LEGS')), legs3(run)):
            want = recount_leg(leg)
            assert all(got[c] in want[c] for c in RECOUNTED), (k, leg['leg'])


def test_recount_builder_r3_windows_equal_cell_by_cell(batch):
    skip_in_mutation()
    for name, stored, _ in builder_windows():
        run = batch[f'b_{name}']
        got, want = legs3(run), rows(stored)
        assert len(got) == len(want), name
        for c in want[0]:
            if c in ('tool', 'def_hash'):
                continue
            assert [g.get(c) for g in got] == [w[c] for w in want], f'{name} LEGS3 {c}'
        st3 = stored.with_name(stored.name.replace('_LEGS3', '_TEXT3'))
        t_got = sorted(rows(one(run['dir'], 'TEXT3')), key=lambda r: r['line'])
        t_want = rows(st3)
        if 'line' in t_want[0]:
            t_want = sorted(t_want, key=lambda r: r['line'])
        assert [r['text'] for r in t_got] == [r['text'] for r in t_want], f'{name} TEXT3 text'


def test_recount_v018_tables_equal_v018_own_output(batch, tmp_path):
    skip_in_mutation()
    run = ok(batch['ex1'])
    coin, day, hhmm, lo, hi = EX1
    p = subprocess.run([PY, '-I', str(v018_file()), 'read', coin, day, hhmm, str(lo), str(hi), '--out', str(tmp_path)],
                       capture_output=True, text=True, timeout=900, check=False)
    assert p.returncode == 0, p.stdout[-1000:] + p.stderr[-1000:]
    own = sorted(tmp_path.glob('*.parquet'))
    assert own
    for f in own:
        mine = run['dir'] / f.name
        assert mine.is_file(), f'v0_18 table {f.name} missing beside LEGS3'
        assert pq.ParquetFile(str(mine)).read().equals(pq.ParquetFile(str(f)).read()), f.name


# ---------------------------------------------------------------- speed
def test_speed_lab_batch_within_limit(batch):
    assert batch['_n'] >= 15
    assert all(r['code'] == 0 for r in all_runs(batch))
    assert batch['_wall'] <= BATCH_LIMIT_S, f'{batch["_n"]} windows took {batch["_wall"]:.0f} s with {WORKERS} workers'


# ---------------------------------------------------------------- cut-off date
def test_cutoff_day_2026_06_01_refused(tmp_path):
    refused(('BTC', '2026-06-01', '12:00', -5, 24), tmp_path)


def test_cutoff_day_after_last_allowed_refused(tmp_path):
    refused(('ETH', '2026-03-29', '12:00', -5, 24), tmp_path)


# ---------------------------------------------------------------- real stores (real_sample) and the guard's 00:00 edge
def test_real_w053_equals_real_sample(batch):
    run = ok(batch['ex1'])
    for name in ('LEGS', 'TEXT2', 'LEGS3', 'TEXT3'):
        stored = STORED / f'R3_W053_SOL_2025-10-15_{name}.parquet'
        want = rows(stored)
        got = rows(one(run['dir'], name))
        assert len(got) == len(want), name
        for c in want[0]:
            if c in ('tool', 'def_hash'):
                continue
            if name == 'TEXT3' and c == 'line':
                continue
            assert [g.get(c) for g in got] == [w[c] for w in want], f'{name} {c}'


def test_real_day_edge_minute_ending_0000_is_the_day_before(batch):
    """SOL 2025-10-15 23:35 with HI 25: minute 25 ends at 2025-10-16 00:00, which the guard puts in 2025-10-15
    ((d0, d0+86400]), so the call is not refused and its legs reach minute 25."""
    run = ok(batch['edge'])
    l3 = legs3(run)
    assert min(r['m_start'] for r in l3) == -5
    assert max(r['m_end'] for r in l3) == 25
    t0 = int(dt.datetime(2025, 10, 15, 23, 35, tzinfo=dt.timezone.utc).timestamp())
    assert {r['t0'] for r in l3} == {t0}
    assert t0 + 25 * 60 == int(dt.datetime(2025, 10, 16, 0, 0, tzinfo=dt.timezone.utc).timestamp())
    for r, line in zip(l3, text3_legs(run)):
        assert line_disagreements(line, r) == []
