"""T3 extra tests for luck_fdr: the tool run in-process through main(), so lines are counted and planted faults in
main, run, read_results, read_n, correct, result_table and the writers are seen (the T2 tests run it as a child
process only). Claims C1-C8 from answers.toml; refusal exit codes from ARCHITECTURE.md section 6.5.
"""
import os
import pathlib
import shutil
import tempfile

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from statsmodels.stats.multitest import multipletests

import luck_fdr
from test_luck_fdr import CHECK, OUT_COLUMNS, QUESTION, RECEIPT_FIELDS, hand_bh, hand_by, ledger_with, write_table

P8 = [0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205]
T8 = [4.0, 3.0, 3.0000001, 2.9, -5.0, 0.0, 3.5, 1.0]


class Box:
    """A temp folder with a results table, a copy of a real ledger and an OUT folder; the tool run in-process."""

    def __init__(self, n_rows=8, n_ledger=None, p=None, t=None):
        self.dir = pathlib.Path(tempfile.mkdtemp(prefix="luck_fdr_extra_"))
        self.table = self.dir / "results.parquet"
        ids = [f"r{i}" for i in range(n_rows)]
        write_table(self.table, ids, P8[:n_rows] if p is None else p, t)
        self.ledger = self.dir / "ledger.parquet"
        shutil.copyfile(ledger_with(n_rows if n_ledger is None else n_ledger), self.ledger)
        self.out = self.dir / "out"

    def argv(self, rate="0.05", p="pv", t=None, check=CHECK, question=QUESTION, table=None):
        a = ["--input", str(table or self.table), "--id", "rid"]
        a += ["--p", p] if p else []
        a += ["--t", t] if t else []
        return a + ["--rate", rate, "--ledger", str(self.ledger), "--check", check, "--question", question,
                    "--out", str(self.out)]

    def run(self, capsys, **kw):
        code = luck_fdr.main(self.argv(**kw))
        cap = capsys.readouterr()
        return code, cap.out, cap.err

    def results(self):
        return pq.ParquetFile(self.out / "results.parquet").read()

    def receipt(self):
        found = sorted(self.out.rglob("receipt_*.parquet"))
        assert len(found) == 1, found
        row = pq.ParquetFile(found[0]).read().to_pylist()[0]
        assert list(row) == RECEIPT_FIELDS
        return row

    def done(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def test_extra_inprocess_known_table_values_c1_c2_c6_c8(capsys):
    """C1 C2 C6 C8: every output column equals hand BH/BY and multipletests; kept_t3 strict; receipt counts."""
    b = Box(t=T8)
    code, out, err = b.run(capsys, t="tv")
    assert code == 0, err
    assert err == ""
    assert '"faults": []' in out and "results.parquet" in out
    tab = b.results()
    assert tab.column_names == OUT_COLUMNS
    assert tab.schema.field("n_tries").type == pa.int64()
    assert tab.schema.field("t").type == pa.float64()
    rows = tab.to_pylist()
    assert [r["id"] for r in rows] == [f"r{i}" for i in range(8)]
    by_ref = multipletests(P8, alpha=0.05, method="fdr_by")
    bh_ref = multipletests(P8, alpha=0.05, method="fdr_bh")
    hb, hy = hand_bh(P8), hand_by(P8)
    for i, r in enumerate(rows):
        assert r["raw_p"] == P8[i]
        assert r["t"] == T8[i]
        assert abs(r["p_bh"] - hb[i]) < 1e-12 and abs(r["p_bh"] - bh_ref[1][i]) < 1e-12
        assert abs(r["p_by"] - hy[i]) < 1e-12 and abs(r["p_by"] - by_ref[1][i]) < 1e-12
        assert r["kept_bh"] is bool(bh_ref[0][i])
        assert r["kept_by"] is bool(by_ref[0][i])
        assert r["kept_t3"] is (T8[i] > 3)
        assert r["n_tries"] == 8
    rc = b.receipt()
    n_by = int(np.sum(by_ref[0]))
    assert n_by > 0 and int(np.sum(bh_ref[0])) > n_by  # the table tells BY from BH
    assert (rc["tool"], rc["check"], rc["result"]) == ("luck_fdr", "luck_fdr", "PASS")
    assert (rc["n_cases"], rc["n_pass"], rc["n_fail"]) == (8, n_by, 8 - n_by)
    assert "Benjamini-Yekutieli" in rc["pass_line"] and "0.05" in rc["pass_line"]
    assert rc["started_utc"].microsecond == 0 and rc["pass_line_utc"] == rc["started_utc"]
    assert len(rc["tool_fp"]) == 16 and len(rc["input_fp"]) == 16
    assert rc["input_fp"] == luck_fdr.sha16(b.table.read_bytes())
    assert rc["tool_fp"] == luck_fdr.sha16(pathlib.Path(luck_fdr.__file__).read_bytes())
    assert 0 <= rc["run_s"] < 300
    assert not (b.out / luck_fdr.COUNT_DIR).exists()
    b.done()


def test_extra_inprocess_no_t_gives_nulls_c6(capsys):
    """C6: with no --t, t and kept_t3 are null with their types."""
    b = Box(n_rows=3)
    code, _, err = b.run(capsys)
    assert code == 0, err
    tab = b.results()
    assert tab.column("t").null_count == 3 and tab.column("kept_t3").null_count == 3
    assert tab.schema.field("kept_t3").type == pa.bool_()
    assert tab.schema.field("kept_by").type == pa.bool_()
    b.done()


def test_extra_inprocess_rate_changes_kept_c2(capsys):
    """C2: the rate is passed to multipletests alpha: a high rate keeps more."""
    b = Box()
    code, _, err = b.run(capsys, rate="0.5")
    assert code == 0, err
    ref = multipletests(P8, alpha=0.5, method="fdr_bh")
    assert b.results().column("kept_bh").to_pylist() == [bool(x) for x in ref[0]]
    assert "0.5" in b.receipt()["pass_line"]
    b.done()


def test_extra_inprocess_n_above_rows_counts_n_c3(capsys):
    """C3: N above rows is taken from the ledger into every row, and the corrected p lie between raw p and 1."""
    b = Box(n_rows=3, n_ledger=5)
    code, _, err = b.run(capsys)
    assert code == 0, err
    rows = b.results().to_pylist()
    assert len(rows) == 3 and all(r["n_tries"] == 5 for r in rows)
    for r in rows:
        assert r["raw_p"] <= r["p_bh"] <= r["p_by"] <= 1.0
    b.done()


def refused(b, capsys, want_code, want_text, **kw):
    code, out, err = b.run(capsys, **kw)
    assert code == want_code, (code, err)
    assert want_text in err
    assert err.startswith("REFUSED: ")
    assert '"results": ""' in out
    assert not (b.out / "results.parquet").exists()
    rc = b.receipt()
    assert rc["result"] == "FAIL" and rc["n_pass"] == 0
    return rc


def test_extra_inprocess_refusals_c7(capsys):
    """C7: each refusal: exact exit code (6.5), its text on stderr, no results file, receipt FAIL."""
    cases = [
        (2, "is not strictly between 0 and 1", dict(rate="0")),
        (2, "is not strictly between 0 and 1", dict(rate="1")),
        (2, "column missing: nope", dict(p="nope")),
        (2, "give --p", dict(p=None, t="tv")),
        (3, "no ledger row for check other", dict(check="other")),
        (3, "no ledger row for check " + CHECK + " and question qx", dict(question="qx")),
    ]
    for code, text, kw in cases:
        b = Box(n_rows=3, t=[1.0, 2.0, 4.0])
        rc = refused(b, capsys, code, text, **kw)
        assert rc["n_cases"] == (0 if "column missing" in text else 3)
        b.done()


def test_extra_inprocess_bad_p_refused_c7(capsys):
    """C7: a p above 1, below 0 or null is refused with exit 2."""
    for p in ([0.1, 1.5], [-0.01, 0.2], [0.1, None], [1.0, 0.0]):
        b = Box(n_rows=2, p=p)
        if p == [1.0, 0.0]:
            code, _, err = b.run(capsys)
            assert code == 0, err  # the edges 0 and 1 are allowed
        else:
            refused(b, capsys, 2, "p outside 0 to 1 in column pv")
        b.done()


def test_extra_inprocess_missing_input_and_n_under_rows_c7(capsys):
    """C7: a missing input file exits 2; N under the rows exits 3; an existing output exits 3."""
    b = Box(n_rows=3)
    refused(b, capsys, 2, "input missing", table=b.dir / "none.parquet")
    b.done()
    b = Box(n_rows=4, n_ledger=3)
    rc = refused(b, capsys, 3, "N 3 from the ledger is smaller than the 4 rows")
    assert rc["n_cases"] == 4
    b.done()
    b = Box(n_rows=3)
    b.out.mkdir()
    (b.out / "results.parquet").write_bytes(b"keep")
    code, _, err = b.run(capsys)
    assert code == 3 and "output exists" in err
    assert (b.out / "results.parquet").read_bytes() == b"keep"
    b.done()


def test_extra_inprocess_bad_ledger_c7(capsys):
    """C7: a ledger the passline_ledger count refuses gives exit 3 and its exit in the error."""
    b = Box(n_rows=2)
    b.ledger.write_bytes(b"not parquet")
    code, _, err = b.run(capsys)
    assert code == 3 and "passline_ledger count exit" in err
    assert not (b.out / "results.parquet").exists()
    assert not (b.out / luck_fdr.COUNT_DIR).exists()
    b.done()


def test_extra_helpers():
    """Small helpers: ancestors, remove_tree, to_second, sha16, column_floats, find_tool, correct."""
    assert luck_fdr.ancestors("/a/b") == ["/a/b", "/a", "/"]
    d = pathlib.Path(tempfile.mkdtemp(prefix="luck_fdr_rt_"))
    (d / "x" / "y").mkdir(parents=True)
    (d / "x" / "y" / "f").write_text("1")
    (d / "g").write_text("2")
    luck_fdr.remove_tree(str(d))
    assert not d.exists()
    assert luck_fdr.sha16(b"") == "e3b0c44298fc1c14"
    assert luck_fdr.file_bytes("/no/such/file") == b""
    col = luck_fdr.column_floats(pa.table({"a": pa.array([0.5, None])}), "a")
    assert col.dtype == np.float64 and col[0] == 0.5 and np.isnan(col[1])
    for parts in (luck_fdr.RECEIPT_PARTS, luck_fdr.LEDGER_PARTS):
        found = luck_fdr.find_tool(parts)
        assert os.path.isfile(found) and found.endswith(os.path.join(*parts))
    assert luck_fdr.find_tool(("no_such_tool", "x.py")).endswith(os.path.join("no_such_tool", "x.py"))
    got = luck_fdr.correct(np.array([0.01, 0.02]), 2, 0.05)
    assert sorted(got) == ["kept_bh", "kept_by", "p_bh", "p_by"]
    assert got["p_bh"].tolist() == [0.02, 0.02] and got["kept_bh"].tolist() == [True, True]
    assert luck_fdr.T_BAR == 3.0
