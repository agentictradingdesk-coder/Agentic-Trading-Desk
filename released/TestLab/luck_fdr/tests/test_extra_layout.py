"""T3 extra tests for luck_fdr, second round against surviving planted faults: what a run leaves on disk (C9: the
tool writes only inside --out), names listed with their real case (the lab disk ignores case), and read_n's answer
when no ledger row matches.
"""
import os
import shutil

import luck_fdr
from test_extra_inprocess import Box
from test_extra_survivors import multi_ledger
from test_luck_fdr import CHECK


def test_extra_out_layout_and_cwd_untouched_c9(capsys, tmp_path, monkeypatch):
    """C8 C9: OUT holds exactly draft.parquet, receipts/ with one receipt, results.parquet; the working folder
    is left empty, also when it already holds a folder named like the ledger count's."""
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)
    b = Box(n_rows=3)
    code, _, err = b.run(capsys)
    assert code == 0, err
    assert sorted(os.listdir(b.out)) == ["draft.parquet", "receipts", "results.parquet"]
    inside = os.listdir(b.out / "receipts")
    assert len(inside) == 1 and inside[0].startswith("receipt_") and inside[0].endswith(".parquet")
    assert os.listdir(work) == []
    b.done()
    (work / luck_fdr.COUNT_DIR).mkdir()
    (work / "receipts").mkdir()
    b = Box(n_rows=3)
    code, _, err = b.run(capsys)
    assert code == 0, err
    assert sorted(os.listdir(work)) == sorted([luck_fdr.COUNT_DIR, "receipts"])
    assert os.listdir(work / luck_fdr.COUNT_DIR) == [] and os.listdir(work / "receipts") == []
    assert sorted(os.listdir(b.out)) == ["draft.parquet", "receipts", "results.parquet"]
    b.done()


def test_extra_read_n_no_row_returns_zero(tmp_path):
    """read_n with no matching row: N 0 and one fault naming the check and question; the count folder removed."""
    led = tmp_path / "ledger.parquet"
    shutil.copyfile(multi_ledger(), led)
    out = tmp_path / "out"
    out.mkdir()
    args = luck_fdr.parse_args(["--input", "x", "--id", "i", "--rate", "0.1", "--ledger", str(led), "--check", CHECK,
                                "--question", "q_none", "--out", str(out)])
    assert luck_fdr.read_n(args) == (0, [f"no ledger row for check {CHECK} and question q_none"])
    assert os.listdir(out) == []
