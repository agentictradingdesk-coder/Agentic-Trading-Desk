"""T2 tests of old_day_part_swap_v1_1 for lab owner rulings 6 and 7 (tester, 15 Dec 2026), from answers.toml claims
and the rulings only (src/ is not read before T3).

Real layout read 15 Dec 2026: root_20261212/COMPARE_20261212.tsv has the header part, verdict, cells_changed,
compare_file, carry_root, carry_fp, and HOLES reads "NOT BUILT"; year_ready_v2.py (DAILY_CHAIN_V1_0_2) takes
make|check --day D ... --out DIR, writes --out/READY_<D>_<mode>.tsv (step what day state rc seconds detail), exit 0 every
item OK, 3 a maker failed or an item MISSING. The fake maker below keeps that interface and logs each call.
"""
import json
import os
import tempfile
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from helpers_rs import DAYS, PARTS, Store, receipt_schema, same_part, sha_file, write_part
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

M, N = DAYS[-1], '20230104'
NAMES = ['producers', 'reader-map', 'for', 'k', 'kf', 'seller', 'ext', 'first-day', 'day-build', 'pk', 'fire-reader',
         'fill', 'workers', 'fire-kinds']
COMPARE_HEAD = 'part\tverdict\tcells_changed\tcompare_file\tcarry_root\tcarry_fp\n'
FAKE_MAKER = '''"""planted year_ready: logs its call, writes READY_<D>_<mode>.tsv, exit from rc_<mode> beside it"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[1:]
mode = argv[0]
day = argv[argv.index('--day') + 1]
out = argv[argv.index('--out') + 1]
with open(os.path.join(here, 'calls.jsonl'), 'a') as f:
    f.write(json.dumps({'mode': mode, 'day': day, 'out': out}) + '\\n')
rc_file = os.path.join(here, 'rc_' + mode)
rc = int(open(rc_file).read()) if os.path.exists(rc_file) else 0
os.makedirs(out, exist_ok=True)
state = 'OK' if rc == 0 else ('MISSING' if mode == 'check' else 'FAILED')
with open(os.path.join(out, 'READY_%s_%s.tsv' % (day, mode)), 'w') as f:
    f.write('step\\twhat\\tday\\tstate\\trc\\tseconds\\tdetail\\n')
    f.write('check_packs\\ttrades_v1\\t%s\\t%s\\t-\\t-\\tplanted\\n' % (day, state))
sys.exit(rc)
'''


class Store67(Store):
    """the planted store with a COMPARE file and NOT_RECORDED table per root, empty-exchange receipt rows, a fake
    year_ready maker and its settings file"""

    def __init__(self, base, **kw):
        super().__init__(base, **kw)
        b = self.base
        self.pack_maker = b / 'ready' / 'year_ready_fake.py'
        self.put(self.pack_maker, FAKE_MAKER.encode())
        self.calls = self.pack_maker.parent / 'calls.jsonl'
        env = b / 'ready_env'
        values = {'first-day': '20220101', 'workers': '1', 'fire-kinds': 'engine'}
        for name in ('producers', 'reader-map', 'day-build', 'fire-reader', 'fill'):
            values[name] = str(self.put(env / (name + '.txt'), b'# planted\n'))
        for name in ('for', 'k', 'kf', 'seller', 'ext', 'pk'):
            (env / name).mkdir(parents=True)
            values[name] = str(env / name)
        self.settings_file = b / 'ready_settings.tsv'
        self.write_settings(values)
        for day in DAYS:
            self.write_compare(day, {p: 'CHANGED' for p in PARTS})
            table = b'venue\tname\nbinance-futures\tnone_%s\n' % day.encode()
            self.put(self.fu / ('NOT_RECORDED_%s.tsv' % day), table)
            self.put(self.root(day) / 'fu' / ('NOT_RECORDED_%s.tsv' % day), table)
        self.add_empty_exchange_rows()

    def write_settings(self, values):
        """the two-column settings file, name and value"""
        self.settings = dict(values)
        self.settings_file.write_text(''.join('%s\t%s\n' % kv for kv in values.items()))

    def write_compare(self, day, verdicts):
        """root COMPARE_D.tsv in the real columns, one row per part"""
        lines = [COMPARE_HEAD] + ['%s\t%s\t0\t\t%s\t%s\n' % (p, v, self.root(day), '0' * 64)
                                  for p, v in verdicts.items()]
        (self.root(day) / ('COMPARE_%s.tsv' % day)).write_text(''.join(lines))

    def add_empty_exchange_rows(self):
        """the receipt's own tables (FILL, LATE, NOT_RECORDED, UNION) as input rows with an empty exchange; two days
        name other bytes for them, which must not be read as a feed file clash"""
        schema = receipt_schema()
        for n, day in enumerate(DAYS[:2]):
            path = self.root(day) / 'RECEIPT.parquet'
            rows = pq.ParquetFile(path).read().to_pylist()
            for kind in ('FILL', 'LATE', 'NOT_RECORDED', 'UNION'):
                rows.append({'day': day, 'stamp': '20230105T000000Z', 'tool_edition': 'day_rebuild_seller V0.1',
                             'result': 'DONE', 'reason': '', 'row_kind': 'input', 'exchange': '', 'kind': kind,
                             'symbol': '', 'file_day': '2023-01-02', 'source': 'table', 'source_root': str(self.root(day)),
                             'sha256': ('%x' % (n + 1)) * 64, 'bytes': 10 + n})
            full = [{name: r.get(name) for name in schema.names} for r in rows]
            pq.write_table(pa.Table.from_pylist(full, schema=schema), path)

    def argv(self, dry=False, min_free_gb=None, busy=()):
        """the command with --ready-settings added"""
        a = super().argv(dry=dry, min_free_gb=min_free_gb, busy=busy)
        a[a.index('--pack-maker') + 1] = str(self.pack_maker)
        return a[:-2] + ['--ready-settings', str(self.settings_file)] + a[-2:]

    def maker_calls(self):
        """every call the fake maker logged"""
        if not self.calls.exists():
            return []
        return [json.loads(line) for line in self.calls.read_text().splitlines() if line]

    def set_rc(self, mode, rc):
        """the exit code the fake maker gives in one mode"""
        (self.pack_maker.parent / ('rc_' + mode)).write_text(str(rc))

    def run(self, **kw):
        """one call; returns (exit code, receipt rows)"""
        if self.calls.exists():
            self.calls.unlink()
        return super().run(**kw)


@pytest.fixture
def store(tmp_path):
    """a fresh planted store for rulings 6 and 7"""
    return Store67(tmp_path)


def old_holds_only_ready(store):
    """a refusal or a dry run moves nothing to the old folder: only the year_ready check output under it"""
    if not store.old.exists():
        return True
    return all('ready' in p.relative_to(store.old).parts[:1] or p.name == 'ready' for p in store.old.rglob('*'))


def refused(store, *needles):
    """run once on a planted fault: exit 2, every row day REFUSED with the needles, nothing changed"""
    before = store.snapshot()
    rc, rows = store.run()
    assert rc == 2, rc
    bad = [r for r in rows if r['verdict'] == 'REFUSED']
    assert {r['day'] for r in bad} == set(DAYS)
    for r in bad:
        for needle in needles:
            assert needle in r['reason'], (needle, r['reason'])
    assert not [r for r in rows if r['verdict'] in ('SWAPPED', 'PLANNED')]
    assert store.snapshot() == before, 'a refusal changes nothing'
    assert old_holds_only_ready(store)
    assert not [c for c in store.maker_calls() if c['mode'] == 'make'], 'a refusal never makes'
    return rows


def full(store):
    """a full run that must not refuse"""
    rc, rows = store.run()
    assert rc in (0, 3), [r['reason'] for r in rows if r['verdict'] == 'REFUSED']
    assert not [r for r in rows if r['verdict'] == 'REFUSED']
    return rc, rows


# ---------------------------------------------------------------- ruling 6: parts the root does not hold

def test_known_not_built_and_absent_parts_left_as_stored(store):
    """ruling 6 d2: a live part named NOT BUILT in COMPARE, or absent from it, stays as stored: LEFT_AS_STORED"""
    day = DAYS[1]
    live = store.live_day(day)
    write_part(live, 'HOLES', day, 'old')
    write_part(live, 'X1.HLFLOWX', day, 'old')
    store.write_compare(day, dict({p: 'CHANGED' for p in PARTS}, HOLES='NOT BUILT'))
    keep = {p: [(f.name, sha_file(f)) for f in sorted((live / p).iterdir())] for p in ('HOLES', 'X1.HLFLOWX')}
    rc, rows = full(store)
    left = {Path(r['path']).name: r for r in rows if r['verdict'] == 'LEFT_AS_STORED'}
    assert set(left) == {'HOLES', 'X1.HLFLOWX'}, sorted(left)
    for part, r in left.items():
        assert r['place'] == 'lab_part' and r['day'] == day
        assert part in r['reason']
        assert r['old_sha256'] == r['new_sha256'] and len(r['old_sha256']) == 64
        assert [(f.name, sha_file(f)) for f in sorted((live / part).iterdir())] == keep[part]
    for part in PARTS:
        assert same_part(live / part, store.root_days(day) / ('day=%s' % day) / part)
    assert rc == 0 or [r for r in rows if r['check'] not in ('', None, 'PASS', 'SECOND_NAME_OLD_BYTES')]


def test_planted_missing_part_compare_names_built_is_refused(store):
    """ruling 6 d2: a live part the root lacks while its COMPARE lists it as built is still refused"""
    day = DAYS[1]
    write_part(store.live_day(day), 'X1.GONE', day, 'old')
    store.write_compare(day, dict({p: 'CHANGED' for p in PARTS}, **{'X1.GONE': 'CHANGED'}))
    refused(store, 'root of %s misses the live part X1.GONE' % day)


def test_planted_root_without_compare_is_refused(store):
    """ruling 6 d2: a root with no COMPARE_D.tsv is refused"""
    (store.root(DAYS[0]) / ('COMPARE_%s.tsv' % DAYS[0])).unlink()
    refused(store, DAYS[0], 'COMPARE')


def test_known_empty_exchange_rows_are_not_feed_files(store):
    """ruling 6 d1: RECEIPT input rows with an empty exchange are not feed files: no clash reason, no feed row"""
    rc, rows = full(store)
    for r in rows:
        assert 'name other bytes' not in (r['reason'] or '')
        if r['place'] == 'feed_file':
            assert '__' not in Path(r['path']).name, r['path']


def test_known_not_recorded_same_is_listed_same_fill(store):
    """ruling 6 d1: NOT_RECORDED_D.tsv stays as stored and is listed SAME, place fill, one row per day"""
    before = {d: sha_file(store.fu / ('NOT_RECORDED_%s.tsv' % d)) for d in DAYS}
    rc, rows = full(store)
    nr = [r for r in rows if Path(r['path']).name.startswith('NOT_RECORDED_')]
    assert sorted(r['day'] for r in nr) == DAYS
    for r in nr:
        assert r['place'] == 'fill' and r['verdict'] == 'SAME'
        assert r['old_sha256'] == r['new_sha256'] == before[r['day']]
    assert {d: sha_file(store.fu / ('NOT_RECORDED_%s.tsv' % d)) for d in DAYS} == before


def test_planted_not_recorded_differs_is_refused(store):
    """ruling 6 d1: a root NOT_RECORDED table with another sha256 than the store copy is refused"""
    day = DAYS[1]
    store.put(store.root(day) / 'fu' / ('NOT_RECORDED_%s.tsv' % day), b'venue\tname\nother\n')
    refused(store, 'root of %s has another NOT_RECORDED_%s.tsv' % (day, day))


# ---------------------------------------------------------------- ruling 7: the year_ready maker and its settings

def test_known_full_run_calls_maker_the_nightly_way(store):
    """ruling 7 d2 as changed by ruling old_day_part_swap_v1_1__T2__20261215T073123Z (after ruling 9): check --day N
    before, one make --day M, check --day M after, check --day N after; no check of M before the first make; never
    make N; every --out a folder under --old"""
    rc, rows = full(store)
    calls = store.maker_calls()
    makes = [c for c in calls if c['mode'] == 'make']
    assert [c['day'] for c in makes] == [M]
    assert sorted(c['day'] for c in calls if c['mode'] == 'check') == [M, N, N]
    first_make = calls.index(makes[0])
    before = [c for c in calls[:first_make] if c['mode'] == 'check']
    after = [c for c in calls[first_make:] if c['mode'] == 'check']
    assert [c['day'] for c in before] == [N], before
    assert sorted(c['day'] for c in after) == [M, N], after
    for c in calls:
        assert Path(c['out']).resolve().is_relative_to(store.old.resolve()), c['out']


def test_known_dry_checks_n_and_never_makes(store):
    """ruling 7 d2b and d6 as changed by ruling old_day_part_swap_v1_1__T2__20261215T073123Z: --dry runs check --day N
    (rc 0), no check of M, makes nothing, changes no store, lists PLANNED"""
    before = store.snapshot()
    rc, rows = store.run(dry=True)
    assert rc == 0, [r['reason'] for r in rows if r['verdict'] == 'REFUSED']
    calls = store.maker_calls()
    assert not [c for c in calls if c['mode'] == 'make']
    assert [c for c in calls if c['mode'] == 'check' and c['day'] == N]
    assert not [c for c in calls if c['mode'] == 'check' and c['day'] == M]
    assert [r for r in rows if r['verdict'] == 'PLANNED']
    assert store.snapshot() == before
    assert old_holds_only_ready(store)


def test_planted_make_fails_after_renames_exit_3_swap_stands(store):
    """ruling 7 d2g: a make with rc not 0 after the renames: exit 3, the swap stands, the receipt names the READY tsv"""
    store.set_rc('make', 3)
    rc, rows = store.run()
    assert rc == 3
    assert not [r for r in rows if r['verdict'] == 'REFUSED']
    for day in DAYS:
        for part in PARTS:
            assert same_part(store.live_day(day) / part, store.root_days(day) / ('day=%s' % day) / part)
    assert [r for r in rows if 'READY_%s_make.tsv' % M in (r['check'] or '')]


@pytest.mark.parametrize('change, needle', [
    ({'drop': 'fill'}, 'fill'),
    ({'add': ('colour', 'blue')}, 'colour'),
    ({'set': ('producers', '/nonexistent/planted/producers.txt')}, '/nonexistent/planted/producers.txt'),
    ({'same_k_kf': True}, 'kf'),
])
def test_planted_bad_ready_settings_refused(store, change, needle):
    """ruling 7 d3: a missing name, an unknown name, a path not on disk, or k equal to kf is refused at plan time"""
    values = dict(store.settings)
    if 'drop' in change:
        values.pop(change['drop'])
    if 'add' in change:
        values[change['add'][0]] = change['add'][1]
    if 'set' in change:
        values[change['set'][0]] = change['set'][1]
    if 'same_k_kf' in change:
        values['kf'] = values['k']
    store.write_settings(values)
    refused(store, needle)


@settings(max_examples=6, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(st.sampled_from(NAMES))
def test_property_any_missing_settings_name_refuses_and_names_it(name):
    """ruling 7 d3: whichever name is missing, the call refuses before any change and names it"""
    with tempfile.TemporaryDirectory() as tmp:
        s = Store67(tmp)
        values = dict(s.settings)
        values.pop(name)
        s.write_settings(values)
        refused(s, name)


def test_recount_left_as_stored_and_fill_rows(store):
    """a separate count: LEFT_AS_STORED rows = live parts the root lacks whose COMPARE says NOT BUILT or nothing;
    fill SAME rows = days whose two NOT_RECORDED tables have one sha256"""
    for day in DAYS:
        write_part(store.live_day(day), 'HOLES', day, 'old')
        store.write_compare(day, dict({p: 'CHANGED' for p in PARTS}, HOLES='NOT BUILT'))
    write_part(store.live_day(DAYS[0]), 'X1.HLPX', DAYS[0], 'old')
    want_left = set()
    for day in DAYS:
        root = store.root_days(day) / ('day=%s' % day)
        listed = {}
        for line in (store.root(day) / ('COMPARE_%s.tsv' % day)).read_text().splitlines()[1:]:
            part, verdict = line.split('\t')[:2]
            listed[part] = verdict
        for p in store.live_day(day).iterdir():
            if p.is_dir() and not (root / p.name).exists() and listed.get(p.name, 'NOT BUILT') == 'NOT BUILT':
                want_left.add((day, p.name))
    want_fill = {d for d in DAYS if sha_file(store.fu / ('NOT_RECORDED_%s.tsv' % d))
                 == sha_file(store.root(d) / 'fu' / ('NOT_RECORDED_%s.tsv' % d))}
    rc, rows = full(store)
    got_left = {(r['day'], Path(r['path']).name) for r in rows if r['verdict'] == 'LEFT_AS_STORED'}
    got_fill = {r['day'] for r in rows if r['place'] == 'fill' and r['verdict'] == 'SAME'
                and Path(r['path']).name.startswith('NOT_RECORDED_')}
    assert got_left == want_left
    assert got_fill == want_fill


def test_speed_planted_stop_with_maker_under_30s(store):
    """N5: the planted stop with its year_ready calls and a dry run take under 30 s"""
    t0 = time.perf_counter()
    store.run(dry=True)
    full(store)
    assert time.perf_counter() - t0 < 30


def test_known_receipt_never_names_a_real_path(store):
    """R7: every path of the receipt lies in the planted store (no path written in the code)"""
    rc, rows = full(store)
    base = os.path.realpath(store.base)
    for r in rows:
        if r['path'] and r['place'] != 'disk':
            assert os.path.realpath(r['path']).startswith(base), r['path']
