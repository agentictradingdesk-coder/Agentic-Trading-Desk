"""T3 extra tests of midnight_gap_check: the planted faults the first T3 run left alive.

Reuses the T2 helpers (Lab, gap_day_lab, run, rows_of) from test_midnight_gap_check. Each test states what the tool
must do (ASK.md design: every path given as an argument, the lab days refused with a message, NOT_CHECKED rows of D).
"""
import pytest

import test_midnight_gap_check as T

ROOTS = ("--day", "--notes-root", "--feedday-root", "--tar-root", "--known", "--out")


@pytest.mark.parametrize("left_out", ROOTS)
def test_every_argument_is_required(tmp_path, left_out):
    """The day and the five roots are arguments (R13: none typed in the code): leaving one out is refused with
    exit 2, the argument named, and nothing written."""
    lab = T.gap_day_lab(tmp_path)
    argv = lab.argv()
    i = argv.index(left_out)
    del argv[i:i + 2]
    rc, _, err = T.run(argv)
    assert rc == 2
    assert "required" in err and left_out in err, err
    assert not lab.out.exists()


def test_lab_days_refusal_names_the_path(tmp_path):
    """An output folder inside a lab_days folder is refused (exit 2) with a message naming that path and the lab
    days, and nothing is written (ASK.md: it never lists or reads the lab days)."""
    lab = T.gap_day_lab(tmp_path)
    inside = tmp_path / "lab_days" / "out"
    rc, out, err = T.run(lab.argv(**{"--out": str(inside)}))
    assert rc == 2
    assert str(inside) in err and "lab days" in err, err
    assert not inside.exists() and not lab.out.exists()
    assert out == ""


def test_not_checked_rows_carry_the_day(tmp_path):
    """Tar missing on a gap day: the trades and book_ticker NOT_CHECKED rows hold day D like every other row."""
    lab = T.gap_day_lab(tmp_path, with_tar=False)
    rc, _, err = T.run(lab.argv())
    assert rc == 0, err
    rows = T.rows_of(lab.outfile())
    nc = [r for r in rows if r["status"] == "NOT_CHECKED"]
    assert sorted(r["feed_group"] for r in nc) == ["book_ticker", "trades"]
    assert all(r["day"] == lab.day for r in rows), [r["day"] for r in rows]
