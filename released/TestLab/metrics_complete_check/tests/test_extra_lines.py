"""T3 extra tests of metrics_complete_check (tester3, 2026-12-12): the three lines no T2 test ran.

- mcc_args.day_start: a day text that is not 8 digits is refused.
- mcc_read.read_layer_each: after a failed joint read, a readable file is still kept beside the unreadable one.
- metrics_complete_check: run as a script (__main__), --help exits 0.
"""
from __future__ import annotations

import runpy
import shutil
import sys
from pathlib import Path

import pytest

import mcc_args
import mcc_read
import metrics_complete_check

REAL_LAYER_DAY = Path("${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE/coin=BTC/day=20251015")


def _a_real_layer_file() -> Path:
    """One real stored layer file of BTC 20251015 (real schema, real key columns)."""
    files = sorted(p for p in REAL_LAYER_DAY.iterdir() if p.suffix == ".parquet")
    assert files, f"no layer file under {REAL_LAYER_DAY}"
    return files[0]


@pytest.mark.parametrize("text", ["2025101", "202510155", "2025-10-1", "abcdefgh"])
def test_extra_day_text_not_eight_digits_refused(text: str) -> None:
    """A day that is not YYYYMMDD (wrong length or not digits) is refused before any read."""
    with pytest.raises(mcc_args.Refused, match="is not YYYYMMDD"):
        mcc_args.day_start(text)


def test_extra_read_each_keeps_the_readable_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """One good and one broken file: the joint read fails, the fallback keeps the good file and names the bad one."""
    good = tmp_path / "day=20251015" / "lay.parquet"
    bad = tmp_path / "day=20251016" / "lay.parquet"
    good.parent.mkdir()
    bad.parent.mkdir()
    shutil.copyfile(_a_real_layer_file(), good)
    bad.write_bytes(b"not a parquet file")
    assert mcc_read.read_layer_days([good, bad]) is None
    tables = mcc_read.read_layer_each([good, bad])
    out = capsys.readouterr().out
    assert len(tables) == 1
    t = tables[0]
    assert t.num_rows > 0
    assert set(t.column("day").to_pylist()) == {20251015}
    assert t.column_names == [*mcc_read.KEYS, mcc_read.DAY_KEY]
    assert out == f"unreadable layer file {bad}\n"


def test_extra_script_entry_runs_main(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Run as a script, the module calls main(): --help prints the usage and exits 0."""
    monkeypatch.setattr(sys, "argv", ["metrics_complete_check", "--help"])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(str(Path(metrics_complete_check.__file__)), run_name="__main__")
    assert e.value.code == 0
    assert "--kind" in capsys.readouterr().out
