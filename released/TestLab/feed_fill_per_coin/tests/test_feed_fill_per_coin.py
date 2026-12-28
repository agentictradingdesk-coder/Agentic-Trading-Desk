"""feed_fill_per_coin, T2 tests (tester2, 10 Dec 2026), written from SCOPE.md, answers.toml and ASK.md (design and rulings
1-3), never from the code. This is the next edition of feed_fill_before_build: the same outputs, one coin at a time.

- The parent's locked planted world (its test file, imported by path, never changed) is reused with SCRIPT pointed at the new
  edition, so every parent claim (rows, CAUGHT, WAIT/LATE, B0 lines, exit codes) is asked again of the new code.
- Design "Generic": the same planted worlds run through both editions give the same trade rows and the same CAUGHT bytes.
- New claims: FILLED_<D>.ok ends with one '# peak_rss_gb <x>' line and check skips '#' lines, one stderr line per coin of the
  union of sealed, refill and zip coins, (T, t, r) order of added rows, null symbols as the parent, .work removed and a crashed
  .work emptied first.
- test_real_*: the real day 20261209 (real_sample
  ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261209/trade/hour=16.parquet) filled
  from the live sealed feed, the real trades zip cache and the live feed_refill output of that day (copied by a planted
  feed_refill, so no download), against the reference ${DATA_DRIVE}/judge_scratch/work_LAYERS/fill_proof_mem/fill_20261209/
  (ruling 1 point 1 as ruling 3 keeps it), with the peak RSS sampled every 2 s with ps and the guard's day edge (D+1 hour 00).
"""
import hashlib
import importlib
import importlib.util
import inspect
import json
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parents[1]
NEW = HOME / 'src' / 'feed_fill_per_coin.py'
PARENT_REL = Path('testlab') / 'tools' / 'feed_fill_before_build'
REAL_SAMPLE = '${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261209/trade/hour=16.parquet'
REFERENCE = Path('${DATA_DRIVE}/judge_scratch/work_LAYERS/fill_proof_mem/fill_20261209')
REF_CAUGHT_SHA16 = '5b334196445d022b'
LIVE_SETTINGS = Path('${HOME_DIR}/volat_release/Live/feed_refill/current/settings/SETTINGS_MAC_MINI.env')
PEAK_GB = 4.0
H = 3_600_000
DAY = 86_400_000


def lab_root():
    """The first parent of this file that holds the parent edition (any copy depth)."""
    for parent in Path(__file__).resolve().parents:
        if (parent / PARENT_REL / 'src' / 'feed_fill_before_build.py').is_file():
            return parent
    raise FileNotFoundError('no %s above %s' % (PARENT_REL, __file__))


def load_parent_tests():
    path = lab_root() / PARENT_REL / 'tests' / 'test_feed_fill_before_build.py'
    spec = importlib.util.spec_from_file_location('parent_tests_feed_fill_before_build', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.SCRIPT = NEW                      # every parent test now runs the new edition
    mod.tool_home = lambda: HOME          # planted tables copy THIS tool's real schema receipt
    return mod


P = load_parent_tests()
PARENT = lab_root() / PARENT_REL / 'src' / 'feed_fill_before_build.py'
D = P.D
NOW = '2026-11-16T09:00Z'


# ---------- helpers ----------
def run_script(script, *args, timeout=1800):
    assert Path(script).is_file(), 'no code yet: %s' % script
    py = P.BUILD_PY if Path(P.BUILD_PY).is_file() else sys.executable
    return subprocess.run([py, '-B', str(script)] + [str(a) for a in args], capture_output=True, text=True, timeout=timeout)


def fill_with(script, w, now=NOW):
    return run_script(script, 'fill', w['day'], '--out-root', w['out'], '--feed', w['feed'], '--refill-tool', w['tool'],
                      '--settings', w['settings'], '--now', now)


def check_with(script, w, now=NOW):
    return run_script(script, 'check', w['day'], '--out-root', w['out'], '--now', now)


def fdir(w):
    return w['out'] / ('fill_' + w['day'])


def hour_path(w, hh):
    return fdir(w) / 'feed' / 'sealed' / ('day=' + w['day']) / 'trade' / ('hour=%02d.parquet' % hh)


def plain(tab):
    """Symbol as text, rows sorted by (symbol, t): the design meaning 11 comparison (bytes may differ)."""
    cols = []
    for name in tab.column_names:
        col = tab.column(name)
        if pa.types.is_dictionary(col.type):
            col = col.cast(col.type.value_type)
        cols.append(col)
    t = pa.table(cols, names=tab.column_names)
    keyed = t.append_column('_s', pc.fill_null(t.column('symbol').cast(pa.string()), ''))
    sort_keys = [('_s', 'ascending'), ('t', 'ascending')]
    if 'arrival_seq' in t.column_names:      # the parent keeps repeated null-symbol rows (probe 10 Dec): order ties too
        sort_keys.append(('arrival_seq', 'ascending'))
    idx = pc.sort_indices(keyed, sort_keys=sort_keys)
    return t.take(idx).combine_chunks()


def same_rows(a, b):
    """'' when the two hour tables hold the same rows (sorted by symbol, t, every column equal), else what differs."""
    if a.column_names != b.column_names:
        return 'columns %s vs %s' % (a.column_names, b.column_names)
    if a.num_rows != b.num_rows:
        return 'rows %d vs %d' % (a.num_rows, b.num_rows)
    pa_, pb = plain(a), plain(b)
    for name in a.column_names:
        if not pa_.column(name).equals(pb.column(name)):
            return 'column %s differs' % name
    return ''


def assert_same_outputs(wn, wp):
    """Design Generic: the new (wn) and the parent (wp) edition give the same trade rows and the same CAUGHT bytes."""
    name = 'CAUGHT_%s.tsv' % wn['day']
    assert (fdir(wn) / name).read_bytes() == (fdir(wp) / name).read_bytes()
    for hh in range(24):
        a = pq.ParquetFile(hour_path(wn, hh)).read()
        b = pq.ParquetFile(hour_path(wp, hh)).read()
        diff = same_rows(a, b)
        assert diff == '', 'hour %02d: %s' % (hh, diff)


def twin(tmp_path_factory, name, make):
    """The same planted world built twice; fill by the new edition in one and by the parent in the other."""
    wn = make(tmp_path_factory.mktemp(name + '_new'))
    wp = make(tmp_path_factory.mktemp(name + '_parent'))
    wn['before_feed'] = P.tree_digest(wn['feed'])
    wn['result'] = fill_with(NEW, wn)
    wp['result'] = fill_with(PARENT, wp)
    return wn, wp


_TWINS = {}


def shared_twin(tmp_path_factory, name, make):
    if name not in _TWINS:
        _TWINS[name] = twin(tmp_path_factory, name, make)
    return _TWINS[name]


def complete_world(root):
    return P.main_world(root / 'w', complete=True)


def short_world(root):
    return P.main_world(root / 'w')


COIN_LINE = re.compile(r'^coin (\S+) rows (\d+) rss_gb (\d+\.\d)$')
PEAK_LINE = re.compile(r'^# peak_rss_gb (\d+\.\d)$')


def coin_lines(stderr):
    return [COIN_LINE.match(x.strip()).groups() for x in stderr.splitlines() if COIN_LINE.match(x.strip())]


def sha16(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


# ---------- the parent's claims, asked of the new edition (its locked tests, SCRIPT = new) ----------
def test_known_caught_rows_planted_day(tmp_path_factory):
    P.test_known_caught_rows_planted_day(tmp_path_factory)


def test_known_pct_never_rounds_up_to_100(tmp_path_factory):
    P.test_known_pct_never_rounds_up_to_100(tmp_path_factory)


def test_known_filled_hours_rows(tmp_path_factory):
    P.test_known_filled_hours_rows(tmp_path_factory)


def test_known_refill_rows_columns(tmp_path_factory):
    P.test_known_refill_rows_columns(tmp_path_factory)


def test_known_one_row_per_id_whole_day(tmp_path_factory):
    P.test_known_one_row_per_id_whole_day(tmp_path_factory)


def test_known_symlinks_for_every_other_file(tmp_path_factory):
    P.test_known_symlinks_for_every_other_file(tmp_path_factory)


def test_known_mark_written_last_with_sha16(tmp_path_factory):
    P.test_known_mark_written_last_with_sha16(tmp_path_factory)


def test_known_inputs_untouched_and_outputs_only_under_fill(tmp_path_factory):
    P.test_known_inputs_untouched_and_outputs_only_under_fill(tmp_path_factory)


def test_known_refill_called_as_released(tmp_path_factory):
    P.test_known_refill_called_as_released(tmp_path_factory)


def test_known_check_ok_on_complete_day(tmp_path_factory):
    P.test_known_check_ok_on_complete_day(tmp_path_factory)


def test_known_rerun_byte_identical(tmp_path_factory):
    P.test_known_rerun_byte_identical(tmp_path_factory)


def test_planted_silent_loss_says_fill_short(tmp_path_factory):
    P.test_planted_silent_loss_says_fill_short(tmp_path_factory)


def test_planted_tampered_hour_is_not_ok(tmp_path_factory):
    P.test_planted_tampered_hour_is_not_ok(tmp_path_factory)


def test_planted_refill_rc3_wait_then_late(tmp_path):
    P.test_planted_refill_rc3_wait_then_late(tmp_path)


def test_planted_missing_zip_waits(tmp_path):
    P.test_planted_missing_zip_waits(tmp_path)


def test_planted_refill_rc_passed_through(tmp_path):
    P.test_planted_refill_rc_passed_through(tmp_path)


def test_planted_part_sha16_mismatch_refused(tmp_path):
    P.test_planted_part_sha16_mismatch_refused(tmp_path)


def test_planted_fill_missing(tmp_path):
    P.test_planted_fill_missing(tmp_path)


def test_planted_bad_arguments_refused(tmp_path):
    P.test_planted_bad_arguments_refused(tmp_path)


def test_cutoff_later_rows_do_not_change_day(tmp_path_factory):
    P.test_cutoff_later_rows_do_not_change_day(tmp_path_factory)


def test_recount_caught_and_rows(tmp_path_factory):
    P.test_recount_caught_and_rows(tmp_path_factory)


def test_property_counts_and_rows(tmp_path_factory):
    P.test_property_counts_and_rows(tmp_path_factory=tmp_path_factory)


def test_speed_planted_day(tmp_path):
    P.test_speed_planted_day(tmp_path)


def test_known_in_process_main(tmp_path, monkeypatch, capsys):
    mod = importlib.import_module('feed_fill_per_coin')
    w = P.main_world(tmp_path / 'w', complete=True)

    def call(argv):
        monkeypatch.setattr(sys, 'argv', ['feed_fill_per_coin.py'] + argv)
        try:
            rc = mod.main(argv) if inspect.signature(mod.main).parameters else mod.main()
        except SystemExit as e:
            rc = e.code
        return 0 if rc is None else rc

    rc = call(['fill', D, '--out-root', str(w['out']), '--feed', str(w['feed']), '--refill-tool', str(w['tool']),
               '--settings', str(w['settings']), '--now', NOW])
    assert rc == 0
    P.assert_caught(P.read_caught(fdir(w) / ('CAUGHT_%s.tsv' % D)), P.EXPECTED_COMPLETE)
    capsys.readouterr()
    rc = call(['check', D, '--out-root', str(w['out']), '--now', NOW])
    assert rc == 0 and capsys.readouterr().out.strip().splitlines()[-1] == 'B0 fill OK'


# ---------- design Generic: the new and the parent edition, same planted worlds ----------
def test_recount_parent_edition_same_outputs_short(tmp_path_factory):
    wn, wp = shared_twin(tmp_path_factory, 'short', short_world)
    assert wn['result'].returncode == wp['result'].returncode == 0, wn['result'].stderr[-2000:]
    assert_same_outputs(wn, wp)
    assert one_check(NEW, wn) == one_check(PARENT, wp)


def test_recount_parent_edition_same_outputs_complete(tmp_path_factory):
    wn, wp = shared_twin(tmp_path_factory, 'complete', complete_world)
    assert wn['result'].returncode == wp['result'].returncode == 0, wn['result'].stderr[-2000:]
    assert_same_outputs(wn, wp)
    assert one_check(NEW, wn) == one_check(PARENT, wp) == ('B0 fill OK', 0)


def one_check(script, w, now=NOW):
    r = check_with(script, w, now)
    return P.one_line(r), r.returncode


def test_planted_missing_zip_same_as_parent(tmp_path_factory):
    wn, wp = twin(tmp_path_factory, 'nozip', lambda root: P.main_world(root / 'w', drop_zip='ETHUSDT'))
    assert wn['result'].returncode == wp['result'].returncode == 3
    assert sorted(p.name for p in fdir(wn).iterdir()) == ['WAIT_%s.txt' % D], 'nothing but the WAIT file, no .work'
    assert (fdir(wn) / ('WAIT_%s.txt' % D)).read_bytes() == (fdir(wp) / ('WAIT_%s.txt' % D)).read_bytes()
    assert one_check(NEW, wn, '2026-11-16T10:00Z') == one_check(PARENT, wp, '2026-11-16T10:00Z')


# ---------- new: FILLED_<D>.ok, the '# peak_rss_gb' line, check skips '#' ----------
def test_known_filled_ends_with_one_peak_line(tmp_path_factory):
    wn, wp = shared_twin(tmp_path_factory, 'complete', complete_world)
    lines = (fdir(wn) / ('FILLED_%s.ok' % D)).read_text().splitlines()
    hashes = [x for x in lines if x.startswith('#')]
    assert len(hashes) == 1 and lines[-1] == hashes[0], lines[-3:]
    m = PEAK_LINE.match(lines[-1])
    assert m, lines[-1]
    assert 0.0 <= float(m.group(1)) <= PEAK_GB
    parent_lines = (fdir(wp) / ('FILLED_%s.ok' % D)).read_text().splitlines()
    names = [x.split(None, 1)[1].strip() for x in lines[:-1]]
    assert names == [x.split(None, 1)[1].strip() for x in parent_lines], 'the parent sha16 lines, same files, same order'
    for x in lines[:-1]:
        h, rel = x.split(None, 1)
        assert re.fullmatch(r'[0-9a-f]{16}', h) and h == sha16(fdir(wn) / rel.strip()), x


def test_planted_check_skips_hash_lines(tmp_path_factory):
    w = P.ran(tmp_path_factory, 'hashline', complete=True)
    assert w['result'].returncode == 0, w['result'].stderr[-2000:]
    mark = fdir(w) / ('FILLED_%s.ok' % D)
    mark.write_text(mark.read_text() + '# a planted comment line, not a sha\n')
    assert one_check(NEW, w) == ('B0 fill OK', 0)
    lines = mark.read_text().splitlines()
    first = lines[0].split(None, 1)
    lines[0] = '0123456789abcdef  ' + first[1]
    mark.write_text('\n'.join(lines) + '\n')
    line, rc = one_check(NEW, w)
    assert line != 'B0 fill OK' and rc == 3, 'a wrong sha line is still caught'


# ---------- new: one stderr line per coin, the union of sealed, refill and zip coins ----------
def union_world(root):
    """ETHUSDT sealed and zipped, ADAUSDT only in the refill and the zips, XRPUSDT only in the zips."""
    sealed = {(D, 5): [('ETHUSDT', i, P.tms(D, 5, i), None) for i in range(10, 15)]}
    zips = {'ETHUSDT': [(i, P.tms(D, 5, i)) for i in range(10, 18)],
            'ADAUSDT': [(i, P.tms(D, 6, i)) for i in range(100, 104)],
            'XRPUSDT': [(i, P.tms(D, 7, i)) for i in range(7, 9)]}
    parts = {5: [('ETHUSDT', i, P.tms(D, 5, i)) for i in range(15, 18)],
             6: [('ADAUSDT', i, P.tms(D, 6, i)) for i in range(100, 104)]}
    return P.plant_world(root / 'w', D, sealed, zips, parts)


def test_known_coin_pass_covers_union(tmp_path_factory):
    wn, wp = shared_twin(tmp_path_factory, 'union', union_world)
    assert wn['result'].returncode == wp['result'].returncode == 0, wn['result'].stderr[-2000:]
    got = coin_lines(wn['result'].stderr)
    assert [g[0] for g in got] == ['ADAUSDT', 'ETHUSDT', 'XRPUSDT'], wn['result'].stderr[-2000:]
    caught = P.read_caught(fdir(wn) / ('CAUGHT_%s.tsv' % D))
    assert caught[('ETHUSDT', 5)] == (8, 5, 8, 100.0)
    assert caught[('ADAUSDT', 6)] == (4, 0, 4, 100.0)
    assert caught[('XRPUSDT', 7)][:3] == (2, 0, 0)
    assert_same_outputs(wn, wp)


def test_known_coin_lines_rss_not_over_peak(tmp_path_factory):
    wn, _ = shared_twin(tmp_path_factory, 'complete', complete_world)
    got = coin_lines(wn['result'].stderr)
    assert [g[0] for g in got] == ['ETHUSDT', 'SOLUSDT'], wn['result'].stderr[-2000:]
    peak = float(PEAK_LINE.match((fdir(wn) / ('FILLED_%s.ok' % D)).read_text().splitlines()[-1]).group(1))
    rss = [float(g[2]) for g in got]
    assert rss == sorted(rss), 'peak RSS so far never goes down'
    assert all(x <= peak + 1e-9 for x in rss)


# ---------- new: (T, t, r) order of two coins' refill rows in one hour ----------
def same_tt_world(root):
    t_same = P.tms(D, 8, 40)
    sealed = {(D, 8): [('ETHUSDT', i, P.tms(D, 8, i - 490), None) for i in range(490, 496)]
              + [('SOLUSDT', 400, P.tms(D, 8, 1), None)]}
    zips = {'ETHUSDT': [(i, P.tms(D, 8, i - 490)) for i in range(490, 496)] + [(499, t_same), (500, t_same)],
            'SOLUSDT': [(400, P.tms(D, 8, 1)), (500, t_same)]}
    parts = {8: [('SOLUSDT', 500, t_same), ('ETHUSDT', 500, t_same), ('ETHUSDT', 499, t_same)]}
    return P.plant_world(root / 'w', D, sealed, zips, parts)


def test_planted_same_T_and_t_two_coins_order(tmp_path_factory):
    wn, wp = shared_twin(tmp_path_factory, 'same_tt', same_tt_world)
    assert wn['result'].returncode == wp['result'].returncode == 0, wn['result'].stderr[-2000:]
    rows = pq.ParquetFile(hour_path(wn, 8)).read().to_pylist()
    seq = {(r['symbol'], r['t']): r['arrival_seq'] for r in rows}
    kept_max = max(seq[('ETHUSDT', i)] for i in range(490, 496))
    kept_max = max(kept_max, seq[('SOLUSDT', 400)])
    order = [seq[('ETHUSDT', 499)], seq[('SOLUSDT', 500)], seq[('ETHUSDT', 500)]]
    assert order[0] > kept_max and order == sorted(order) and len(set(order)) == 3, order
    assert_same_outputs(wn, wp)


# ---------- new: rows with a null symbol, as the parent ----------
def null_world(root):
    sealed = {(D, 9): [(None, 700, P.tms(D, 9, 1), None), (None, 700, P.tms(D, 9, 1), None),
                       (None, 701, P.tms(D, 9, 2), None), ('ETHUSDT', 700, P.tms(D, 9, 3), None)],
              (D, 10): [(None, 701, P.tms(D, 9, 2), None)]}
    zips = {'ETHUSDT': [(700, P.tms(D, 9, 3))]}
    return P.plant_world(root / 'w', D, sealed, zips, {})


def test_planted_null_symbol_as_parent(tmp_path_factory):
    wn, wp = shared_twin(tmp_path_factory, 'nulls', null_world)
    assert wn['result'].returncode == wp['result'].returncode, (wn['result'].stderr[-2000:], wp['result'].stderr[-2000:])
    if wp['result'].returncode == 0:
        assert_same_outputs(wn, wp)
    assert not (fdir(wn) / '.work').exists()


# ---------- new: .work removed at the end, a crashed .work emptied first ----------
def test_known_work_folder_removed(tmp_path_factory):
    wn, _ = shared_twin(tmp_path_factory, 'complete', complete_world)
    assert not (fdir(wn) / '.work').exists()
    assert sorted(p.name for p in fdir(wn).iterdir()) == sorted(['CAUGHT_%s.tsv' % D, 'FILLED_%s.ok' % D, 'feed'])


def test_planted_crashed_work_emptied_first(tmp_path_factory):
    def crashed(root):
        w = P.main_world(root / 'w', complete=True)
        work = w['out'] / ('fill_' + D) / '.work'
        junk = pa.table({'t': pa.array([1000, 999_999], pa.int64()), 'T': pa.array([P.tms(D, 3, 0), P.tms(D, 3, 1)], pa.int64()),
                         'hour': pa.array([3, 3], pa.int64()), 'pos': pa.array([0, 7], pa.int64())})
        for rel in ('keys/ETHUSDT.parquet', 'keys/SOLUSDT.parquet', 'coin/ETHUSDT.parquet', 'hours/hour=03.parquet'):
            (work / rel).parent.mkdir(parents=True, exist_ok=True)
            pq.write_table(junk, work / rel)
        (work / 'keys' / 'DOGEUSDT.parquet').write_bytes(b'not a parquet file')
        return w
    wn = crashed(tmp_path_factory.mktemp('crashed'))
    wn['result'] = fill_with(NEW, wn)
    assert wn['result'].returncode == 0, wn['result'].stderr[-2000:]
    _, wp = shared_twin(tmp_path_factory, 'complete', complete_world)
    assert_same_outputs(wn, wp)
    assert not (fdir(wn) / '.work').exists()
    assert [g[0] for g in coin_lines(wn['result'].stderr)] == ['ETHUSDT', 'SOLUSDT'], 'no coin from the old .work'


# ---------- rules that always hold: random hours, new edition against the parent ----------
@settings(max_examples=4, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(hour=st.integers(0, 23), states=st.lists(st.sampled_from([0, 1, 2, 3]), min_size=1, max_size=60),
       repeat=st.integers(0, 3))
def test_property_two_coins_same_as_parent(tmp_path_factory, hour, states, repeat):
    """Two coins share every id. state 0 = recorder holds it, 1 = refill part has it, 2 = lost, 3 = both coins refilled
    with the same T and t (meaning 7). repeat: sealed rows stored twice."""
    def make(root):
        ids = [(20_000 + k, P.tms(D, hour, k)) for k in range(len(states))]
        sealed, part = [], []
        for coin in ('LINKUSDT', 'DOGEUSDT'):
            sealed += [(coin, i, t, None) for (i, t), s in zip(ids, states) if s == 0]
            part += [(coin, i, t) for (i, t), s in zip(ids, states) if s in (1, 3) and (s == 3 or coin == 'LINKUSDT')]
        sealed += sealed[:repeat]
        zips = {c: ids for c in ('LINKUSDT', 'DOGEUSDT')}
        return P.plant_world(root / 'w', D, {(D, hour): sealed}, zips, {hour: part} if part else {})
    wn, wp = twin(tmp_path_factory, 'prop2', make)
    assert wn['result'].returncode == wp['result'].returncode == 0, wn['result'].stderr[-2000:]
    assert_same_outputs(wn, wp)


# ---------- the real day 20261209 against the reference folder (ruling 1 point 1, ruling 3) ----------
REAL = {}


def card_sample():
    for parent in Path(__file__).resolve().parents:
        state = parent / '.keeper' / 'state.json'
        if state.is_file():
            with open(state) as f:
                first = str(json.load(f).get('card', {}).get('real_sample') or '').split(';')[0].strip()
            if first:
                return Path(first)
            break
    return Path(REAL_SAMPLE)


def read_env(path):
    out = {}
    for line in Path(path).read_text().splitlines():
        if line and not line.startswith('#') and '=' in line:
            k, v = line.split('=', 1)
            out[k.strip()] = v.strip()
    return out


def sample_rss(pid, peaks, stop):
    """Every 2 s, the process's RSS by ps (KB), as testlab measured the parent's 26.8 GB."""
    while not stop.is_set():
        r = subprocess.run(['ps', '-o', 'rss=', '-p', str(pid)], capture_output=True, text=True)
        if r.stdout.strip().isdigit():
            peaks.append(int(r.stdout.strip()))
        stop.wait(2.0)


def real_run(tmp_path_factory):
    """One fill and one check of the real day, shared by the test_real_ tests."""
    if 'run' in REAL:
        return REAL['run']
    assert NEW.is_file(), 'no code yet: %s' % NEW
    sample = card_sample()
    feed = sample.parents[3]
    day = sample.parents[1].name.split('=')[1]
    live = read_env(LIVE_SETTINGS)
    live_refill = Path(live['REFILL_OUT'])
    assert (live_refill / ('REFILL_REPORT_%s.json' % day)).is_file()
    root = tmp_path_factory.mktemp('real')
    out, refill_out = root / 'out', root / 'refill_out'
    out.mkdir()
    refill_out.mkdir()
    settings_file = root / 'SETTINGS_REAL_COPY.env'
    settings_file.write_text('REFILL_OUT=%s\nCACHE_TRADES=%s\n' % (refill_out, live['CACHE_TRADES']))
    tool = root / 'feed_refill.sh'
    tool.write_text('#!/bin/bash\n'
                    'cp "%s/REFILL_REPORT_%s.json" "%s/"\n'
                    'mkdir -p "%s/day=%s"\n'
                    'cp -R "%s/day=%s/." "%s/day=%s/"\n'
                    'echo "REFILL copied from the live output of %s"\n'
                    'exit 0\n' % (live_refill, day, refill_out, refill_out, day, live_refill, day, refill_out, day, day))
    tool.chmod(0o755)
    sealed = feed / 'sealed'
    watched = [sealed / ('day=' + day) / 'trade' / ('hour=%02d.parquet' % h) for h in range(24)]
    watched += [sealed / ('day=' + P.day_shift(day, -1)) / 'trade' / 'hour=23.parquet',
                sealed / ('day=' + P.day_shift(day, 1)) / 'trade' / 'hour=00.parquet']
    watched = [f for f in watched if f.is_file()]
    before = {f: (f.stat().st_size, f.stat().st_mtime_ns) for f in watched}
    py = P.BUILD_PY if Path(P.BUILD_PY).is_file() else sys.executable
    now = '%sT12:00Z' % P.dash(P.day_shift(day, 1))
    proc = subprocess.Popen([py, '-B', str(NEW), 'fill', day, '--out-root', str(out), '--feed', str(feed),
                             '--refill-tool', str(tool), '--settings', str(settings_file), '--now', now],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    peaks, stop = [], threading.Event()
    sampler = threading.Thread(target=sample_rss, args=(proc.pid, peaks, stop), daemon=True)
    sampler.start()
    t0 = time.monotonic()
    stdout, stderr = proc.communicate(timeout=3600)
    took = time.monotonic() - t0
    stop.set()
    sampler.join(5)
    check = run_script(NEW, 'check', day, '--out-root', out, '--now', now)
    REAL['run'] = {'day': day, 'feed': feed, 'out': out, 'rc': proc.returncode, 'stdout': stdout, 'stderr': stderr,
                   'ps_kb': max(peaks) if peaks else None, 'took': took, 'check': check, 'watched': watched,
                   'before': before, 'refill_out': refill_out}
    return REAL['run']


def real_fd(r):
    return r['out'] / ('fill_' + r['day'])


def test_real_reference_caught_bytes_and_b0(tmp_path_factory):
    r = real_run(tmp_path_factory)
    assert r['rc'] == 0, (r['stdout'][-2000:], r['stderr'][-2000:])
    name = 'CAUGHT_%s.tsv' % r['day']
    assert sha16(REFERENCE / name) == REF_CAUGHT_SHA16
    assert (real_fd(r) / name).read_bytes() == (REFERENCE / name).read_bytes()
    assert P.one_line(r['check']) == 'B0 fill OK' and r['check'].returncode == 0


def test_real_reference_rows_every_hour(tmp_path_factory):
    r = real_run(tmp_path_factory)
    assert r['rc'] == 0, r['stderr'][-2000:]
    for hh in range(24):
        rel = Path('feed') / 'sealed' / ('day=' + r['day']) / 'trade' / ('hour=%02d.parquet' % hh)
        got = pq.ParquetFile(real_fd(r) / rel).read()
        ref = pq.ParquetFile(REFERENCE / rel).read()
        diff = same_rows(got, ref)
        assert diff == '', 'hour %02d: %s' % (hh, diff)
        del got, ref
    names = set()
    for hh in range(24):
        rel = Path('feed') / 'sealed' / ('day=' + r['day']) / 'trade' / ('hour=%02d.parquet' % hh)
        tab = pq.ParquetFile(real_fd(r) / rel).read(columns=['symbol', 't'])
        names |= set(pc.unique(tab.column('symbol').cast(pa.string())).to_pylist())
    lookup = pa.array(sorted(n for n in names if n is not None))
    all_keys, n_rows = [], 0
    for hh in range(24):
        rel = Path('feed') / 'sealed' / ('day=' + r['day']) / 'trade' / ('hour=%02d.parquet' % hh)
        tab = pq.ParquetFile(real_fd(r) / rel).read(columns=['symbol', 't'])
        code = pc.index_in(tab.column('symbol').cast(pa.string()), value_set=lookup)
        code = pc.fill_null(code, -1).to_numpy(zero_copy_only=False).astype(np.int64)
        all_keys.append(((code + 1) << 40) | tab.column('t').to_numpy().astype(np.int64))
        n_rows += tab.num_rows
    assert len(np.unique(np.concatenate(all_keys))) == n_rows, 'one row per (symbol, t) in the whole filled day'


def test_real_peak_rss_both_ways(tmp_path_factory):
    r = real_run(tmp_path_factory)
    assert r['rc'] == 0, r['stderr'][-2000:]
    assert r['ps_kb'] is not None, 'ps sampled the fill at least once'
    assert r['ps_kb'] * 1024 / 1024 ** 3 <= PEAK_GB, 'ps peak %.1f GB' % (r['ps_kb'] * 1024 / 1024 ** 3)
    lines = (real_fd(r) / ('FILLED_%s.ok' % r['day'])).read_text().splitlines()
    m = PEAK_LINE.match(lines[-1])
    assert m and float(m.group(1)) <= PEAK_GB, lines[-1]
    assert sum(x.startswith('#') for x in lines) == 1
    ref = (REFERENCE / ('FILLED_%s.ok' % r['day'])).read_text().splitlines()
    assert [x.split()[1] for x in lines[:-1]] == [x.split()[1] for x in ref], 'the parent sha16 lines, same files'
    assert lines[-2].split()[0] == REF_CAUGHT_SHA16


def test_real_busiest_coin_btcusdt(tmp_path_factory):
    """Example 2 (design meaning 3): BTCUSDT's stderr line under 4 GB, its CAUGHT rows the reference's."""
    r = real_run(tmp_path_factory)
    assert r['rc'] == 0, r['stderr'][-2000:]
    btc = [g for g in coin_lines(r['stderr']) if g[0] == 'BTCUSDT']
    assert len(btc) == 1 and float(btc[0][2]) <= PEAK_GB and int(btc[0][1]) > 0, btc
    name = 'CAUGHT_%s.tsv' % r['day']
    mine = [x for x in (real_fd(r) / name).read_text().splitlines() if x.startswith('BTCUSDT\t')]
    ref = [x for x in (REFERENCE / name).read_text().splitlines() if x.startswith('BTCUSDT\t')]
    assert mine == ref and len(ref) == 24
    coins = [g[0] for g in coin_lines(r['stderr'])]
    assert coins == sorted(coins) and len(coins) == len(set(coins)) >= 85


def test_real_day_edge_next_day_hour_00(tmp_path_factory):
    """The guard's day edge: day D is T in [D0, D0 + 86400 s) in ms. Rows of D+1 hour 00 with T in D are counted (in the
    reference CAUGHT bytes) but stay in D+1; no filled hour holds a row whose T is outside D unless the sealed hour of D
    stored it; every added row (recv_wall_ns = T x 1e6) sits in the hour of its T."""
    r = real_run(tmp_path_factory)
    assert r['rc'] == 0, r['stderr'][-2000:]
    day = r['day']
    d0 = P.day0_ms(day)
    n00 = r['feed'] / 'sealed' / ('day=' + P.day_shift(day, 1)) / 'trade' / 'hour=00.parquet'
    assert n00.is_file(), 'D+1 hour 00 must be in the feed: the 00:00 UTC edge'
    edge = pq.ParquetFile(n00).read(columns=['symbol', 't', 'T'])
    late = edge.filter(pc.less(edge.column('T'), d0 + DAY))
    own = set()
    for hh in range(24):
        src = pq.ParquetFile(r['feed'] / 'sealed' / ('day=' + day) / 'trade' / ('hour=%02d.parquet' % hh))
        tab = src.read(columns=['symbol', 't', 'T'])
        sel = tab.filter(pc.greater_equal(tab.column('T'), d0 + DAY - H))
        own |= set(zip(sel.column('symbol').cast(pa.string()).to_pylist(), sel.column('t').to_pylist()))
    late_only = set(zip(late.column('symbol').cast(pa.string()).to_pylist(), late.column('t').to_pylist())) - own
    filled_keys = set()
    for hh in range(24):
        tab = pq.ParquetFile(real_fd(r) / 'feed' / 'sealed' / ('day=' + day) / 'trade' / ('hour=%02d.parquet' % hh)).read(
            columns=['symbol', 't', 'T', 'recv_wall_ns'])
        big_t = tab.column('T').to_numpy()
        recv = pc.fill_null(tab.column('recv_wall_ns'), -1).to_numpy(zero_copy_only=False)
        added = recv == big_t * 1_000_000
        assert np.all((big_t[added] >= d0 + hh * H) & (big_t[added] < d0 + (hh + 1) * H)), 'added rows in the hour of T'
        if hh == 23:
            filled_keys = set(zip(tab.column('symbol').cast(pa.string()).to_pylist(), tab.column('t').to_pylist()))
    assert not (late_only & filled_keys), 'a late row of D+1 hour 00 is counted, never copied into D'


def test_real_inputs_untouched_and_work_removed(tmp_path_factory):
    r = real_run(tmp_path_factory)
    assert r['rc'] == 0, r['stderr'][-2000:]
    assert {f: (f.stat().st_size, f.stat().st_mtime_ns) for f in r['watched']} == r['before'], 'live sealed files untouched'
    assert sorted(p.name for p in r['out'].iterdir()) == ['fill_' + r['day']]
    assert not (real_fd(r) / '.work').exists()
