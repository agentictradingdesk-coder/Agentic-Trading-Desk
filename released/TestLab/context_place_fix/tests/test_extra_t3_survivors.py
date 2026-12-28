"""T3 extra tests for context_place_fix (tester2, 2026-12-09): planted faults that survived the first T3 run.
Exact answers for residue_path, ago, the lines' text and availability columns, and the 3-second read once per run of
consecutive allowed days (docstring of load_minutes_3s, Speed budget: read the data once)."""
import numpy as np
import pyarrow as pa

import context_place_fix as T

NAMES = ['coin', 'market', 'BTC']


def test_residue_path_seen_per_residue():
    v = np.array([1.0, np.nan, np.nan, np.nan, np.nan, np.nan])
    out = T.residue_path(v, 3)
    assert out[0] == 1.0 and out[3] == 1.0
    assert np.isnan(out[[1, 2, 4, 5]]).all()


def test_ago_takes_none_as_unknown():
    assert T.ago([None, 90, 5, 1500]).tolist() == ['?', '1h 30m', '5 min', '1d 1h']


class FakePrices:
    def __init__(self):
        self.calls = []

    def prices(self, coin, a, b):
        self.calls.append((coin, a, b))
        n = (b - a) // 3
        ends = a + 3 * np.arange(1, n + 1)
        return ends, (ends % 997).astype(float)


def test_load_minutes_3s_reads_each_run_of_days_once():
    G = FakePrices()
    grid = T.Grid(['2026-01-01', '2026-01-02', '2026-01-03'])
    hi, lo, cl = T.load_minutes_3s(G, grid, 'BTC')
    assert len(G.calls) == 1
    a = T.d0_of('2026-01-01')
    assert G.calls[0] == ('BTC', a, a + 3 * T.DAY)
    assert np.isfinite(hi).all() and np.isfinite(lo).all() and np.isfinite(cl).all()
    G2 = FakePrices()
    T.load_minutes_3s(G2, T.Grid(['2026-01-01', '2026-01-02', '2026-01-04']), 'BTC')
    assert len(G2.calls) == 2


def test_picture_rows_text_and_availability():
    schema = pa.schema([('minute_t', pa.int64()), ('dim', pa.string()), ('column', pa.string()),
                        ('window', pa.string()), ('class', pa.string()), ('text', pa.string()),
                        ('availability', pa.string()), ('causal', pa.string())])
    t = np.array([1767312300, 1767312360], np.int64)
    D = {'t': t}
    for nm in NAMES:
        for w, *_ in T.TF:
            for k in ('net', 'rank', 'change', 'crank', 'eff', 'erank') + T.STATS:
                D['%s_%s_%s' % (nm, w, k)] = np.array([0.5, -0.25])
    tb = T.picture_rows('BTC', D, np.array([True, True]), NAMES, schema)
    assert tb.num_rows == 2 * len(NAMES) * len(T.TF)
    assert set(tb.column('availability').to_pylist()) == {'SHOWN_UNPROVEN'}
    assert set(tb.column('causal').to_pylist()) == {'UNPROVEN'}
    txt = tb.column('text').to_pylist()
    g = {k: np.array([0.5, -0.25]) for k in ('net', 'rank', 'change', 'crank', 'eff', 'erank') + T.STATS}
    want, _ = T.picture_text('1h', g)
    assert txt[:2] == want.tolist()
    assert all(isinstance(s, str) and s for s in txt)
