"""T3 extra tests for line_census: the REAL GATE and the planted faults that survived.

test_real_*: the census run on the lab's own stores as they are (real_sample: EVENTCLOCK_MAG.parquet and
FLUSH_KEEP_V2 parquet of work/strategy_handoff/flush10_20261207, plus the stamped floor-rule text file there as a
line-per-record source). The reader output is built from the real rows themselves, every real column kept with its real
type, plus the file and row columns; the expected census is recounted by separate code here.
line_census has real_days = no (answers.toml): it reads no day, so no guard day edge applies.
test_extra_*: a text source longer than the tool's read block, the receipt's run_s and started_utc, and main() reading
its arguments from sys.argv.
"""
import datetime
import glob
import hashlib
import importlib
import os
import sys

import pyarrow as pa
import pyarrow.parquet as pq

UTC = datetime.timezone.utc
HANDOFF = ("work", "strategy_handoff", "flush10_20261207")
MAG = "EVENTCLOCK_MAG.parquet"
KEEP = "FLUSH_KEEP_V2_20261207T203258Z.parquet"
RULE = "FLOOR_RULE_20261207T203258Z.txt"
SOURCES_SCHEMA = pa.schema([("name", pa.string()), ("path", pa.string()), ("row_col", pa.string()),
                            ("first_row", pa.int64())])


def lab_root():
    """The first folder above this test file that holds the strategy handoff folder."""
    here = os.path.dirname(os.path.abspath(__file__))
    while not os.path.isdir(os.path.join(here, *HANDOFF)):
        parent = os.path.dirname(here)
        assert parent != here, "lab root not found above the test file"
        here = parent
    return here


def real_path(name):
    path = os.path.join(lab_root(), *HANDOFF, name)
    assert os.path.isfile(path), path
    return path


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def read_all(path):
    pf = pq.ParquetFile(str(path))
    return pf.read(columns=pf.schema_arrow.names)


def run(argv):
    census = importlib.import_module("line_census")
    try:
        code = census.main(argv)
    except SystemExit as stop:
        code = stop.code
    return 0 if code is None else code


def argv_for(folder, out):
    return ["--sources", os.path.join(folder, "SOURCES.parquet"), "--output", os.path.join(folder, "OUTPUT.parquet"),
            "--file-col", "src_file", "--row-col", "src_row", "--out", out]


def write_sources(folder, rows):
    table = pa.Table.from_pylist([{"name": n, "path": p, "row_col": None, "first_row": f} for n, p, f in rows],
                                 schema=SOURCES_SCHEMA)
    pq.write_table(table, os.path.join(folder, "SOURCES.parquet"))


def real_output(keys_by_name, real_tables):
    """The reader output: per (name, row) key one row holding that real row's columns (null when the row is not in
    the real table) and src_file, src_row."""
    parts = []
    for name, keys in keys_by_name.items():
        table = real_tables[name]
        idx = pa.array([r if 0 <= r < table.num_rows else None for r in keys], pa.int64())
        part = table.take(idx)
        part = part.append_column("src_file", pa.array([name] * len(keys), pa.string()))
        part = part.append_column("src_row", pa.array(keys, pa.int64()))
        parts.append(part)
    return parts


def text_count(path):
    """Separate recount of a text file's lines: a last line with no newline counts."""
    with open(path, "rb") as fh:
        data = fh.read()
    return data.count(b"\n") + (1 if data and not data.endswith(b"\n") else 0)


def receipt_row(out):
    found = [p for p in glob.glob(os.path.join(out, "receipt_*.parquet"))
             if os.path.basename(p) != "receipt_draft.parquet"]
    assert len(found) == 1, found
    return read_all(found[0]).to_pylist()[0]


def setup_real(folder):
    """The real sources and their own line counts, recounted here."""
    mag, keep, rule = real_path(MAG), real_path(KEEP), real_path(RULE)
    tables = {"mag": read_all(mag), "keep": read_all(keep)}
    counts = {"mag": pq.ParquetFile(mag).metadata.num_rows, "keep": pq.ParquetFile(keep).metadata.num_rows,
              "rule": text_count(rule)}
    write_sources(folder, [("mag", mag, 0), ("keep", keep, 0), ("rule", rule, 1)])
    return (mag, keep, rule), tables, counts


def write_real_output(folder, keys, tables):
    parts = real_output({k: v for k, v in keys.items() if k != "rule"}, tables)
    rule = keys.get("rule", [])
    rule_part = pa.table({"src_file": pa.array(["rule"] * len(rule), pa.string()), "src_row": pa.array(rule, pa.int64())})
    every = pa.concat_tables([*parts, rule_part], promote_options="permissive")
    pq.write_table(every, os.path.join(folder, "OUTPUT.parquet"))


def test_real_census_clean_on_lab_stores(tmp_path):
    """Every real line read once: lines_in equals each store's own count, nothing listed, receipt PASS, stores kept."""
    folder = str(tmp_path)
    paths, tables, counts = setup_real(folder)
    before = [sha(p) for p in paths]
    keys = {"mag": list(range(counts["mag"])), "keep": list(range(counts["keep"])),
            "rule": list(range(1, counts["rule"] + 1))}
    write_real_output(folder, keys, tables)
    out = os.path.join(folder, "out")
    os.mkdir(out)
    assert run(argv_for(folder, out)) == 0
    files = read_all(os.path.join(out, "files.parquet")).to_pylist()
    want = [{"file": n, "lines_in": counts[n], "lines_out": counts[n], "missing": 0, "doubled": 0}
            for n in sorted(counts)]
    assert files == want
    assert read_all(os.path.join(out, "lines.parquet")).num_rows == 0
    rec = receipt_row(out)
    assert (rec["result"], rec["n_cases"], rec["n_fail"]) == ("PASS", sum(counts.values()), 0)
    assert [sha(p) for p in paths] == before
    assert counts["mag"] == 2735 and counts["rule"] == 7


def test_real_census_planted_on_lab_stores(tmp_path):
    """Real rows dropped, doubled and invented: each listed once with its kind and n_out, counts recounted here."""
    folder = str(tmp_path)
    _, tables, counts = setup_real(folder)
    n = counts["mag"]
    mag_keys = [r for r in range(n) if r not in (0, n - 1)] + [7, 7, n, n]
    keys = {"mag": mag_keys, "keep": list(range(counts["keep"])), "rule": [1, 3, 4, 5, 6, 7, 7, 7]}
    write_real_output(folder, keys, tables)
    out = os.path.join(folder, "out")
    os.mkdir(out)
    assert run(argv_for(folder, out)) == 0
    files = {r["file"]: r for r in read_all(os.path.join(out, "files.parquet")).to_pylist()}
    assert files["mag"] == {"file": "mag", "lines_in": n, "lines_out": n + 2, "missing": 2, "doubled": 1}
    assert files["rule"] == {"file": "rule", "lines_in": 7, "lines_out": 8, "missing": 1, "doubled": 1}
    lines = read_all(os.path.join(out, "lines.parquet")).to_pylist()
    want = sorted([("mag", 0, "missing", 0), ("mag", 7, "doubled", 3), ("mag", n - 1, "missing", 0),
                   ("mag", n, "no_source", 2), ("rule", 2, "missing", 0), ("rule", 7, "doubled", 3)])
    assert [(r["file"], r["row"], r["kind"], r["n_out"]) for r in lines] == want
    rec = receipt_row(out)
    assert (rec["result"], rec["n_fail"], rec["n_cases"]) == ("FAIL", 6, sum(counts.values()) + 1)


def make_case(folder, text_body):
    path = os.path.join(folder, "big.txt")
    with open(path, "wb") as fh:
        fh.write(text_body)
    write_sources(folder, [("big", path, 0)])
    n = text_count(path)
    pq.write_table(pa.table({"src_file": pa.array(["big"] * n, pa.string()), "src_row": pa.array(range(n), pa.int64())}),
                   os.path.join(folder, "OUTPUT.parquet"))
    return n


def test_extra_text_longer_than_a_read_block(tmp_path):
    """A text source of about 2.6 MiB, lines across the 1 MiB read blocks, last line with no newline: every line."""
    folder = str(tmp_path)
    body = b"\n".join(b"line %07d of the census" % i for i in range(110_000))
    n = make_case(folder, body)
    assert n == 110_000 and len(body) > 2 * (1 << 20)
    out = os.path.join(folder, "out")
    os.mkdir(out)
    assert run(argv_for(folder, out)) == 0
    assert read_all(os.path.join(out, "files.parquet")).to_pylist() == [
        {"file": "big", "lines_in": n, "lines_out": n, "missing": 0, "doubled": 0}]


def test_extra_receipt_run_s_and_started_utc(tmp_path):
    """run_s is the run's own seconds (0 to 60 on a small case) and started_utc is the UTC clock of the run."""
    folder = str(tmp_path)
    make_case(folder, b"a\nb\nc\n")
    out = os.path.join(folder, "out")
    os.mkdir(out)
    before = datetime.datetime.now(UTC).replace(microsecond=0)
    assert run(argv_for(folder, out)) == 0
    after = datetime.datetime.now(UTC)
    rec = receipt_row(out)
    assert 0 <= rec["run_s"] < 60
    started = rec["started_utc"]
    if started.tzinfo is None:
        started = started.replace(tzinfo=UTC)
    assert before <= started <= after


def test_extra_main_reads_sys_argv(tmp_path, monkeypatch):
    """main() with no argv reads its arguments from sys.argv after the program name."""
    folder = str(tmp_path)
    make_case(folder, b"a\nb\n")
    out = os.path.join(folder, "out")
    os.mkdir(out)
    monkeypatch.setattr(sys, "argv", ["line_census.py", *argv_for(folder, out)])
    assert run(None) == 0
    assert read_all(os.path.join(out, "files.parquet")).num_rows == 1
