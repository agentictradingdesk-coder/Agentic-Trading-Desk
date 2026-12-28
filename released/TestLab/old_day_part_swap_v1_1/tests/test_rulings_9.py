"""T2 tests of old_day_part_swap_v1_1 for lab owner ruling 9 (tester, 15 Dec 2026), from answers.toml and the ruling
only (src/ is not read before T3).

Ruling 9: the nightly's roll deletes every marker of a reader-day before N's cut, so after M's nightly `check --day M`
is rc 3 on the real store. Before any change (and on --dry) the tool runs `check --day N` and refuses only when an
item is MISSING whose day (the READY tsv day column) is before N: "year ready check of N misses items before N:
<READY tsv path>". After the renames: make --day M once, then check --day M rc 0, then check --day N (MISSING after =
MISSING before plus LEFT_FOR_NIGHTLY). make --day N is never run.

Real READY tsv read 15 Dec 2026 (ops/testlab/drt_row/READY_20261213_check_0718Z.tsv): a first comment line
'# READY <D> check: rc 3, n items MISSING (year_ready_v2.py)', then the header step what day state rc seconds detail;
'packs' rows with day '-' and state PENDING; check_packs / check_fire_list / check_fill rows with day YYYYMMDD, state OK
or MISSING, detail 'no marker' for a missing pack. The planted maker below writes that form from marker files, so a
make really restores what the markers lack and a check really reads them.
"""
import json
import os
import tempfile
import time
from pathlib import Path

import pytest
from helpers_rs import DAYS, LATER, PARTS, Store, same_part
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

M, N = DAYS[-1], LATER
ROLL_MAKER = '''"""planted year_ready with markers: check reads them, make writes what they lack; logs each call"""
import json, os, shutil, sys
here = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[1:]
mode = argv[0]
day = argv[argv.index('--day') + 1]
out = argv[argv.index('--out') + 1]
with open(os.path.join(here, 'calls.jsonl'), 'a') as f:
    f.write(json.dumps({'mode': mode, 'day': day, 'out': out}) + '\\n')
with open(os.path.join(here, 'windows.json')) as f:
    window = json.load(f)[day]
marks = os.path.join(here, 'markers')
os.makedirs(marks, exist_ok=True)
rc_file = os.path.join(here, 'rc_' + mode)
forced = int(open(rc_file).read()) if os.path.exists(rc_file) else 0
rows = [('packs', 'trades_v1', '-', 'PENDING', '-', '-', 'COIN_C10: PENDING FID')]
if mode == 'make' and forced == 0:
    for step, what, d in window:
        open(os.path.join(marks, '%s_%s_%s' % (step, what, d)), 'w').close()
missing = 0
for step, what, d in window:
    ok = os.path.exists(os.path.join(marks, '%s_%s_%s' % (step, what, d)))
    missing += 0 if ok else 1
    rows.append((step, what, d, 'OK' if ok else 'MISSING', '-', '-', '1 marker(s)' if ok else 'no marker'))
rc = forced if forced else (3 if missing and mode == 'check' else 0)
os.makedirs(out, exist_ok=True)
name = 'READY_%s_%s.tsv' % (day, mode)
text = '# READY %s %s: rc %d, %d items MISSING (year_ready_v2.py)\\n' % (day, mode, rc, missing)
text += 'step\\twhat\\tday\\tstate\\trc\\tseconds\\tdetail\\n' + ''.join('\\t'.join(r) + '\\n' for r in rows)
with open(os.path.join(out, name), 'w') as f:
    f.write(text)
log = os.path.join(here, 'ready_log')
os.makedirs(log, exist_ok=True)
with open(os.path.join(log, '%03d_%s' % (len(os.listdir(log)), name)), 'w') as f:
    f.write(text)
sys.exit(rc)
'''


def window_of(day):
    """the planted reader window of a build day: trades_v1 packs and fill of the build day and the two days before it,
    and the build day's own fire list"""
    days = (DAYS + [LATER])
    i = days.index(day)
    items = []
    for d in days[max(0, i - 2):i + 1]:
        items += [['check_packs', 'trades_v1', d], ['check_fill', 'trades_v1', d]]
    return items + [['check_fire_list', 'engine', day]]


class Store9(Store):
    """the planted store with a year_ready that reads and writes markers; the state after M's nightly: every item of
    M's window made, N's own items not yet"""

    def __init__(self, base, **kw):
        super().__init__(base, **kw)
        self.put(self.pack_maker, ROLL_MAKER.encode())
        self.here = self.pack_maker.parent
        self.marks = self.here / 'markers'
        self.marks.mkdir(exist_ok=True)
        (self.here / 'windows.json').write_text(json.dumps({d: window_of(d) for d in DAYS + [LATER]}))
        for step, what, d in window_of(M):
            self.mark(step, what, d).touch()

    def mark(self, step, what, day):
        """the marker file of one item"""
        return self.marks / ('%s_%s_%s' % (step, what, day))

    def roll(self):
        """as the real nightly of M does for N: every marker of a reader-day before N's cut is deleted"""
        cut = window_of(N)[0][2]
        for p in list(self.marks.iterdir()):
            if p.name.rsplit('_', 1)[1] < cut:
                p.unlink()

    def drop(self, day):
        """a damaged next window: the pack marker of one day is gone"""
        self.mark('check_packs', 'trades_v1', day).unlink()

    def run(self, **kw):
        """one call with a fresh call log and READY log"""
        if self.calls.exists():
            self.calls.unlink()
        log = self.here / 'ready_log'
        if log.exists():
            for p in log.iterdir():
                p.unlink()
        return super().run(**kw)

    def ready_log(self):
        """(name, text) of every READY tsv the maker wrote in this run, in call order"""
        log = self.here / 'ready_log'
        if not log.exists():
            return []
        return [(p.name.split('_', 1)[1], p.read_text()) for p in sorted(log.iterdir())]


@pytest.fixture
def store(tmp_path):
    """a fresh planted store for ruling 9"""
    return Store9(tmp_path)


def missing_of(text):
    """a separate reader of a READY tsv: (what, day) of every MISSING row, the comment line skipped"""
    lines = [ln for ln in text.splitlines() if ln and not ln.startswith('#')]
    head = lines[0].split('\t')
    got = set()
    for ln in lines[1:]:
        r = dict(zip(head, ln.split('\t')))
        if r['state'] == 'MISSING':
            got.add((r['step'], r['what'], r['day']))
    return got


def only_ready_under_old(store):
    """a refusal or a dry run moves nothing to the old folder: only the year_ready output under it"""
    if not store.old.exists():
        return True
    return all('ready' in p.relative_to(store.old).parts[:1] or p.name == 'ready' for p in store.old.rglob('*'))


def refused_on(store, *needles):
    """exit 2, every row day REFUSED with the needles, nothing changed, nothing made"""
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
    assert only_ready_under_old(store)
    assert not [c for c in store.maker_calls() if c['mode'] == 'make'], 'a refusal never makes'
    return rows


def full_ok(rc, rows):
    """a full run that is not refused and whose after checks pass except the built marker check: the planted store has
    no built_marker_v2 near --built, so rc 3 is accepted (as in test_row_swap.full_run) only when every row whose check
    is not PASS is a marker row naming built_marker_v2 (builder dispute 15 Dec 07:28Z)"""
    assert not [r for r in rows if r['verdict'] == 'REFUSED'], [r['reason'] for r in rows if r['verdict'] == 'REFUSED']
    bad = [(r['place'], r['check']) for r in rows if r['check'] not in ('', None, 'SECOND_NAME_OLD_BYTES')
           and 'PASS' not in r['check']]
    assert rc in (0, 3), (rc, bad)
    others = [b for b in bad if not (b[0] == 'marker' and 'built_marker_v2' in b[1])]
    assert not others, others
    assert rc == 0 or bad, 'rc 3 only for a failed marker check'


def test_known_rolled_store_dry_run_is_not_refused(store):
    """ruling 9 d1-d2 and d6: after the planted roll check --day M would be rc 3, yet --dry checks N, refuses nothing,
    makes nothing, changes nothing and lists PLANNED"""
    store.roll()
    assert not store.mark('check_packs', 'trades_v1', DAYS[0]).exists()
    before = store.snapshot()
    rc, rows = store.run(dry=True)
    assert rc == 0, [r['reason'] for r in rows if r['verdict'] == 'REFUSED']
    assert not [r for r in rows if r['verdict'] == 'REFUSED']
    calls = store.maker_calls()
    assert [c for c in calls if c['mode'] == 'check' and c['day'] == N]
    assert not [c for c in calls if c['mode'] == 'make']
    assert [r for r in rows if r['verdict'] == 'PLANNED']
    assert store.snapshot() == before
    assert only_ready_under_old(store)


def test_known_rolled_store_full_run_remakes_dropped_day(store):
    """ruling 9 d3-d4: the stop is not refused; one make --day M remakes the dropped first day; check M after rc 0;
    check N before and after; never make N; every --out under --old"""
    store.roll()
    rc, rows = store.run()
    full_ok(rc, rows)
    calls = store.maker_calls()
    makes = [c for c in calls if c['mode'] == 'make']
    assert [c['day'] for c in makes] == [M]
    first = calls.index(makes[0])
    assert [c for c in calls[:first] if c['mode'] == 'check' and c['day'] == N], 'check N before the make'
    assert [c for c in calls[first:] if c['mode'] == 'check' and c['day'] == M], 'check M after the make'
    assert [c for c in calls[first:] if c['mode'] == 'check' and c['day'] == N], 'check N after'
    for step, what, d in window_of(M):
        assert store.mark(step, what, d).exists(), (step, what, d)
    for c in calls:
        assert Path(c['out']).resolve().is_relative_to(store.old.resolve()), c['out']
    for day in DAYS:
        for part in PARTS:
            assert same_part(store.live_day(day) / part, store.root_days(day) / ('day=%s' % day) / part)


def test_planted_check_of_n_misses_a_day_before_n_is_refused(store):
    """ruling 9 d2: check --day N with a MISSING item of a day before N refuses before any change, naming the READY tsv"""
    store.drop(DAYS[1])
    rows = refused_on(store, 'year ready check of %s misses items before %s' % (N, N))
    assert all('READY_%s_check.tsv' % N in r['reason'] for r in rows if r['verdict'] == 'REFUSED')


def test_planted_rolled_and_damaged_next_window_is_refused(store):
    """ruling 9 d2 with the roll: a dropped first day of M (outside N's window) is no reason, but a gap inside N's
    window before N still refuses"""
    store.roll()
    store.drop(M)
    refused_on(store, 'year ready check of %s misses items before %s' % (N, N))


def test_known_missing_items_of_n_alone_do_not_refuse(store):
    """ruling 9 d2: N's own items (packs, fire list, trades fill) are missing before N's nightly and never refuse; on
    the rolled store N's check shows only them"""
    store.roll()
    before = store.snapshot()
    rc, rows = store.run(dry=True)
    assert rc == 0, [r['reason'] for r in rows if r['verdict'] == 'REFUSED']
    checks = [t for n, t in store.ready_log() if n == 'READY_%s_check.tsv' % N]
    assert checks, 'check --day N ran'
    assert {d for _, _, d in missing_of(checks[0])} == {N}
    assert store.snapshot() == before


def test_known_receipt_check_names_check_of_n_before(store):
    """ruling 9 d6: the receipt check column names 'year_ready check of N before', with PASS when nothing before N
    is missing; no check names 'check of M before'"""
    store.roll()
    rc, rows = store.run(dry=True)
    texts = [r['check'] or '' for r in rows]
    named = [t for t in texts if 'year_ready check of %s before' % N in t]
    assert named, texts
    assert all('PASS' in t for t in named), named
    assert not [t for t in texts if 'check of %s before' % M in t]


@settings(max_examples=5, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(st.sampled_from([(step, what, d) for step, what, d in window_of(N) if d != N]),
       st.booleans())
def test_property_any_missing_item_before_n_refuses(item, rolled):
    """ruling 9 d2: whichever item of N's window before N is missing, rolled or not, the stop refuses before any
    change and names the READY tsv of N"""
    with tempfile.TemporaryDirectory() as tmp:
        s = Store9(tmp)
        if rolled:
            s.roll()
        s.mark(*item).unlink()
        rows = refused_on(s, 'year ready check of %s misses items before %s' % (N, N))
        assert all('READY_%s_check.tsv' % N in r['reason'] for r in rows if r['verdict'] == 'REFUSED')


def test_recount_missing_after_equals_before_plus_left_for_nightly(store):
    """a separate recount from the READY tsvs the maker wrote: before the swap no MISSING item of N's check has a day
    before N; after, check M has no MISSING item and check N's MISSING set = before plus the LEFT_FOR_NIGHTLY items"""
    store.roll()
    rc, rows = store.run()
    log = store.ready_log()
    n_checks = [missing_of(t) for n, t in log if n == 'READY_%s_check.tsv' % N]
    m_checks = [missing_of(t) for n, t in log if n == 'READY_%s_check.tsv' % M]
    assert len(n_checks) == 2, [n for n, _ in log]
    assert not [i for i in n_checks[0] if i[2] < N]
    assert m_checks and m_checks[-1] == set()
    nightly = {r['path'] for r in rows if r['verdict'] == 'LEFT_FOR_NIGHTLY'}
    assert len(n_checks[1]) == len(n_checks[0]) + len(nightly)
    assert n_checks[0] <= n_checks[1]
    full_ok(rc, rows)


def test_speed_rolled_stop_under_30s(store):
    """N5: the planted rolled stop, a dry run and the real run, take under 30 s"""
    store.roll()
    t0 = time.perf_counter()
    rc_dry, _ = store.run(dry=True)
    rc_full, rows = store.run()
    assert time.perf_counter() - t0 < 30
    assert rc_dry == 0
    full_ok(rc_full, rows)


def test_known_dry_reads_no_check_of_m_before(store):
    """ruling 9 d1-d2: check --day M is withdrawn before the swap: a --dry run never calls it"""
    store.roll()
    store.run(dry=True)
    assert not [c for c in store.maker_calls() if c['mode'] == 'check' and c['day'] == M]
    assert [c for c in store.maker_calls() if c['mode'] == 'check' and c['day'] == N]
    assert os.path.realpath(store.old).startswith(os.path.realpath(store.base))
