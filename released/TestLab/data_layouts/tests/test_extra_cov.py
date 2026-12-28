"""T3 extra tests for data_layouts (Tester 4, 12 Dec 2026): the lines no T2 test ran, called in this process.

Covers: the KEY=VALUE and NAME_COIN_YYYYMMDD root namings, the coin list head read past 64 KiB and a bad one, the closed
day proof from index names, the guard child (bounds, codes, failure, time-out), the proof rows of a build, the day count
check, and the refusals (bad --proof-days, no coin, no guarded store, missing proof day, bad DAY, no table, bad
--extra-root, a failed guard). Every expected value is worked out by hand from the contract, never from the code.
"""
import json
import sys
from pathlib import Path

import pyarrow.parquet as pq
import pytest

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME / "src"))

import data_layouts as D  # noqa: E402
import dl_read as R  # noqa: E402
import dl_settings as S  # noqa: E402

HEADER = ["store", "part", "kind", "what", "readings", "days", "first", "last", "coins", "market_row_days", "tables",
          "of_part", "root", "reader"]
READER_TEXT = "onefmt_open (guarded): OPEN"


def plant_reader(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    return str(path)


GOOD_READER = (
    "FIRST, LAST = 20260103, 20260110\n\n\n"
    "def codes(day):\n    return {'A1': 'BASE', 'C3': 'P1'}\n")


def plant_index(idx, root, reader_body=GOOD_READER, reader_text=READER_TEXT):
    idx.mkdir(parents=True, exist_ok=True)
    reader = plant_reader(idx / "onefmt_open.py", reader_body)
    with open(idx / "DATA_STORES.tsv", "w") as f:
        f.write("\t".join(HEADER) + "\n")
        row = dict.fromkeys(HEADER, "")
        row.update(store="s1", part="BASE", kind="CLOCK", what="planted", root=str(root), reader=reader_text)
        f.write("\t".join(row[k] for k in HEADER) + "\n")
    with open(idx / "SETTINGS.json", "w") as f:
        json.dump({"reader": reader, "first_open_day_reader": 20260103, "last_open_day": 20260110}, f)


def plant_proof_store(root):
    """day=20260102 (closed): BASE readings A1 for BTC and MARKET, P1 readings B2 for MARKET, P2 without an index,
    a .tmp_ part. day=20260105 (open) and day=20260106: BASE, P1."""
    d = root / "day=20260102"
    for p in ("BASE", "P1", "P2", "P9.tmp_x"):
        (d / p).mkdir(parents=True)
    (d / "BASE" / "index.json").write_text(json.dumps(
        {"coins": ["BTC"], "readings": {"A1": {"coins_with_rows": ["BTC", "MARKET"]}}}))
    (d / "P1" / "index.json").write_text(json.dumps({"readings": {"B2": {"coins_with_rows": ["MARKET", "ETH"]}}}))
    (d / "P9.tmp_x" / "index.json").write_text(json.dumps({"readings": {"Z9": {"coins_with_rows": ["BTC"]}}}))
    for day in (20260105, 20260106):
        for p in ("BASE", "P1"):
            (root / f"day={day}" / p).mkdir(parents=True)


def build_argv(tmp, *extra):
    return ["build", "--index-dir", str(tmp / "idx"), "--out", str(tmp / "out"), *extra]


# ---------------------------------------------------------------- dl_read: namings and coin lists
def test_extra_cov_keyed_root_union_of_coins(tmp_path):
    root = tmp_path / "keyed"
    for coin, names in (("BTC", ["P1", "P2", "P2.aside_1"]), ("ETH", ["P1", "P3"])):
        for n in names:
            (root / f"coin={coin}" / "day=20260101" / n).mkdir(parents=True)
    (root / "coin=BTC" / "day=20260102" / "P1").mkdir(parents=True)
    (root / "coin=BTC" / "notes").mkdir()
    (root / "coin=BTC" / "day=2026").mkdir()
    (root / "coin=BTC" / "day=20260103").write_text("a file, not a day folder")
    (root / "loose=X").write_text("a file")
    (root / "plain").mkdir()
    status, days = R.list_root(str(root), set())
    assert status == ""
    got = [(d.day, d.parts, d.aside, d.coins) for d in days]
    assert got == [(20260101, ("P1", "P2", "P3"), 1, ["BTC", "ETH"]), (20260102, ("P1",), 0, ["BTC"])]


def test_extra_cov_named_root_files_and_folders(tmp_path):
    root = tmp_path / "named"
    root.mkdir()
    (root / "TAB_BTC_20260101.parquet").write_text("x")
    (root / "TAB_ETH_20260101.parquet").write_text("x")
    (root / "OLD_TAB_BTC_20260101.aside_1.parquet").write_text("x")
    (root / "DIR_SOL_20260102").mkdir()
    (root / "DIR_SOL_20260102" / "A").mkdir()
    (root / "DIR_SOL_20260102" / "B.aside_2").mkdir()
    (root / "readme.txt").write_text("x")
    (root / "X_20260101").write_text("only two bits")
    status, days = R.list_root(str(root), set())
    assert status == ""
    got = [(d.day, d.parts, d.aside, d.coins) for d in days]
    assert got == [(20260101, ("TAB.parquet",), 1, ["BTC", "ETH"]), (20260102, ("A",), 1, ["SOL"])]


def test_extra_cov_root_that_is_a_file_is_refused_text(tmp_path):
    f = tmp_path / "afile"
    f.write_text("x")
    status, days = R.list_root(str(f), set())
    assert status.startswith("refused: ")
    assert days == []


def test_extra_cov_coins_head_past_64k_and_bad(tmp_path):
    far = tmp_path / "far.json"
    far.write_text('{"pad": "' + "x" * 70000 + '", "coins": ["BTC", "ETH"]}')
    assert R.read_coins(str(far), False) == (["BTC", "ETH"], None)
    bad = tmp_path / "bad.json"
    bad.write_text('{"coins": [oops')
    assert R.read_coins(str(bad), False) == (None, None)
    none = tmp_path / "none.json"
    none.write_text('{"day": 1}')
    assert R.read_coins(str(none), False) == (None, None)
    notlist = tmp_path / "notlist.json"
    notlist.write_text('{"coins": "BTC"}')
    assert R.read_coins(str(notlist), False) == (None, None)


def test_extra_cov_coins_full_read(tmp_path):
    p = tmp_path / "i.json"
    p.write_text('{"coins": ["SOL"], "readings": {}}')
    assert R.read_coins(str(p), True) == (["SOL"], {"coins": ["SOL"], "readings": {}})
    q = tmp_path / "l.json"
    q.write_text("[1, 2]")
    assert R.read_coins(str(q), True) == (None, None)
    assert R.read_coins(str(tmp_path / "missing.json"), True) == (None, None)


def test_extra_cov_index_codes_closed_day(tmp_path):
    root = tmp_path / "s"
    plant_proof_store(root)
    status, days = R.list_root(str(root), {20260102})
    assert status == ""
    day = days[0]
    assert day.base is not None
    got = R.index_codes(str(root / "day=20260102"), day, ["BTC", "MARKET"])
    assert got == {"A1": ["BTC", "MARKET"], "B2": ["MARKET"]}


# ---------------------------------------------------------------- dl_read: the guard child
def test_extra_cov_guard_bounds_and_codes(tmp_path):
    good = plant_reader(tmp_path / "g" / "onefmt_open.py", GOOD_READER)
    assert R.guard_bounds(good) == (20260103, 20260110)
    assert R.guard_codes(good, 20260105, ["BTC", "MARKET"]) == {"A1": ["BTC", "MARKET"], "C3": ["BTC", "MARKET"]}
    nob = plant_reader(tmp_path / "n" / "onefmt_open.py", "def codes(day):\n    return {}\n")
    assert R.guard_bounds(nob) is None


def test_extra_cov_guard_codes_through_dy(tmp_path):
    body = (
        "class _D:\n"
        "    def index(self, day, part):\n"
        "        assert day == '20260105'\n"
        "        return {'readings': {'A1': {'coins_with_rows': ['MARKET']}}} if part == 'BASE' else {'readings': {}}\n\n\n"
        "_dy = _D()\n\n\n"
        "def codes(day):\n    return {'A1': 'BASE', 'C3': 'P1'}\n")
    rd = plant_reader(tmp_path / "onefmt_open.py", body)
    assert R.guard_codes(rd, 20260105, ["BTC", "MARKET"]) == {"A1": ["MARKET"], "C3": []}


def test_extra_cov_guard_failure_and_timeout(tmp_path, monkeypatch):
    bad = plant_reader(tmp_path / "b" / "onefmt_open.py", "raise RuntimeError('planted guard failure')\n")
    with pytest.raises(R.GuardFailed, match="bounds failed"):
        R.guard_bounds(bad)
    silent = plant_reader(tmp_path / "s" / "onefmt_open.py", "import sys\nsys.stdout.close()\n")
    with pytest.raises(R.GuardFailed):
        R.guard_bounds(silent)
    slow = plant_reader(tmp_path / "t" / "onefmt_open.py", "import time\ntime.sleep(30)\n")
    monkeypatch.setattr(R, "TIMEOUT", 1)
    with pytest.raises(R.GuardFailed, match="timed out after 1 s"):
        R.guard_bounds(slow)


def test_extra_cov_guard_codes_no_mapping(monkeypatch):
    monkeypatch.setattr(R, "_child", lambda args: [1, 2])
    with pytest.raises(R.GuardFailed, match="no mapping"):
        R.guard_codes("x.py", 20260105, ["BTC"])


# ---------------------------------------------------------------- dl_settings
def test_extra_cov_settings_absent_or_not_a_dict(tmp_path):
    assert S.load_settings(str(tmp_path)) == {}
    (tmp_path / "SETTINGS.json").write_text("[1]")
    assert S.load_settings(str(tmp_path)) == {}


@pytest.mark.parametrize("item", ["noequals", "=path", "name=", " = "])
def test_extra_cov_bad_extra_root_refused(item):
    with pytest.raises(S.Refused):
        S.extra_roots([item])


# ---------------------------------------------------------------- the entry: proof rows and refusals
def test_extra_cov_build_proof_rows_closed_and_open(tmp_path):
    root = tmp_path / "s"
    plant_proof_store(root)
    plant_index(tmp_path / "idx", root)
    assert D.main(build_argv(tmp_path, "--proof-days", "20260105,20260102", "--proof-coin", "BTC")) == 0
    rows = pq.ParquetFile(tmp_path / "out" / "LAYOUT_CODES_PROOF.parquet").read().to_pylist()
    got = sorted((int(r["day"]), r["row"], r["code"], int(r["present"]), r["source"]) for r in rows)
    closed, opened = D.SRC_CLOSED, D.SRC_OPEN
    want = sorted([
        (20260102, "BTC", "A1", 1, closed), (20260102, "MARKET", "A1", 1, closed),
        (20260102, "MARKET", "B2", 1, closed), (20260102, "BTC", "C3", 0, closed),
        (20260102, "MARKET", "C3", 0, closed),
        (20260105, "BTC", "A1", 1, opened), (20260105, "MARKET", "A1", 1, opened),
        (20260105, "MARKET", "B2", 0, opened), (20260105, "BTC", "C3", 1, opened),
        (20260105, "MARKET", "C3", 1, opened)])
    assert got == want
    ids = {int(r["day"]): r["layout_id"] for r in rows}
    assert ids[20260102] != ids[20260105]


def test_extra_cov_build_proof_market_coin_only(tmp_path):
    root = tmp_path / "s"
    plant_proof_store(root)
    plant_index(tmp_path / "idx", root)
    assert D.main(build_argv(tmp_path, "--proof-days", "20260102", "--proof-coin", "MARKET")) == 0
    rows = pq.ParquetFile(tmp_path / "out" / "LAYOUT_CODES_PROOF.parquet").read().to_pylist()
    assert sorted((r["row"], r["code"], int(r["present"])) for r in rows) == [("MARKET", "A1", 1), ("MARKET", "B2", 1)]


@pytest.mark.parametrize(("extra", "words"), [
    (["--proof-days", "2026010"], "--proof-days wants"),
    (["--proof-days", "20260102"], "needs --proof-coin"),
    (["--proof-days", "20260104", "--proof-coin", "BTC"], "no day folder for [20260104]"),
])
def test_extra_cov_build_proof_refusals(tmp_path, capsys, extra, words):
    root = tmp_path / "s"
    plant_proof_store(root)
    plant_index(tmp_path / "idx", root)
    assert D.main(build_argv(tmp_path, *extra)) == 2
    cap = capsys.readouterr()
    assert cap.out == ""
    assert "REFUSED" in cap.err and words in cap.err
    assert not (tmp_path / "out" / "DATA_LAYOUTS.parquet").exists()


def test_extra_cov_build_proof_without_guarded_store(tmp_path, capsys):
    root = tmp_path / "s"
    plant_proof_store(root)
    plant_index(tmp_path / "idx", root, reader_text="other_reader.read")
    assert D.main(build_argv(tmp_path, "--proof-days", "20260102", "--proof-coin", "BTC")) == 2
    assert "no store is read through the SETTINGS reader" in capsys.readouterr().err


def test_extra_cov_failed_guard_exit_3(tmp_path, capsys):
    root = tmp_path / "s"
    plant_proof_store(root)
    plant_index(tmp_path / "idx", root, reader_body="raise RuntimeError('planted')\n")
    assert D.main(build_argv(tmp_path)) == 3
    cap = capsys.readouterr()
    assert cap.out == "" and "STOPPED" in cap.err
    assert not (tmp_path / "out" / "DATA_LAYOUTS.parquet").exists()


def test_extra_cov_day_count_mismatch_exit_3(tmp_path, capsys, monkeypatch):
    root = tmp_path / "s"
    plant_proof_store(root)
    plant_index(tmp_path / "idx", root)
    monkeypatch.setattr(D.C, "runs", lambda days: [days[:-1]])
    assert D.main(build_argv(tmp_path)) == 3
    cap = capsys.readouterr()
    assert "days in DATA_LAYOUTS 2 differ from day folders 3: s1" in cap.err
    assert not (tmp_path / "out" / "DATA_LAYOUTS.parquet").exists()


def test_extra_cov_layout_verb_edges(tmp_path, capsys):
    root = tmp_path / "s"
    plant_proof_store(root)
    plant_index(tmp_path / "idx", root)
    lay = ["--index-dir", str(tmp_path / "idx"), "--out", str(tmp_path / "out")]
    assert D.main(["layout", "s1", *lay]) == 2
    assert "run build first" in capsys.readouterr().err
    assert D.main(build_argv(tmp_path)) == 0
    capsys.readouterr()
    assert D.main(["layout", "s1", "2026-01-02", *lay]) == 2
    cap = capsys.readouterr()
    assert cap.out == "" and "DAY wants YYYYMMDD" in cap.err
    assert D.main(["layout", "s1", "20260104", *lay]) == 0
    cap = capsys.readouterr()
    assert "no row of s1 holds day 20260104" in cap.err
    assert cap.out.splitlines() == ["\t".join(D.W.LAYOUTS)]
    assert D.main(["layout", "s1", "20260106", *lay]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 2
    row = dict(zip(D.W.LAYOUTS, lines[1].split("\t"), strict=True))
    assert (row["first_day"], row["last_day"], row["open"]) == ("20260105", "20260106", "OPEN")
