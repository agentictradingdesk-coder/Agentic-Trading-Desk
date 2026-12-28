"""T2 tests for reading_finder (tester4, 2026-12-10), from ASK.md, SCOPE.md, answers.toml, ARCHITECTURE.md and ruling 1.

The tool is called in this process through its main when it has one (else as a command), inside a staging folder as
strategy_receipt seal gives it, with the real receipt library. The answer is compared with a recount: this file's own
reading of the print of the lab's lookup. Planted registers carry the real registers' own header lines and reach the
lookup through its environment overrides (METRICS_V1, METRICS_V2, METRIC_TRAPS, CATALOGS).
"""
import contextlib
import importlib
import inspect
import io
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import types
from unittest import mock

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

METRICS_V1 = "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAB3/METRICS_V1.tsv"
METRIC_TRAPS_V3 = ("${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAB3/LAB4/proposals/metric_traps/"
                   "METRIC_TRAPS_V3.tsv")
METRICS_V2 = "${HOME_DIR}/volat_release/Metric_Register/register/current/METRICS_V2.tsv"
LAB = next(p for p in pathlib.Path(__file__).resolve().parents
           if (p / "testlab" / "tools" / "strategy_receipt" / "src").is_dir())
HOME = LAB / "testlab" / "tools" / "reading_finder"
PY = sys.executable
STAGE = "STRATEGY_RECEIPT_STAGE"
DAY = "2026-05-31"
LIMIT_S = 10.0
LABELS = {"STATUS": "status", "MEANS": "means", "UNIT": "unit", "SCOPE": "scope_text", "STEP": "step",
          "WINDOW": "window", "MAY USE": "may_use", "FIRST DAY": "first_day", "LAST DAY": "last_day", "CARD": "card",
          "EMPTY MEANS": "empty_means", "NEVER READ AS": "never_as", "READ IT AS": "read_it_as"}
TEXTS = ("code", "name", "status", "flag", "means", "unit", "scope_text", "step", "window", "may_use", "first_day",
         "last_day", "card", "empty_means", "never_as", "read_it_as", "runs_to", "why_excluded")
BOOLS = ("scope_match", "usable")
A6_WHY = "WITHDRAWN (A DROPPED MODEL): never use it"


# ---------- the tool, called ----------

def home_settings():
    cols = ["lookup_path", "receipt_lib", "last_allowed_day"]
    return pq.ParquetFile(HOME / "settings" / "settings.parquet").read(columns=cols).to_pylist()[0]


def settings_folder(folder, **changes):
    """A settings folder: the home's one row with the given changes; a change to None drops the key."""
    row = {**home_settings(), **changes}
    row = {k: str(v) for k, v in row.items() if v is not None}
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.table({k: pa.array([v], pa.string()) for k, v in row.items()}), folder / "settings.parquet")
    return folder


def call(argv):
    """(exit code, printed, errors) of the tool with these arguments, in this process when it has a main."""
    mod = importlib.import_module("reading_finder")
    main = getattr(mod, "main", None)
    if main is None:
        done = subprocess.run([PY, "-B", mod.__file__, *argv], capture_output=True, text=True)
        return done.returncode, done.stdout, done.stderr
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(sys, "argv", [mod.__file__, *argv]):
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                rc = main(argv) if inspect.signature(main).parameters else main()
            except SystemExit as stop:
                rc = stop.code
                if isinstance(rc, str):
                    err.write(rc + "\n")
                    rc = 1
    return int(rc or 0), out.getvalue(), err.getvalue()


def find(words, scope="coin", day=DAY, codes=(), env=None, sealed=True, settings_dir=None, **changes):
    """One run of the tool in a fresh staging folder; what it wrote is read back before the folder goes."""
    with tempfile.TemporaryDirectory() as tmp:
        stage = pathlib.Path(tmp) / "stage"
        stage.mkdir()
        conf = settings_dir or settings_folder(pathlib.Path(tmp) / "settings", **changes)
        argv = ["find", "--words", words, "--scope", scope, "--run-last-day", day, "--settings", str(conf)]
        if codes:
            argv += ["--code", *codes]
        with mock.patch.dict(os.environ, {**(env or {}), STAGE: str(stage)}):
            if not sealed:
                del os.environ[STAGE]
            rc, out, err = call(argv)
        files = sorted(str(p.relative_to(stage)) for p in stage.rglob("*") if p.is_file())
        got = types.SimpleNamespace(rc=rc, out=out, err=err, files=files, rows=[], receipt=[], schema=None)
        for name in files:
            pf = pq.ParquetFile(stage / name)
            if name.endswith("readings.parquet"):
                got.schema = pf.schema_arrow
                got.rows = pf.read(columns=pf.schema_arrow.names).to_pylist()
            elif name == "receipt.parquet":
                got.receipt = pf.read(columns=pf.schema_arrow.names).to_pylist()
    return got


def ok(*args, **kw):
    got = find(*args, **kw)
    assert got.rc == 0, got.err
    return got


def refused(got, *quoted):
    assert got.rc == 2, (got.rc, got.out, got.err)
    assert got.files == [], "a refusal writes nothing"
    said = [x for x in (got.out + got.err).split("\n") if x.strip()]
    assert len(said) == 1, f"a refusal is one line: {said}"
    for q in quoted:
        assert q in said[0]


def number(got, name):
    found = [r["value"] for r in got.receipt if r["kind"] == "number" and r["name"] == name]
    assert len(found) == 1
    return found[0]


def left_out(got):
    rows = [r for r in got.receipt if r["kind"] == "left_out"]
    assert len(rows) == 1, rows
    return rows[0]


def by_code(got):
    codes = [r["code"] for r in got.rows]
    assert len(codes) == len(set(codes)), "one row per code"
    return {r["code"]: r for r in got.rows}


# ---------- the recount: the lookup's own print, read by separate code ----------

def printed(args, env=None):
    done = subprocess.run([PY, home_settings()["lookup_path"], *args], capture_output=True, text=True,
                          env={**os.environ, **(env or {})}, check=True)
    return done.stdout


def blocks(text, words):
    rows = []
    for line in text.split("\n"):
        if line.startswith("== "):
            row = dict.fromkeys(TEXTS + BOOLS)
            rows.append(row)
            unknown = re.match(r"== (\S+): NOT FOUND in ", line)
            if unknown:
                row.update(code=unknown.group(1), status="NOT FOUND", usable=False, why_excluded="NEW: " + words)
            else:
                code, _, name = line[3:].partition("  ")
                row.update(code=code, name=name or None)
        elif line.startswith("   "):
            label, _, value = line[3:].partition(": ")
            if label in ("STOP", "CAUTION", "RULE"):
                rows[-1]["flag"] = line[3:]
            else:
                rows[-1][LABELS[label]] = value
        elif line == "nothing matched":
            row = dict.fromkeys(TEXTS + BOOLS)
            row.update(status="NOT FOUND", usable=False, why_excluded="NEW: " + words)
            rows.append(row)
        else:
            assert line == "", f"the recount does not know this line: {line!r}"
    return rows


def reason(row, day):
    flag, first = row["flag"] or "", row["first_day"] or ""
    no_card = any((row[k] or "").startswith("NO_CARD") for k in ("status", "card"))
    if flag.startswith("STOP"):
        return flag.partition(": ")[2]
    if "not in the nightly build" in flag:
        return row["status"]
    if "never the basis of a claim" in flag:
        return flag.partition(": ")[2]
    if no_card and (row["may_use"] or "").startswith("NONE"):
        return "NO_CARD"
    if re.fullmatch(r"\d{8}", first) and int(first) > int(day):
        return "no day inside the run: FIRST DAY " + first
    return None


def recount(words, scope="coin", day=DAY, codes=(), env=None):
    """(the rows the table must hold, in order; found; the number left out for a late first day)."""
    end = day.replace("-", "")
    rows = blocks(printed(["--grep", words], env), words)
    found = sum(r["code"] is not None for r in rows)
    if codes:
        seen = {r["code"] for r in rows}
        rows += [r for r in blocks(printed(list(codes), env), words) if r["code"] not in seen]
    for r in rows:
        if r["status"] == "NOT FOUND" and r["usable"] is False:
            continue
        r["why_excluded"] = reason(r, end)
        r["usable"] = r["why_excluded"] is None
        r["scope_match"] = None if r["scope_text"] is None else scope in r["scope_text"]
        last = r["last_day"]
        r["runs_to"] = end if last and re.fullmatch(r"\d{8}", last) and int(last) > int(end) else last
    late = sum((r["why_excluded"] or "").startswith("no day inside the run") for r in rows)
    return [r for r in rows if r["usable"]] + [r for r in rows if not r["usable"]], found, late


def same(got, want):
    rows, found, late = want
    assert [r["code"] for r in got.rows] == [r["code"] for r in rows]
    for mine, theirs in zip(got.rows, rows, strict=True):
        assert mine == theirs
    assert number(got, "found") == found
    assert number(got, "usable") == sum(r["usable"] for r in rows)
    assert left_out(got)["n"] == late


# ---------- planted registers and planted lookups ----------

def header(path):
    """The column names of a real register: its first line that is not a comment."""
    with open(path) as f:
        return next(x for x in f if not x.startswith("#")).rstrip("\n").split("\t")


def write_register(path, names, rows):
    for r in rows:
        assert set(r) <= set(names), "a planted column the real register does not have"
    lines = ["# planted"] + ["\t".join(names)] + ["\t".join(r.get(n, "") for n in names) for r in rows]
    pathlib.Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


def registers(folder, cards=(), cards2=(), traps=()):
    folder = pathlib.Path(folder)
    v1 = header(METRICS_V1)
    return {"METRICS_V1": write_register(folder / "v1.tsv", v1, cards),
            "METRICS_V2": write_register(folder / "v2.tsv", header(METRICS_V2), cards2),
            "METRIC_TRAPS": write_register(folder / "traps.tsv", header(METRIC_TRAPS_V3), traps),
            "CATALOGS": ":".join(write_register(folder / n, v1, []) for n in ("ctx.tsv", "epi.tsv"))}


def card(code, **more):
    base = {"code": code, "card_name": "zeta " + code, "meaning": "the zeta of " + code, "unit_text": "bp",
            "scope_text": "coin", "step": "1 min", "window": "60 s", "use_may": "CARD_LEVEL: its size",
            "first": "20250910", "last": "20260309", "card": "notes/" + code + ".yaml"}
    return {**base, **more}


def trap(code, status="PROVEN", **more):
    return {"code": code, "name": "zeta " + code, "status": status, "never_read_as": "a price",
            "read_it_as": "a rate", "empty_means": "not seen", **more}


def one(tmp_path, status="PROVEN", day=DAY, **cells):
    """The answer for one planted reading P.ONE."""
    env = registers(tmp_path, cards=[card("P.ONE", **cells)], traps=[trap("P.ONE", status)])
    got = ok("zeta", day=day, env=env)
    same(got, recount("zeta", day=day, env=env))
    assert len(got.rows) == 1
    return got.rows[0]


def lookup(folder, body):
    """A planted lookup file: the path constants of the real one, and this body when it is run."""
    folder = pathlib.Path(folder)
    reg = folder / "reg.tsv"
    reg.write_text("code\n")
    lines = ["import sys", f"METRICS = METRICS2 = TRAPS = {str(reg)!r}", "CATALOGS = [METRICS]",
             "if __name__ == '__main__':"] + ["    " + x for x in body]
    path = folder / "lookup.py"
    path.write_text("\n".join(lines) + "\n")
    return path


GOOD = ["print('== L.ONE  the one')", "print('   STATUS: PROVEN')", "print('   MEANS: a thing')"]


# ---------- known answers ----------

def test_known_premium():
    got = ok("premium")
    rows = by_code(got)
    same(got, recount("premium"))
    assert number(got, "found") >= 33, "ASK Example 1; the registers only grow"
    for code in ("E3.S01", "E3.S02", "E3.S03"):
        assert rows[code]["usable"] is True and rows[code]["why_excluded"] is None
        assert rows[code]["status"].startswith("PROVEN")
    assert rows["E3.S01"]["name"] == "mark premium over index, bp"
    for code in ("X1.CTXH.S73", "X1.CTXH.S74"):
        assert rows[code]["usable"] is False
        assert rows[code]["why_excluded"] == rows[code]["status"]
        assert rows[code]["why_excluded"].startswith("CANDIDATE, not in the nightly build")


def test_known_open_interest():
    got = ok("open interest")
    same(got, recount("open interest"))
    row = by_code(got)["A6.S01"]
    assert (row["usable"], row["why_excluded"]) == (False, A6_WHY)
    assert row["flag"] == "STOP: " + A6_WHY
    assert row["name"] == "m1_long_1pct_usd"


def test_known_table_form():
    got = ok("premium")
    assert set(got.schema.names) == set(TEXTS + BOOLS)
    for name in TEXTS:
        assert got.schema.field(name).type in (pa.string(), pa.large_string()), name
    for name in BOOLS:
        assert got.schema.field(name).type == pa.bool_(), name
    assert not [r for r in got.rows if "" in r.values()], "empty is null, never an empty text"
    usable = [r["usable"] for r in got.rows]
    assert usable == sorted(usable, reverse=True), "usable rows first"


def test_known_receipt_of_premium():
    got = ok("premium")
    assert [f for f in got.files if f != "receipt.parquet"] == [os.path.join("tables", "readings.parquet")]
    inputs = [r for r in got.receipt if r["kind"] == "input"]
    assert {r["name"] for r in inputs} == {"register"}
    mod = {"__name__": "lookup_constants"}
    exec(pathlib.Path(home_settings()["lookup_path"]).read_text(), mod)
    paths = [home_settings()["lookup_path"], mod["METRICS"], mod["METRICS2"], mod["TRAPS"], *mod["CATALOGS"]]
    assert sorted(r["path"] for r in inputs) == sorted(os.path.realpath(p) for p in paths)
    assert {METRICS_V1, METRICS_V2, METRIC_TRAPS_V3} <= set(paths)
    assert [r["name"] for r in got.receipt if r["kind"] == "table"] == ["readings"]
    scope = {r["name"]: r for r in got.receipt if r["kind"] == "scope"}
    assert (scope["coins"]["value"], scope["days"]["value"], scope["rows"]["value"]) == (0, 0, 0)
    assert scope["first_day"]["text"] is None and scope["last_day"]["text"] is None
    assert not [r for r in got.receipt if r["kind"] == "coin"]


def test_known_one_printed_line_per_row():
    got = ok("premium")
    lines = [x for x in got.out.split("\n") if x.strip()]
    assert len(lines) == len(got.rows)
    for line, row in zip(lines, got.rows, strict=True):
        assert row["code"] in line


def test_known_code_not_found():
    got = ok("premium", codes=["NO.SUCH"])
    same(got, recount("premium", codes=["NO.SUCH"]))
    row = by_code(got)["NO.SUCH"]
    assert (row["status"], row["usable"], row["why_excluded"]) == ("NOT FOUND", False, "NEW: premium")
    assert number(got, "found") == len(got.rows) - 1


def test_known_code_also_found_by_the_words_is_one_row():
    got = ok("premium", codes=["E3.S02", "A6.S01", "A6.S01"])
    same(got, recount("premium", codes=["E3.S02", "A6.S01", "A6.S01"]))
    assert by_code(got)["A6.S01"]["why_excluded"] == A6_WHY


def test_known_nothing_matched():
    got = ok("qqzz nosuchword")
    same(got, recount("qqzz nosuchword"))
    assert len(got.rows) == 1
    row = got.rows[0]
    assert (row["code"], row["usable"], row["why_excluded"]) == (None, False, "NEW: qqzz nosuchword")
    assert number(got, "found") == 0 and number(got, "usable") == 0


def test_known_nothing_matched_but_a_code_given():
    got = ok("qqzz nosuchword", codes=["E3.S01"])
    rows = by_code(got)
    assert set(rows) == {None, "E3.S01"}
    assert rows["E3.S01"]["usable"] is True and rows[None]["why_excluded"] == "NEW: qqzz nosuchword"
    assert number(got, "found") == 0 and number(got, "usable") == 1


def test_known_command_with_the_home_settings(tmp_path):
    src = HOME / "src" / "reading_finder.py"
    argv = [PY, "-B", str(src), "find", "--words", "premium", "--scope", "market", "--run-last-day", DAY]
    done = subprocess.run(argv, capture_output=True, text=True, env={**os.environ, STAGE: str(tmp_path)})
    assert done.returncode == 0, done.stderr
    assert (tmp_path / "receipt.parquet").is_file()
    assert (tmp_path / "tables" / "readings.parquet").is_file()


# ---------- under the real seal ----------

def sealed_run(tmp_path, day):
    """init and seal, with the real receipt library copied beside a planted requests folder."""
    lib = pathlib.Path(home_settings()["receipt_lib"])
    copy = tmp_path / "lib"
    for part in ("src", "settings"):  # file by file: the released folders are read-only, and a tree copy keeps that
        (copy / part).mkdir(parents=True)
        for p in (lib.parent.parent / part).iterdir():
            if p.is_file():
                shutil.copyfile(p, copy / part / p.name)
    conf = copy / "settings" / "settings.parquet"
    pf = pq.ParquetFile(conf)
    table = pf.read(columns=pf.schema_arrow.names)
    place = table.schema.get_field_index("requests_root")
    pq.write_table(table.set_column(place, "requests_root", pa.array([str(tmp_path / "req")])), conf)
    (tmp_path / "req" / "R1").mkdir(parents=True)
    (tmp_path / "req" / "R1" / "REQUEST.md").write_text("planted\n")
    run, program = tmp_path / "run", copy / "src" / lib.name
    (run / "provisional").mkdir(parents=True)
    tool = run / "provisional" / "reading_finder.py"
    shutil.copyfile(importlib.import_module("reading_finder").__file__, tool)
    mine = settings_folder(tmp_path / "conf", receipt_lib=program)
    subprocess.run([PY, "-B", str(program), "init", "--run", str(run)], check=True, capture_output=True)
    seal = [PY, "-B", str(program), "seal", "--run", str(run), "--step", "8", "--tool", str(tool), "--request", "R1"]
    command = [PY, "-B", str(tool), "find", "--words", "premium", "--scope", "coin", "--run-last-day", day,
               "--settings", str(mine)]
    done = subprocess.run([*seal, "--", *command], capture_output=True, text=True)
    check = subprocess.run([PY, "-B", str(program), "check", "--run", str(run)], capture_output=True, text=True)
    return run, done, check


def test_known_sealed_receipt(tmp_path):
    run, done, check = sealed_run(tmp_path, DAY)
    assert done.returncode == 0, done.stderr
    table = pq.ParquetFile(run / "receipts" / "1_8" / "readings.parquet").read(columns=["code"])
    assert table.column("code").to_pylist() == [r["code"] for r in recount("premium")[0]]
    assert check.returncode == 0, check.stdout


def test_planted_refusal_under_seal_leaves_no_receipt(tmp_path):
    run, done, _ = sealed_run(tmp_path, "2026-06-01")
    assert done.returncode == 3 and "exit 2" in done.stderr
    assert list((run / "receipts").iterdir()) == []


# ---------- planted readings: the split ----------

@pytest.mark.parametrize("status, why", [
    ("WITHDRAWN (A DROPPED MODEL)", A6_WHY),
    ("DO NOT USE: NOT BUILT", "DO NOT USE: NOT BUILT: never use it"),
    ("DO NOT USE: PRODUCER FAULT", "DO NOT USE: PRODUCER FAULT: never use it"),
    ("COMPUTED RIGHT, MEANING NOT YET TESTED",
     "COMPUTED RIGHT, MEANING NOT YET TESTED: a described reading only, never the basis of a claim"),
])
def test_planted_status_not_usable(tmp_path, status, why):
    row = one(tmp_path, status)
    assert (row["usable"], row["why_excluded"], row["status"]) == (False, why, status)


@pytest.mark.parametrize("status, flag", [
    ("PROVEN", None),
    ("PROVEN, READ BY THE RULE", None),
    ("NAME MISLEADS: READ THE RULE", "RULE: "),
    ("NOT YET CHECKED", "CAUTION: "),
    ("READ ONLY THROUGH ITS READER", "CAUTION: "),
])
def test_planted_status_usable_keeps_its_flag(tmp_path, status, flag):
    row = one(tmp_path, status)
    assert row["usable"] is True and row["why_excluded"] is None
    assert row["flag"] is None if flag is None else row["flag"].startswith(flag + status)


def test_planted_no_card_on_the_status_line(tmp_path):
    row = one(tmp_path, "NO_CARD", use_may="NONE: not for analysis")
    assert (row["usable"], row["why_excluded"]) == (False, "NO_CARD")


def test_planted_no_card_on_the_card_line(tmp_path):
    row = one(tmp_path, "PROVEN", card="NO_CARD; producer card x.md", use_may="NONE: not for analysis")
    assert (row["usable"], row["why_excluded"]) == (False, "NO_CARD")


@pytest.mark.parametrize("cells", [
    {"card": "NO_CARD; producer card x.md", "use_may": "CARD_LEVEL: its size, NONE of its sign"},
    {"card": "NO_CARD; producer card x.md", "use_may": ""},
    {"card": "notes/x.yaml", "use_may": "NONE stated"},
    {"meaning": "NO_CARD (zeta from the producer)", "use_may": "NONE: not reviewed"},
])
def test_planted_no_card_needs_both_lines(tmp_path, cells):
    assert one(tmp_path, "PROVEN", **cells)["usable"] is True


def test_planted_stop_comes_before_no_card(tmp_path):
    row = one(tmp_path, "WITHDRAWN (A DROPPED MODEL)", card="NO_CARD; x", use_may="NONE: x", first="20260701")
    assert row["why_excluded"] == A6_WHY


def test_planted_candidate(tmp_path):
    note = "CANDIDATE, not in the nightly build: read with lab3.days.Days(/some/reader, purpose)"
    env = registers(tmp_path, cards2=[card("P.CAND", register_status="CANDIDATE", status_note=note),
                                      card("P.FREE", register_status="IN_FORCE")])
    got = ok("zeta", env=env)
    same(got, recount("zeta", env=env))
    rows = by_code(got)
    assert (rows["P.CAND"]["usable"], rows["P.CAND"]["why_excluded"]) == (False, note)
    assert rows["P.FREE"]["usable"] is True
    assert [r["code"] for r in got.rows] == ["P.FREE", "P.CAND"]


def test_planted_texts_kept_word_for_word(tmp_path):
    odd = "zeta STATUS: STOP: not a flag CARD: x\x0bEMPTY MEANS: y\x85 a  b: c"
    row = one(tmp_path, "PROVEN", meaning=odd, card_name="zeta  with  two spaces: here", unit_text="1: bp")
    assert (row["means"], row["name"], row["unit"]) == (odd, "zeta  with  two spaces: here", "1: bp")
    assert row["usable"] is True


def test_planted_empty_cells_are_null(tmp_path):
    blank = dict.fromkeys(("scope_text", "step", "window", "use_may", "first", "last", "card"), "")
    row = one(tmp_path, "PROVEN", **blank)
    names = ("scope_text", "step", "window", "may_use", "first_day", "last_day", "card", "runs_to", "scope_match")
    assert [row[n] for n in names] == [None] * len(names)
    assert row["usable"] is True


def test_planted_scope_fills_scope_match_only(tmp_path):
    env = registers(tmp_path, cards=[card("P.C", scope_text="coin"), card("P.M", scope_text="market")])
    coin, market = ok("zeta", "coin", env=env), ok("zeta", "market", env=env)
    assert [(r["code"], r["scope_match"]) for r in coin.rows] == [("P.C", True), ("P.M", False)]
    assert [(r["code"], r["scope_match"]) for r in market.rows] == [("P.C", False), ("P.M", True)]


# ---------- planted wrong inputs: refusals ----------

@pytest.mark.parametrize("words, scope, day", [
    ("premium", "coin", "soon"),
    ("premium", "coin", "2026-02-30"),
    ("premium", "coin", ""),
    ("premium", "planet", DAY),
    ("premium", "", DAY),
    ("", "coin", DAY),
    ("   ", "coin", DAY),
])
def test_planted_bad_arguments(words, scope, day):
    refused(find(words, scope, day))


def test_planted_not_under_seal():
    refused(find("premium", sealed=False), "seal")


@pytest.mark.parametrize("name", ["METRICS_V1", "METRICS_V2", "METRIC_TRAPS", "CATALOGS"])
def test_planted_register_missing(tmp_path, name):
    env = registers(tmp_path, cards=[card("P.ONE")])
    gone = str(tmp_path / "gone.tsv")
    env[name] = env[name].split(":")[0] + ":" + gone if name == "CATALOGS" else gone
    refused(find("zeta", env=env), gone)


def test_planted_lookup_ends_not_zero(tmp_path):
    path = lookup(tmp_path, GOOD + ["sys.stderr.write('first line\\nthe last line\\n')", "sys.exit(4)"])
    refused(find("thing", lookup_path=path), "the last line")


def test_planted_lookup_prints_nothing(tmp_path):
    path = lookup(tmp_path, ["sys.stderr.write('odd words\\n')"])
    refused(find("thing", lookup_path=path), "odd words")


def test_planted_lookup_fails_only_for_the_codes(tmp_path):
    path = lookup(tmp_path, GOOD + ["if '--grep' not in sys.argv:", "    sys.stderr.write('code trouble\\n')",
                                    "    sys.exit(1)"])
    assert ok("thing", lookup_path=path).rows[0]["code"] == "L.ONE"
    refused(find("thing", codes=["L.TWO"], lookup_path=path), "code trouble")


@pytest.mark.parametrize("line", ["   COLOUR: red", "   STATUSES: PROVEN", "something else"])
def test_planted_unknown_line(tmp_path, line):
    path = lookup(tmp_path, GOOD + [f"print({line!r})"])
    refused(find("thing", lookup_path=path), line.strip())


def test_planted_lookup_called_once_per_question(tmp_path):
    log = tmp_path / "calls.txt"
    path = lookup(tmp_path, [f"open({str(log)!r}, 'a').write('|'.join(sys.argv[1:]) + '\\n')"] + GOOD)
    ok("the thing", lookup_path=path)
    assert log.read_text() == "--grep|the thing\n"
    ok("the thing", codes=["L.ONE", "L.TWO"], lookup_path=path)
    assert log.read_text().split("\n")[1:] == ["--grep|the thing", "L.ONE|L.TWO", ""]


def test_planted_settings_missing(tmp_path):
    refused(find("premium", settings_dir=tmp_path))


@pytest.mark.parametrize("key", ["lookup_path", "receipt_lib", "last_allowed_day"])
def test_planted_settings_key_missing(key):
    refused(find("premium", **{key: None}), key)


def test_planted_settings_of_two_rows(tmp_path):
    row = home_settings()
    pq.write_table(pa.table({k: pa.array([v, v], pa.string()) for k, v in row.items()}), tmp_path / "settings.parquet")
    refused(find("premium", settings_dir=tmp_path))


# ---------- the cut-off ----------

@pytest.mark.parametrize("day", ["2026-06-01", "2026-12-10", "2027-01-01"])
def test_cutoff_a_later_run_is_refused(day):
    refused(find("premium", day=day))


def test_cutoff_the_last_allowed_day_is_a_setting():
    refused(find("premium", day="2026-04-01", last_allowed_day="2026-03-31"))
    ok("premium", day="2026-03-31", last_allowed_day="2026-03-31")


def test_cutoff_no_answer_reaches_past_the_run():
    got = ok("premium")
    row = by_code(got)["X1.CTXH.S73"]
    assert int(row["last_day"]) > 20260531 and row["runs_to"] == "20260531"
    assert all(int(r["runs_to"]) <= 20260531 for r in got.rows if r["runs_to"])


def test_cutoff_first_and_last_day_at_the_edge(tmp_path):
    env = registers(tmp_path, cards=[card("P.LATE", first="20260601", last="20261001"),
                                     card("P.EDGE", first="20260531", last="20260601"),
                                     card("P.DONE", first="20250910", last="20260531")])
    got = ok("zeta", env=env)
    same(got, recount("zeta", env=env))
    rows = by_code(got)
    assert [r["code"] for r in got.rows] == ["P.EDGE", "P.DONE", "P.LATE"]
    assert rows["P.LATE"]["why_excluded"] == "no day inside the run: FIRST DAY 20260601"
    assert [rows[c]["runs_to"] for c in ("P.EDGE", "P.DONE", "P.LATE")] == ["20260531"] * 3
    assert number(got, "found") == 3 and number(got, "usable") == 2


@pytest.mark.parametrize("first, n", [("20260601", 1), ("20260531", 0)])
def test_cutoff_the_left_out_row(tmp_path, first, n):
    got = ok("zeta", env=registers(tmp_path, cards=[card("P.ONE", first=first)]))
    row = left_out(got)
    assert row["n"] == n and row["text"] == "rule"
    assert re.fullmatch("readings that start after the run last day (2026-05-31|20260531)", row["name"])
    assert row["rule"] == "FIRST DAY is after the run last day"


# ---------- the recount ----------

def test_recount_funding():
    got = ok("funding", "market")
    same(got, recount("funding", "market"))
    assert len(got.rows) > 1


def test_recount_early_run():
    day = "2025-09-10"
    want = recount("open interest", day=day)
    same(ok("open interest", day=day), want)
    assert want[2] > 0, "some readings start on 11 September 2025"


# ---------- rules that always hold ----------

READING = st.fixed_dictionaries({
    "status": st.sampled_from([None, "PROVEN", "NO_CARD", "NOT YET CHECKED", "WITHDRAWN (X)", "DO NOT USE: X",
                               "NAME MISLEADS: X", "COMPUTED RIGHT, MEANING NOT YET TESTED"]),
    "register": st.sampled_from(["IN_FORCE", "CANDIDATE"]),
    "card": st.sampled_from(["", "NO_CARD; x", "notes/x.yaml"]),
    "use_may": st.sampled_from(["", "NONE: not reviewed", "its size"]),
    "scope_text": st.sampled_from(["", "coin", "market", "per coin at minute end"]),
    "first": st.sampled_from(["", "20250910", "20260309", "20260310", "20260531"]),
    "last": st.sampled_from(["", "20260308", "20260309", "20260310", "20261102"]),
    "zeta": st.booleans(),
})
FAST = settings(max_examples=12, deadline=None, database=None, suppress_health_check=list(HealthCheck))


def drawn(folder, readings):
    cards, traps = [], []
    for i, r in enumerate(readings):
        code = f"P.S{i:02d}"
        word = "zeta" if r["zeta"] else "other"
        cells = {k: r[k] for k in ("card", "use_may", "scope_text", "first", "last")}
        cards.append(card(code, card_name=word, meaning="the " + word, register_status=r["register"],
                          status_note="CANDIDATE, not in the nightly build: " + code, **cells))
        if r["status"]:
            traps.append(trap(code, r["status"], name=word))
    return registers(folder, cards2=cards, traps=traps)


@FAST
@given(st.lists(READING, max_size=8), st.sampled_from(["2026-03-09", "2025-09-09", DAY]),
       st.sampled_from(["coin", "market"]), st.lists(st.sampled_from(["P.S00", "P.S03", "NO.SUCH"]), max_size=2))
def test_property_equals_the_print(readings, day, scope, codes):
    with tempfile.TemporaryDirectory() as tmp:
        env = drawn(tmp, readings)
        want = recount("zeta", scope, day, codes, env)
        same(ok("zeta", scope, day, codes, env), want)


@FAST
@given(st.lists(READING, min_size=1, max_size=6))
def test_property_scope_drops_nothing_and_every_exclusion_has_a_reason(readings):
    with tempfile.TemporaryDirectory() as tmp:
        env = drawn(tmp, readings)
        coin, market = ok("zeta", "coin", env=env), ok("zeta", "market", env=env)
    assert [(r["code"], r["usable"]) for r in coin.rows] == [(r["code"], r["usable"]) for r in market.rows]
    for r in coin.rows:
        assert (r["why_excluded"] is None) == r["usable"]
        assert r["why_excluded"] != ""


# ---------- speed, and the real registers ----------

@pytest.mark.parametrize("words", ["premium", "open interest"])
def test_speed_one_word_set(words):
    start = time.perf_counter()
    ok(words)
    assert time.perf_counter() - start < LIMIT_S


@pytest.mark.parametrize("words", ["premium", "open interest", "basis"])
def test_real_registers(words):
    for path in (METRICS_V1, METRICS_V2, METRIC_TRAPS_V3):
        assert os.path.isfile(path)
    got = ok(words)
    same(got, recount(words))
    real = {os.path.realpath(p) for p in (METRICS_V1, METRICS_V2, METRIC_TRAPS_V3)}  # a receipt keeps real paths
    assert real <= {r["path"] for r in got.receipt if r["kind"] == "input"}
