"""T3 extra test for open_log on the real store named by real_sample (${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE),
the REAL GATE. A child program run under the start command opens real files of that store as
they are; the log must hold each open with its absolute path, and the check must pass when the file's day is allowed and
list it as outside when it is not (answers.toml claims 1, 4, 7)."""
import os
import re
import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pyarrow.parquet as pq

import open_log

STORE = Path("${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE")
DAY_FORMS = ((r"\d{4}-\d{2}-\d{2}", "%Y-%m-%d"), (r"(?<!\d)\d{8}(?!\d)", "%Y%m%d"))


def real_files(limit: int) -> list[Path]:
    """The first real files of the store, in name order, as the lab keeps them."""
    found: list[Path] = []
    for root, dirs, names in os.walk(STORE):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for name in sorted(n for n in names if not n.startswith(".")):
            found.append(Path(root) / name)
            if len(found) == limit:
                return found
    return found


def day_of(path: str) -> tuple[str, str, date] | None:
    """The day a real path holds, with the pattern and format that read it, or None."""
    for pattern, form in DAY_FORMS:
        for m in re.finditer(pattern, path):
            try:
                return pattern, form, datetime.strptime(m.group(0), form).date()
            except ValueError:
                continue
    return None


def run_under_log(tmp_path: Path, files: list[Path]) -> Path:
    """Run a child program that opens each real file under the start command; return the log folder."""
    child = tmp_path / "child.py"
    child.write_text("import sys\nfor p in sys.argv[1:]:\n    with open(p, 'rb') as f:\n        f.read(16)\n",
                     encoding="utf-8")
    logs = tmp_path / "logs"
    logs.mkdir()
    cmd = [sys.executable, "-B", str(Path(open_log.__file__).resolve()), "run", "--run-id", "real_run",
           "--log-dir", str(logs), "--", str(child)] + [str(p) for p in files]
    done = subprocess.run(cmd, capture_output=True, text=True, timeout=300, check=False)
    assert done.returncode == 0, done.stderr
    return logs


def check(tmp_path: Path, logs: Path, first: date, last: date, pattern: str, form: str, tag: str) -> tuple[int, Path]:
    out = tmp_path / ("out_" + tag)
    out.mkdir()
    code = tmp_path / "child.py"
    argv = ["check", "--run-id", "real_run", "--log-dir", str(logs), "--first-day", first.isoformat(),
            "--last-day", last.isoformat(), "--day-pattern", pattern, "--day-format", form,
            "--code", str(code), "--out", str(out)]
    return open_log.main(argv), out


def test_real_store_opens_are_logged_and_checked(tmp_path: Path) -> None:
    assert STORE.is_dir(), "real_sample store missing: " + str(STORE)
    files = real_files(3)
    assert files, "no file in the real store"
    logs = run_under_log(tmp_path, files)
    rows = pq.ParquetFile(str(logs / "real_run.parquet")).read().to_pylist()
    assert all(r["run_id"] == "real_run" for r in rows)
    logged = {str(Path(r["path"]).resolve()) for r in rows if "r" in str(r["mode"])}
    for p in files:
        assert str(p.resolve()) in logged, "real open not logged: " + str(p)
    dated = [(p, day_of(str(p.resolve()))) for p in files]
    dated = [(p, d) for p, d in dated if d is not None]
    if not dated:
        # The store's paths hold no day: every open is of a file with no day, so the check lists none outside.
        code, out = check(tmp_path, logs, date(2020, 1, 1), date(2020, 1, 1), DAY_FORMS[0][0], DAY_FORMS[0][1], "no")
        assert pq.ParquetFile(str(out / "outside.parquet")).read().num_rows == 0
        return
    p0, (pattern, form, d0) = dated[0]
    days = sorted({d for _, (pt, _, d) in dated if pt == pattern})
    code, out = check(tmp_path, logs, days[0], days[-1], pattern, form, "allowed")
    outside = pq.ParquetFile(str(out / "outside.parquet")).read().to_pylist()
    assert not any(str(Path(r["path"]).resolve()) == str(p0.resolve()) for r in outside)
    code, out = check(tmp_path, logs, d0 + timedelta(days=1), d0 + timedelta(days=2), pattern, form, "shut")
    assert code != 0
    outside = pq.ParquetFile(str(out / "outside.parquet")).read().to_pylist()
    assert any(str(Path(r["path"]).resolve()) == str(p0.resolve()) and r["day"] == d0 for r in outside)
