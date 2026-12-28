"""T2 tests for gate, round 2 (tester5, 8 Dec 2026): the lab owner's ruling 1 (ASK.md end,
testlab/rulings/gate_1.md), each meaning tested again on cases test_gate.py does not hold.

1. Newest receipt: the latest written_utc; on a tie, the latest started_utc.
2. Full tie in written_utc and started_utc: the FAIL receipt wins.
3. A tool with no needed check gets FAIL.
Self-contained on purpose: no import from test_gate.py, so a copied test folder still runs.
"""

import random
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from hypothesis import given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parent.parent
SRC = HOME / "src" / "gate.py"
TS = pa.timestamp("s", tz="UTC")
RECEIPT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
    ("written_utc", TS),
])
FPA, FPB = "0123456789abcdef", "fedcba9876543210"
T0 = datetime(2026, 12, 1, tzinfo=timezone.utc)


def at(seconds):
    return T0 + timedelta(seconds=seconds)


def put_receipt(folder, name, check="c1", result="PASS", started=10, written=20, pass_line=None):
    """One receipt in the lab shape; the pass line is one second before the start unless given."""
    folder.mkdir(parents=True, exist_ok=True)
    row = {"tool": "alpha", "tool_fp": FPA, "check": check, "input_fp": FPB,
           "pass_line": "all cases pass",
           "pass_line_utc": at(started - 1 if pass_line is None else pass_line),
           "started_utc": at(started), "result": result, "n_cases": 1,
           "n_pass": 1 if result == "PASS" else 0, "n_fail": 0 if result == "PASS" else 1,
           "run_s": 0.5, "written_utc": at(written)}
    path = folder / f"receipt_{name}.parquet"
    pq.write_table(pa.Table.from_pylist([row], schema=RECEIPT_SCHEMA), path)
    return path


def put_checks(path, rows):
    t = pa.table({"tool": [r[0] for r in rows], "check": [r[1] for r in rows],
                  "required": pa.array([r[2] for r in rows], pa.bool_())})
    pq.write_table(t, path)


def run_gate(root, tool="alpha"):
    (root / "out").mkdir(parents=True, exist_ok=True)
    (root / "own").mkdir(parents=True, exist_ok=True)
    return subprocess.run([sys.executable, "-B", str(SRC), "--tool", tool, "--tool-fp", FPA,
                           "--checks", str(root / "checks.parquet"), "--receipts", str(root / "rc"),
                           "--out", str(root / "out"), "--receipt-dir", str(root / "own")],
                          capture_output=True, text=True, timeout=300)


def gate_rows(root):
    return pq.ParquetFile(root / "out" / "gate.parquet").read().to_pylist()


def own_receipt(root):
    found = sorted((root / "own").glob("receipt_*.parquet"))
    assert len(found) == 1, found
    return pq.ParquetFile(found[0]).read().to_pylist()[0]


# ------------------------------------------------------------------ ruling 1.1: newest by written, then started
def test_known_later_written_wins_over_later_started(tmp_path):
    """A pass written later is newest even when an older-written fail started later."""
    put_checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    put_receipt(tmp_path / "rc", "fail_late_start", result="FAIL", started=40, written=41)
    put_receipt(tmp_path / "rc", "pass_late_written", result="PASS", started=5, written=60)
    r = run_gate(tmp_path)
    assert r.returncode == 0, r.stderr
    assert gate_rows(tmp_path)[0]["passed"] is True


def test_known_written_tie_later_started_pass_wins(tmp_path):
    """Same written second: the later started receipt is newest, here a pass over an older fail."""
    put_checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    put_receipt(tmp_path / "rc", "a_fail", result="FAIL", started=10, written=50)
    put_receipt(tmp_path / "rc", "b_pass", result="PASS", started=30, written=50)
    r = run_gate(tmp_path)
    assert r.returncode == 0, r.stderr
    assert gate_rows(tmp_path)[0]["passed"] is True


def test_known_file_name_order_does_not_pick_newest(tmp_path):
    """The newest is read from the fields, never from the file name or the folder order."""
    put_checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    put_receipt(tmp_path / "rc", "zzz_old_pass", result="PASS", started=10, written=20)
    put_receipt(tmp_path / "rc", "aaa_new_fail", result="FAIL", started=30, written=40)
    assert run_gate(tmp_path).returncode == 1
    assert gate_rows(tmp_path)[0]["passed"] is False


# ------------------------------------------------------------------ ruling 1.2: full tie, FAIL wins
def test_known_full_tie_fail_wins_whatever_the_name_order(tmp_path):
    for k, (n_fail, n_pass) in enumerate((("a", "b"), ("b", "a"))):
        root = tmp_path / f"case{k}"
        root.mkdir()
        put_checks(root / "checks.parquet", [("alpha", "c1", True)])
        put_receipt(root / "rc", n_fail, result="FAIL", started=10, written=20)
        put_receipt(root / "rc", n_pass, result="PASS", started=10, written=20)
        assert run_gate(root).returncode == 1, k
        assert gate_rows(root)[0]["passed"] is False, k


def test_known_full_tie_two_passes_still_pass(tmp_path):
    """A tie of two good passes is a pass: the tie rule only stops a pass hiding a fail."""
    put_checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    put_receipt(tmp_path / "rc", "a", result="PASS", started=10, written=20)
    put_receipt(tmp_path / "rc", "b", result="PASS", started=10, written=20)
    assert run_gate(tmp_path).returncode == 0
    assert gate_rows(tmp_path)[0]["passed"] is True


def test_planted_tie_pass_with_bad_pass_line_is_not_a_pass(tmp_path):
    """Two tied PASS receipts, one with its pass line not before its start: the gate does not pass."""
    put_checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    put_receipt(tmp_path / "rc", "good", result="PASS", started=10, written=20)
    put_receipt(tmp_path / "rc", "late_line", result="PASS", started=10, written=20, pass_line=10)
    assert run_gate(tmp_path).returncode == 1
    assert gate_rows(tmp_path)[0]["passed"] is False


# ------------------------------------------------------------------ ruling 1.3: no needed check, FAIL
def test_known_empty_checks_table_fails(tmp_path):
    put_checks(tmp_path / "checks.parquet", [])
    put_receipt(tmp_path / "rc", "a")
    r = run_gate(tmp_path)
    assert r.returncode == 1, (r.returncode, r.stderr)
    rs = gate_rows(tmp_path)
    assert len(rs) == 1 and rs[0]["check"] is None and rs[0]["passed"] is False
    rc = own_receipt(tmp_path)
    assert rc["result"] == "FAIL" and rc["n_cases"] == 0


def test_known_only_unrequired_checks_fails(tmp_path):
    put_checks(tmp_path / "checks.parquet", [("alpha", "c1", False), ("alpha", "c2", False)])
    put_receipt(tmp_path / "rc", "a", check="c1")
    put_receipt(tmp_path / "rc", "b", check="c2")
    assert run_gate(tmp_path).returncode == 1
    rs = gate_rows(tmp_path)
    assert len(rs) == 1 and rs[0]["passed"] is False


# ------------------------------------------------------------------ recount and property, ruling 1.1 and 1.2
def newest_recount(recs):
    """Separate code: sort by (written, started, fail first), take the top group, all must pass."""
    ordered = sorted(recs, key=lambda r: (r["w"], r["s"], r["res"] == "FAIL"), reverse=True)
    top = [r for r in ordered if (r["w"], r["s"]) == (ordered[0]["w"], ordered[0]["s"])]
    return all(r["res"] == "PASS" for r in top)


def ruling_case(root, seed):
    rnd = random.Random(seed)
    put_checks(root / "checks.parquet", [("alpha", "c1", True)])
    recs = []
    for k in range(rnd.randint(1, 6)):
        rec = {"s": rnd.randint(1, 4), "res": rnd.choice(["PASS", "FAIL"])}
        rec["w"] = rec["s"] + rnd.randint(0, 2)
        recs.append(rec)
        put_receipt(root / "rc", f"r{k}", result=rec["res"], started=rec["s"], written=rec["w"])
    return newest_recount(recs)


def test_recount_ruling_fixed_seed(tmp_path):
    want = ruling_case(tmp_path, 2026_12_08)
    assert run_gate(tmp_path).returncode == (0 if want else 1)
    assert gate_rows(tmp_path)[0]["passed"] is want


@settings(max_examples=10, deadline=None)
@given(seed=st.integers(0, 10**6))
def test_property_newest_and_tie_match_recount(tmp_path_factory, seed):
    root = tmp_path_factory.mktemp("r1")
    want = ruling_case(root, seed)
    assert run_gate(root).returncode == (0 if want else 1)
    assert gate_rows(root)[0]["passed"] is want


# ------------------------------------------------------------------ speed: many tied receipts
def test_speed_many_tied_receipts(tmp_path):
    put_checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    for k in range(300):
        put_receipt(tmp_path / "rc", f"t{k:04d}", result="PASS", started=10, written=20)
    put_receipt(tmp_path / "rc", "t_fail", result="FAIL", started=10, written=20)
    began = time.monotonic()
    r = run_gate(tmp_path)
    took = time.monotonic() - began
    assert r.returncode == 1, r.stderr
    assert took < 60, took
