"""T2 tests for provenance, written before the code (tester3, 7 Dec 2026).

Claims: testlab/tools/provenance/answers.toml (claims). Every file is made here; the known
graph below is worked by hand. An edge is an input read by a stamped output (answers.toml
output_row). decisions.toml D1 also lists the program as an edge; the tests accept a trace
with the program edges or without them, but if any is there all must be, each with stale false.

Known graph (raw a, b; programs p1 p2 p3):
  o1 = p1(a)   o2 = p2(a, b)   o3 = p3(o1, o2)   o4 = p1(o3)   o5 = p1(a, o3)
"""

import hashlib
import random
import subprocess
import sys
import time
from collections import deque
from datetime import datetime, timezone
from pathlib import Path

import pyarrow.parquet as pq
from hypothesis import given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parent.parent
SRC = HOME / "src" / "provenance.py"
LEDGER_COLS = ["output_path", "output_fp", "program_path", "program_fp", "version", "run_id",
               "time_utc", "input_path", "input_fp"]
EDGE_COLS = ["from", "to", "depth", "stale"]


def tool():
    import provenance  # the keeper puts src/ on the path
    return provenance


def fp(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def folder(path):
    """A ledger folder made before the first stamp (the contract does not say who makes it)."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path.resolve()


def cli(*args):
    return subprocess.run([sys.executable, "-B", str(SRC), *map(str, args)],
                          capture_output=True, text=True, timeout=300)


def trace(ledger, file, direction, out):
    return cli("trace", "--ledger", ledger, "--file", file, "--direction", direction, "--out", out)


def rows(path):
    return pq.ParquetFile(path).read().to_pylist()


def ledger_rows(ledger):
    found = []
    for f in sorted(Path(ledger).glob("*.parquet")):
        found.extend(rows(f))
    return found


def edges(out):
    return {(r["from"], r["to"]): r for r in rows(Path(out) / "edges.parquet")}


def receipt(out):
    found = [rows(f)[0] for f in Path(out).rglob("*.parquet")
             if "n_cases" in pq.ParquetFile(f).schema_arrow.names]
    assert len(found) == 1, found
    return found[0]


def blank(v):
    return v is None or v == ""


def whole_utc_seconds(v):
    t = v if isinstance(v, datetime) else datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    assert t.microsecond == 0, v
    assert t.tzinfo is None or t.utcoffset().total_seconds() == 0, v


def world(root):
    f = {n: put(root / "files" / n, f"bytes of {n}".encode()) for n in
         ("a.csv", "b.bin", "p1.py", "p2.py", "p3.py")}
    for n in ("o1", "o2", "o3", "o4", "o5"):
        f[n] = put(root / "files" / f"{n}.parquet", f"output {n}".encode())
    plan = [("o1", "p1.py", ["a.csv"]), ("o2", "p2.py", ["a.csv", "b.bin"]),
            ("o3", "p3.py", ["o1", "o2"]), ("o4", "p1.py", ["o3"]),
            ("o5", "p1.py", ["a.csv", "o3"])]
    ledger = folder(root / "ledger")
    for out, prog, ins in plan:
        tool().stamp(ledger, f[out], f[prog], "V1", f"run_{out}", [f[i] for i in ins])
    return f, ledger, plan


def check_program_edges(got, want_inputs, want_programs):
    """Input edges exactly; program edges all or none, stale false."""
    inputs = {k: v for k, v in got.items() if k in want_inputs}
    extra = {k: v for k, v in got.items() if k not in want_inputs}
    assert set(inputs) == set(want_inputs), (sorted(set(want_inputs) - set(inputs)))
    if extra:
        assert set(extra) == set(want_programs), sorted(extra)
        for k, r in extra.items():
            assert r["depth"] == want_programs[k] and r["stale"] is False, (k, r)
    for k, d in want_inputs.items():
        assert got[k]["depth"] == d, (k, got[k])


# ------------------------------------------------------------------ the stamp
def test_known_stamp_rows(tmp_path):
    f, ledger, _ = world(tmp_path)
    files = sorted(ledger.glob("*.parquet"))
    assert len(files) == 5
    rs = ledger_rows(ledger)
    assert len(rs) == 1 + 2 + 2 + 1 + 2
    for r in rs:
        assert set(LEDGER_COLS) <= set(r), r
        for k in ("output_path", "program_path", "input_path"):
            assert Path(r[k]).is_absolute(), r
        assert r["output_fp"] == fp(r["output_path"])
        assert r["program_fp"] == fp(r["program_path"])
        assert r["input_fp"] == fp(r["input_path"])
        assert r["version"] == "V1"
        whole_utc_seconds(r["time_utc"])
    o2 = sorted(r["input_path"] for r in rs if r["output_path"] == str(f["o2"]))
    assert o2 == sorted([str(f["a.csv"]), str(f["b.bin"])])
    assert {r["run_id"] for r in rs if r["output_path"] == str(f["o3"])} == {"run_o3"}


def test_known_stamp_without_input_has_one_empty_row(tmp_path):
    out = put(tmp_path / "x.out", b"x")
    prog = put(tmp_path / "p.py", b"p")
    tool().stamp(folder(tmp_path / "ledger"), out, prog, "V2", "r1", [])
    rs = ledger_rows(tmp_path / "ledger")
    assert len(rs) == 1
    assert blank(rs[0]["input_path"]) and blank(rs[0]["input_fp"])
    assert rs[0]["output_fp"] == fp(out)


def test_planted_ledger_is_append_only(tmp_path):
    f, ledger, _ = world(tmp_path)
    before = {p.name: p.read_bytes() for p in ledger.glob("*.parquet")}
    tool().stamp(ledger, f["o4"], f["p1.py"], "V1", "again", [f["o3"]])
    after = {p.name: p.read_bytes() for p in ledger.glob("*.parquet")}
    assert len(after) == len(before) + 1
    for name, data in before.items():
        assert after[name] == data, name


def test_known_stamp_command_same_rows_no_receipt(tmp_path):
    out = put(tmp_path / "o.dat", b"out")
    prog = put(tmp_path / "prog.sh", b"#!/bin/sh")
    i1, i2 = put(tmp_path / "i1", b"1"), put(tmp_path / "i2", b"22")
    tool().stamp(folder(tmp_path / "L1"), out, prog, "V3", "rid", [i1, i2])
    r = cli("stamp", "--ledger", folder(tmp_path / "L2"), "--output", out, "--program", prog,
            "--version", "V3", "--run-id", "rid", "--input", i1, "--input", i2)
    assert r.returncode == 0, r.stderr
    strip = lambda rs: sorted((tuple((k, x[k]) for k in LEDGER_COLS if k != "time_utc")  # noqa: E731
                               for x in rs))
    assert strip(ledger_rows(tmp_path / "L1")) == strip(ledger_rows(tmp_path / "L2"))
    assert len(list((tmp_path / "L2").glob("*.parquet"))) == 1
    for p in tmp_path.rglob("*.parquet"):
        assert "n_cases" not in pq.ParquetFile(p).schema_arrow.names, p


def test_planted_stamp_missing_input_refused(tmp_path):
    out = put(tmp_path / "o", b"o")
    prog = put(tmp_path / "p", b"p")
    r = cli("stamp", "--ledger", folder(tmp_path / "L"), "--output", out, "--program", prog,
            "--version", "V", "--run-id", "r", "--input", tmp_path / "gone")
    assert r.returncode == 2, (r.returncode, r.stderr)
    assert "REFUSED" in r.stderr
    assert not list((tmp_path / "L").glob("*.parquet"))


# ------------------------------------------------------------------ the trace
def test_known_trace_down_from_raw_file(tmp_path):
    f, ledger, _ = world(tmp_path)
    r = trace(ledger, f["a.csv"], "down", tmp_path / "out")
    assert r.returncode == 0, r.stderr
    got = edges(tmp_path / "out")
    s = lambda n: str(f[n])  # noqa: E731
    want = {(s("a.csv"), s("o1")): 1, (s("a.csv"), s("o2")): 1, (s("a.csv"), s("o5")): 1,
            (s("o1"), s("o3")): 2, (s("o2"), s("o3")): 2,
            (s("o3"), s("o4")): 3, (s("o3"), s("o5")): 3}
    assert set(got) == set(want), sorted(set(got) ^ set(want))
    for k, d in want.items():
        assert got[k]["depth"] == d and got[k]["stale"] is False, (k, got[k])
    assert (s("b.bin"), s("o2")) not in got
    assert len(rows(tmp_path / "out" / "edges.parquet")) == len(want)


def test_known_trace_up_from_last_output(tmp_path):
    f, ledger, _ = world(tmp_path)
    r = trace(ledger, f["o4"], "up", tmp_path / "out")
    assert r.returncode == 0, r.stderr
    s = lambda n: str(f[n])  # noqa: E731
    want = {(s("o3"), s("o4")): 1, (s("o1"), s("o3")): 2, (s("o2"), s("o3")): 2,
            (s("a.csv"), s("o1")): 3, (s("a.csv"), s("o2")): 3, (s("b.bin"), s("o2")): 3}
    progs = {(s("p1.py"), s("o4")): 1, (s("p3.py"), s("o3")): 2, (s("p1.py"), s("o1")): 3,
             (s("p2.py"), s("o2")): 3}
    check_program_edges(edges(tmp_path / "out"), want, progs)
    assert (s("a.csv"), s("o5")) not in edges(tmp_path / "out")


def test_planted_changed_and_gone_inputs_are_stale(tmp_path):
    f, ledger, _ = world(tmp_path)
    f["o1"].write_bytes(b"o1 rebuilt with other bytes")
    f["b.bin"].unlink()
    r = trace(ledger, f["o4"], "up", tmp_path / "out")
    assert (tmp_path / "out" / "edges.parquet").exists(), (r.returncode, r.stderr)
    got = edges(tmp_path / "out")
    s = lambda n: str(f[n])  # noqa: E731
    stale = {k for k, v in got.items() if v["stale"]}
    assert stale == {(s("o1"), s("o3")), (s("b.bin"), s("o2"))}, sorted(stale)
    rc = receipt(tmp_path / "out")
    assert rc["n_cases"] == len(got) and rc["n_fail"] == 2 and rc["n_pass"] == len(got) - 2
    assert rc["result"] == "FAIL" and rc["tool"] == "provenance"


def test_known_clean_trace_receipt_pass(tmp_path):
    f, ledger, _ = world(tmp_path)
    assert trace(ledger, f["a.csv"], "down", tmp_path / "out").returncode == 0
    rc = receipt(tmp_path / "out")
    assert rc["n_cases"] == 7 and rc["n_fail"] == 0 and rc["n_pass"] == 7
    assert rc["result"] == "PASS" and rc["input_fp"] == fp(f["a.csv"])


def test_known_latest_stamp_is_traced(tmp_path):
    a, b = put(tmp_path / "a", b"a"), put(tmp_path / "b", b"b")
    o, p = put(tmp_path / "o", b"o"), put(tmp_path / "p", b"p")
    tool().stamp(folder(tmp_path / "L"), o, p, "V1", "first", [a])
    time.sleep(1.2)  # time_utc is in whole seconds
    tool().stamp(tmp_path / "L", o, p, "V1", "second", [b])
    assert trace(tmp_path / "L", o, "up", tmp_path / "out").returncode == 0
    # owner ruling 20:59Z: no rule on older stamps; only the new input must be traced
    got = {k for k in edges(tmp_path / "out") if k[0] != str(p)}
    assert (str(b), str(o)) in got, sorted(got)


def test_known_file_with_no_edge_gives_empty_table(tmp_path):
    f, ledger, _ = world(tmp_path)
    lone = put(tmp_path / "lone.txt", b"nobody read me")
    r = trace(ledger, lone, "down", tmp_path / "out")
    assert r.returncode == 0, r.stderr
    t = pq.ParquetFile(tmp_path / "out" / "edges.parquet").read()
    assert t.num_rows == 0 and t.column_names == EDGE_COLS


def test_planted_unreadable_ledger_writes_nothing(tmp_path):
    f, ledger, _ = world(tmp_path)
    (ledger / "zz_broken.parquet").write_bytes(b"not a parquet file")
    r = trace(ledger, f["a.csv"], "down", tmp_path / "out")
    assert r.returncode == 3, (r.returncode, r.stderr)
    assert "REFUSED" in r.stderr
    assert not (tmp_path / "out" / "edges.parquet").exists()
    assert not list(tmp_path.joinpath("out").rglob("*.parquet"))


def test_planted_existing_edges_not_overwritten(tmp_path):
    f, ledger, _ = world(tmp_path)
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "edges.parquet").write_bytes(b"keep")
    r = trace(ledger, f["a.csv"], "down", tmp_path / "out")
    assert r.returncode == 3, (r.returncode, r.stderr)
    assert (tmp_path / "out" / "edges.parquet").read_bytes() == b"keep"


def test_known_trace_reads_files_only(tmp_path):
    f, ledger, _ = world(tmp_path)
    before = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    assert trace(ledger, f["a.csv"], "down", tmp_path / "out").returncode == 0
    for p, data in before.items():
        assert p.read_bytes() == data, p


LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
REAL_OUT = LAB / "testlab" / "tools" / "compare" / "receipts" / "receipts.parquet"
REAL_IN = LAB / "testlab" / "tools" / "compare" / "card.parquet"
REAL_PROG = LAB / "testlab" / "keeper" / "keeper.py"


def test_real_stamp_and_trace_lab_store(tmp_path):
    """The REAL GATE: stamp and trace the lab's own stores as they are (real_sample), reading only."""
    before = {p: fp(p) for p in (REAL_OUT, REAL_IN, REAL_PROG)}
    ledger = folder(tmp_path / "L")
    tool().stamp(ledger, REAL_OUT, REAL_PROG, "V1", "real", [REAL_IN])
    rs = ledger_rows(ledger)
    assert len(rs) == 1
    assert rs[0]["output_fp"] == before[REAL_OUT] and rs[0]["input_fp"] == before[REAL_IN]
    assert trace(ledger, REAL_OUT, "up", tmp_path / "up").returncode == 0
    got = edges(tmp_path / "up")
    key = (str(REAL_IN.resolve()), str(REAL_OUT.resolve()))
    assert key in got and got[key]["depth"] == 1 and got[key]["stale"] is False, got
    assert trace(ledger, REAL_IN, "down", tmp_path / "down").returncode == 0
    assert key in edges(tmp_path / "down")
    assert {p: fp(p) for p in before} == before


# ------------------------------------------------------------------ recount and random graphs
def recount(ledger, start, direction):
    """Separate code: plain dict of inputs per output, from the latest stamp, then a BFS."""
    latest = {}
    for r in ledger_rows(ledger):
        k = r["output_path"]
        if k not in latest or str(r["time_utc"]) > str(latest[k][0]):
            latest[k] = (r["time_utc"], [])
    for r in ledger_rows(ledger):
        if str(r["time_utc"]) == str(latest[r["output_path"]][0]) and not blank(r["input_path"]):
            latest[r["output_path"]][1].append(r["input_path"])
    nxt = {}
    for out, (_, ins) in latest.items():
        for i in ins:
            a, b = (i, out) if direction == "down" else (out, i)
            nxt.setdefault(a, []).append(b)
    found, seen, q = {}, {str(start)}, deque([(str(start), 0)])
    while q:
        node, d = q.popleft()
        for n in nxt.get(node, []):
            e = (node, n) if direction == "down" else (n, node)
            found.setdefault(e, d + 1)
            if n not in seen:
                seen.add(n)
                q.append((n, d + 1))
    return found


def random_world(root, seed, n_raw, n_out):
    rnd = random.Random(seed)
    nodes = [put(root / f"raw{k}", f"r{k}".encode()) for k in range(n_raw)]
    prog = put(root / "prog.py", b"prog")
    folder(root / "L")
    for k in range(n_out):
        ins = rnd.sample(nodes, rnd.randint(1, min(3, len(nodes))))
        o = put(root / f"out{k}", f"o{k}".encode())
        tool().stamp(root / "L", o, prog, "V1", f"r{k}", ins)
        nodes.append(o)
    return nodes, prog


@settings(max_examples=10, deadline=None)
@given(seed=st.integers(0, 10**6), n_raw=st.integers(1, 4), n_out=st.integers(1, 9),
       pick=st.integers(0, 100), up=st.booleans())
def test_property_trace_matches_bfs_each_edge_once(tmp_path_factory, seed, n_raw, n_out, pick, up):
    root = tmp_path_factory.mktemp("g")
    nodes, prog = random_world(root, seed, n_raw, n_out)
    start = nodes[pick % len(nodes)]
    direction = "up" if up else "down"
    r = trace(root / "L", start, direction, root / "out")
    assert r.returncode == 0, r.stderr
    table = rows(root / "out" / "edges.parquet")
    pairs = [(x["from"], x["to"]) for x in table]
    assert len(pairs) == len(set(pairs))
    got = {k: v for k, v in edges(root / "out").items() if k[0] != str(prog)}
    want = recount(root / "L", start, direction)
    assert {k: v["depth"] for k, v in got.items()} == want
    assert all(v["stale"] is False for v in got.values())


def test_recount_known_graph_both_directions(tmp_path):
    f, ledger, _ = world(tmp_path)
    for start, direction in (("a.csv", "down"), ("o4", "up"), ("o3", "down"), ("o5", "up")):
        out = tmp_path / f"out_{start}_{direction}"
        assert trace(ledger, f[start], direction, out).returncode == 0
        got = {k: v["depth"] for k, v in edges(out).items()
               if not k[0].endswith(".py")}
        assert got == recount(ledger, f[start], direction), (start, direction)


def test_speed_trace_of_large_ledger(tmp_path):
    nodes, _ = random_world(tmp_path, 7, 20, 400)
    began = time.monotonic()
    r = trace(tmp_path / "L", nodes[0], "down", tmp_path / "out")
    took = time.monotonic() - began
    assert r.returncode == 0, r.stderr
    assert took < 30, took
