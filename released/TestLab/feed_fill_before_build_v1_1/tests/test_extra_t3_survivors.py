"""T3: the planted faults that the first check left alive, each with the rule of the request it breaks."""
import os

import ffb_late as late
import ffb_store as store
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

D = "20261211"
HOUR_MS = 3_600_000
ROOT = "${DATA_DRIVE}/judge_scratch/latefill_raw_20261213/feed_v2"      # ruling 6 point 4


def hour_source(hour, first_e, last_e):
    spans = {("AAAUSDT", "E"): (first_e, last_e), ("AAAUSDT", "recv_wall_ns"): (first_e * 1_000_000, last_e * 1_000_000)}
    return store.Source("markPrice", hour, store.Layout("hour_%d" % hour, 2, {}, spans), [])


def test_x_last_millisecond_of_an_hour_belongs_to_it():
    """Ruling 3 point 2: the UTC hour of E decides. E = 05:59:59.999 in file hour 6 is a row of hour 5, E = 06:00:00.000 is not."""
    start = store.day_ms(D)
    six = start + 6 * HOUR_MS
    own = hour_source(5, start + 5 * HOUR_MS, six - 5)
    for first, hours in ((six - 1, [5, 6]), (six, [5])):
        sources = [own, hour_source(6, first, six + HOUR_MS - 5)]
        assert [s.hour for s in late.sharing(sources, 5, start, "AAAUSDT")] == hours


def test_x_rows_of_a_coin_keep_the_file_order_when_coins_share_a_row_group(tmp_path):
    """Design step 5: the order per coin is the recorder's. Many rows, because a short sort keeps the order by luck."""
    n = 6000
    coin = np.random.default_rng(7).integers(0, 3, n)
    names = np.array(["AAAUSDT", "BBBUSDT", "CCCUSDT"])[coin]
    path = str(tmp_path / "shared.parquet")
    pq.write_table(pa.table({"symbol": names.tolist(), "E": np.arange(n), "recv_wall_ns": np.arange(n) * 1_000_000,
                             "arrival_seq": np.arange(n)}), path)
    layout = store.layout_of(path)
    assert layout.groups is None, "the planted file must hold several coins in one row group"
    assert (np.argsort(coin) != np.argsort(coin, kind="stable")).any(), "these rows cannot show a lost order"
    reader = store.Reader()
    for k, name in enumerate(("AAAUSDT", "BBBUSDT", "CCCUSDT")):
        got = reader.coin(layout, name, ["symbol", "arrival_seq"])
        assert set(got["symbol"].to_pylist()) == {name}
        assert got["arrival_seq"].to_pylist() == np.flatnonzero(coin == k).tolist()


def test_real_manifest_lines_all_have_every_column():
    """Every line of the recorder's own manifests is whole, so reading them strictly or not gives the same."""
    for day in ("20261209", "20261210", "20261211", "20261212"):
        with open(os.path.join(ROOT, "sealed", "day=" + day, "MANIFEST.tsv")) as f:
            widths = [len(line.rstrip("\n").split("\t")) for line in f if line.strip()]
        head, lines = store.read_manifest(ROOT, day)
        assert len(widths) > 400 and set(widths) == {len(head)} == {12}
        assert len(lines) == len(widths) - 1 and all(list(line) == head for line in lines)
