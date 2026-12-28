"""T2 tests for gate, written before the code (tester5, 7 Dec 2026).

Claims: testlab/tools/gate/answers.toml (claims, command, input, output_row, receipt_fields) and
decisions.toml. Receipts are made in the lab receipt shape (RECEIPT_SCHEMA of the receipt tool),
named receipt_*.parquet; the real case runs the lab's own receipt tool to write them.
"""

import hashlib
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
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
RECEIPT_TOOL = LAB / "testlab" / "tools" / "receipt" / "src" / "receipt.py"
SRC = HOME / "src" / "gate.py"
TS = pa.timestamp("s", tz="UTC")
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])
RECEIPT_SCHEMA = DRAFT_SCHEMA.append(pa.field("written_utc", TS))
RECEIPT_COLS = RECEIPT_SCHEMA.names
GATE_COLS = ["check", "found", "passed", "why"]
FPA, FPB = "0123456789abcdef", "fedcba9876543210"
T0 = datetime(2026, 12, 1, tzinfo=timezone.utc)


def at(seconds):
    return T0 + timedelta(seconds=seconds)


def fp16(data):
    return hashlib.sha256(data).hexdigest()[:16]


def receipt(folder, name, tool="alpha", tool_fp=FPA, check="c1", result="PASS",
            pass_line=0, started=10, written=20):
    """One receipt file in the lab shape; times are seconds after T0, or None for a null."""
    folder.mkdir(parents=True, exist_ok=True)
    row = {"tool": tool, "tool_fp": tool_fp, "check": check, "input_fp": FPB,
           "pass_line": "all cases pass",
           "pass_line_utc": None if pass_line is None else at(pass_line),
           "started_utc": None if started is None else at(started),
           "result": result, "n_cases": 1, "n_pass": 1 if result == "PASS" else 0,
           "n_fail": 0 if result == "PASS" else 1, "run_s": 0.5,
           "written_utc": None if written is None else at(written)}
    path = folder / f"receipt_{name}.parquet"
    pq.write_table(pa.Table.from_pylist([row], schema=RECEIPT_SCHEMA), path)
    return path


def checks(path, rows):
    """rows: (tool, check, required)."""
    t = pa.table({"tool": [r[0] for r in rows], "check": [r[1] for r in rows],
                  "required": pa.array([r[2] for r in rows], pa.bool_())})
    pq.write_table(t, path)
    return path


def gate(root, tool="alpha", tool_fp=FPA, checks_file=None, receipts=None, out=None, own=None):
    out = out or root / "out"
    own = own or root / "own"
    out.mkdir(parents=True, exist_ok=True)
    own.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, "-B", str(SRC), "--tool", tool, "--tool-fp", tool_fp,
                        "--checks", str(checks_file or root / "checks.parquet"),
                        "--receipts", str(receipts or root / "rc"), "--out", str(out),
                        "--receipt-dir", str(own)], capture_output=True, text=True, timeout=300)
    return r


def rows(root):
    t = pq.ParquetFile(root / "out" / "gate.parquet").read()
    assert t.column_names[:4] == GATE_COLS or set(GATE_COLS) <= set(t.column_names), t.column_names
    return t.to_pylist()


def by_check(rs):
    return {r["check"]: r for r in rs[:-1]}


def own_receipts(root):
    return sorted((root / "own").glob("receipt_*.parquet"))


def refused(r):
    """Exit 2 with the reason on stderr (ARCHITECTURE 6.5: REFUSED, names it)."""
    assert r.returncode == 2, (r.returncode, r.stderr)
    assert "REFUSED" in r.stderr, r.stderr


def nothing_written(root):
    assert not (root / "out" / "gate.parquet").exists()
    assert not list((root / "out").glob("*.parquet"))
    assert not own_receipts(root)


# ------------------------------------------------------------------ known answers
def test_known_all_pass_exit_0(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c2", True), ("alpha", "c1", True)])
    receipt(tmp_path / "rc", "a", check="c1")
    receipt(tmp_path / "rc", "b", check="c2")
    r = gate(tmp_path)
    assert r.returncode == 0, r.stderr
    rs = rows(tmp_path)
    assert [x["check"] for x in rs] == ["c1", "c2", None]
    for x in rs[:2]:
        assert x["found"] is True and x["passed"] is True, x
    assert rs[-1]["found"] is None and rs[-1]["passed"] is True
    assert "2" in rs[-1]["why"], rs[-1]


def test_known_needed_checks_are_this_tools_required_distinct(tmp_path):
    checks(tmp_path / "checks.parquet",
           [("alpha", "c1", True), ("alpha", "c1", True), ("alpha", "c3", False),
            ("beta", "c4", True), ("alpha", "c2", True)])
    receipt(tmp_path / "rc", "a", check="c1")
    r = gate(tmp_path)
    assert r.returncode == 1, r.stderr
    rs = rows(tmp_path)
    assert [x["check"] for x in rs] == ["c1", "c2", None]
    assert by_check(rs)["c1"]["passed"] is True and by_check(rs)["c2"]["passed"] is False


def test_known_no_receipt_for_check(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    receipt(tmp_path / "rc", "x", check="other")
    receipt(tmp_path / "rc", "y", tool="beta", check="c1")
    r = gate(tmp_path)
    assert r.returncode == 1, r.stderr
    row = rows(tmp_path)[0]
    assert row["found"] is False and row["passed"] is False
    assert "no receipt for this tool and check" in row["why"].lower(), row


def test_known_other_fingerprint_never_counts(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    receipt(tmp_path / "rc", "old", tool_fp=FPB, check="c1")
    r = gate(tmp_path)
    assert r.returncode == 1, r.stderr
    row = rows(tmp_path)[0]
    assert row["found"] is False and row["passed"] is False
    assert "version fingerprint" in row["why"].lower(), row


def test_known_newest_failed_hides_older_pass(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    receipt(tmp_path / "rc", "first", result="PASS", started=10, written=20)
    newest = receipt(tmp_path / "rc", "second", result="FAIL", started=30, written=40)
    r = gate(tmp_path)
    assert r.returncode == 1, r.stderr
    row = rows(tmp_path)[0]
    assert row["found"] is True and row["passed"] is False
    assert "failed" in row["why"].lower() and newest.name in row["why"], row


def test_known_newest_pass_after_older_fail(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    receipt(tmp_path / "rc", "first", result="FAIL", started=10, written=20)
    receipt(tmp_path / "rc", "second", result="PASS", started=30, written=40)
    assert gate(tmp_path).returncode == 0
    assert rows(tmp_path)[0]["passed"] is True


def test_known_newest_is_by_written_then_started(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    # same written second: the later started one is the newest, and it failed
    receipt(tmp_path / "rc", "a", result="PASS", started=10, written=50)
    receipt(tmp_path / "rc", "b", result="FAIL", started=11, written=50)
    # an earlier written receipt with a later start does not count as newest
    receipt(tmp_path / "rc", "c", result="PASS", started=45, written=46)
    assert gate(tmp_path).returncode == 1
    assert rows(tmp_path)[0]["passed"] is False


def test_known_tie_never_hides_a_fail(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    receipt(tmp_path / "rc", "a", result="PASS", started=10, written=20)
    receipt(tmp_path / "rc", "b", result="FAIL", started=10, written=20)
    assert gate(tmp_path).returncode == 1
    assert rows(tmp_path)[0]["passed"] is False


def test_known_pass_line_at_start_is_not_before(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True), ("alpha", "c2", True)])
    p1 = receipt(tmp_path / "rc", "same", check="c1", pass_line=10, started=10, written=20)
    p2 = receipt(tmp_path / "rc", "after", check="c2", pass_line=15, started=10, written=20)
    r = gate(tmp_path)
    assert r.returncode == 1, r.stderr
    rs = by_check(rows(tmp_path))
    for c, p in (("c1", p1), ("c2", p2)):
        assert rs[c]["found"] is True and rs[c]["passed"] is False, rs[c]
        assert "not before" in rs[c]["why"].lower() and p.name in rs[c]["why"], rs[c]


def test_known_pass_line_one_second_before_passes(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    receipt(tmp_path / "rc", "a", pass_line=9, started=10, written=10)
    assert gate(tmp_path).returncode == 0


def test_known_no_needed_check_fails(tmp_path):
    checks(tmp_path / "checks.parquet", [("beta", "c1", True), ("alpha", "c2", False)])
    receipt(tmp_path / "rc", "a", check="c2")
    r = gate(tmp_path)
    assert r.returncode == 1, r.stderr
    rs = rows(tmp_path)
    assert len(rs) == 1 and rs[0]["check"] is None and rs[0]["passed"] is False
    assert "no needed check" in rs[0]["why"].lower(), rs[0]


def test_known_own_receipt_in_lab_shape(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True), ("alpha", "c2", True),
                                         ("alpha", "c3", True)])
    receipt(tmp_path / "rc", "a", check="c1")
    receipt(tmp_path / "rc", "b", check="c2", result="FAIL")
    assert gate(tmp_path).returncode == 1
    found = own_receipts(tmp_path)
    assert len(found) == 1
    t = pq.ParquetFile(found[0]).read()
    assert t.column_names == RECEIPT_COLS and t.num_rows == 1
    rc = t.to_pylist()[0]
    assert rc["tool"] == "gate" and rc["check"] == "gate"
    assert rc["n_cases"] == 3 and rc["n_pass"] == 1 and rc["n_fail"] == 2
    assert rc["result"] == "FAIL"
    assert rc["tool_fp"] == fp16(SRC.read_bytes())
    assert len(rc["input_fp"]) == 16 and all(ch in "0123456789abcdef" for ch in rc["input_fp"])
    assert rc["pass_line_utc"].replace(tzinfo=None) == datetime.fromtimestamp(
        int(SRC.stat().st_mtime), timezone.utc).replace(tzinfo=None)


def test_known_own_receipt_pass_when_verdict_pass(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    receipt(tmp_path / "rc", "a")
    assert gate(tmp_path).returncode == 0
    rc = pq.ParquetFile(own_receipts(tmp_path)[0]).read().to_pylist()[0]
    assert rc["result"] == "PASS" and rc["n_cases"] == 1 and rc["n_pass"] == 1


def test_known_same_output_twice_and_inputs_unchanged(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True), ("alpha", "c2", True)])
    receipt(tmp_path / "rc", "a", check="c1")
    receipt(tmp_path / "rc", "b", check="c2", result="FAIL")
    before = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    gate(tmp_path, out=tmp_path / "o1", own=tmp_path / "w1")
    gate(tmp_path, out=tmp_path / "o2", own=tmp_path / "w2")
    for p, data in before.items():
        assert p.read_bytes() == data, p
    a = pq.ParquetFile(tmp_path / "o1" / "gate.parquet").read().to_pylist()
    b = pq.ParquetFile(tmp_path / "o2" / "gate.parquet").read().to_pylist()
    assert a == b


# ------------------------------------------------------------------ planted inputs
def test_planted_bad_fingerprint_refused(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    receipt(tmp_path / "rc", "a")
    for bad in ("0123456789ABCDEF", "0123", "0123456789abcdefg"):
        refused(gate(tmp_path, tool_fp=bad))
        nothing_written(tmp_path)


def test_planted_checks_missing_column_refused(tmp_path):
    pq.write_table(pa.table({"tool": ["alpha"], "check": ["c1"]}), tmp_path / "checks.parquet")
    receipt(tmp_path / "rc", "a")
    refused(gate(tmp_path))
    nothing_written(tmp_path)


def test_planted_missing_checks_file_refused(tmp_path):
    receipt(tmp_path / "rc", "a")
    refused(gate(tmp_path, checks_file=tmp_path / "gone.parquet"))
    nothing_written(tmp_path)


def test_planted_unreadable_receipt_refused(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    receipt(tmp_path / "rc", "a")
    (tmp_path / "rc" / "receipt_broken.parquet").write_bytes(b"not a parquet file")
    refused(gate(tmp_path))
    nothing_written(tmp_path)


def test_planted_existing_gate_file_not_overwritten(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    receipt(tmp_path / "rc", "a")
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "gate.parquet").write_bytes(b"keep")
    refused(gate(tmp_path))
    assert (tmp_path / "out" / "gate.parquet").read_bytes() == b"keep"


def test_planted_null_time_is_not_a_pass(tmp_path):
    """ARCHITECTURE 5.4: a null receipt field gives passed false, never a pass."""
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    receipt(tmp_path / "rc", "a", pass_line=None)
    r = gate(tmp_path)
    assert r.returncode == 1, (r.returncode, r.stderr)
    assert rows(tmp_path)[0]["passed"] is False


def test_planted_other_tool_same_fp_never_counts(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True)])
    receipt(tmp_path / "rc", "a", tool="alphabet", check="c1")
    assert gate(tmp_path).returncode == 1
    assert rows(tmp_path)[0]["found"] is False


# ------------------------------------------------------------------ recount by separate code
def recount(folder, tool, tool_fp, checks_rows):
    """Separate code: plain dicts from the files, newest by (written, started), ties all must pass."""
    needed = sorted({c for t, c, req in checks_rows if t == tool and req is True})
    recs = [pq.ParquetFile(p).read().to_pylist()[0] for p in sorted(folder.glob("receipt_*.parquet"))]
    out = {}
    for c in needed:
        mine = [r for r in recs if r["tool"] == tool and r["check"] == c]
        same = [r for r in mine if r["tool_fp"] == tool_fp]
        if not same:
            out[c] = (False, False)
            continue
        top = max((r["written_utc"], r["started_utc"]) for r in same)
        tied = [r for r in same if (r["written_utc"], r["started_utc"]) == top]
        ok = all(r["result"] == "PASS" and r["pass_line_utc"] < r["started_utc"] for r in tied)
        out[c] = (True, ok)
    verdict = bool(needed) and all(v[1] for v in out.values())
    return needed, out, verdict


def random_case(root, seed, n_checks, n_receipts):
    rnd = random.Random(seed)
    names = [f"c{k}" for k in range(n_checks)]
    crow = [(rnd.choice(["alpha", "beta"]), rnd.choice(names), rnd.choice([True, False]))
            for _ in range(n_checks + 2)]
    checks(root / "checks.parquet", crow)
    (root / "rc").mkdir(parents=True, exist_ok=True)
    for k in range(n_receipts):
        st_ = rnd.randint(0, 20)
        receipt(root / "rc", f"r{k}", tool=rnd.choice(["alpha", "beta"]),
                tool_fp=rnd.choice([FPA, FPB]), check=rnd.choice(names),
                result=rnd.choice(["PASS", "PASS", "FAIL"]),
                pass_line=st_ + rnd.choice([-3, -1, 0, 1]), started=st_,
                written=st_ + rnd.randint(0, 4))
    return crow


def compare_to_recount(root, crow):
    r = gate(root)
    needed, want, verdict = recount(root / "rc", "alpha", FPA, crow)
    assert r.returncode == (0 if verdict else 1), (r.returncode, r.stderr)
    rs = rows(root)
    assert [x["check"] for x in rs] == needed + [None]
    assert {x["check"]: (x["found"], x["passed"]) for x in rs[:-1]} == want
    assert rs[-1]["passed"] is verdict
    rc = pq.ParquetFile(own_receipts(root)[0]).read().to_pylist()[0]
    assert rc["n_cases"] == len(needed)
    assert rc["n_pass"] == sum(1 for v in want.values() if v[1])
    assert rc["result"] == ("PASS" if verdict else "FAIL")


def test_recount_mixed_case(tmp_path):
    crow = random_case(tmp_path, 12345, 6, 40)
    compare_to_recount(tmp_path, crow)


@settings(max_examples=12, deadline=None)
@given(seed=st.integers(0, 10**6), n_checks=st.integers(1, 5), n_receipts=st.integers(0, 15))
def test_property_gate_matches_recount(tmp_path_factory, seed, n_checks, n_receipts):
    root = tmp_path_factory.mktemp("g")
    crow = random_case(root, seed, n_checks, n_receipts)
    compare_to_recount(root, crow)


@settings(max_examples=8, deadline=None)
@given(seed=st.integers(0, 10**6))
def test_property_adding_a_newer_fail_never_opens(tmp_path_factory, seed):
    root = tmp_path_factory.mktemp("h")
    crow = random_case(root, seed, 3, 8)
    receipt(root / "rc", "zz_newest", check="c0", result="FAIL", started=100, written=200)
    crow.append(("alpha", "c0", True))
    checks(root / "checks.parquet", crow)
    r = gate(root)
    assert r.returncode == 1, r.stderr
    assert by_check(rows(root))["c0"]["passed"] is False


# ------------------------------------------------------------------ speed
def test_speed_many_receipts(tmp_path):
    checks(tmp_path / "checks.parquet", [("alpha", f"c{k}", True) for k in range(20)])
    for k in range(600):
        receipt(tmp_path / "rc", f"s{k:04d}", check=f"c{k % 20}", started=k, written=k + 1,
                pass_line=k - 1)
    began = time.monotonic()
    r = gate(tmp_path)
    took = time.monotonic() - began
    assert r.returncode == 0, r.stderr
    assert took < 60, took


# ------------------------------------------------------------------ the real case (REAL GATE)
def lab_receipt(draft_dir, receipts_dir, name, **row):
    """Write a receipt with the lab's own receipt tool, as a real check does."""
    draft_dir.mkdir(parents=True, exist_ok=True)
    receipts_dir.mkdir(parents=True, exist_ok=True)
    full = {"tool": "alpha", "tool_fp": FPA, "check": "c1", "input_fp": FPB,
            "pass_line": "all cases pass", "pass_line_utc": at(0), "started_utc": at(10),
            "result": "PASS", "n_cases": 2, "n_pass": 2, "n_fail": 0, "run_s": 1.5}
    full.update(row)
    draft = draft_dir / f"{name}.parquet"
    pq.write_table(pa.Table.from_pylist([full], schema=DRAFT_SCHEMA), draft)
    r = subprocess.run([sys.executable, "-B", str(RECEIPT_TOOL), str(draft), str(receipts_dir)],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr


def test_real_receipts_from_lab_receipt_tool(tmp_path):
    """Receipts written by the lab's receipt tool itself, then gated; then the gate's own receipt."""
    lab_receipt(tmp_path / "d", tmp_path / "rc", "a", check="c1")
    lab_receipt(tmp_path / "d", tmp_path / "rc", "b", check="c2", started_utc=at(20),
                pass_line_utc=at(20))
    checks(tmp_path / "checks.parquet", [("alpha", "c1", True), ("alpha", "c2", True)])
    r = gate(tmp_path)
    assert r.returncode == 1, r.stderr
    rs = by_check(rows(tmp_path))
    assert rs["c1"]["passed"] is True and rs["c2"]["passed"] is False
    assert "not before" in rs["c2"]["why"].lower()
    # the gate's own receipt is a lab receipt a later gate can read
    own = own_receipts(tmp_path)
    assert len(own) == 1
    rc = pq.ParquetFile(own[0]).read().to_pylist()[0]
    checks(tmp_path / "checks2.parquet", [("gate", "gate", True)])
    r2 = gate(tmp_path, tool="gate", tool_fp=rc["tool_fp"], checks_file=tmp_path / "checks2.parquet",
              receipts=tmp_path / "own", out=tmp_path / "out2", own=tmp_path / "own2")
    assert r2.returncode == 1, r2.stderr  # the first verdict was FAIL
    t = pq.ParquetFile(tmp_path / "out2" / "gate.parquet").read().to_pylist()
    assert t[0]["check"] == "gate" and t[0]["found"] is True and t[0]["passed"] is False
