"""The guard's clock edge on the real lab_days (Tester 4, 12 Dec 2026). data_layouts reads no minute clock (ARCHITECTURE
5.3: a day is the folder's day), but its open word comes from the guard's day rule, whose edge is a clock edge: the minute
ending 2026-06-01 00:00 UTC belongs to the day before, (t - 1) // 86400, i.e. last_open_day 20260531."""
import builtins
import datetime as dt
import io
import json
import os
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import pyarrow.parquet as pq

HOME = Path(__file__).resolve().parents[1]
SCRIPT = HOME / "src" / "data_layouts.py"
REAL_DATA = Path("${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/DATA")
REAL_STORES = REAL_DATA / "DATA_STORES.tsv"
REAL_SETTINGS = REAL_DATA / "SETTINGS.json"
REAL_LAB_DAYS = Path("${HOME_DIR}/volat_store/lab_days")


def _cli(args):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, text=True, timeout=600)


HEADER = ["store", "part", "kind", "what", "readings", "days", "first", "last", "coins", "market_row_days", "tables",
          "of_part", "root", "reader"]
GUARDED = "onefmt_open (guarded): OPEN"


def _plant(tmp, n_days=6, value_mode=None):
    """Two planted one-format stores (day=YYYYMMDD/<part>/, BASE/index.json coins, value files .lz4 and .parquet)
    and INDEX_DIR with the real DATA_STORES header (one row a store and part) and SETTINGS.json with a reader."""
    days = [20260101 + i for i in range(n_days)]
    idx = tmp / "idx"
    idx.mkdir()
    reader = idx / "onefmt_open.py"
    reader.write_text("FIRST, LAST = 20260102, 20260104\n\n\ndef codes(day):\n    return []\n")
    rows = []
    for s in ("alpha", "beta"):
        for i, d in enumerate(days):
            dd = tmp / s / f"day={d}"
            for part in (["BASE", "P1", "P2"] if i < 3 else ["BASE", "P1", "P3"]):
                (dd / part).mkdir(parents=True)
                for vf in (dd / part / "A1.S01.v.lz4", dd / part / "TABLE.parquet"):
                    vf.write_bytes(b"PAR1value")
                    if value_mode is not None:
                        os.chmod(vf, value_mode)
            with open(dd / "BASE" / "index.json", "w") as f:
                json.dump({"coins": ["AAA", "BBB"], "coins_missing": [], "day": d, "part": "BASE", "readings": {}}, f)
        for part in ("BASE", "P1", "P2", "P3"):
            r = {k: "" for k in HEADER}
            r.update(store=s, part=part, kind="CLOCK", what="planted", root=str(tmp / s), reader=GUARDED)
            rows.append("\t".join(r[k] for k in HEADER))
    with open(idx / "DATA_STORES.tsv", "w") as f:
        f.write("\t".join(HEADER) + "\n" + "\n".join(rows) + "\n")
    with open(idx / "SETTINGS.json", "w") as f:
        json.dump({"reader": str(reader), "first_open_day_reader": 20260102, "last_open_day": 20260104}, f)
    return idx


def _run_in_process(args, monkeypatch):
    """Run src/data_layouts.py as __main__ in this process, counting every open() by resolved path."""
    opened = {}
    real_open = builtins.open

    def counting_open(file, *a, **k):
        if isinstance(file, (str, bytes, os.PathLike)):
            p = os.path.realpath(os.fsdecode(file))
            mode = a[0] if a else k.get("mode", "r")
            if "r" in mode and "+" not in mode:
                opened[p] = opened.get(p, 0) + 1
        return real_open(file, *a, **k)

    monkeypatch.setattr(builtins, "open", counting_open)
    monkeypatch.setattr(io, "open", counting_open)
    monkeypatch.setattr(sys, "argv", [str(SCRIPT), *args])
    code = 0
    try:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    return code, opened


def test_known_no_file_read_twice(tmp_path, monkeypatch, capsys):
    """Ruling 7, L-489 (no file read twice per worker): in one build every file the tool reads (DATA_STORES.tsv,
    SETTINGS.json, each day's BASE/index.json) is opened for reading at most once, and each day index it needs is read."""
    idx = _plant(tmp_path)
    code, opened = _run_in_process(["build", "--index-dir", str(idx), "--out", str(tmp_path / "out")], monkeypatch)
    capsys.readouterr()
    assert code == 0
    twice = {p: n for p, n in opened.items() if n > 1}
    assert not twice, twice
    assert opened.get(os.path.realpath(idx / "DATA_STORES.tsv")) == 1
    assert (tmp_path / "out" / "DATA_LAYOUTS.parquet").is_file()


def test_planted_no_value_columns_or_files_read(tmp_path, monkeypatch, capsys):
    """Ruling 7, L-493 (columns asked) for a names-only tool: no value column is asked because no value file is
    opened at all. Every .lz4 and .parquet value file is planted unreadable (mode 000); the build still succeeds, and
    no path opened for reading ends in .lz4 or .parquet."""
    idx = _plant(tmp_path, value_mode=0)
    code, opened = _run_in_process(["build", "--index-dir", str(idx), "--out", str(tmp_path / "out")], monkeypatch)
    capsys.readouterr()
    assert code == 0
    assert not [p for p in opened if p.endswith((".lz4", ".parquet"))]
    stores = set(pq.ParquetFile(tmp_path / "out" / "DATA_LAYOUTS.parquet").read(columns=["store"]).column(0).to_pylist())
    assert {"alpha", "beta"} <= stores


def test_real_edge_minute_at_midnight_belongs_to_last_open_day(tmp_path):
    """The day holding the minute that ends 2026-06-01 00:00 UTC is 20260531 (the last open day of the real
    SETTINGS.json); `layout lab_days` for that day and for 20260601 prints the same one row, the 24-part row
    20260209-20260719, and its open word is MIXED (it holds open and closed days)."""
    with open(REAL_STORES) as f:
        lines = f.read().splitlines()
    idx, out = tmp_path / "idx", tmp_path / "out"
    idx.mkdir()
    with open(idx / "DATA_STORES.tsv", "w") as f:
        f.write("\n".join([lines[0]] + [ln for ln in lines[1:] if ln.split("\t")[0] == "lab_days"]) + "\n")
    shutil.copy(REAL_SETTINGS, idx / "SETTINGS.json")
    assert REAL_LAB_DAYS.is_dir()
    proc = _cli(["build", "--index-dir", str(idx), "--out", str(out)])
    assert proc.returncode == 0, proc.stderr[-3000:]
    t_edge = int(dt.datetime(2026, 6, 1, tzinfo=dt.timezone.utc).timestamp())
    d_edge = dt.datetime.fromtimestamp((t_edge - 1) // 86400 * 86400, tz=dt.timezone.utc).strftime("%Y%m%d")
    with open(REAL_SETTINGS) as f:
        assert int(d_edge) == json.load(f)["last_open_day"] == 20260531
    got = []
    for d in (d_edge, "20260601"):
        p = _cli(["layout", "lab_days", d, "--index-dir", str(idx), "--out", str(out)])
        assert p.returncode == 0, p.stderr[-2000:]
        got.append([ln.split("\t") for ln in p.stdout.splitlines() if ln.split("\t")[0] == "lab_days"])
    assert len(got[0]) == 1 and got[0] == got[1]
    row = got[0][0]
    assert "20260209" in row and "20260719" in row and "cdb6cc3217de8f79" in row and "MIXED" in row
