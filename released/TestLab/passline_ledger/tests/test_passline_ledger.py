"""Tests for passline_ledger, written from SCOPE.md, the card (answers.toml), decisions.toml and ARCHITECTURE.md only,
before the code. Claims C1-C12 are in answers.toml; each test names the claims it proves.

The tool is driven through its one command (answers.toml command):
  python -B src/passline_ledger.py stamp|try|count --ledger L --out OUT [...]
Its receipt is written by the receipt tool somewhere under OUT (receipt_*.parquet); the tests look for it anywhere
under OUT. Receipt times are compared to the second only (TL01: the receipt tool keeps times to the second).
"""
import datetime
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

import pyarrow as pa
import pyarrow.parquet as pq
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = HOME / "src" / "passline_ledger.py"
UTC = datetime.timezone.utc
MICRO = datetime.timedelta(microseconds=1)
LEDGER_COLUMNS = {"kind", "check", "tool", "question", "line", "numbers", "who", "at_utc", "started_utc", "receipt", "fp"}
RECEIPT_FIELDS = ["tool", "tool_fp", "check", "input_fp", "pass_line", "pass_line_utc", "started_utc", "result",
                  "n_cases", "n_pass", "n_fail", "run_s", "written_utc"]
R11_LIMIT_S = 300.0  # testlab/keeper/RULES.md R11: seconds; over 5 minutes means redesign


def lab_root():
    """The first folder above the tests that holds the lab's receipt tool (never a fixed depth: the notebook)."""
    for p in HOME.parents:
        if (p / "testlab" / "tools" / "receipt" / "src" / "receipt.py").exists():
            return p
    return HOME.parents[2]


LAB = lab_root()


def run(*args):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)], capture_output=True, text=True,
                          timeout=600, cwd=str(LAB))


def iso(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


class Lab:
    """One temporary ledger and a new OUT folder per command."""

    def __init__(self, root):
        self.root = pathlib.Path(root)
        self.ledger = self.root / "ledger.parquet"
        self.n = 0

    def out(self):
        self.n += 1
        d = self.root / f"out_{self.n}"
        d.mkdir()
        return d

    def stamp(self, check="chk", question="q1", tool="toolA", line="all cases pass", numbers="1,2.5", who="tester"):
        out = self.out()
        p = run("stamp", "--ledger", self.ledger, "--out", out, "--check", check, "--tool", tool,
                "--question", question, "--line", line, "--numbers", numbers, "--who", who)
        return p, out

    def try_(self, started, check="chk", question="q1", tool="toolA", receipt="runs/receipt_x.parquet"):
        out = self.out()
        p = run("try", "--ledger", self.ledger, "--out", out, "--check", check, "--tool", tool,
                "--question", question, "--started", iso(started), "--receipt", receipt)
        return p, out

    def count(self):
        out = self.out()
        p = run("count", "--ledger", self.ledger, "--out", out)
        return p, out

    def rows(self):
        return raw_rows(self.ledger) if self.ledger.exists() else []

    def bytes(self):
        return self.ledger.read_bytes() if self.ledger.exists() else b""


def raw_rows(path):
    """Separate code from the tool: rows read batch by batch to plain Python values."""
    rows = []
    for batch in pq.ParquetFile(path).iter_batches():
        rows.extend(batch.to_pylist())
    return rows


def one_row(out):
    rows = raw_rows(out / "row.parquet")
    assert len(rows) == 1, rows
    return rows[0]


def receipt_of(out):
    found = sorted(out.rglob("receipt_*.parquet"))
    assert len(found) == 1, found
    rows = raw_rows(found[0])
    assert len(rows) == 1
    assert list(rows[0].keys()) == RECEIPT_FIELDS
    return rows[0]


def to_second(t):
    return t.astimezone(UTC).replace(microsecond=0)


def empty(v):
    return v is None or v == "" or v == []


def ok(p):
    assert p.returncode == 0, p.stderr
    return p


def recount_tries(path):
    """Separate recount of n_tries per (check, question) from the raw ledger rows, with a plain dict."""
    n = {}
    for r in raw_rows(path):
        if r["kind"] == "try":
            n[(r["check"], r["question"])] = n.get((r["check"], r["question"]), 0) + 1
    return n


def count_table(out):
    t = pq.ParquetFile(out / "count.parquet").read()
    assert sorted(t.column_names) == ["check", "n_tries", "question"]
    return {(r["check"], r["question"]): r["n_tries"] for r in t.to_pylist()}


def is_utc_us(typ):
    return pa.types.is_timestamp(typ) and typ.unit == "us" and typ.tz in ("UTC", "+00:00", "Etc/UTC")


# ---------- known answers ----------

def test_known_first_stamp_creates_ledger_with_one_row_C1_C9(tmp_path):
    lab = Lab(tmp_path)
    before = datetime.datetime.now(UTC)
    p, out = lab.stamp(check="chk", question="q1", tool="toolA", line="hit rate at least 0.6", numbers="0.6,3,-1.25",
                       who="tester")
    after = datetime.datetime.now(UTC)
    ok(p)
    rows = lab.rows()
    assert len(rows) == 1
    r = rows[0]
    assert set(r.keys()) == LEDGER_COLUMNS and len(r) == 11
    assert (r["kind"], r["check"], r["tool"], r["question"]) == ("stamp", "chk", "toolA", "q1")
    assert r["line"] == "hit rate at least 0.6" and r["who"] == "tester"
    assert r["numbers"] == [0.6, 3.0, -1.25]
    assert before <= r["at_utc"] <= after
    assert r["started_utc"] is None
    assert empty(r["receipt"])
    assert isinstance(r["fp"], str) and len(r["fp"]) == 64 and all(c in "0123456789abcdef" for c in r["fp"])
    assert one_row(out) == r
    schema = pq.ParquetFile(lab.ledger).schema_arrow
    assert is_utc_us(schema.field("at_utc").type) and is_utc_us(schema.field("started_utc").type)
    assert schema.field("numbers").type == pa.list_(pa.float64()) or schema.field("numbers").type == pa.large_list(
        pa.float64())
    assert set(pq.ParquetFile(out / "row.parquet").schema_arrow.names) == LEDGER_COLUMNS


def test_known_second_stamp_is_new_row_first_unchanged_C2_C7(tmp_path):
    lab = Lab(tmp_path)
    ok(lab.stamp(line="first line", numbers="1")[0])
    first = lab.rows()
    first_bytes_rows = first[0]
    p, out = lab.stamp(line="second line", numbers="2")
    ok(p)
    rows = lab.rows()
    assert len(rows) == 2
    assert rows[0] == first_bytes_rows
    assert rows[1]["line"] == "second line" and rows[1]["kind"] == "stamp"
    assert rows[1]["at_utc"] >= rows[0]["at_utc"]
    assert rows[1]["fp"] != rows[0]["fp"]
    assert one_row(out) == rows[1]


def test_known_try_at_or_after_newest_stamp_adds_one_row_C5(tmp_path):
    lab = Lab(tmp_path)
    ok(lab.stamp()[0])
    stamp_at = lab.rows()[0]["at_utc"]
    started = stamp_at + datetime.timedelta(seconds=3, microseconds=123457)
    before = datetime.datetime.now(UTC)
    p, out = lab.try_(started, receipt="some/where/receipt_run7.parquet")
    after = datetime.datetime.now(UTC)
    ok(p)
    rows = lab.rows()
    assert len(rows) == 2
    r = rows[1]
    assert (r["kind"], r["check"], r["tool"], r["question"]) == ("try", "chk", "toolA", "q1")
    assert r["started_utc"] == started
    assert r["receipt"] == "some/where/receipt_run7.parquet"
    assert empty(r["line"]) and empty(r["who"]) and empty(r["numbers"])
    assert before <= r["at_utc"] <= after
    assert len(r["fp"]) == 64
    assert one_row(out) == r


def test_known_try_started_exactly_at_stamp_time_is_accepted_C5(tmp_path):
    lab = Lab(tmp_path)
    ok(lab.stamp()[0])
    stamp_at = lab.rows()[0]["at_utc"]
    p, out = lab.try_(stamp_at)
    ok(p)
    assert len(lab.rows()) == 2
    assert one_row(out)["started_utc"] == stamp_at


def test_known_count_tries_per_check_and_question_C6(tmp_path):
    lab = Lab(tmp_path)
    ok(lab.stamp(check="a", question="q1")[0])
    ok(lab.stamp(check="a", question="q2")[0])
    ok(lab.stamp(check="b", question="q1")[0])
    t = max(r["at_utc"] for r in lab.rows()) + datetime.timedelta(seconds=1)
    for _ in range(3):
        ok(lab.try_(t, check="a", question="q1")[0])
    ok(lab.try_(t, check="b", question="q1")[0])
    assert lab.try_(t, check="c", question="q1")[0].returncode != 0  # refused: no stamp, never counted
    p, out = lab.count()
    ok(p)
    n = count_table(out)
    assert n.get(("a", "q1")) == 3 and n.get(("b", "q1")) == 1
    assert n.get(("a", "q2"), 0) == 0 and ("c", "q1") not in n
    assert sum(n.values()) == 4


def test_known_receipt_of_try_names_newest_stamp_C10(tmp_path):
    lab = Lab(tmp_path)
    ok(lab.stamp(line="old line")[0])
    ok(lab.stamp(line="new line")[0])
    newest = lab.rows()[1]
    started = newest["at_utc"] + datetime.timedelta(seconds=2)
    p, out = lab.try_(started)
    ok(p)
    rc = receipt_of(out)
    assert "try" in rc["check"]
    assert rc["pass_line"] == "new line"
    assert abs((rc["pass_line_utc"].astimezone(UTC) - newest["at_utc"]).total_seconds()) < 1.0
    assert rc["result"] == "PASS"
    assert (rc["n_cases"], rc["n_pass"], rc["n_fail"]) == (2, 2, 0)


def test_known_receipt_of_stamp_and_count_C10(tmp_path):
    lab = Lab(tmp_path)
    p, out = lab.stamp()
    ok(p)
    rc = receipt_of(out)
    assert "stamp" in rc["check"] and rc["result"] == "PASS"
    assert (rc["n_cases"], rc["n_pass"], rc["n_fail"]) == (0, 0, 0)
    ok(lab.stamp()[0])
    p1, out1 = lab.count()
    p2, out2 = lab.count()
    ok(p1)
    ok(p2)
    r1, r2 = receipt_of(out1), receipt_of(out2)
    assert "count" in r1["check"] and r1["result"] == "PASS"
    assert (r1["n_cases"], r1["n_pass"], r1["n_fail"]) == (2, 2, 0)
    assert r1["input_fp"] == r2["input_fp"]  # the same ledger before the command
    ok(lab.stamp()[0])
    p3, out3 = lab.count()
    ok(p3)
    assert receipt_of(out3)["input_fp"] != r1["input_fp"]  # a different ledger before the command


# ---------- planted wrong inputs ----------

def assert_refused(lab, p, out, before_bytes):
    assert p.returncode != 0
    assert lab.bytes() == before_bytes
    t = pq.ParquetFile(out / "row.parquet").read()
    assert t.num_rows == 0
    rc = receipt_of(out)
    assert rc["result"] == "FAIL"


def test_planted_try_with_no_ledger_is_refused_C3(tmp_path):
    lab = Lab(tmp_path)
    p, out = lab.try_(datetime.datetime(2026, 12, 7, 10, 0, tzinfo=UTC))
    assert_refused(lab, p, out, b"")
    assert not lab.ledger.exists()


def test_planted_try_with_no_stamp_for_its_pair_is_refused_C3_C4(tmp_path):
    lab = Lab(tmp_path)
    ok(lab.stamp(check="other", question="q1")[0])
    ok(lab.stamp(check="chk", question="q2")[0])
    before = lab.bytes()
    late = max(r["at_utc"] for r in lab.rows()) + datetime.timedelta(hours=1)
    p, out = lab.try_(late, check="chk", question="q1")
    assert_refused(lab, p, out, before)


def test_planted_try_one_microsecond_before_stamp_is_refused_C4(tmp_path):
    lab = Lab(tmp_path)
    ok(lab.stamp()[0])
    before = lab.bytes()
    p, out = lab.try_(lab.rows()[0]["at_utc"] - MICRO)
    assert_refused(lab, p, out, before)


def test_planted_try_between_first_and_second_stamp_is_refused_C4(tmp_path):
    lab = Lab(tmp_path)
    ok(lab.stamp(line="one")[0])
    first_at = lab.rows()[0]["at_utc"]
    time.sleep(0.01)
    ok(lab.stamp(line="two")[0])
    second_at = lab.rows()[1]["at_utc"]
    assert second_at > first_at
    before = lab.bytes()
    p, out = lab.try_(first_at + (second_at - first_at) / 2)
    assert_refused(lab, p, out, before)


def test_planted_newer_stamp_of_another_pair_never_refuses_C4(tmp_path):
    lab = Lab(tmp_path)
    ok(lab.stamp(check="chk", question="q1")[0])
    started = lab.rows()[0]["at_utc"] + MICRO
    time.sleep(0.01)
    ok(lab.stamp(check="chk", question="q2")[0])
    ok(lab.stamp(check="other", question="q1")[0])
    assert all(r["at_utc"] > started for r in lab.rows()[1:])
    p, out = lab.try_(started, check="chk", question="q1")
    ok(p)
    assert len(lab.rows()) == 4


def tamper(path, i, column, value):
    t = pq.ParquetFile(path).read()
    rows = t.to_pylist()
    rows[i][column] = value
    pq.write_table(pa.Table.from_pylist(rows, schema=t.schema), path)


def tampered_lab(tmp_path, column, value):
    lab = Lab(tmp_path)
    ok(lab.stamp(line="the line")[0])
    ok(lab.try_(lab.rows()[0]["at_utc"] + datetime.timedelta(seconds=1))[0])
    ok(lab.stamp(check="b")[0])
    tamper(lab.ledger, 1 if column in ("receipt", "started_utc") else 0, column, value)
    return lab


def assert_stopped(lab, p, out, before):
    assert p.returncode != 0
    assert lab.bytes() == before
    rc = receipt_of(out)
    assert rc["result"] == "FAIL" and rc["n_fail"] >= 1


def test_planted_changed_line_stops_every_command_C8(tmp_path):
    lab = tampered_lab(tmp_path, "line", "a softer line")
    before = lab.bytes()
    late = datetime.datetime.now(UTC) + datetime.timedelta(hours=1)
    for p, out in (lab.stamp(check="b"), lab.try_(late, check="b"), lab.count()):
        assert_stopped(lab, p, out, before)


def test_planted_changed_numbers_stops_C8(tmp_path):
    lab = tampered_lab(tmp_path, "numbers", [0.5, 2.5])
    before = lab.bytes()
    p, out = lab.count()
    assert_stopped(lab, p, out, before)


def test_planted_changed_started_time_stops_C8(tmp_path):
    lab = tampered_lab(tmp_path, "started_utc", datetime.datetime(2020, 1, 1, tzinfo=UTC))
    before = lab.bytes()
    p, out = lab.count()
    assert_stopped(lab, p, out, before)


def test_planted_changed_fp_stops_C8(tmp_path):
    lab = tampered_lab(tmp_path, "fp", "0" * 64)
    before = lab.bytes()
    p, out = lab.stamp()
    assert_stopped(lab, p, out, before)


# ---------- recount by separate code ----------

def test_recount_count_equals_separate_recount_and_is_stable_C6_C11(tmp_path):
    lab = Lab(tmp_path)
    for c, q in (("a", "x"), ("a", "y"), ("b", "x")):
        ok(lab.stamp(check=c, question=q)[0])
    t = max(r["at_utc"] for r in lab.rows())
    for c, q, k in (("a", "x", 2), ("a", "y", 1), ("b", "x", 3)):
        for _ in range(k):
            ok(lab.try_(t + MICRO, check=c, question=q)[0])
    expected = recount_tries(lab.ledger)
    p1, out1 = lab.count()
    p2, out2 = lab.count()
    ok(p1)
    ok(p2)
    assert count_table(out1) == expected == count_table(out2)
    assert expected == {("a", "x"): 2, ("a", "y"): 1, ("b", "x"): 3}
    rc = receipt_of(out1)
    assert rc["n_cases"] == len(raw_rows(lab.ledger)) == 9


# ---------- random inputs (hypothesis) ----------

PAIRS = [("chk", "q1"), ("chk", "q2"), ("other", "q1")]
OPS = st.lists(
    st.one_of(
        st.tuples(st.just("stamp"), st.integers(0, 2), st.just(0)),
        st.tuples(st.just("try"), st.integers(0, 2), st.sampled_from([-1, 0, 1])),
    ),
    min_size=1, max_size=5)


@settings(max_examples=6, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(OPS)
def test_property_append_only_refusal_and_count_C4_C5_C7_C11(ops):
    root = tempfile.mkdtemp()
    try:
        lab = Lab(root)
        newest = {}
        accepted = {}
        for kind, i, offset in ops:
            c, q = PAIRS[i]
            before_rows = lab.rows()
            if kind == "stamp":
                p, out = lab.stamp(check=c, question=q)
                ok(p)
                newest[(c, q)] = one_row(out)["at_utc"]
                grew = True
            else:
                base = newest.get((c, q), datetime.datetime.now(UTC))
                p, out = lab.try_(base + offset * MICRO, check=c, question=q)
                grew = (c, q) in newest and offset >= 0
                assert (p.returncode == 0) == grew, (ops, p.stderr)
                if grew:
                    accepted[(c, q)] = accepted.get((c, q), 0) + 1
            after_rows = lab.rows()
            assert after_rows[:len(before_rows)] == before_rows
            assert len(after_rows) == len(before_rows) + (1 if grew else 0)
        p, out = lab.count()
        ok(p)
        got = {k: v for k, v in count_table(out).items() if v}
        assert got == accepted
        if lab.ledger.exists():
            assert {k: v for k, v in recount_tries(lab.ledger).items()} == accepted
    finally:
        shutil.rmtree(root, ignore_errors=True)


NAMES = st.text(alphabet=st.characters(categories=["L", "N"], include_characters=" _-.é"), min_size=1,
                max_size=12).filter(lambda s: s.strip() == s and not s.startswith("-"))


@settings(max_examples=4, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(NAMES, NAMES, NAMES)
def test_property_any_check_tool_question_name_works_C12(check, tool, question):
    root = tempfile.mkdtemp()
    try:
        lab = Lab(root)
        p, out = lab.stamp(check=check, tool=tool, question=question)
        ok(p)
        r = one_row(out)
        assert (r["check"], r["tool"], r["question"]) == (check, tool, question)
        ok(lab.try_(r["at_utc"], check=check, tool=tool, question=question)[0])
        p, out = lab.count()
        ok(p)
        assert count_table(out) == {(check, question): 1}
    finally:
        shutil.rmtree(root, ignore_errors=True)


# ---------- speed ----------

def test_speed_each_command_on_10000_row_ledger_within_R11(tmp_path):
    """R11 (testlab/keeper/RULES.md): over 5 minutes means redesign. The ledger size is the one ARCHITECTURE.md 12.5
    plans; the rows are the tool's own rows repeated, so every fingerprint still matches."""
    lab = Lab(tmp_path)
    ok(lab.stamp()[0])
    ok(lab.try_(lab.rows()[0]["at_utc"] + datetime.timedelta(seconds=1))[0])
    t = pq.ParquetFile(lab.ledger).read()
    big = pa.concat_tables([t] * 5000)
    pq.write_table(big, lab.ledger)
    assert big.num_rows == 10000
    late = datetime.datetime.now(UTC) + datetime.timedelta(hours=1)
    for name, call in (("count", lab.count), ("try", lambda: lab.try_(late)), ("stamp", lab.stamp)):
        t0 = time.monotonic()
        p, out = call()
        took = time.monotonic() - t0
        ok(p)
        assert took < R11_LIMIT_S, (name, took)
        assert receipt_of(out)["n_cases"] >= 10000
