"""T3 extra tests for what_matters (tester, 8 Dec 2026): the planted faults that survived the T2 tests.

Each test names the answers.toml claim or output_row words it proves. Helpers come from the locked T2 module.
"""

import datetime

import numpy as np
import pyarrow as pa
from test_what_matters import (SOL, SOL_DAY, TGT, folds, make_allowed, make_clusters, make_table, planted, read,
                               receipt, return_case, run)


def test_extra_table_cost_known_answer_has_every_fold_row_c1_c8(tmp_path):
    """C8 with --cost table: the target is worked out with the table's cost to buy AND to sell, so every row before
    the last H minutes has a target and folds.parquet holds one row per cluster and fold (C1: 2 clusters x 3 folds).
    The locked test checks base_score on every fold row, which an empty table would also pass."""
    table, clusters = return_case(tmp_path, SOL, 5, use_table=True)
    allowed = make_allowed(tmp_path / "allowed.parquet", SOL_DAY)
    code, err = run(table, clusters, allowed, tmp_path / "out", k=3, gap=5, repeats=2, ret=5, cost="table",
                    params={"fit_intercept": False})
    assert code == 0, err
    fr = folds(tmp_path / "out")
    assert len(fr) == 2 * 3
    assert all(f["base_score"] > 1 - 1e-9 for f in fr)


def test_extra_zero_row_tables_keep_the_column_types_of_a_full_run(tmp_path):
    """output_row: a run where every row lacks a target writes both tables with zero rows AND their columns; a
    column keeps the type a full run gives it (fold, n_train, n_test are integer counts, never a null type)."""
    cols, mapping = planted(np.random.default_rng(8))
    clusters = make_clusters(tmp_path / "clusters.parquet", mapping)
    allowed = make_allowed(tmp_path / "allowed.parquet", SOL_DAY)
    full = make_table(tmp_path / "full.parquet", cols)
    assert run(full, clusters, allowed, tmp_path / "full", k=3, gap=5, repeats=2)[0] == 0
    cols[TGT] = [None] * 1440
    empty = make_table(tmp_path / "empty.parquet", cols)
    run(empty, clusters, allowed, tmp_path / "empty", k=3, gap=5, repeats=2)
    for name in ("folds.parquet", "clusters.parquet"):
        want = read(tmp_path / "full" / name).schema
        got = read(tmp_path / "empty" / name)
        assert got.num_rows == 0
        for f in want:
            assert got.schema.field(f.name).type == f.type, (name, f.name, got.schema.field(f.name).type)
    for name in ("fold", "n_train", "n_test"):
        assert read(tmp_path / "full" / "folds.parquet").schema.field(name).type == pa.int64()


def test_extra_receipt_times_and_counts_have_one_type_c9(tmp_path):
    """C9: the receipt in the lab shape; pass_line_utc is started_utc (answers.toml receipt_fields), the same instant
    in the same type, and the counts are integers."""
    cols, mapping = planted(np.random.default_rng(4))
    table = make_table(tmp_path / "in.parquet", cols)
    clusters = make_clusters(tmp_path / "clusters.parquet", mapping)
    allowed = make_allowed(tmp_path / "allowed.parquet", SOL_DAY)
    assert run(table, clusters, allowed, tmp_path / "out", k=3, gap=5, repeats=2)[0] == 0
    found = sorted((tmp_path / "out").rglob("*receipt*.parquet"))
    schema = read(found[0]).schema
    assert schema.field("started_utc").type == schema.field("pass_line_utc").type
    assert pa.types.is_timestamp(schema.field("started_utc").type)
    for name in ("n_cases", "n_pass", "n_fail"):
        assert schema.field(name).type == pa.int64(), (name, schema.field(name).type)
    r = receipt(tmp_path / "out")
    assert r["started_utc"] == r["pass_line_utc"]
    assert isinstance(r["started_utc"], datetime.datetime)
