"""T3 extra tests for echo_share (tester4, 8 Dec 2026): the refusal paths no T2 test ran (k check, lines 81, 92, 96,
111, 117-118, 185, 241, 258-259, 261, 284-287, 290-291, 298). Each runs main() in-process and asserts the exit code,
the REFUSED text on stderr, and that no streams or pairs file was written.
"""

import runpy
import sys
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import echo_share

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
SOL = LAB / "testlab" / "real_cases" / "cuts" / "CUT_SOL_20251014.parquet"
SCHEMA = pq.ParquetFile(SOL).schema_arrow
D0 = 1760572800  # 16 Oct 2025 00:00 UTC
RULE = "up=move_1m_pct>0"


def cut(path, coins, extra=None, drop=None):
    """A small cut with the real cut's coin and minute_t types; move_1m_pct alternates 1, -1."""
    n = len(coins)
    fields = [SCHEMA.field("coin"), SCHEMA.field("minute_t"), pa.field("move_1m_pct", pa.float64())]
    cols = [pa.array(coins).cast(SCHEMA.field("coin").type),
            pa.array(D0 + 60 * np.arange(1, n + 1, dtype=np.int64), type=pa.int64()),
            pa.array([1.0 if i % 2 else -1.0 for i in range(n)], type=pa.float64())]
    for name, arr in (extra or {}).items():
        fields.append(pa.field(name, arr.type))
        cols.append(arr)
    keep = [i for i, f in enumerate(fields) if f.name != drop]
    pq.write_table(pa.Table.from_arrays([cols[i] for i in keep], schema=pa.schema([fields[i] for i in keep])), path)
    return path


def refused(capsys, argv, code, text):
    rc = echo_share.main([str(a) for a in argv])
    err = capsys.readouterr().err
    assert rc == code
    assert err.startswith("REFUSED: ")
    assert text in err
    return err


def no_tables(out):
    assert not (Path(out) / "streams.parquet").exists()
    assert not (Path(out) / "pairs.parquet").exists()


def fail_receipt(out):
    found = sorted(Path(out).rglob("receipt*.parquet"))
    assert len(found) == 1, found
    row = pq.ParquetFile(found[0]).read().to_pylist()[0]
    assert row["result"] == "FAIL"
    assert row["n_pass"] == 0
    return row


def test_extra_value_not_finite(tmp_path, capsys):
    out = tmp_path / "o"
    refused(capsys, ["--cut", SOL, "--stream", "up=move_1m_pct>inf", "--decay", "0.01", "--out", out], 2,
            "--stream 'up=move_1m_pct>inf': empty name or column, or VALUE not finite")
    no_tables(out)
    fail_receipt(out)


def test_extra_name_blank(tmp_path, capsys):
    out = tmp_path / "o"
    refused(capsys, ["--cut", SOL, "--stream", " =move_1m_pct>0", "--decay", "0.01", "--out", out], 2,
            "empty name or column, or VALUE not finite")
    no_tables(out)


def test_extra_cut_missing(tmp_path, capsys):
    out = tmp_path / "o"
    gone = tmp_path / "nothing.parquet"
    refused(capsys, ["--cut", gone, "--stream", RULE, "--decay", "0.01", "--out", out], 2, f"cut missing: {gone}")
    no_tables(out)
    row = fail_receipt(out)
    expect = echo_share.sha16(("missing:" + str(gone)).encode("utf-8"))
    assert row["input_fp"] == expect


def test_extra_input_fp_missing_by_name(tmp_path):
    a, b = tmp_path / "a.parquet", tmp_path / "b.parquet"
    assert echo_share.input_fp([str(a)]) != echo_share.input_fp([str(b)])
    assert echo_share.input_fp([str(a)]) == echo_share.sha16(("missing:" + str(a)).encode("utf-8"))


def test_extra_no_coin_column(tmp_path, capsys):
    out = tmp_path / "o"
    p = cut(tmp_path / "c.parquet", ["SOL"] * 6, drop="coin")
    refused(capsys, ["--cut", p, "--stream", RULE, "--decay", "0.01", "--out", out], 2,
            f"{p}: no minute_t or coin column")
    no_tables(out)


def test_extra_no_minute_column(tmp_path, capsys):
    out = tmp_path / "o"
    p = cut(tmp_path / "c.parquet", ["SOL"] * 6, drop="minute_t")
    refused(capsys, ["--cut", p, "--stream", RULE, "--decay", "0.01", "--out", out], 2,
            f"{p}: no minute_t or coin column")


def test_extra_two_coins(tmp_path, capsys):
    out = tmp_path / "o"
    p = cut(tmp_path / "c.parquet", ["SOL", "SOL", "BTC", "BTC"])
    refused(capsys, ["--cut", p, "--stream", RULE, "--decay", "0.01", "--out", out], 2,
            f"{p}: a cut holds one coin, found ['BTC', 'SOL']")
    no_tables(out)


def test_extra_column_not_numeric(tmp_path, capsys):
    out = tmp_path / "o"
    p = cut(tmp_path / "c.parquet", ["SOL"] * 4, extra={"word": pa.array(["a", "b", "c", "d"])})
    refused(capsys, ["--cut", p, "--stream", "w=word>0", "--decay", "0.01", "--out", out], 2,
            f"{p}: column word is not numeric")
    no_tables(out)


@pytest.mark.parametrize("decay", ["0", "-1", "inf", "nan"])
def test_extra_decay_refused(tmp_path, capsys, decay):
    out = tmp_path / "o"
    err = refused(capsys, ["--cut", SOL, "--stream", RULE, "--decay", decay, "--out", out], 2,
                  "--decay must be a finite number above 0 (1 per second)")
    assert err == "REFUSED: --decay must be a finite number above 0 (1 per second)\n"
    no_tables(out)


@pytest.mark.parametrize("exc", [ValueError("bad window"), RuntimeError("bad window")])
def test_extra_tick_refuses(tmp_path, capsys, monkeypatch, exc):
    def boom(arrays, end_time, decay):
        raise exc
    monkeypatch.setattr(echo_share, "fit", boom)
    out = tmp_path / "o"
    err = refused(capsys, ["--cut", SOL, "--stream", RULE, "--decay", "0.01", "--out", out], 3,
                  "tick refused the fit: bad window")
    assert err == "REFUSED: tick refused the fit: bad window\n"
    no_tables(out)
    row = fail_receipt(out)
    assert row["n_cases"] == 1


@pytest.mark.parametrize("bad", ["base", "adj"])
def test_extra_fit_not_finite(tmp_path, capsys, monkeypatch, bad):
    def nan_fit(arrays, end_time, decay):
        k = len(arrays)
        base, adj = np.full(k, 0.1), np.full((k, k), 0.2)
        (base if bad == "base" else adj)[0] = np.nan
        return base, adj
    monkeypatch.setattr(echo_share, "fit", nan_fit)
    out = tmp_path / "o"
    refused(capsys, ["--cut", SOL, "--stream", RULE, "--decay", "0.01", "--out", out], 3,
            "tick gave a baseline or adjacency that is not finite")
    no_tables(out)


def test_extra_cannot_write(tmp_path, capsys, monkeypatch):
    real = echo_share.write_parquet

    def refuse_tables(table, path):
        if str(path).endswith(echo_share.STREAMS):
            raise PermissionError(13, "denied", path)
        real(table, path)
    monkeypatch.setattr(echo_share, "write_parquet", refuse_tables)
    monkeypatch.setattr(echo_share, "fit", lambda a, e, d: (np.full(len(a), 0.1), np.full((len(a), len(a)), 0.2)))
    out = tmp_path / "o"
    err = refused(capsys, ["--cut", SOL, "--stream", RULE, "--decay", "0.01", "--out", out], 3,
                  "REFUSED: cannot write outputs: ")
    assert "denied" in err
    no_tables(out)
    row = fail_receipt(out)
    assert row["n_cases"] == 1


def test_extra_receipt_tool_fails(tmp_path, capsys, monkeypatch):
    tool = tmp_path / "bad_receipt.py"
    tool.write_text("import sys\nsys.stderr.write('no receipt today\\n')\nsys.exit(4)\n")
    monkeypatch.setattr(echo_share, "RECEIPT_TOOL", str(tool))
    monkeypatch.setattr(echo_share, "fit", lambda a, e, d: (np.full(len(a), 0.1), np.full((len(a), len(a)), 0.2)))
    out = tmp_path / "o"
    rc = echo_share.main(["--cut", str(SOL), "--stream", RULE, "--decay", "0.01", "--out", str(out)])
    captured = capsys.readouterr()
    assert rc == 3
    assert captured.err == "REFUSED: receipt tool exit 4: no receipt today\n"
    assert captured.out == ""
    assert not list(out.glob("draft_*"))


def test_extra_run_as_script(tmp_path, monkeypatch, capsys):
    out = tmp_path / "o"
    monkeypatch.setattr(sys, "argv", ["echo_share.py", "--cut", str(SOL), "--stream", RULE, "--decay", "0",
                                      "--out", str(out)])
    with pytest.raises(SystemExit) as done:
        runpy.run_path(str(HOME / "src" / "echo_share.py"), run_name="__main__")
    assert done.value.code == 2
    assert "REFUSED: --decay must be a finite number above 0" in capsys.readouterr().err
