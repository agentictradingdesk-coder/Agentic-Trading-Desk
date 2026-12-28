"""TEST2 tests for the LOAD GATE (gatekeeper V4; LAB1 ruling hb/LAB1 2026-10-23T13:20:39Z; owner LIVE4, builder BUILD1), written FIRST.
Planted health rows (the feed_v2 row shape, one a minute) and load samples; seconds; no network, no real gate file.
Run: GATE_TARGET=code (default) or oracle; pytest -q. Mutants: run_teeth_gate_v4.py. V3's tests (tests/gatekeeper/test_feed_gatekeeper.py)
must stay green on V4 too (stall rules, whole write, log on change)."""
import os, sys, tempfile, time
import pytest

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import gate_iface_v4 as G

NOW = 1_761_225_600                                         # a planted clock (epoch s)


def utc(t):
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))


def row(t, write, recv=None, bt_write=None):
    s = {k: {'write_lag_ms': {'p50': 50.0, 'p99': float(write)}, 'lag_ms': {'p50': 80.0, 'p99': float(recv if recv is not None else 200)},
             'frames_s': 100.0} for k in ('trade', 'aggTrade', 'depth')}
    s['bookTicker'] = {'write_lag_ms': {'p99': float(bt_write if bt_write is not None else 100)}, 'lag_ms': {'p99': 1400.0}, 'frames_s': 900.0}
    return {'utc': utc(t), 'streams': s, 'conns': {}, 'disk_stopped': False}


def rows(writes, recvs=None, end=NOW):
    n = len(writes); recvs = recvs or [200] * n
    return [row(end - 60 * (n - 1 - i), w, r) for i, (w, r) in enumerate(zip(writes, recvs))]


def loads(vals, end=NOW):
    n = len(vals)
    return [{'t': end - 60 * (n - 1 - i), 'load1': float(l), 'idle_pct': float(i_)} for i, (l, i_) in enumerate(vals)]


CALM = [(5, 80)] * 8


# ---------------------------------------------------------------- PAUSE triggers
def test_write_lag_over_half_second_pauses():
    assert G.decide_v4(rows([200] * 7 + [520]), loads(CALM), 'RUN', NOW)[0] == 'PAUSE'
    assert G.decide_v4(rows([200] * 7 + [500]), loads(CALM), 'RUN', NOW)[0] == 'RUN'           # 0.5 s itself is not over


def test_today_12_11_shape_pauses():
    """13:19:41Z today: trade 1,500 ms, depth 2,042 ms write p99 at load 55: PAUSE"""
    assert G.decide_v4(rows([200] * 5 + [924, 1500, 1311]), loads([(55, 40)] * 8), 'RUN', NOW)[0] == 'PAUSE'


def test_bookticker_write_lag_alone_does_not_pause():
    r = rows([200] * 8); r[-1] = row(NOW, 200, bt_write=3000)
    assert G.decide_v4(r, loads(CALM), 'RUN', NOW)[0] == 'RUN'


def test_receive_lag_rising_pauses():
    assert G.decide_v4(rows([200] * 8, [200] * 5 + [450, 700, 950]), loads(CALM), 'RUN', NOW)[0] == 'PAUSE'
    assert G.decide_v4(rows([200] * 8, [200] * 5 + [950, 700, 450]), loads(CALM), 'RUN', NOW)[0] == 'RUN'   # falling: fine


def test_load_with_little_idle_pauses():
    assert G.decide_v4(rows([200] * 8), loads(CALM[:-1] + [(25, 20)]), 'RUN', NOW)[0] == 'PAUSE'


def test_load_alone_with_idle_cpu_does_not_pause():
    """LAB1: at load 60 the CPU was 57 pct idle (disk waits): load alone misleads, the feed lag decides"""
    assert G.decide_v4(rows([200] * 8), loads(CALM[:-1] + [(60, 57)]), 'RUN', NOW)[0] == 'RUN'


def test_no_or_stale_health_pauses():
    assert G.decide_v4([], loads(CALM), 'RUN', NOW)[0] == 'PAUSE'
    assert G.decide_v4(rows([200] * 8, end=NOW - 400), loads(CALM), 'RUN', NOW)[0] == 'PAUSE'


# ---------------------------------------------------------------- RUN again: under 0.3 s and load under 12 for 5 minutes
def test_resume_needs_five_calm_minutes():
    assert G.decide_v4(rows([900] * 4 + [200] * 4), loads([(30, 20)] * 4 + [(5, 80)] * 4), 'PAUSE', NOW)[0] == 'PAUSE'   # 4 calm min
    assert G.decide_v4(rows([900] * 2 + [200] * 6), loads([(30, 20)] * 2 + [(5, 80)] * 6), 'PAUSE', NOW)[0] == 'RUN'     # 6 calm min


def test_resume_needs_lag_under_0_3():
    """hysteresis: 0.4 s keeps a RUN gate running but never re-opens a PAUSED one"""
    assert G.decide_v4(rows([400] * 8), loads(CALM), 'PAUSE', NOW)[0] == 'PAUSE'
    assert G.decide_v4(rows([400] * 8), loads(CALM), 'RUN', NOW)[0] == 'RUN'


def test_resume_needs_load_under_12():
    assert G.decide_v4(rows([200] * 8), loads([(5, 80)] * 6 + [(13, 80)] + [(5, 80)]), 'PAUSE', NOW)[0] == 'PAUSE'


# ---------------------------------------------------------------- gate_wait (start and between chunks)
def _gate(text):
    d = tempfile.mkdtemp(prefix='test2_gate_'); p = os.path.join(d, 'BACKFILL_GATE.txt')
    if text is not None:
        open(p, 'w').write(text)
    return p


def test_gate_wait_run_returns_at_once():
    calls = []
    assert G.gate_wait(_gate('RUN\n# planted\n'), 30, sleep=calls.append) == 0 and calls == []


def test_gate_wait_waits_while_paused():
    p = _gate('PAUSE\n'); calls = []

    def sleep(s):
        calls.append(s)
        if len(calls) == 3:
            open(p, 'w').write('RUN\n')
    assert G.gate_wait(p, 30, sleep=sleep) == 90 and calls == [30, 30, 30]


@pytest.mark.parametrize('text', [None, 'garbage\n', ''], ids=['missing', 'garbage', 'empty'])
def test_gate_wait_unreadable_counts_as_pause(text):
    with pytest.raises(TimeoutError):
        G.gate_wait(_gate(text), 30, max_wait_s=60, sleep=lambda s: None)


def test_gate_wait_times_out():
    with pytest.raises(TimeoutError):
        G.gate_wait(_gate('PAUSE\n'), 30, max_wait_s=120, sleep=lambda s: None)
