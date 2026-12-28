"""T2 tests for data_layouts (Tester 4, 12 Dec 2026), written before the code from SCOPE.md, answers.toml, ASK.md
(examples 1-3, rulings 1-6) and ARCHITECTURE.md.

Probe of the real store (K test, 09:20Z): the ruling 1 layout ids (fbbc4a2653dc7191, cdb6cc3217de8f79, 9dd30c70abe408cf,
2d0f9acd52f3e130) come out only when the hidden names of a day folder (".lock_<part>" files, as `ls` hides them) are left
out: day=20260720 holds 290 names, 61 of them hidden; the 229 the lab owner counted are the visible ones (90 ".aside_").
So an entry is a visible name; hidden names are neither parts nor asides.
"""
import datetime as dt
import hashlib
import json
import os
import runpy
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parents[1]
SCRIPT = HOME / "src" / "data_layouts.py"
HEADER = ["store", "part", "kind", "what", "readings", "days", "first", "last", "coins", "market_row_days", "tables",
          "of_part", "root", "reader"]
GUARDED = "onefmt_open (guarded): OPEN"

REAL_DATA = Path("${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/DATA")
REAL_STORES = REAL_DATA / "DATA_STORES.tsv"
REAL_SETTINGS = REAL_DATA / "SETTINGS.json"
REAL_LAB_DAYS = Path("${HOME_DIR}/volat_store/lab_days")
REAL_CANDIDATE_DAYS = Path("${HOME_DIR}/volat_store/candidate_days")
REAL_NARRATOR = Path("${DATA_DRIVE}/playground/PG20261112_narrator/all_days_v1/tables_v1_parquet")

L_A = ["BASE", "P1", "P2"]
L_B = ["BASE", "P1", "P3"]
L_C = ["BASE", "P1", "P2", "P4"]


# ---------------------------------------------------------------- helpers (no tool code)
def sha16(names):
    """layout_id by the contract: first 16 hex of sha256 of the sorted names, each followed by ';'."""
    return hashlib.sha256("".join(n + ";" for n in sorted(names)).encode()).hexdigest()[:16]


def day_after(d):
    x = dt.date(d // 10000, d // 100 % 100, d % 100) + dt.timedelta(days=1)
    return x.year * 10000 + x.month * 100 + x.day


def day_span(first, n):
    out = [first]
    while len(out) < n:
        out.append(day_after(out[-1]))
    return out


def make_store(root, days, coins=None, value_mode=None):
    """Plant a one-format store: day=YYYYMMDD/<part>/ folders; BASE/index.json with the day's coins."""
    root.mkdir(parents=True, exist_ok=True)
    for d, names in days.items():
        dd = root / f"day={d}"
        dd.mkdir()
        for n in names:
            if n.startswith("."):
                (dd / n).write_bytes(b"")
                continue
            (dd / n).mkdir()
            vf = dd / n / "A1.S01.v.lz4"
            vf.write_bytes(b"value")
            if value_mode is not None:
                os.chmod(vf, value_mode)
        if coins is not None and d in coins:
            with open(dd / "BASE" / "index.json", "w") as f:
                json.dump({"coins": coins[d], "coins_missing": [], "day": d, "part": "BASE", "readings": {}}, f)


def make_index(index_dir, stores, first=20260103, last=20260110, day_rule=True):
    """Plant INDEX_DIR: DATA_STORES.tsv (the real header, one row a store and part) and SETTINGS.json with a reader."""
    index_dir.mkdir(parents=True, exist_ok=True)
    reader = index_dir / "onefmt_open.py"
    reader.write_text(
        f"FIRST, LAST = {first}, {last}\n\n\nclass Refused(Exception):\n    pass\n\n\n"
        "def _check(day):\n    if not FIRST <= int(day) <= LAST:\n        raise Refused(str(day))\n\n\n"
        "def codes(day):\n    _check(day)\n    return []\n")
    with open(index_dir / "DATA_STORES.tsv", "w") as f:
        f.write("\t".join(HEADER) + "\n")
        for store, root, rdr, parts in stores:
            for part in parts:
                row = {k: "" for k in HEADER}
                row.update(store=store, part=part, kind="CLOCK", what="planted", root=str(root), reader=rdr)
                f.write("\t".join(row[k] for k in HEADER) + "\n")
    sett = {"reader": str(reader)}
    if day_rule:
        sett.update(last_open_day=last, first_open_day_reader=first)
    with open(index_dir / "SETTINGS.json", "w") as f:
        json.dump(sett, f)


def run_tool(args, capsys):
    """Run src/data_layouts.py in this process as __main__; return (exit code, stdout, stderr)."""
    old = sys.argv
    sys.argv = [str(SCRIPT), *args]
    code, extra = 0, ""
    try:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    except SystemExit as e:
        if e.code is None:
            code = 0
        elif isinstance(e.code, int):
            code = e.code
        else:
            code, extra = 1, str(e.code)
    finally:
        sys.argv = old
    cap = capsys.readouterr()
    return code, cap.out, cap.err + extra


def build(tmp, capsys, extra=()):
    out = tmp / "out"
    code, so, se = run_tool(["build", "--index-dir", str(tmp / "idx"), "--out", str(out), *extra], capsys)
    assert code == 0, f"build exit {code}: {se[-2000:]}"
    return out


def _text(v):
    """A Parquet cell as the text the old .tsv held: None -> '', a flag -> '1'/'0', else str (ruling 10)."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return "1" if v else "0"
    return str(v)


def read_pq(p):
    """Ruling 10: every output is Parquet; rows as dicts of text so the column checks stay as they were."""
    return [{k: _text(v) for k, v in r.items()} for r in pq.ParquetFile(p).read().to_pylist()]


def pq_columns(p):
    return list(pq.ParquetFile(p).schema_arrow.names)


def read_run(out):
    """Ruling 10 point 2: receipts/run.parquet, one row of the fields run.json held. A per-store field may be a
    struct, a map (list of pairs) or JSON text; each is given back as a dict."""
    rows = pq.ParquetFile(out / "receipts" / "run.parquet").read().to_pylist()
    assert len(rows) == 1, len(rows)
    run = dict(rows[0])
    for k, v in run.items():
        if isinstance(v, str) and v[:1] in "{[":
            try:
                run[k] = json.loads(v)
            except ValueError:
                pass
        elif isinstance(v, list) and v and all(isinstance(x, tuple) and len(x) == 2 for x in v):
            run[k] = dict(v)
    return run


def rows_of(out, store, name="DATA_LAYOUTS.parquet"):
    return sorted((r for r in read_pq(out / name) if r["store"] == store), key=lambda r: int(r["first_day"]))


def recount(root):
    """A separate plain walk: per day visible names, parts without '.aside_', runs split at a layout change or a
    calendar gap. Returns the runs as dicts and the day folder count."""
    days = sorted(int(n[4:]) for n in os.listdir(root) if n.startswith("day=") and n[4:].isdigit())
    runs = []
    for d in days:
        names = [n for n in os.listdir(root / f"day={d}") if not n.startswith(".")]
        parts = sorted(n for n in names if ".aside_" not in n)
        lid = sha16(parts)
        aside = len(names) - len(parts)
        if runs and runs[-1]["layout_id"] == lid and day_after(runs[-1]["last_day"]) == d:
            runs[-1]["last_day"] = d
            runs[-1]["days"] += 1
            runs[-1]["aside_dirs"] += aside
        else:
            runs.append({"first_day": d, "last_day": d, "days": 1, "parts": len(parts),
                         "part_names": ";".join(parts), "layout_id": lid, "aside_dirs": aside})
    return runs, len(days)


def as_runs(rows):
    return [{"first_day": int(r["first_day"]), "last_day": int(r["last_day"]), "days": int(r["days"]),
             "parts": int(r["parts"]), "part_names": r["part_names"], "layout_id": r["layout_id"],
             "aside_dirs": int(r["aside_dirs"])} for r in rows]


def stdout_rows(text, store):
    return [ln.split("\t") for ln in text.splitlines() if ln.split("\t")[0] == store]


# ---------------------------------------------------------------- known answers (planted)
def test_known_runs_and_layout_ids(tmp_path, capsys):
    """Job 1, F1, F3: one row per run of consecutive days with the same sorted part names; a returning layout opens a
    new row; layout_id = sha16 of the sorted names each followed by ';'."""
    ds = day_span(20260101, 6)
    layout = {ds[0]: L_A, ds[1]: L_A, ds[2]: L_B, ds[3]: L_A, ds[4]: L_A, ds[5]: L_A}
    make_store(tmp_path / "alpha", layout)
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", GUARDED, ["BASE", "P1"])])
    out = build(tmp_path, capsys)
    got = [(int(r["first_day"]), int(r["last_day"]), int(r["days"]), int(r["parts"]), r["part_names"], r["layout_id"])
           for r in rows_of(out, "alpha")]
    assert got == [(ds[0], ds[1], 2, 3, "BASE;P1;P2", sha16(L_A)),
                   (ds[2], ds[2], 1, 3, "BASE;P1;P3", sha16(L_B)),
                   (ds[3], ds[5], 3, 3, "BASE;P1;P2", sha16(L_A))]
    # the hash rule itself: the ruling 1 id of the 5-part day 20250901 layout is reproduced by sha16 only with ';' after each
    assert sha16(L_A) == hashlib.sha256(b"BASE;P1;P2;").hexdigest()[:16]
    assert rows_of(out, "alpha")[0]["reader"] == GUARDED


def test_known_columns_of_every_table(tmp_path, capsys):
    """answers.toml output_row and ARCHITECTURE 5.2: the column names of the four tables."""
    ds = day_span(20260101, 2)
    make_store(tmp_path / "alpha", {d: L_A for d in ds}, coins={d: ["AAA"] for d in ds})
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", GUARDED, ["BASE"])])
    out = build(tmp_path, capsys)
    head = pq_columns(out / "DATA_LAYOUTS.parquet")
    assert head == ["store", "first_day", "last_day", "days", "parts", "part_names", "layout_id", "reader", "open",
                    "aside_dirs", "coins", "coin_list", "note"]
    assert pq_columns(out / "DATA_COVERAGE.parquet") == ["store", "coin", "first_day", "last_day", "days"]
    gh = pq_columns(out / "DATA_GAPS.parquet")
    for c in ("store", "root", "first_day", "last_day", "days", "note"):
        assert c in gh
    # ruling 10: no text file is written, only Parquet
    assert not [p.name for p in out.rglob("*") if p.is_file() and p.suffix != ".parquet"]


def test_known_aside_names_are_not_parts(tmp_path, capsys):
    """Job 1, F2, Example 2: '.aside_' entries are not parts, are counted in aside_dirs (summed over the run), and a day
    whose other names equal its neighbour's joins that neighbour's row."""
    ds = day_span(20260101, 3)
    layout = {ds[0]: L_A + ["P1.aside_20261021T221138297367Z", "P2.aside_stale_20267385"],
              ds[1]: L_A, ds[2]: L_A + ["BASE.aside_x"]}
    make_store(tmp_path / "alpha", layout)
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", GUARDED, ["BASE"])])
    out = build(tmp_path, capsys)
    rows = rows_of(out, "alpha")
    assert len(rows) == 1
    r = rows[0]
    assert (int(r["first_day"]), int(r["last_day"]), int(r["days"])) == (ds[0], ds[2], 3)
    assert int(r["parts"]) == 3 and r["part_names"] == "BASE;P1;P2" and r["layout_id"] == sha16(L_A)
    assert int(r["aside_dirs"]) == 3
    assert ".aside_" not in r["part_names"]


def test_planted_hidden_lock_files_are_not_parts(tmp_path, capsys):
    """Ruling 1 point 1 ids hold only without hidden names (probe in the module docstring): '.lock_<part>' files and
    '.DS_Store' in a day folder are neither parts nor asides and do not split a run."""
    ds = day_span(20260101, 2)
    layout = {ds[0]: L_A + [".lock_BASE", ".lock_P1", ".DS_Store"], ds[1]: L_A}
    make_store(tmp_path / "alpha", layout)
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", GUARDED, ["BASE"])])
    out = build(tmp_path, capsys)
    rows = rows_of(out, "alpha")
    assert len(rows) == 1
    assert rows[0]["layout_id"] == sha16(L_A) and int(rows[0]["parts"]) == 3 and int(rows[0]["aside_dirs"]) == 0


def test_known_gap_splits_run_and_is_listed(tmp_path, capsys):
    """Ruling 5 point 1, F11: runs are calendar-consecutive; a missing day folder splits a run and its days are a
    DATA_GAPS.tsv row with 'no day folder'."""
    ds = day_span(20260101, 7)
    keep = [ds[0], ds[1], ds[4], ds[5], ds[6]]
    make_store(tmp_path / "alpha", {d: L_A for d in keep})
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", GUARDED, ["BASE"])])
    out = build(tmp_path, capsys)
    got = [(int(r["first_day"]), int(r["last_day"]), int(r["days"])) for r in rows_of(out, "alpha")]
    assert got == [(ds[0], ds[1], 2), (ds[4], ds[6], 3)]
    gaps = [g for g in read_pq(out / "DATA_GAPS.parquet") if g["store"] == "alpha" and "no day folder" in g["note"]]
    assert len(gaps) == 1
    assert (int(gaps[0]["first_day"]), int(gaps[0]["last_day"])) == (ds[2], ds[3])


def test_known_open_words_from_the_day_rule(tmp_path, capsys):
    """Job 1, ruling 4 point 3, F4: open is OPEN when every day of the row is inside the day rule, CLOSED when none
    is, MIXED when both (rule: 20260103-20260110, in SETTINGS.json and the planted reader's own FIRST, LAST alike)."""
    ds = day_span(20260101, 15)  # 20260101 .. 20260115
    lay = {}
    for d in ds:
        if d <= 20260102:
            lay[d] = L_A
        elif d <= 20260105:
            lay[d] = L_B
        elif d <= 20260112:
            lay[d] = L_C
        else:
            lay[d] = L_A
    make_store(tmp_path / "alpha", lay)
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", GUARDED, ["BASE"])], first=20260103, last=20260110)
    out = build(tmp_path, capsys)
    got = [(int(r["first_day"]), int(r["last_day"]), r["open"]) for r in rows_of(out, "alpha")]
    assert got == [(20260101, 20260102, "CLOSED"), (20260103, 20260105, "OPEN"),
                   (20260106, 20260112, "MIXED"), (20260113, 20260115, "CLOSED")]


def test_known_open_none_without_any_rule(tmp_path, capsys):
    """Ruling 4 point 3, ARCHITECTURE 5.4: a store whose reader has no guard, with no day rule in SETTINGS.json, has
    open NONE, never OPEN by default."""
    ds = day_span(20260101, 2)
    make_store(tmp_path / "alpha", {d: L_A for d in ds})
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", "numpy", ["BASE"])], day_rule=False)
    out = build(tmp_path, capsys)
    assert [r["open"] for r in rows_of(out, "alpha")] == ["NONE"]


def test_known_coins_and_coverage(tmp_path, capsys):
    """Ruling 1 point 4, F5: coins and coin_list (sorted, ';') from the store's own day index; a coin present on only
    some days of a row is a DATA_COVERAGE.tsv row with its own first_day, last_day and days."""
    ds = day_span(20260101, 5)
    make_store(tmp_path / "even", {d: L_A for d in ds}, coins={d: ["BBB", "AAA"] for d in ds})
    part = {d: (["AAA", "BBB", "ZZZ"] if d <= ds[2] else ["AAA", "BBB"]) for d in ds}
    make_store(tmp_path / "part", {d: L_A for d in ds}, coins=part)
    make_index(tmp_path / "idx", [("even", tmp_path / "even", GUARDED, ["BASE"]),
                                  ("part", tmp_path / "part", GUARDED, ["BASE"])])
    out = build(tmp_path, capsys)
    ev = rows_of(out, "even")
    assert len(ev) == 1
    names = [c for c in ev[0]["coin_list"].split(";") if c and c != "MARKET"]
    assert names == ["AAA", "BBB"]
    assert int(ev[0]["coins"]) == len([c for c in ev[0]["coin_list"].split(";") if c])
    pr = rows_of(out, "part")
    assert len(pr) == 1 and {"AAA", "BBB"} <= set(pr[0]["coin_list"].split(";"))
    cov = read_pq(out / "DATA_COVERAGE.parquet")
    assert [(c["coin"], int(c["first_day"]), int(c["last_day"]), int(c["days"])) for c in cov if c["store"] == "part"] \
        == [("ZZZ", ds[0], ds[2], 3)]
    assert not [c for c in cov if c["store"] == "even"]


def test_known_extra_root_not_in_index(tmp_path, capsys):
    """Ruling 1 point 5, F6: a store root the index lacks (--extra-root NAME=PATH) is written as rows with reader
    'NONE (not in the index)' and listed in DATA_GAPS.tsv, never left out."""
    ds = day_span(20260101, 3)
    make_store(tmp_path / "alpha", {d: L_A for d in ds})
    make_store(tmp_path / "loose", {d: L_B for d in ds})
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", GUARDED, ["BASE"])])
    out = build(tmp_path, capsys, extra=["--extra-root", f"loose={tmp_path / 'loose'}"])
    rows = rows_of(out, "loose")
    assert [(int(r["first_day"]), int(r["last_day"]), int(r["days"])) for r in rows] == [(ds[0], ds[2], 3)]
    assert rows[0]["reader"] == "NONE (not in the index)"
    assert [g for g in read_pq(out / "DATA_GAPS.parquet") if g["store"] == "loose"]
    assert rows_of(out, "alpha")[0]["reader"] == GUARDED


def test_known_receipt_counts(tmp_path, capsys):
    """Accepted 1, F10, ruling 10: receipts/run.parquet (one row) days_in_layouts equals day_folders per store; it
    holds the fields run.json held."""
    ds = day_span(20260101, 9)
    keep = [d for i, d in enumerate(ds) if i != 4]
    make_store(tmp_path / "alpha", {d: (L_A if i < 3 else L_B) for i, d in enumerate(keep)})
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", GUARDED, ["BASE"])])
    out = build(tmp_path, capsys)
    assert not (out / "receipts" / "run.json").exists()
    run = read_run(out)
    for k in ("utc", "index_dir", "stores", "day_folders", "days_in_layouts", "proof_days", "reader_path",
              "guard_first", "guard_last", "seconds", "exit"):
        assert k in run, k
    assert run["day_folders"]["alpha"] == 8
    assert run["days_in_layouts"]["alpha"] == 8
    assert sum(int(r["days"]) for r in rows_of(out, "alpha")) == 8
    assert "alpha" in run["stores"]


def test_known_same_tables_on_a_rerun(tmp_path, capsys):
    """N5: the four tables are byte-identical on a re-run over the same disk."""
    ds = day_span(20260101, 6)
    make_store(tmp_path / "alpha", {d: (L_A if i % 3 else L_B) for i, d in enumerate(ds)},
               coins={d: ["AAA", "BBB"] for d in ds})
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", GUARDED, ["BASE"])])
    o1 = build(tmp_path, capsys)
    first = {n: (o1 / n).read_bytes() for n in ("DATA_LAYOUTS.parquet", "DATA_COVERAGE.parquet", "DATA_GAPS.parquet")}
    shutil.rmtree(o1)
    o2 = build(tmp_path, capsys)
    assert {n: (o2 / n).read_bytes() for n in first} == first


def test_known_layout_verb_rows_and_day(tmp_path, capsys):
    """Job 2, F8: `layout STORE` prints the store's rows; `layout STORE DAY` prints the one row holding DAY."""
    ds = day_span(20260101, 6)
    make_store(tmp_path / "alpha", {d: (L_A if i < 2 else L_B) for i, d in enumerate(ds)})
    make_store(tmp_path / "beta", {d: L_C for d in ds})
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", GUARDED, ["BASE"]),
                                  ("beta", tmp_path / "beta", GUARDED, ["BASE"])])
    out = build(tmp_path, capsys)
    base = ["--index-dir", str(tmp_path / "idx"), "--out", str(out)]
    code, so, _ = run_tool(["layout", "alpha", *base], capsys)
    assert code == 0
    assert len(stdout_rows(so, "alpha")) == 2 and not stdout_rows(so, "beta")
    code, so, _ = run_tool(["layout", "alpha", str(ds[3]), *base], capsys)
    assert code == 0
    one = stdout_rows(so, "alpha")
    assert len(one) == 1
    assert str(ds[2]) in one[0] and str(ds[5]) in one[0] and sha16(L_B) in one[0]


# ---------------------------------------------------------------- planted wrong inputs
def _small_world(tmp_path, capsys):
    ds = day_span(20260101, 2)
    make_store(tmp_path / "alpha", {d: L_A for d in ds})
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", GUARDED, ["BASE"])])
    return build(tmp_path, capsys)


def test_planted_values_flag_refused(tmp_path, capsys):
    """Example 3, F9: `layout STORE DAY --values` is REFUSED, exit 2, nothing printed; build --values too."""
    out = _small_world(tmp_path, capsys)
    base = ["--index-dir", str(tmp_path / "idx"), "--out", str(out)]
    code, so, se = run_tool(["layout", "alpha", "20260101", "--values", *base], capsys)
    assert code == 2 and so == "" and "REFUSED" in se
    code, so, se = run_tool(["build", *base, "--values"], capsys)
    assert code == 2 and so == "" and "REFUSED" in se


def test_planted_unknown_store_refused(tmp_path, capsys):
    """Example 3, F9: a store not in DATA_STORES.tsv nor an --extra-root is REFUSED, exit 2, nothing printed."""
    out = _small_world(tmp_path, capsys)
    code, so, se = run_tool(["layout", "nosuchstore", "--index-dir", str(tmp_path / "idx"), "--out", str(out)], capsys)
    assert code == 2 and so == "" and "REFUSED" in se


def test_planted_missing_or_bad_store_list_refused(tmp_path, capsys):
    """ARCHITECTURE 6.5: a missing DATA_STORES.tsv, or one whose header lacks store/root/reader, is refused (exit 2)
    before any table is written."""
    ds = day_span(20260101, 2)
    make_store(tmp_path / "alpha", {d: L_A for d in ds})
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", GUARDED, ["BASE"])])
    (tmp_path / "idx" / "DATA_STORES.tsv").unlink()
    code, so, _ = run_tool(["build", "--index-dir", str(tmp_path / "idx"), "--out", str(tmp_path / "o1")], capsys)
    assert code == 2 and so == ""
    assert not (tmp_path / "o1" / "DATA_LAYOUTS.parquet").exists()
    with open(tmp_path / "idx" / "DATA_STORES.tsv", "w") as f:
        f.write("store\tpart\tplace\talpha\tBASE\t" + str(tmp_path / "alpha") + "\n")
    code, so, _ = run_tool(["build", "--index-dir", str(tmp_path / "idx"), "--out", str(tmp_path / "o2")], capsys)
    assert code == 2 and so == ""
    assert not (tmp_path / "o2" / "DATA_LAYOUTS.parquet").exists()


def test_planted_empty_and_missing_roots(tmp_path, capsys):
    """Ruling 5 point 4, F12: an empty or missing store root is a DATA_GAPS.tsv row with days 0 and a reason, no layout
    row, and run.json day_folders 'unknown'; the other stores are still written."""
    ds = day_span(20260101, 2)
    make_store(tmp_path / "alpha", {d: L_A for d in ds})
    (tmp_path / "empty").mkdir()
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", GUARDED, ["BASE"]),
                                  ("hollow", tmp_path / "empty", GUARDED, ["BASE"]),
                                  ("ghost", tmp_path / "not_there", GUARDED, ["BASE"])])
    out = build(tmp_path, capsys)
    assert len(rows_of(out, "alpha")) == 1
    gaps = read_pq(out / "DATA_GAPS.parquet")
    for s in ("hollow", "ghost"):
        assert not rows_of(out, s)
        g = [x for x in gaps if x["store"] == s]
        assert len(g) == 1 and int(g[0]["days"]) == 0 and g[0]["note"].strip()
    run = read_run(out)
    assert run["day_folders"]["hollow"] == "unknown" and run["day_folders"]["ghost"] == "unknown"


def test_planted_unknown_flag_refused(tmp_path, capsys):
    """ARCHITECTURE 10: an unknown flag is refused with exit 2 and nothing on stdout."""
    out = _small_world(tmp_path, capsys)
    code, so, _ = run_tool(["layout", "alpha", "--prices", "--index-dir", str(tmp_path / "idx"), "--out", str(out)],
                           capsys)
    assert code == 2 and so == ""


# ---------------------------------------------------------------- cut-off: names only, no value file opened
def test_cutoff_value_files_never_opened(tmp_path, capsys):
    """Not its job: reading data from 1 Jun 2026 on as values (names only), N7: no value file is opened on any day.
    Every value file is planted unreadable (mode 000) on days each side of 20260601; the build still lists them all."""
    ds = day_span(20260528, 8)  # 20260528 .. 20260604
    make_store(tmp_path / "alpha", {d: L_A for d in ds}, coins={d: ["AAA"] for d in ds}, value_mode=0)
    make_index(tmp_path / "idx", [("alpha", tmp_path / "alpha", GUARDED, ["BASE"])], first=20251010, last=20260531)
    out = build(tmp_path, capsys)
    rows = rows_of(out, "alpha")
    assert [(int(r["first_day"]), int(r["last_day"]), int(r["days"]), r["open"]) for r in rows] == \
        [(20260528, 20260604, 8, "MIXED")]


# ---------------------------------------------------------------- property and recount
@settings(max_examples=12, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(plan=st.lists(st.tuples(st.sampled_from([0, 1, 2, None]), st.integers(min_value=0, max_value=2)),
                     min_size=1, max_size=10))
def test_property_rows_equal_plain_walk(tmp_path_factory, capsys, plan):
    """Rules that always hold: rows equal a plain walk (runs split at layout change and calendar gap), the days of the
    rows sum to the day folders, and rows never overlap."""
    if all(p[0] is None for p in plan):
        plan = [(0, 0), *plan]
    tmp = tmp_path_factory.mktemp("prop")
    sets = [L_A, L_B, L_C]
    ds = day_span(20251220, len(plan))
    lay = {}
    for d, (k, na) in zip(ds, plan):
        if k is not None:
            lay[d] = sets[k] + [f"P1.aside_{i}" for i in range(na)]
    make_store(tmp / "alpha", lay)
    make_index(tmp / "idx", [("alpha", tmp / "alpha", GUARDED, ["BASE"])])
    out = build(tmp, capsys)
    rows = as_runs(rows_of(out, "alpha"))
    want, n = recount(tmp / "alpha")
    assert rows == want
    assert sum(r["days"] for r in rows) == n
    for a, b in zip(rows, rows[1:]):
        assert a["last_day"] < b["first_day"]


def test_recount_planted_three_stores(tmp_path, capsys):
    """R9: a separate recount by different code (the plain walk) gives the same rows on a seeded 60-day, 3-store world
    with gaps, asides and returning layouts."""
    import random
    rnd = random.Random(20261212)
    stores = []
    for s in ("s1", "s2", "s3"):
        lay = {}
        for d in day_span(20251101, 60):
            if rnd.random() < 0.08:
                continue
            base = [L_A, L_B, L_C][rnd.choice([0, 0, 0, 1, 2])]
            lay[d] = base + [f"P2.aside_{i}" for i in range(rnd.choice([0, 0, 1, 3]))]
        make_store(tmp_path / s, lay)
        stores.append((s, tmp_path / s, GUARDED, ["BASE", "P1"]))
    make_index(tmp_path / "idx", stores)
    out = build(tmp_path, capsys)
    for s, root, _, _ in stores:
        want, n = recount(root)
        assert as_runs(rows_of(out, s)) == want, s
        assert read_run(out)["day_folders"][s] == n


# ---------------------------------------------------------------- speed (planted)
def test_speed_planted_470_days_two_stores(tmp_path, capsys):
    """Design speed budget: listing names of about 470 day folders x 2 stores under 30 s."""
    for s in ("s1", "s2"):
        make_store(tmp_path / s, {d: (L_A + ["P5", "P6", "P7", "P8"] if i % 30 else L_B)
                                  for i, d in enumerate(day_span(20250901, 470))})
    make_index(tmp_path / "idx", [("s1", tmp_path / "s1", GUARDED, ["BASE"]), ("s2", tmp_path / "s2", GUARDED, ["BASE"])])
    t0 = time.monotonic()
    out = build(tmp_path, capsys)
    took = time.monotonic() - t0
    assert took < 30.0, took
    assert sum(int(r["days"]) for r in rows_of(out, "s1")) == 470


# ---------------------------------------------------------------- real stores (answers.toml real_sample)
RULING1 = [
    (20250901, 20250909, 5, "fbbc4a2653dc7191"), (20250910, 20250910, 25, "d7561a14bf29b867"),
    (20250911, 20251010, 24, "cdb6cc3217de8f79"), (20251011, 20251011, 25, "97f3d00cec34fc4d"),
    (20251012, 20251109, 24, "cdb6cc3217de8f79"), (20251110, 20251110, 25, "5bb3391c976cbe64"),
    (20251111, 20251209, 24, "cdb6cc3217de8f79"), (20251210, 20251210, 25, "2e272fdbe72e8c34"),
    (20251211, 20260108, 24, "cdb6cc3217de8f79"), (20260109, 20260109, 25, "49ff52dc0bba34e7"),
    (20260110, 20260207, 24, "cdb6cc3217de8f79"), (20260208, 20260208, 25, "be0aa2316b5cce9f"),
    (20260209, 20260719, 24, "cdb6cc3217de8f79"), (20260720, 20261024, 139, "9dd30c70abe408cf"),
    (20261025, 20261029, 134, "c4c8ae5f302421ac"), (20261030, 20261030, 135, "2d0f9acd52f3e130"),
    (20261031, 20261112, 132, "d3566867885d9924"), (20261113, 20261113, 131, "1d703e1936dea084"),
    (20261114, 20261210, 132, "d3566867885d9924"),
]
PROOF_DAYS = "20260719,20260721,20260531"


def _real_index(idx, keep):
    with open(REAL_STORES) as f:
        lines = f.read().splitlines()
    idx.mkdir(parents=True, exist_ok=True)
    with open(idx / "DATA_STORES.tsv", "w") as f:
        f.write("\n".join([lines[0]] + [ln for ln in lines[1:] if ln.split("\t")[0] in keep]) + "\n")
    shutil.copy(REAL_SETTINGS, idx / "SETTINGS.json")


def _cli(args, timeout=600):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, text=True, timeout=timeout)


@pytest.fixture(scope="module")
def real_build(tmp_path_factory):
    """One build over the real lab_days, candidate_days and big_table rows of the real DATA_STORES.tsv, the real
    SETTINGS.json, the narrator root as --extra-root, and the three proof days with coin BTC (ruling 5 point 3)."""
    idx = tmp_path_factory.mktemp("real_idx")
    out = tmp_path_factory.mktemp("real_out")
    _real_index(idx, {"lab_days", "candidate_days", "big_table"})
    proc = _cli(["build", "--index-dir", str(idx), "--out", str(out), "--extra-root", f"narrator={REAL_NARRATOR}",
                 "--proof-days", PROOF_DAYS, "--proof-coin", "BTC"])
    return proc, idx, out


def _ok(real_build):
    proc, idx, out = real_build
    assert proc.returncode == 0, proc.stderr[-3000:]
    return idx, out


def test_real_known_lab_days_ruling1_rows(real_build):
    """Example 1, rulings 1 and 2: the 19 lab_days rows with first_day, last_day, parts, layout_id; the 24-part row ends
    20260719 and the 139-part row is 20260720-20261024 holding 20260721. The last row may grow with new days."""
    _, out = _ok(real_build)
    rows = rows_of(out, "lab_days")
    got = [(int(r["first_day"]), int(r["last_day"]), int(r["parts"]), r["layout_id"]) for r in rows]
    assert got[:18] == RULING1[:18]
    last = got[18]
    assert (last[0], last[2], last[3]) == (20261114, 132, "d3566867885d9924") and last[1] >= 20261210
    r24 = [r for r in rows if int(r["last_day"]) == 20260719][0]
    assert int(r24["parts"]) == 24
    assert {"BAND.BASE", "BAND.X1.BOOKX", "BAND.X1.COST"} <= set(r24["part_names"].split(";"))
    r139 = [r for r in rows if int(r["first_day"]) <= 20260721 <= int(r["last_day"])][0]
    assert (int(r139["first_day"]), int(r139["last_day"]), int(r139["parts"])) == (20260720, 20261024, 139)
    assert {"BAND.BASE.A1", "BAND.BASE.A2", "BAND.BASE.A4"} <= set(r139["part_names"].split(";"))
    for r in rows:
        assert r["layout_id"] == sha16(r["part_names"].split(";"))


def test_real_known_example2_day_20260720(real_build):
    """Example 2, ruling 1 point 2: day=20260720 has 229 entries, 90 '.aside_'; its 139 other names equal 21 Jul's, so
    it joins the 20260720-20261024 row; `layout lab_days 20260720` prints that one row."""
    idx, out = _ok(real_build)
    names = [n for n in os.listdir(REAL_LAB_DAYS / "day=20260720") if not n.startswith(".")]
    aside = [n for n in names if ".aside_" in n]
    assert (len(names), len(aside)) == (229, 90)
    proc = _cli(["layout", "lab_days", "20260720", "--index-dir", str(idx), "--out", str(out)], timeout=120)
    assert proc.returncode == 0, proc.stderr[-2000:]
    one = stdout_rows(proc.stdout, "lab_days")
    assert len(one) == 1 and "20260720" in one[0] and "20261024" in one[0] and "139" in one[0]
    row = [r for r in rows_of(out, "lab_days") if int(r["first_day"]) == 20260720][0]
    want = [w for w in recount(REAL_LAB_DAYS)[0] if w["first_day"] == 20260720][0]
    assert int(row["aside_dirs"]) == want["aside_dirs"] and int(row["aside_dirs"]) >= 90


def test_real_day_edge_open_words(real_build):
    """The guard's day edges (first_open_day_reader 20251010, last_open_day 20260531, read at run time): the row
    20250911-20251010 ends on the first open day and the row 20260209-20260719 runs past the last open day, both MIXED;
    20251012-20251109 is OPEN; 20250901-20250909 and 20260720-20261024 are CLOSED. 20260531 and 20260601 sit in the
    same row."""
    idx, out = _ok(real_build)
    word = {int(r["first_day"]): r["open"] for r in rows_of(out, "lab_days")}
    assert word[20250911] == "MIXED" and word[20260209] == "MIXED"
    assert word[20251011] == "OPEN" and word[20251012] == "OPEN"
    assert word[20250901] == "CLOSED" and word[20260720] == "CLOSED"
    lines = []
    for d in ("20260531", "20260601"):
        proc = _cli(["layout", "lab_days", d, "--index-dir", str(idx), "--out", str(out)], timeout=120)
        assert proc.returncode == 0, proc.stderr[-2000:]
        lines.append(stdout_rows(proc.stdout, "lab_days"))
    assert len(lines[0]) == 1 and lines[0] == lines[1] and "20260209" in lines[0][0]


def test_real_recount_lab_days_and_candidate_days(real_build):
    """R9 on the real stores: every lab_days and candidate_days row equals the plain walk; days equal day folders."""
    _, out = _ok(real_build)
    run = read_run(out)
    for store, root in (("lab_days", REAL_LAB_DAYS), ("candidate_days", REAL_CANDIDATE_DAYS)):
        want, n = recount(root)
        assert as_runs(rows_of(out, store)) == want, store
        assert run["day_folders"][store] == n == run["days_in_layouts"][store]


def test_real_big_table_coins_and_days(real_build):
    """Ruling 1 point 6: big_table shows coins BTC, ETH, HYPE, SOL, ZEC and days 20250910-20260531."""
    _, out = _ok(real_build)
    rows = rows_of(out, "big_table")
    assert rows
    coins = set()
    for r in rows:
        coins |= set(c for c in r["coin_list"].split(";") if c)
    assert {"BTC", "ETH", "HYPE", "SOL", "ZEC"} <= coins
    assert min(int(r["first_day"]) for r in rows) == 20250910
    assert max(int(r["last_day"]) for r in rows) == 20260531


def test_real_narrator_root_not_in_index(real_build):
    """Ruling 1 point 5: the narrator's per-minute words tables, missing from DATA_STORES.tsv, are rows with reader
    'NONE (not in the index)' and a DATA_GAPS.tsv row."""
    _, out = _ok(real_build)
    rows = rows_of(out, "narrator")
    assert rows and all(r["reader"] == "NONE (not in the index)" for r in rows)
    assert [g for g in read_pq(out / "DATA_GAPS.parquet") if g["store"] == "narrator"]


def test_real_proof_codes_both_layouts(real_build):
    """Job 3, Accepted 2, ruling 4: LAYOUT_CODES_PROOF.tsv holds 20260719 and 20260721 (index names, day closed) and
    20260531 (guard codes, day open) for BTC and MARKET; a code on one side only has present 0 on the other day, so
    both sides list the same (row, code) pairs; present is 1 or 0; the layout ids are those of ruling 1."""
    _, out = _ok(real_build)
    proof = read_pq(out / "LAYOUT_CODES_PROOF.parquet")
    assert {int(p["day"]) for p in proof} == {20260719, 20260721, 20260531}
    assert {p["row"] for p in proof} == {"BTC", "MARKET"}
    assert {p["present"] for p in proof} <= {"0", "1"}
    by_day = {}
    for p in proof:
        by_day.setdefault(int(p["day"]), []).append(p)
    assert {p["layout_id"] for p in by_day[20260719]} == {"cdb6cc3217de8f79"}
    assert {p["layout_id"] for p in by_day[20260721]} == {"9dd30c70abe408cf"}
    assert {p["source"] for p in by_day[20260719] + by_day[20260721]} == {"index names, day closed"}
    assert {p["source"] for p in by_day[20260531]} == {"guard codes, day open"}
    pairs = {d: {(p["row"], p["code"]) for p in by_day[d]} for d in (20260719, 20260721)}
    assert pairs[20260719] == pairs[20260721] and pairs[20260719]
    on = {d: {(p["row"], p["code"]) for p in by_day[d] if p["present"] == "1"} for d in (20260719, 20260721)}
    assert on[20260719] and on[20260721]
    # recount from the day's BASE index (names only): every BASE reading with a BTC row is a present BTC code on 20260719
    with open(REAL_LAB_DAYS / "day=20260719" / "BASE" / "index.json") as f:
        readings = json.load(f)["readings"]
    btc = {c for (r, c) in on[20260719] if r == "BTC"}
    for k, v in readings.items():
        if "BTC" in v.get("coins_with_rows", []):
            assert any(c == k or c.endswith("." + k) for c in btc), k


def test_real_receipt_matches_folders(real_build):
    """Accepted 1: DATA_LAYOUTS days equal the day folders on disk for lab_days (a plain count of day= folders)."""
    _, out = _ok(real_build)
    n = len([x for x in os.listdir(REAL_LAB_DAYS) if x.startswith("day=")])
    assert sum(int(r["days"]) for r in rows_of(out, "lab_days")) == n >= 466


def test_speed_real_full_index(tmp_path):
    """Design speed budget on the real workload: every store of the real DATA_STORES.tsv plus the narrator root, names
    and the proof days, under 90 s (30 s names + 60 s proof). Ruling 10 point 4: the guard reader has no option to
    point its OPENLOG elsewhere (it writes beside its own file, refused in the sandbox), so this test reads names from
    index.json only: the two closed proof days (index names, ruling 4), never the guard's open day."""
    idx, out = tmp_path / "idx", tmp_path / "out"
    idx.mkdir()
    shutil.copy(REAL_STORES, idx / "DATA_STORES.tsv")
    shutil.copy(REAL_SETTINGS, idx / "SETTINGS.json")
    t0 = time.monotonic()
    proc = _cli(["build", "--index-dir", str(idx), "--out", str(out), "--extra-root", f"narrator={REAL_NARRATOR}",
                 "--proof-days", "20260719,20260721", "--proof-coin", "BTC"])
    took = time.monotonic() - t0
    assert proc.returncode == 0, proc.stderr[-3000:]
    assert took < 90.0, took
