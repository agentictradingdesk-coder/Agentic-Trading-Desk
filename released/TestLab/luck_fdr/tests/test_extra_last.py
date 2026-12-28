"""T3 extra tests for luck_fdr, third round against surviving planted faults: the stdout line of a statsmodels
refusal names no results file (C7), and the input is read for the named columns only (rule R15, the docstring of
read_results: "The named columns only").
"""
import json

import pyarrow as pa
import pyarrow.parquet as pq

import luck_fdr
from test_extra_inprocess import Box


def test_extra_statsmodels_refusal_names_no_results(capsys, monkeypatch):
    """C7: when statsmodels refuses, stdout says results "" and faults holds the refusal."""
    def bad(*_a, **_k):
        raise ValueError("planted")
    monkeypatch.setattr(luck_fdr, "multipletests", bad)
    b = Box(n_rows=3)
    code, out, _ = b.run(capsys)
    assert code == 3
    said = json.loads(out)
    assert said["results"] == ""
    assert said["faults"] == ["statsmodels refused: planted"]
    b.done()


def test_extra_reads_named_columns_only(monkeypatch, tmp_path):
    """R15: read_results asks the parquet reader for the named columns only, each once."""
    path = tmp_path / "r.parquet"
    pq.write_table(pa.table({"rid": ["a", "b"], "pv": [0.1, 0.2], "other": [1, 2], "tv": [1.0, 4.0]}), path)
    asked = []
    real = pq.ParquetFile.read

    def spy(self, *a, **k):
        asked.append(k.get("columns", a[0] if a else None))
        return real(self, *a, **k)

    monkeypatch.setattr(pq.ParquetFile, "read", spy)
    for t, want in ((None, ["rid", "pv"]), ("tv", ["rid", "pv", "tv"]), ("pv", ["rid", "pv"])):
        argv = ["--input", str(path), "--id", "rid", "--p", "pv", "--rate", "0.1", "--ledger", "x", "--check", "c",
                "--question", "q", "--out", str(tmp_path / "o")] + (["--t", t] if t else [])
        asked.clear()
        table, faults = luck_fdr.read_results(luck_fdr.parse_args(argv))
        assert faults == []
        assert asked == [want]
        assert table.column_names == want
