"""Tests for blind_sheet, written from ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml (the contract and the T1 claims)
and decisions.toml only, before the code.

The tool is driven in-process through its entry blind_sheet.main(argv) (ARCHITECTURE 6.1 L5), argv being the one
command's arguments after the script: ["draw", ...] or ["score", ...] (answers.toml command).
Exit codes (decisions.toml "exit codes"): 2 = refused before any output, nothing written; 3 = refused after reading
(an output file already there, a key fingerprint that differs, a filled case not in the key); 0 = receipt written.
Every specific rule below names its source: ask (ASK.md), claims / output_row / receipt_fields / chance_line
(answers.toml), decisions (decisions.toml, by its "what"), ARCH (ARCHITECTURE.md section), R (testlab/keeper/RULES.md).
"""
import datetime
import glob
import hashlib
import importlib
import math
import os
import random
import time
from collections import defaultdict

import pyarrow as pa
import pyarrow.parquet as pq
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

UTC = datetime.timezone.utc
DRAW_FILES = ("key.parquet", "key_fp.parquet", "sheet.parquet")  # output_row: draw writes these three, in DIR
SCORE_COLS = ["stratum", "n_cases", "n_answered", "n_agree", "agreement", "kappa"]  # output_row, ARCH 5.2
MISSING = object()  # a key case with no row in the filled sheet (decisions: an unanswered case)


# ---------- helpers ----------

def call(argv):
    """Run blind_sheet.main(argv); return the exit code."""
    tool = importlib.import_module("blind_sheet")
    try:
        code = tool.main([str(a) for a in argv])
    except SystemExit as stop:
        code = stop.code
    return 0 if code is None else code


def draw(output, raw, out, case_key="id", order="t", answer="answer", hide="verdict", around=2, n=15,
         strata="answer=3,coin=2,near=1", seed=11):
    argv = ["draw", "--output", output, "--raw", raw, "--case-key", case_key, "--order", order, "--answer", answer]
    if hide:
        argv += ["--hide", hide]
    argv += ["--around", around, "--n", n, "--strata", strata, "--seed", seed, "--out", out]
    return call(argv)


def score(sheet, d, out, pass_line="0.5"):
    # decisions (receipt counts and result): the ask gives no agreement bar, so the caller gives --pass-line A.
    # 0.5 is only a caller value these tests pick; no claim rests on it. The receipt tests set their own A beside the
    # hand count (0.5, 0.65, 0.75, 1) to land on each side of the strata and ALL agreements.
    return call(["score", "--sheet", sheet, "--key", os.path.join(d, "key.parquet"),
                 "--key-fp", os.path.join(d, "key_fp.parquet"), "--pass-line", pass_line, "--out", out])


def write(path, cols, schema=None):
    pq.write_table(pa.table(cols, schema=schema), str(path))
    return str(path)


def read_all(path):
    pf = pq.ParquetFile(str(path))
    return pf.read(columns=pf.schema_arrow.names)


def rows(path):
    return read_all(path).to_pylist()


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def tree(d):
    """{relative path: sha256} of every file under d."""
    found = {}
    for p in glob.glob(os.path.join(str(d), "**", "*"), recursive=True):
        if os.path.isfile(p):
            found[os.path.relpath(p, str(d))] = sha(p)
    return found


def new_dir(base, name):
    p = os.path.join(str(base), name)
    os.makedirs(p)
    return p


def receipt_files(d):
    """The receipts in d: parquet files holding written_utc (the receipt tool's RECEIPT_SCHEMA)."""
    out = []
    for p in sorted(glob.glob(os.path.join(d, "*.parquet"))):
        if "written_utc" in pq.ParquetFile(p).schema_arrow.names:
            out.append(p)
    return out


def receipt(d):
    found = receipt_files(d)
    assert len(found) == 1, found  # ask: one receipt
    got = rows(found[0])
    assert len(got) == 1
    return got[0]


def scores_by_stratum(d):
    got = rows(os.path.join(d, "scores.parquet"))
    return {r["stratum"]: r for r in got}


def lab_tables(tmp):
    """A small output table and its raw table. Raw is written out of --order order; it also holds columns named
    answer and verdict (decisions: left off the sheet wherever a column of that name is) and missing prices
    (ARCH 5.4: a missing raw cell stays missing on the sheet)."""
    ids = list(range(60))
    out_ids = ids[:]
    random.Random(7).shuffle(out_ids)
    output = write(os.path.join(tmp, "OUT.parquet"), {
        "id": out_ids,
        "answer": ["up" if i % 3 else "down" for i in out_ids],
        "coin": ["A" if i % 2 else "B" for i in out_ids],
        "near": ["y" if i % 5 == 0 else "n" for i in out_ids],
        "verdict": ["ok" if i % 4 else "bad" for i in out_ids],
    })
    raw_ids = ids[:]
    random.Random(8).shuffle(raw_ids)
    raw = write(os.path.join(tmp, "RAW.parquet"), {
        "id": raw_ids,
        "t": [1000 + 7 * i for i in raw_ids],
        "price": [None if i % 11 == 0 else 1.5 * i for i in raw_ids],
        "vol": [i * 3 for i in raw_ids],
        "answer": ["x"] * len(raw_ids),
        "verdict": ["y"] * len(raw_ids),
    })
    return output, raw


def big_tables(tmp, size):
    """size output rows, half up and half down, and a raw table of the same ids."""
    ids = list(range(size))
    output = write(os.path.join(tmp, "OUT.parquet"), {
        "id": ids, "answer": ["up" if i % 2 else "down" for i in ids], "coin": ["A" if i % 3 else "B" for i in ids]})
    raw = write(os.path.join(tmp, "RAW.parquet"), {
        "id": ids, "t": [10 * i for i in ids], "price": [0.5 * i for i in ids]})
    return output, raw


def filled(tmp, name, answers):
    """A filled sheet (case int64, answer string) from {case: answer}; MISSING leaves the case out."""
    cases = [c for c in sorted(answers) if answers[c] is not MISSING]
    schema = pa.schema([("case", pa.int64()), ("answer", pa.string())])
    return write(os.path.join(tmp, name), {"case": cases, "answer": [answers[c] for c in cases]}, schema)


# ---------- the separate recount (dict loops, R9) ----------

def row_base(out_rows, key_rows, case_key):
    """output_row is 'its row number in the output table' (output_row); 0- or 1-based is not said, so find the one
    that matches every key row's case key."""
    for b in (0, 1):
        ok = True
        for k in key_rows:
            i = k["output_row"] - b
            if not (0 <= i < len(out_rows)) or any(out_rows[i][c] != k[c] for c in case_key):
                ok = False
                break
        if ok:
            return b
    raise AssertionError("output_row does not point at the output row of the case key")


def check_key(out_rows, key_rows, case_key, answer):
    """claims: the key holds per case its stratum, output row, case key and the tool answer as in the output table."""
    n = len(key_rows)
    assert [k["case"] for k in key_rows] == list(range(1, n + 1))  # output_row: 1..n; decisions: key by case
    assert len({k["output_row"] for k in key_rows}) == n  # claims: no output row drawn twice
    b = row_base(out_rows, key_rows, case_key)
    for k in key_rows:
        assert k["answer"] == str(out_rows[k["output_row"] - b][answer])  # output_row: the tool answer as text
    return b


def check_strata(out_rows, key_rows, strata, n, base):
    """claims: each COL=N stratum has N cases whose output column COL has that value, n cases in all;
    decisions: N cases for each distinct value of COL; ARCH 6.3: the rest are stratum rest."""
    assert len(key_rows) == n
    forced = set()
    n_forced = 0
    for col, want in strata:
        for v in sorted({str(r[col]) for r in out_rows}):
            name = f"{col}={v}"  # output_row: stratum (COL=VALUE it was drawn for)
            forced.add(name)
            n_forced += want
            got = [k for k in key_rows if k["stratum"] == name]
            assert len(got) == want, (name, len(got))
            assert all(str(out_rows[k["output_row"] - base][col]) == v for k in got)
    rest = [k for k in key_rows if k["stratum"] not in forced]
    assert len(rest) == n - n_forced  # decisions: the rest up to --n
    assert all(k["stratum"] == "rest" for k in rest)  # ARCH 6.3 and 18: stratum is COL=VALUE or rest


def check_sheet(raw_rows, key_rows, sheet_rows, case_key, order, k, dropped):
    """claims: for each drawn case the raw lines around its case line, line 0 the case line itself, at most K on
    each side in --order (decisions: fewer at the table ends); every raw column but the dropped ones is kept."""
    ordered = sorted(raw_rows, key=lambda r: r[order])
    pos = {tuple(r[c] for c in case_key): i for i, r in enumerate(ordered)}
    kept = [c for c in ordered[0] if c not in dropped]
    by_case = defaultdict(list)
    for r in sheet_rows:
        by_case[r["case"]].append(r)
    assert set(by_case) == {kr["case"] for kr in key_rows}
    for kr in key_rows:
        p = pos[tuple(kr[c] for c in case_key)]
        want = list(range(max(-k, -p), min(k, len(ordered) - 1 - p) + 1))
        got = by_case[kr["case"]]
        assert [r["line"] for r in got] == want, (kr["case"], [r["line"] for r in got], want)
        for r in got:
            src = ordered[p + r["line"]]
            assert {c: r[c] for c in kept} == {c: src[c] for c in kept}
    assert [(r["case"], r["line"]) for r in sheet_rows] == sorted((r["case"], r["line"]) for r in sheet_rows)


def label(v):
    return "\x00blank" if v is MISSING or v is None or v == "" else v


def recount_scores(key_rows, answers):
    """decisions: agreement and kappa per stratum and ALL; an unanswered case is in n_cases, never agrees, and is its
    own value in kappa; kappa null when p_e = 1."""
    groups = defaultdict(list)
    for k in key_rows:
        groups[k["stratum"]].append(k)
        groups["ALL"].append(k)
    out = {}
    for s, ks in groups.items():
        n = len(ks)
        answered = [k for k in ks if label(answers.get(k["case"], MISSING)) != "\x00blank"]
        agree = [k for k in answered if answers[k["case"]] == k["answer"]]
        key_count = defaultdict(int)
        chk_count = defaultdict(int)
        for k in ks:
            key_count[k["answer"]] += 1
            chk_count[label(answers.get(k["case"], MISSING))] += 1
        p_o = len(agree) / n
        p_e = sum((key_count[v] / n) * (chk_count[v] / n) for v in set(key_count) | set(chk_count))
        kappa = None if math.isclose(p_e, 1.0) else (p_o - p_e) / (1 - p_e)
        out[s] = {"n_cases": n, "n_answered": len(answered), "n_agree": len(agree), "agreement": p_o, "kappa": kappa}
    return out


def assert_scores(d, want):
    got = scores_by_stratum(d)
    assert set(got) == set(want)
    for s, w in want.items():
        g = got[s]
        assert (g["n_cases"], g["n_answered"], g["n_agree"]) == (w["n_cases"], w["n_answered"], w["n_agree"]), s
        assert math.isclose(g["agreement"], w["agreement"], rel_tol=1e-9), s
        if w["kappa"] is None:
            assert g["kappa"] is None, s
        else:
            assert g["kappa"] is not None and math.isclose(g["kappa"], w["kappa"], rel_tol=1e-9, abs_tol=1e-12), s


def drawn(tmp, **kw):
    output, raw = lab_tables(tmp)
    d = new_dir(tmp, "draw")
    assert draw(output, raw, d, **kw) == 0
    return output, raw, d


# ---------- known answers ----------

def test_known_draw_writes_three_files_and_the_key_matches_the_output(tmp_path):
    """F4, N3, claims (key): draw writes key, key_fp and sheet only; the key holds case 1..n, stratum, output row,
    the case key and the tool answer as text."""
    output, raw, d = drawn(str(tmp_path))
    assert sorted(os.listdir(d)) == sorted(DRAW_FILES)  # output_row: these three files
    key_rows = rows(os.path.join(d, "key.parquet"))
    assert {"case", "stratum", "output_row", "id", "answer"} <= set(key_rows[0])  # output_row (key columns)
    check_key(rows(output), key_rows, ["id"], "answer")


def test_known_draw_meets_the_forced_strata(tmp_path):
    """F1, claims: answer=3,coin=2,near=1 gives 3 per answer, 2 per coin, 1 per near flag, the rest to --n."""
    output, raw, d = drawn(str(tmp_path))
    out_rows = rows(output)
    key_rows = rows(os.path.join(d, "key.parquet"))
    b = check_key(out_rows, key_rows, ["id"], "answer")
    check_strata(out_rows, key_rows, [("answer", 3), ("coin", 2), ("near", 1)], 15, b)
    labels = [k["stratum"] for k in key_rows]
    assert labels.count("rest") == 15 - 12  # 2 answers x3 + 2 coins x2 + 2 flags x1 = 12 forced (decisions)


def test_known_sheet_is_blind_and_keeps_every_other_raw_column(tmp_path):
    """F6, claims (blind): no --answer or --hide column on the sheet, wherever a column of that name is; every other
    raw column kept; case and line first (output_row)."""
    output, raw, d = drawn(str(tmp_path))
    names = pq.ParquetFile(os.path.join(d, "sheet.parquet")).schema_arrow.names
    assert names[:2] == ["case", "line"]
    assert set(names) == {"case", "line", "id", "t", "price", "vol"}
    assert "answer" not in names and "verdict" not in names


def test_known_sheet_lines_around_each_case(tmp_path):
    """F6, claims: K lines each side in --order, line 0 the case line, missing raw cells kept missing (ARCH 5.4)."""
    output, raw, d = drawn(str(tmp_path), around=2)
    check_sheet(rows(raw), rows(os.path.join(d, "key.parquet")), rows(os.path.join(d, "sheet.parquet")),
                ["id"], "t", 2, {"answer", "verdict"})


def test_known_fewer_lines_at_the_table_ends(tmp_path):
    """decisions (lines around): fewer at the table ends; every row drawn, so the first and last raw lines are cases."""
    output, raw, d = drawn(str(tmp_path), around=3, n=60, strata="coin=30")
    sheet_rows = rows(os.path.join(d, "sheet.parquet"))
    key_rows = rows(os.path.join(d, "key.parquet"))
    check_sheet(rows(raw), key_rows, sheet_rows, ["id"], "t", 3, {"answer", "verdict"})
    first = [k["case"] for k in key_rows if k["id"] == 0][0]  # id 0 has the smallest t
    assert [r["line"] for r in sheet_rows if r["case"] == first] == [0, 1, 2, 3]


def test_known_missing_raw_value_stays_missing_on_the_sheet(tmp_path):
    """ARCH 5.4: a missing value in a raw cell is kept missing on the sheet, never filled."""
    output, raw, d = drawn(str(tmp_path), around=0, n=60, strata="coin=30")
    sheet_rows = rows(os.path.join(d, "sheet.parquet"))
    assert len(sheet_rows) == 60
    for r in sheet_rows:
        assert (r["price"] is None) == (r["id"] % 11 == 0)


def test_known_key_fp_is_sha256_of_key_bytes_written_before_the_sheet(tmp_path):
    """F5, claims, decisions (fingerprint): key_file = sha256 of key.parquet bytes, written after key, before sheet."""
    output, raw, d = drawn(str(tmp_path))
    fp = rows(os.path.join(d, "key_fp.parquet"))
    assert len(fp) == 1
    assert fp[0]["key_file"] == sha(os.path.join(d, "key.parquet"))
    times = [os.stat(os.path.join(d, f)).st_mtime_ns for f in DRAW_FILES]
    assert times[0] <= times[1] <= times[2]  # ask: fingerprint recorded before the sheet goes out


def test_known_same_seed_gives_byte_identical_files(tmp_path):
    """N5, claims: the same inputs and seed give the same key and sheet."""
    output, raw = lab_tables(str(tmp_path))
    d1 = new_dir(tmp_path, "a")
    d2 = new_dir(tmp_path, "b")
    assert draw(output, raw, d1) == 0
    assert draw(output, raw, d2) == 0
    for f in DRAW_FILES:
        assert sha(os.path.join(d1, f)) == sha(os.path.join(d2, f)), f


def test_known_case_numbers_are_shuffled(tmp_path):
    """F3, claims, decisions (case numbers): case order is neither stratum order nor output row order."""
    output, raw = lab_tables(str(tmp_path))
    for seed in (1, 2, 3, 4, 5):
        d = new_dir(tmp_path, f"s{seed}")
        assert draw(output, raw, d, seed=seed) == 0
        key_rows = rows(os.path.join(d, "key.parquet"))
        by_case = sorted(key_rows, key=lambda k: k["case"])
        out_order = [k["output_row"] for k in by_case]
        assert out_order != sorted(out_order) and out_order != sorted(out_order, reverse=True), seed
        strata = [k["stratum"] for k in by_case]
        runs = sum(1 for i in range(1, len(strata)) if strata[i] != strata[i - 1])
        assert runs > len(set(strata)) - 1, seed  # grouped by stratum would change label only between groups


def test_known_two_column_case_key_and_number_answer(tmp_path):
    """ask: generic, any tool output with a case key; output_row: the --case-key columns, answer as text."""
    tmp = str(tmp_path)
    syms = ["X", "Y"] * 15
    ts = [i // 2 for i in range(30)]
    output = write(os.path.join(tmp, "o.parquet"), {
        "sym": syms[::-1], "ts": ts[::-1], "signal": [i % 2 for i in range(30)], "fire": ["a", "b", "c"] * 10})
    raw = write(os.path.join(tmp, "r.parquet"), {
        "sym": syms, "ts": ts, "seq": list(range(30)), "close": [float(i) for i in range(30)],
        "fire": ["z"] * 30})
    d = new_dir(tmp, "d")
    assert draw(output, raw, d, case_key="sym,ts", order="seq", answer="signal", hide="fire", around=1, n=8,
                strata="signal=2", seed=3) == 0
    key_rows = rows(os.path.join(d, "key.parquet"))
    out_rows = rows(output)
    b = check_key(out_rows, key_rows, ["sym", "ts"], "signal")
    assert {k["answer"] for k in key_rows} <= {"0", "1"}
    check_strata(out_rows, key_rows, [("signal", 2)], 8, b)
    sheet_rows = rows(os.path.join(d, "sheet.parquet"))
    assert set(sheet_rows[0]) == {"case", "line", "sym", "ts", "seq", "close"}
    check_sheet(rows(raw), key_rows, sheet_rows, ["sym", "ts"], "seq", 1, {"signal", "fire"})


def test_known_types_are_plain(tmp_path):
    """N7, ARCH 5.2: int64, string and double."""
    output, raw, d = drawn(str(tmp_path))
    key = pq.ParquetFile(os.path.join(d, "key.parquet")).schema_arrow
    assert key.field("case").type == pa.int64() and key.field("output_row").type == pa.int64()
    assert key.field("stratum").type == pa.string() and key.field("answer").type == pa.string()
    assert pq.ParquetFile(os.path.join(d, "key_fp.parquet")).schema_arrow.field("key_file").type == pa.string()
    sheet = pq.ParquetFile(os.path.join(d, "sheet.parquet")).schema_arrow
    assert sheet.field("case").type == pa.int64() and sheet.field("line").type == pa.int64()
    answers = {k["case"]: k["answer"] for k in rows(os.path.join(d, "key.parquet"))}
    d2 = new_dir(tmp_path, "s")
    assert score(filled(str(tmp_path), "f.parquet", answers), d, d2) == 0
    sc = pq.ParquetFile(os.path.join(d2, "scores.parquet")).schema_arrow
    assert sc.names == SCORE_COLS
    assert sc.field("stratum").type == pa.string()
    assert all(sc.field(c).type == pa.int64() for c in ("n_cases", "n_answered", "n_agree"))
    assert sc.field("agreement").type == pa.float64() and sc.field("kappa").type == pa.float64()


def five_five(tmp):
    """A draw of 5 up and 5 down (strata answer=5, n=10) and its key rows split by stratum, in case order."""
    output, raw, d = drawn(tmp, strata="answer=5", n=10, around=1)
    key_rows = rows(os.path.join(d, "key.parquet"))
    up = sorted(k["case"] for k in key_rows if k["stratum"] == "answer=up")
    down = sorted(k["case"] for k in key_rows if k["stratum"] == "answer=down")
    assert len(up) == 5 and len(down) == 5
    return d, up, down


def hand_sheet(up, down, blank):
    """The hand contingency table (output_row: a small sheet recounted by hand from its contingency table):
    answer=up cases: up, up, down, blank, up; answer=down cases: down, down, down, down, up."""
    answers = dict(zip(up, ["up", "up", "down", blank, "up"]))
    answers.update(zip(down, ["down", "down", "down", "down", "up"]))
    return answers


# By hand: up stratum n 5, answered 4, agree 3, p_o 0.6, p_e = 1 x 3/5 = 0.6, kappa 0.
# down stratum n 5, answered 5, agree 4, p_o 0.8, p_e = 1 x 4/5 = 0.8, kappa 0.
# ALL n 10, answered 9, agree 7, p_o 0.7; key up 5 down 5, checker up 4 down 5 blank 1:
# p_e = 0.5 x 0.4 + 0.5 x 0.5 = 0.45, kappa = 0.25 / 0.55.
HAND = {
    "answer=down": {"n_cases": 5, "n_answered": 5, "n_agree": 4, "agreement": 0.8, "kappa": 0.0},
    "answer=up": {"n_cases": 5, "n_answered": 4, "n_agree": 3, "agreement": 0.6, "kappa": 0.0},
    "ALL": {"n_cases": 10, "n_answered": 9, "n_agree": 7, "agreement": 0.7, "kappa": 0.25 / 0.55},
}


def test_known_hand_counted_sheet_scores(tmp_path):
    """F8, claims, output_row (the proof the research names): agreement and kappa equal the hand count."""
    tmp = str(tmp_path)
    d, up, down = five_five(tmp)
    d2 = new_dir(tmp, "s")
    assert score(filled(tmp, "f.parquet", hand_sheet(up, down, MISSING)), d, d2) == 0
    assert_scores(d2, HAND)
    order = [r["stratum"] for r in rows(os.path.join(d2, "scores.parquet"))]
    assert order == ["answer=down", "answer=up", "ALL"]  # decisions (row order): by stratum text, ALL last


def test_known_empty_and_null_answers_count_as_unanswered(tmp_path):
    """decisions (agreement): an empty or missing checker answer is unanswered and does not agree."""
    tmp = str(tmp_path)
    d, up, down = five_five(tmp)
    for i, blank in enumerate(("", None)):
        d2 = new_dir(tmp, f"s{i}")
        assert score(filled(tmp, f"f{i}.parquet", hand_sheet(up, down, blank)), d, d2) == 0
        assert_scores(d2, HAND)


def test_known_receipt_of_the_hand_sheet(tmp_path):
    """F9, receipt_fields: tool, check, n_cases, n_pass, n_fail, input_fp, PASS at pass-line 0.5 (every stratum and ALL
    at or above it)."""
    tmp = str(tmp_path)
    d, up, down = five_five(tmp)
    d2 = new_dir(tmp, "s")
    t0 = datetime.datetime.now(UTC).replace(microsecond=0) - datetime.timedelta(seconds=1)
    assert score(filled(tmp, "f.parquet", hand_sheet(up, down, MISSING)), d, d2, pass_line="0.5") == 0
    t1 = datetime.datetime.now(UTC) + datetime.timedelta(seconds=1)
    r = receipt(d2)
    assert r["tool"] == "blind_sheet" and r["check"] == "blind_sheet score"  # receipt_fields
    assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (10, 7, 3)  # receipt_fields: unanswered counted in n_fail
    assert r["result"] == "PASS"
    key_sha = sha(os.path.join(d, "key.parquet"))
    assert len(r["input_fp"]) >= 16 and key_sha.startswith(r["input_fp"])  # receipt_fields: sha256 of the key file
    assert ">=" in r["pass_line"]  # receipt_fields: pass_line (agreement >= A)
    assert r["pass_line_utc"] == r["started_utc"]  # receipt_fields
    started = r["started_utc"].astimezone(UTC)
    assert t0 <= started <= t1 and started.microsecond == 0  # ARCH 5.3: wall clock at score start, whole seconds


def test_known_receipt_fails_above_every_stratum(tmp_path):
    """F9, receipt_fields: pass-line 0.75 is above ALL (0.7): FAIL, still exit 0 (decisions: exit codes)."""
    tmp = str(tmp_path)
    d, up, down = five_five(tmp)
    d2 = new_dir(tmp, "s")
    assert score(filled(tmp, "f.parquet", hand_sheet(up, down, MISSING)), d, d2, pass_line="0.75") == 0
    assert receipt(d2)["result"] == "FAIL"


def test_known_receipt_fails_when_one_stratum_is_below_the_pass_line(tmp_path):
    """claims (receipt): PASS only when the agreement of every stratum is at or above the --pass-line, not the pooled
    ALL row alone (the outside research: report per stratum). ALL 0.7 and answer=down 0.8 reach 0.65, answer=up 0.6
    does not: FAIL."""
    tmp = str(tmp_path)
    d, up, down = five_five(tmp)
    d2 = new_dir(tmp, "s")
    assert score(filled(tmp, "f.parquet", hand_sheet(up, down, MISSING)), d, d2, pass_line="0.65") == 0
    assert receipt(d2)["result"] == "FAIL"


def test_known_sheet_equal_to_key_agrees_fully_and_passes(tmp_path):
    """claims, output_row: answers equal to the key give agreement 1 in every stratum and a PASS, here at pass-line 1
    (at or above). One-answer strata have p_e = 1, so kappa is null (decisions: kappa); ALL kappa is 1."""
    tmp = str(tmp_path)
    d, up, down = five_five(tmp)
    answers = {k["case"]: k["answer"] for k in rows(os.path.join(d, "key.parquet"))}
    d2 = new_dir(tmp, "s")
    assert score(filled(tmp, "f.parquet", answers), d, d2, pass_line="1") == 0
    got = scores_by_stratum(d2)
    assert set(got) == {"answer=up", "answer=down", "ALL"}
    for s, r in got.items():
        assert r["agreement"] == 1.0 and r["n_agree"] == r["n_cases"] == r["n_answered"], s
    assert got["answer=up"]["kappa"] is None and got["answer=down"]["kappa"] is None
    assert math.isclose(got["ALL"]["kappa"], 1.0)
    r = receipt(d2)
    assert r["result"] == "PASS" and (r["n_cases"], r["n_pass"], r["n_fail"]) == (10, 10, 0)


def test_known_draw_and_score_change_no_input_and_write_only_into_their_folders(tmp_path):
    """F10, claims: inputs never changed; draw writes only into DIR, score only into DIR2."""
    tmp = str(tmp_path)
    output, raw = lab_tables(tmp)
    before = tree(tmp)
    d = new_dir(tmp, "draw")
    assert draw(output, raw, d) == 0
    after = tree(tmp)
    assert {p: h for p, h in after.items() if not p.startswith("draw" + os.sep)} == before
    answers = {k["case"]: k["answer"] for k in rows(os.path.join(d, "key.parquet"))}
    sheet = filled(tmp, "f.parquet", answers)
    before = tree(tmp)
    d2 = new_dir(tmp, "s")
    assert score(sheet, d, d2) == 0
    after = tree(tmp)
    assert {p: h for p, h in after.items() if not p.startswith("s" + os.sep)} == before
    names = os.listdir(d2)
    assert "scores.parquet" in names and len(receipt_files(d2)) == 1
    assert all(n == "scores.parquet" or n.startswith("receipt") for n in names), names  # N3, ARCH 5.2


# ---------- planted wrong inputs ----------

def test_planted_changed_key_is_refused_by_its_fingerprint(tmp_path):
    """F7, claims, output_row: a changed key gives scores with zero rows and its columns, a FAIL receipt, exit 3."""
    tmp = str(tmp_path)
    output, raw, d = drawn(tmp)
    key_path = os.path.join(d, "key.parquet")
    table = read_all(key_path)
    answers = {k["case"]: k["answer"] for k in table.to_pylist()}
    flipped = ["down" if a == "up" else "up" for a in table.column("answer").to_pylist()]
    pq.write_table(table.set_column(table.schema.get_field_index("answer"), "answer", pa.array(flipped)), key_path)
    d2 = new_dir(tmp, "s")
    assert score(filled(tmp, "f.parquet", answers), d, d2) == 3  # decisions: exit codes
    sc = read_all(os.path.join(d2, "scores.parquet"))
    assert sc.num_rows == 0 and sc.schema.names == SCORE_COLS
    assert receipt(d2)["result"] == "FAIL"


def test_planted_key_fp_of_another_draw_is_refused(tmp_path):
    """F7: a key_fp that is not this key's sha256 is refused the same way."""
    tmp = str(tmp_path)
    output, raw = lab_tables(tmp)
    d1 = new_dir(tmp, "a")
    d2 = new_dir(tmp, "b")
    assert draw(output, raw, d1, seed=1) == 0
    assert draw(output, raw, d2, seed=2) == 0
    answers = {k["case"]: k["answer"] for k in rows(os.path.join(d1, "key.parquet"))}
    out = new_dir(tmp, "s")
    code = call(["score", "--sheet", filled(tmp, "f.parquet", answers), "--key", os.path.join(d1, "key.parquet"),
                 "--key-fp", os.path.join(d2, "key_fp.parquet"), "--pass-line", "0.5", "--out", out])
    assert code == 3
    assert read_all(os.path.join(out, "scores.parquet")).num_rows == 0
    assert receipt(out)["result"] == "FAIL"


def test_planted_filled_case_not_in_the_key_is_refused(tmp_path):
    """F7, claims: a filled sheet naming a case not in the key: no scores rows, FAIL receipt, exit 3."""
    tmp = str(tmp_path)
    output, raw, d = drawn(tmp)
    answers = {k["case"]: k["answer"] for k in rows(os.path.join(d, "key.parquet"))}
    answers[999] = "up"
    d2 = new_dir(tmp, "s")
    assert score(filled(tmp, "f.parquet", answers), d, d2) == 3
    sc = read_all(os.path.join(d2, "scores.parquet"))
    assert sc.num_rows == 0 and sc.schema.names == SCORE_COLS
    assert receipt(d2)["result"] == "FAIL"


def test_planted_forced_cases_above_n_are_refused(tmp_path):
    """F2, decisions (strata): forced cases above --n: exit 2, nothing written."""
    tmp = str(tmp_path)
    output, raw = lab_tables(tmp)
    d = new_dir(tmp, "d")
    assert draw(output, raw, d, n=11) == 2  # answer=3,coin=2,near=1 forces 12
    assert os.listdir(d) == []


def test_planted_n_above_the_output_rows_is_refused(tmp_path):
    """F2, claims: a draw that cannot meet --n writes nothing and exits non-zero (decisions: exit 2)."""
    tmp = str(tmp_path)
    output, raw = lab_tables(tmp)
    d = new_dir(tmp, "d")
    assert draw(output, raw, d, n=61) == 2
    assert os.listdir(d) == []


def test_planted_missing_columns_are_refused(tmp_path):
    """ARCH 5.1 and 5.4: a missing --answer, --case-key, --order or strata column: exit 2, nothing written."""
    tmp = str(tmp_path)
    output, raw = lab_tables(tmp)
    bad = [{"answer": "nope"}, {"case_key": "nope"}, {"order": "nope"}, {"strata": "nope=2"}]
    for i, kw in enumerate(bad):
        d = new_dir(tmp, f"d{i}")
        assert draw(output, raw, d, **kw) == 2, kw
        assert os.listdir(d) == [], kw


def test_planted_existing_output_is_not_replaced(tmp_path):
    """ARCH 6.5, decisions (exit codes): an output file already in DIR: exit 3, the file is not replaced."""
    tmp = str(tmp_path)
    output, raw = lab_tables(tmp)
    d = new_dir(tmp, "d")
    path = os.path.join(d, "key.parquet")
    with open(path, "wb") as f:
        f.write(b"not mine")
    assert draw(output, raw, d) == 3
    with open(path, "rb") as f:
        assert f.read() == b"not mine"
    assert os.listdir(d) == ["key.parquet"]


def test_planted_bad_pass_line_and_bad_sheet_are_refused(tmp_path):
    """ARCH 5.1: --pass-line a number 0..1, the filled sheet with case and answer; else refused, exit 2."""
    tmp = str(tmp_path)
    output, raw, d = drawn(tmp)
    answers = {k["case"]: k["answer"] for k in rows(os.path.join(d, "key.parquet"))}
    good = filled(tmp, "f.parquet", answers)
    for i, line in enumerate(("abc", "1.5", "-0.1")):
        d2 = new_dir(tmp, f"p{i}")
        assert score(good, d, d2, pass_line=line) == 2, line
        assert os.listdir(d2) == [], line
    no_answer = write(os.path.join(tmp, "g.parquet"), {"case": [1, 2], "verdict": ["up", "down"]})
    d3 = new_dir(tmp, "q")
    assert score(no_answer, d, d3) == 2
    assert os.listdir(d3) == []


# ---------- random inputs (hypothesis) ----------

@settings(max_examples=20, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(seed=st.integers(0, 10**6), n=st.integers(10, 60), around=st.integers(0, 3))
def test_property_every_draw_is_blind_complete_and_meets_its_strata(tmp_path, seed, n, around):
    """claims: strata met, n cases, no row twice, case 1..n, lines around in --order, no answer column."""
    base = os.path.join(str(tmp_path), f"p{seed}_{n}_{around}")
    if os.path.isdir(base):
        return
    os.makedirs(base)
    output, raw = lab_tables(base)
    d = new_dir(base, "d")
    assert draw(output, raw, d, around=around, n=n, strata="answer=3,coin=2", seed=seed) == 0
    out_rows = rows(output)
    key_rows = rows(os.path.join(d, "key.parquet"))
    b = check_key(out_rows, key_rows, ["id"], "answer")
    check_strata(out_rows, key_rows, [("answer", 3), ("coin", 2)], n, b)
    check_sheet(rows(raw), key_rows, rows(os.path.join(d, "sheet.parquet")), ["id"], "t", around,
                {"answer", "verdict"})


CHOICES = ["up", "down", "", None, MISSING, "side"]


@settings(max_examples=12, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(picks=st.lists(st.sampled_from(range(len(CHOICES))), min_size=20, max_size=20))
def test_property_scores_hold_their_rules(tmp_path, picks):
    """claims, decisions: n_agree <= n_answered <= n_cases, agreement = n_agree / n_cases, ALL sums the strata,
    receipt n_pass + n_fail = n_cases; the counts equal the recount."""
    base = os.path.join(str(tmp_path), "b" + "".join(str(p) for p in picks))
    if os.path.isdir(base):
        return
    os.makedirs(base)
    output, raw = lab_tables(base)
    d = new_dir(base, "d")
    assert draw(output, raw, d, n=20, strata="answer=4,coin=3", seed=5) == 0
    key_rows = rows(os.path.join(d, "key.parquet"))
    answers = {k["case"]: CHOICES[p] for k, p in zip(key_rows, picks)}
    d2 = new_dir(base, "s")
    assert score(filled(base, "f.parquet", answers), d, d2, pass_line="0.5") == 0
    got = scores_by_stratum(d2)
    for s, r in got.items():
        assert 0 <= r["n_agree"] <= r["n_answered"] <= r["n_cases"], s
        assert math.isclose(r["agreement"], r["n_agree"] / r["n_cases"]), s
    strata = [s for s in got if s != "ALL"]
    for c in ("n_cases", "n_answered", "n_agree"):
        assert got["ALL"][c] == sum(got[s][c] for s in strata), c
    r = receipt(d2)
    assert r["n_pass"] + r["n_fail"] == r["n_cases"] == 20
    assert r["n_pass"] == got["ALL"]["n_agree"]
    assert_scores(d2, recount_scores(key_rows, answers))


# ---------- a recount by separate code ----------

def test_recount_scores_equal_a_separate_count_on_random_sheets(tmp_path):
    """R9, claims: per stratum and ALL, counts, agreement and kappa equal the dict-loop recount."""
    tmp = str(tmp_path)
    output, raw, d = drawn(tmp, n=30, strata="answer=6,coin=4,near=2")
    key_rows = rows(os.path.join(d, "key.parquet"))
    rnd = random.Random(5)
    for i in range(3):
        answers = {k["case"]: rnd.choice(CHOICES) for k in key_rows}
        d2 = new_dir(tmp, f"s{i}")
        assert score(filled(tmp, f"f{i}.parquet", answers), d, d2) == 0
        assert_scores(d2, recount_scores(key_rows, answers))
        r = receipt(d2)
        n_pass = sum(1 for k in key_rows if answers[k["case"]] == k["answer"])
        assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (30, n_pass, 30 - n_pass)


def test_recount_sheet_lines_equal_a_separate_lookup(tmp_path):
    """R9: the sheet's lines for every case equal a separate sorted lookup of the raw table (K = 3)."""
    output, raw, d = drawn(str(tmp_path), n=25, around=3)
    check_sheet(rows(raw), rows(os.path.join(d, "key.parquet")), rows(os.path.join(d, "sheet.parquet")),
                ["id"], "t", 3, {"answer", "verdict"})


# ---------- chance ----------

def test_chance_shuffled_key_answers_agree_only_by_chance(tmp_path):
    """chance_line: key answers shuffled across cases give ALL agreement at the sum of squared answer shares
    (here 0.5) and kappa near 0. The band is 4 binomial standard deviations for n = 2000: 4 x sqrt(0.25 / 2000)."""
    tmp = str(tmp_path)
    output, raw = big_tables(tmp, 2000)
    d = new_dir(tmp, "d")
    assert draw(output, raw, d, hide=None, around=1, n=2000, strata="answer=1000", seed=9) == 0
    key_rows = rows(os.path.join(d, "key.parquet"))
    shuffled = [k["answer"] for k in key_rows]
    random.Random(3).shuffle(shuffled)
    answers = {k["case"]: a for k, a in zip(key_rows, shuffled)}
    d2 = new_dir(tmp, "s")
    assert score(filled(tmp, "f.parquet", answers), d, d2) == 0
    all_row = scores_by_stratum(d2)["ALL"]
    band = 4 * math.sqrt(0.25 / 2000)
    assert abs(all_row["agreement"] - 0.5) <= band
    assert abs(all_row["kappa"]) <= band / 0.5


# ---------- speed ----------

def test_speed_draw_and_score_on_twenty_thousand_rows(tmp_path):
    """N1, R11 (seconds): draw 2000 cases of 20000 rows with K = 3, then score them; each under 60 s."""
    tmp = str(tmp_path)
    output, raw = big_tables(tmp, 20000)
    d = new_dir(tmp, "d")
    t0 = time.monotonic()
    assert draw(output, raw, d, hide=None, around=3, n=2000, strata="answer=500,coin=300", seed=4) == 0
    t_draw = time.monotonic() - t0
    answers = {k["case"]: k["answer"] for k in rows(os.path.join(d, "key.parquet"))}
    sheet = filled(tmp, "f.parquet", answers)
    d2 = new_dir(tmp, "s")
    t0 = time.monotonic()
    assert score(sheet, d, d2) == 0
    t_score = time.monotonic() - t0
    assert t_draw < 60 and t_score < 60, (t_draw, t_score)
