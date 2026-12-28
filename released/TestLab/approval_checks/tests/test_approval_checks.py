"""approval_checks: clocks, late and cliff, the call and the receipt. Tests before the code (T2); claims C1 to C7, C13 to C18.

Planted tables; each expected value is worked out in the test or by the recount in helpers_ac.py.
"""
import random
import tempfile
import time
from pathlib import Path

import helpers_ac as H
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

A1, A2 = "a first half", "a second half"
T1, T2 = "third first half", "third second half"
LATE_LINES = [f"{d} s {h} half" for d in (3, 9, 30, 60) for h in ("first", "second")] + ["60 s share"]
GOOD_LATE = {0: (4, 4), 3: (4, 4), 9: (3, 3), 30: (3, 3), 60: (2, 2)}
GOOD_CLIFF = {0: (3, 3), -1: (2.5, 2.5), 1: (2.5, 2.5)}
COUNTS = {0: 100, -1: 95, 1: 105}
TINY = 2.0 ** -20


@pytest.fixture
def lab(tmp_path):
    return H.Lab(tmp_path)


# ---------- clocks (C1 to C4, C7) ----------

def test_known_c2_example_1(lab):
    said = lab.check("clocks", H.example_1())
    lab.is_pass(said, "clocks")
    assert said.number("mean of the 11 clocks") == pytest.approx(2.1, abs=1e-6)
    assert said.number("to report: the mean of the 12 clocks") == pytest.approx(2.175, abs=1e-6)
    got = lab.rows("clocks")
    assert list(got) == [A1, A2, "b", "c"]
    for line, value, limit in ((A1, 2.4, 0.0), (A2, 1.8, 0.0), ("b", 11.0, 9.0), ("c", 0.7, 0.6666666667)):
        assert got[line]["value"] == pytest.approx(value, abs=1e-9)
        assert got[line]["limit"] == pytest.approx(limit, abs=1e-12)
    for line in got:
        assert [x for x in said.lines if x.startswith(line + ": ") and "(limit " in x and x.endswith(" PASS")], said


def test_planted_c2_example_2_one_old_reading(lab):
    rows = H.example_1()
    rows[57] = {**rows[57], "oldest_reading_s": 31.0, "oldest_reading": "funding_x"}
    said = lab.check("clocks", rows)
    lab.cannot_tell(said, "clocks", "funding_x", "31", "AAA", str(rows[57]["t"]))
    assert list(lab.rows("clocks")) == [A1, A2, "b", "c"]
    assert "to report" not in said.out and "mean of the 11" not in said.out


@pytest.mark.parametrize("half", [0, 1])
@pytest.mark.parametrize(("extra", "ok"), [(0.0, False), (TINY, True), (-TINY, False)])
def test_known_c7_line_a_at_zero(lab, half, extra, ok):
    """Five clocks pay +1, five pay -1, one pays the rest: the mean of the 11 is extra / 11 in that half."""
    pays = {0: (3.0, 3.0)}
    for i, c in enumerate(H.OTHERS):
        both = [2.5, 2.5]
        both[half] = 1.0 if i < 5 else -1.0 if i < 10 else extra
        pays[c] = tuple(both)
    lab.check("clocks", H.clock_rows(pays))
    got = lab.rows("clocks")
    assert got[(A1, A2)[half]]["result"] == ("PASS" if ok else "FAIL")
    assert got[(A1, A2)[half]]["value"] == pytest.approx(extra / 11, abs=1e-12)
    assert got[(A2, A1)[half]]["result"] == "PASS"


@pytest.mark.parametrize(("over", "bad", "ok"), [(10, -0.5, True), (9, -0.5, True), (8, -0.5, False), (9, 0.0, True),
                                                 (8, 0.0, False)])
def test_known_c7_line_b_nine_of_eleven(lab, over, bad, ok):
    pays = {0: (3.0, 3.0), **{c: ((5.0, 5.0) if i < over else (bad, bad)) for i, c in enumerate(H.OTHERS)}}
    said = lab.check("clocks", H.clock_rows(pays))
    assert lab.rows("clocks")["b"]["value"] == over
    if ok:
        lab.is_pass(said, "clocks")
    else:
        lab.is_fail(said, "clocks", "b")


@pytest.mark.parametrize(("other", "ok"), [(2.0, True), (2.0 + 1e-6, True), (2.0 - 1e-6, False)])
def test_known_c7_line_c_two_thirds(lab, other, ok):
    said = lab.check("clocks", H.flat(3.0, other))
    if ok:
        lab.is_pass(said, "clocks")
    else:
        lab.is_fail(said, "clocks", "c")


@pytest.mark.parametrize("zero", [0.0, -1.0])
def test_known_c7_clock_0_pays_nothing(lab, zero):
    said = lab.check("clocks", H.flat(zero, 2.0))
    lab.is_fail(said, "clocks", "c")
    assert lab.rows("clocks")["c"]["value"] is None


def test_known_c1_a_mean_of_means_not_of_rows(lab):
    """Clock 5 pays -8 on nine rows a half, the ten others 1 on one row: the mean of means is 2 / 11, above zero."""
    rows = H.clock_rows({5: (-8.0, -8.0)}, 9) + H.clock_rows({c: (1.0, 1.0) for c in H.OTHERS[1:]}, 1)
    said = lab.check("clocks", rows + H.clock_rows({0: (0.2, 0.2)}, 1))
    lab.is_pass(said, "clocks")
    assert lab.rows("clocks")[A1]["value"] == pytest.approx(2 / 11)


def test_known_c1_the_days_of_b_are_all_days(lab):
    """Three clocks lose in the first half and win over all days: b counts them."""
    pays = {0: (1.0, 1.0), **{c: ((-1.0, 3.0) if i < 3 else (1.0, 1.0)) for i, c in enumerate(H.OTHERS)}}
    said = lab.check("clocks", H.clock_rows(pays))
    lab.is_pass(said, "clocks")
    assert lab.rows("clocks")["b"]["value"] == 11


def test_known_c1_the_half_day_is_in_the_first_half(lab):
    pays = {0: (1.0, 1.0), **{c: (2.0, -0.5) for c in H.OTHERS}}
    said = lab.check("clocks", H.clock_rows(pays, days=("2026-02-02", "2026-02-03")))
    lab.is_fail(said, "clocks", A2)
    assert lab.rows("clocks")[A1]["value"] == pytest.approx(2.0)


@pytest.mark.parametrize(("age", "ok"), [(5.0, True), (4.999, True), (5.001, False), (None, False), (float("nan"), False)])
def test_planted_c3_age_of_a_reading(lab, age, ok):
    rows = H.example_1(1)
    rows[-1] = {**rows[-1], "oldest_reading_s": age, "oldest_reading": "slow_one"}
    said = lab.check("clocks", rows)
    if ok:
        lab.is_pass(said, "clocks")
    else:
        lab.cannot_tell(said, "clocks", "slow_one")


@pytest.mark.parametrize("clock", H.CLOCKS)
def test_planted_c3_a_clock_missing(lab, clock):
    lab.cannot_tell(lab.check("clocks", [r for r in H.example_1(1) if r["clock"] != clock]), "clocks", str(clock))


@pytest.mark.parametrize("clock", [0, 35])
@pytest.mark.parametrize("day", [H.D1, H.D2])
def test_planted_c3_a_half_of_a_clock_with_no_row(lab, clock, day):
    rows = [r for r in H.example_1(1) if (r["clock"], r["day"]) != (clock, day)]
    lab.cannot_tell(lab.check("clocks", rows), "clocks", str(clock))


@pytest.mark.parametrize("r", [None, float("nan")])
def test_planted_c3_an_empty_r(lab, r):
    rows = H.example_1(2)
    rows[5] = {**rows[5], "r": r}
    lab.cannot_tell(lab.check("clocks", rows), "clocks")


def test_planted_c13_cannot_tell_is_said_before_fail(lab):
    rows = H.flat(3.0, -1.0)
    rows[0] = {**rows[0], "oldest_reading_s": 9.0}
    lab.cannot_tell(lab.check("clocks", rows), "clocks")


@pytest.mark.parametrize(("pays", "fails"), [
    ({1: (1, 1), 2: (-9, -9), 3: (1 + TINY, 1 + TINY)}, []),
    ({1: (1, 1), 2: (0, 0), 3: (1, 2)}, [T1]),
    ({1: (1, 1), 2: (0, 0), 3: (2, 1)}, [T2]),
    ({1: (1, 1), 2: (9, 9), 3: (0.5, 0.5)}, [T1, T2]),
    ({1: (-3, -3), 2: (0, 0), 3: (-2, -2)}, [])])
def test_known_c4_concept_form(lab, pays, fails):
    said = lab.check("clocks", H.third_rows(pays))
    got = lab.rows("clocks")
    assert list(got) == [T1, T2]
    for line, half in ((T1, 0), (T2, 1)):
        assert got[line]["value"] == pytest.approx(pays[3][half] - pays[1][half], abs=1e-9)
    if fails:
        lab.is_fail(said, "clocks", *fails)
    else:
        lab.is_pass(said, "clocks")


def test_known_c4_concept_form_takes_clock_0_and_means_of_means(lab):
    """Third 3 pays 1 more than third 1 at eleven clocks and 23 less at clock 0: 11 - 23 = -12, a mean of -1. Rows: 9 and 1."""
    rows = [{**r, "r": -22.0 if r["clock"] == 0 and r["third"] == 3 else r["r"]}
            for r in H.third_rows({1: (1, 1), 2: (1, 1), 3: (2, 2)})]
    extra = [{**r, "t": r["t"] + 3000 + 60 * i} for i in range(8) for r in rows if r["clock"] == 5 and r["third"] == 3]
    said = lab.check("clocks", rows + extra)
    lab.is_fail(said, "clocks", T1, T2)
    assert lab.rows("clocks")[T1]["value"] == pytest.approx(-1.0)


@pytest.mark.parametrize("third", [1, 2, 3])
def test_planted_c4_a_third_with_no_row(lab, third):
    rows = [r for r in H.third_rows({1: (1, 1), 2: (1, 1), 3: (2, 2)})
            if (r["third"], r["clock"], r["day"]) != (third, 20, H.D2)]
    said = lab.check("clocks", rows)
    lab.cannot_tell(said, "clocks", "20")
    assert list(lab.rows("clocks")) == [T1, T2]


@pytest.mark.parametrize("what", ["age", "clock"])
def test_planted_c4_ages_and_clocks_as_before(lab, what):
    rows = H.third_rows({1: (1, 1), 2: (1, 1), 3: (2, 2)})
    if what == "age":
        rows[3] = {**rows[3], "oldest_reading_s": 6.0}
    else:
        rows = [r for r in rows if r["clock"] != 55]
    lab.cannot_tell(lab.check("clocks", rows), "clocks")


# ---------- late (C5, C7) ----------

def test_known_c5_late_passes(lab):
    said = lab.check("late", H.late_rows(GOOD_LATE))
    lab.is_pass(said, "late")
    got = lab.rows("late")
    assert list(got) == LATE_LINES
    assert got["60 s share"]["value"] == pytest.approx(0.5) and got["60 s share"]["limit"] == 0.5
    assert got["9 s first half"]["value"] == pytest.approx(3.0) and got["9 s first half"]["limit"] == 0.0


@pytest.mark.parametrize("delay", [3, 9, 30, 60])
@pytest.mark.parametrize("half", [0, 1])
@pytest.mark.parametrize(("r", "ok"), [(0.0, False), (TINY, True), (-TINY, False)])
def test_known_c7_late_each_delay_above_zero(lab, delay, half, r, ok):
    both = [9.0, 9.0]
    both[half] = r
    said = lab.check("late", H.late_rows({**GOOD_LATE, delay: tuple(both)}))
    if ok:
        lab.is_pass(said, "late")
    else:
        lab.is_fail(said, "late", f"{delay} s {('first', 'second')[half]} half")


@pytest.mark.parametrize(("r", "ok"), [(2.0, True), (2.0 + 1e-6, True), (2.0 - 1e-6, False)])
def test_known_c7_late_half_is_left(lab, r, ok):
    said = lab.check("late", H.late_rows({**GOOD_LATE, 60: (r, r)}))
    if ok:
        lab.is_pass(said, "late")
    else:
        lab.is_fail(said, "late", "60 s share")


@pytest.mark.parametrize("zero", [0, -2])
def test_known_c7_late_delay_0_pays_nothing(lab, zero):
    said = lab.check("late", H.late_rows({**GOOD_LATE, 0: (zero, zero)}))
    lab.is_fail(said, "late", "60 s share")
    assert lab.rows("late")["60 s share"]["value"] is None


@pytest.mark.parametrize("delay", H.DELAYS)
def test_planted_c5_a_delay_missing(lab, delay):
    lab.cannot_tell(lab.check("late", [r for r in H.late_rows(GOOD_LATE) if r["delay"] != delay]), "late", str(delay))


@pytest.mark.parametrize("how", ["fewer", "other", "more", "coin"])
def test_planted_c5_other_moments_than_delay_0(lab, how):
    rows = H.late_rows(GOOD_LATE)
    spot = next(i for i, r in enumerate(rows) if r["delay"] == 30)
    if how == "fewer":
        del rows[spot]
    elif how == "more":
        rows.append({**rows[spot], "t": rows[spot]["t"] + 1})
    elif how == "coin":
        rows[spot] = {**rows[spot], "coin": "BBB"}
    else:
        rows[spot] = {**rows[spot], "t": rows[spot]["t"] + 1}
    lab.cannot_tell(lab.check("late", rows), "late", "30")


@pytest.mark.parametrize("day", [H.D1, H.D2])
def test_planted_c5_a_half_with_no_row(lab, day):
    lab.cannot_tell(lab.check("late", [r for r in H.late_rows(GOOD_LATE) if r["day"] != day]), "late")


def test_planted_c5_an_empty_r(lab):
    rows = H.late_rows(GOOD_LATE)
    rows[0] = {**rows[0], "r": None}
    lab.cannot_tell(lab.check("late", rows), "late")


# ---------- cliff (C6, C7) ----------

def cliff(counts=None, pays=None, cut="size"):
    return H.cliff_rows({**GOOD_CLIFF, **(pays or {})}, counts or COUNTS, cut)


def test_known_c6_cliff_passes_each_cut_its_own_lines(lab):
    said = lab.check("cliff", cliff() + cliff(cut="dial"))
    lab.is_pass(said, "cliff")
    want = {f"{c} {s} {w}" for c in ("size", "dial") for s in (-1, 1) for w in ("first half", "second half", "share")}
    assert set(lab.rows("cliff")) == want
    assert lab.rows("cliff")["dial -1 share"]["value"] == pytest.approx(2.5 / 3)
    assert lab.rows("cliff")["dial -1 share"]["limit"] == pytest.approx(0.6666666667)


@pytest.mark.parametrize("step", [-1, 1])
@pytest.mark.parametrize("half", [0, 1])
@pytest.mark.parametrize(("r", "ok"), [(0.0, False), (TINY, True), (-TINY, False)])
def test_known_c7_cliff_above_zero(lab, step, half, r, ok):
    both = [9.0, 9.0]
    both[half] = r
    said = lab.check("cliff", cliff(pays={step: tuple(both)}) + cliff(cut="dial"))
    if ok:
        lab.is_pass(said, "cliff")
    else:
        lab.is_fail(said, "cliff", f"size {step} {('first', 'second')[half]} half")


@pytest.mark.parametrize("step", [-1, 1])
@pytest.mark.parametrize(("r", "ok"), [(2.0, True), (2.0 + 1e-6, True), (2.0 - 1e-6, False)])
def test_known_c7_cliff_two_thirds(lab, step, r, ok):
    said = lab.check("cliff", cliff(pays={step: (r, r)}))
    if ok:
        lab.is_pass(said, "cliff")
    else:
        lab.is_fail(said, "cliff", f"size {step} share")


@pytest.mark.parametrize("zero", [0.0, -3.0])
def test_known_c7_cliff_step_0_pays_nothing(lab, zero):
    said = lab.check("cliff", cliff(pays={0: (zero, zero)}))
    lab.is_fail(said, "cliff", "size -1 share", "size 1 share")
    assert lab.rows("cliff")["size 1 share"]["value"] is None


@pytest.mark.parametrize(("less", "zero", "more", "ok"), [
    (95, 100, 105, True), (94, 100, 104, True), (96, 100, 106, True), (105, 100, 95, True),
    (93, 100, 105, False), (97, 100, 105, False), (95, 100, 107, False), (95, 100, 103, False),
    (95, 100, 95, False), (105, 100, 106, False), (86, 90, 95, True), (85, 90, 94, True), (87, 90, 95, False),
    (84, 90, 95, False), (85, 90, 96, False)])
def test_known_c6_one_step_is_a_twentieth_give_or_take_one(lab, less, zero, more, ok):
    """90 moments: a step is 4.5, so 3.5 to 5.5 away counts: 4 or 5."""
    said = lab.check("cliff", cliff({-1: less, 0: zero, 1: more}))
    if ok:
        lab.is_pass(said, "cliff")
    else:
        lab.cannot_tell(said, "cliff", "size")


@pytest.mark.parametrize("step", [-1, 0, 1])
def test_planted_c6_a_step_missing(lab, step):
    rows = [r for r in cliff() if r["step"] != step] + cliff(cut="dial")
    lab.cannot_tell(lab.check("cliff", rows), "cliff", "size")


def test_planted_c6_a_half_with_no_row(lab):
    rows = [{**r, "day": H.D1} if r["step"] == 1 else r for r in cliff()]
    lab.cannot_tell(lab.check("cliff", rows), "cliff")


def test_planted_c6_an_empty_r(lab):
    rows = cliff()
    rows[-1] = {**rows[-1], "r": float("nan")}
    lab.cannot_tell(lab.check("cliff", rows), "cliff")


# ---------- the settings hold every limit (C16) ----------

@pytest.mark.parametrize(("check", "rows", "change", "was", "then"), [
    ("clocks", [{**r, "oldest_reading_s": 31.0} for r in H.example_1(1)], {"AGE_MAX_S": "31"}, "CANNOT", "PASS"),
    ("clocks", H.example_1(1), {"SHARE_CLOCKS": "0.71"}, "PASS", "FAIL"),
    ("clocks", H.clock_rows({0: (1, 1), 5: (-1, -1), **{c: (2, 2) for c in H.OTHERS[1:]}}), {"CLOCKS_OVER_ZERO": "11"},
     "PASS", "FAIL"),
    ("clocks", H.example_1(1), {"HALF_DAY": "2026-03-10"}, "PASS", "CANNOT"),
    ("late", H.late_rows(GOOD_LATE), {"SHARE_LATE": "0.51"}, "PASS", "FAIL"),
    ("cliff", cliff(), {"SHARE_CLIFF": "0.9"}, "PASS", "FAIL"),
    ("cliff", cliff(), {"CLIFF_STEP": "0.1"}, "PASS", "CANNOT")])
def test_known_c16_every_limit_from_the_settings(lab, check, rows, change, was, then):
    assert lab.check(check, rows).last.startswith(was)
    lab.set(**change)
    assert lab.check(check, rows).last.startswith(then)


def test_known_c16_the_input_is_not_changed(lab):
    path = lab.table("clocks", H.example_1())
    before = {**H.prints(lab.in_), **H.prints(lab.settings)}
    H.call("clocks", "--table", path, "--out", lab.out, "--settings", lab.settings)
    assert (lab.out / "approval_clocks_1.parquet").is_file()
    assert {**H.prints(lab.in_), **H.prints(lab.settings)} == before


# ---------- the receipt and its stamp (C14) ----------

def test_known_c14_never_over_and_stamped(lab):
    table = lab.table("late", H.late_rows(GOOD_LATE))
    for k in (1, 2, 3):
        said = H.call("late", "--table", table, "--out", lab.out, "--settings", lab.settings)
        lab.is_pass(said, "late", k)
    first = (lab.out / "approval_late_1.parquet").read_bytes()
    lab.check("clocks", H.example_1())
    assert (lab.out / "approval_clocks_1.parquet").is_file()
    assert (lab.out / "approval_late_1.parquet").read_bytes() == first
    stamps = sorted((lab.out / "provenance").glob("*.parquet"))
    assert len(stamps) == 4
    rows = []
    for p in stamps:
        with pq.ParquetFile(p) as f:
            rows += f.read().to_pylist()
    mine = [r for r in rows if r["output_path"] == str((lab.out / "approval_late_2.parquet").resolve())]
    assert {r["input_path"] for r in mine} >= {str(table.resolve()), str((lab.settings / "settings.parquet").resolve())}
    assert {Path(r["program_path"]).name for r in mine} == {"approval_checks.py"}


def test_known_c14_a_gap_in_k_is_not_written_over(lab):
    lab.out.mkdir()
    (lab.out / "approval_late_1.parquet").write_bytes(b"mine")
    lab.is_pass(lab.check("late", H.late_rows(GOOD_LATE)), "late", 2)
    assert (lab.out / "approval_late_1.parquet").read_bytes() == b"mine"


def test_known_c14_same_input_same_answer(lab):
    one, two = lab.check("cliff", cliff()), lab.check("cliff", cliff())
    assert one.out == two.out and one.code == two.code
    assert lab.rows("cliff", 1) == lab.rows("cliff", 2)


def test_known_c13_the_whole_command(lab):
    said = lab.check("clocks", H.example_1(), how=H.run)
    lab.is_pass(said, "clocks")
    bad = lab.check("late", H.late_rows({**GOOD_LATE, 3: (-1, 1)}), how=H.run)
    lab.is_fail(bad, "late", "3 s first half")
    assert H.run("nothing", "--out", lab.out).code == 2


def test_planted_c13_out_that_cannot_be_made_is_a_fault(lab):
    H.put(lab.root / "a_file", "x")
    table = lab.table("late", H.late_rows(GOOD_LATE))
    said = H.call("late", "--table", table, "--out", lab.root / "a_file" / "out", "--settings", lab.settings)
    assert said.code == 3 and said.err.strip(), said
    assert "PASS" not in said.out


def test_planted_c14_a_stamp_that_fails_leaves_nothing(lab):
    planted = lab.root / "prov"
    text = (Path(H.PROVENANCE) / "provenance.py").read_text(encoding="utf-8")
    start = "    if not str(version).strip()"
    assert start in text
    H.put(planted / "provenance.py", text.replace(start, "    raise OSError('no stamp')\n" + start))
    lab.set(PROVENANCE_PATH=str(planted))
    said = lab.check("late", H.late_rows(GOOD_LATE), how=H.run)
    assert said.code == 3 and said.err.strip(), said
    assert "PASS" not in said.out
    lab.nothing()


# ---------- refused calls (C15) ----------

BAD_CALLS = {
    "no check": [],
    "unknown check": ["clock", "--table", "T", "--out", "O"],
    "no table": ["clocks", "--out", "O"],
    "no out": ["clocks", "--table", "T"],
    "option of later": ["clocks", "--table", "T", "--out", "O", "--rule", "T"],
    "table given to later": ["later", "--table", "T", "--picks", "T", "--rule", "T", "--bases", "IN", "--out", "O"],
    "later with no rule": ["later", "--picks", "T", "--bases", "IN", "--out", "O"],
    "later with no picks": ["later", "--rule", "T", "--bases", "IN", "--out", "O"],
    "later with no bases": ["later", "--picks", "T", "--rule", "T", "--out", "O"],
    "unknown option": ["clocks", "--table", "T", "--out", "O", "--force"],
    "no such table": ["clocks", "--table", "NONE", "--out", "O"],
}


@pytest.mark.parametrize("name", BAD_CALLS)
def test_planted_c15_a_bad_call(lab, name):
    put = {"T": lab.table("clocks", H.example_1(1)), "IN": lab.in_, "O": lab.out, "NONE": lab.in_ / "none.parquet"}
    lab.is_refused(H.call(*[put.get(x, x) for x in BAD_CALLS[name]], "--settings", lab.settings))


ALL_KEYS = [*H.KEYS, "READER_PATH"]


@pytest.mark.parametrize("key", ALL_KEYS)
def test_planted_c15_a_settings_key_missing(lab, key):
    lab.set(**{key: None})
    lab.is_refused(lab.check("clocks", H.example_1(1)))


@pytest.mark.parametrize("change", [{"SEED": "x"}, {"AGE_MAX_S": "x"}, {"SHARE_CLOCKS": ""}, {"HALF_DAY": "soon"},
                                    {"CHILDREN": "many"}, {"READER_PATH": "/no/such/reader.py"},
                                    {"PROVENANCE_PATH": "/no/such/folder"}])
def test_planted_c15_a_settings_value_that_cannot_be_read(lab, change):
    lab.set(**change)
    lab.is_refused(lab.check("clocks", H.example_1(1)))


def test_planted_c15_no_settings(lab):
    table = lab.table("clocks", H.example_1(1))
    lab.is_refused(H.call("clocks", "--table", table, "--out", lab.out, "--settings", lab.root / "none"))


GOOD_ROWS = {"clocks": H.example_1(1), "late": H.late_rows(GOOD_LATE), "cliff": cliff()}
SCHEMAS = {"clocks": H.CLOCK_SCHEMA, "late": H.LATE_SCHEMA, "cliff": H.CLIFF_SCHEMA}


@pytest.mark.parametrize(("check", "column"), [(c, n) for c, s in SCHEMAS.items() for n in s.names])
def test_planted_c15_a_column_missing(lab, check, column):
    schema = SCHEMAS[check]
    short = schema.remove(schema.get_field_index(column))
    rows = [{k: v for k, v in r.items() if k != column} for r in GOOD_ROWS[check]]
    table = lab.table(check, rows, short)
    lab.is_refused(H.call(check, "--table", table, "--out", lab.out, "--settings", lab.settings))


@pytest.mark.parametrize(("check", "change"), [
    ("clocks", {"clock": 7}), ("clocks", {"clock": 60}), ("late", {"delay": 5}), ("cliff", {"step": 2}),
    ("clocks", {"day": "2026-06-01"}), ("late", {"t": H.JUNE}), ("cliff", {"t": H.JUNE + 5}), ("clocks", {"t": H.JUNE}),
    ("late", {"day": "2026-07-01"}), ("cliff", {"day": "2026-06-01"})])
def test_planted_c15_a_row_not_allowed(lab, check, change):
    rows = list(GOOD_ROWS[check])
    rows[-1] = {**rows[-1], **change}
    lab.is_refused(lab.check(check, rows))


def test_planted_c15_a_third_not_listed(lab):
    rows = H.third_rows({1: (1, 1), 2: (1, 1), 3: (2, 2)})
    rows[0] = {**rows[0], "third": 4}
    lab.is_refused(lab.check("clocks", rows))


@pytest.mark.parametrize("check", list(GOOD_ROWS))
def test_planted_c15_two_rows_of_one_key(lab, check):
    rows = GOOD_ROWS[check]
    lab.is_refused(lab.check(check, [*rows, {**rows[0], "r": 1.0}]))


def test_cutoff_c15_the_last_second_before_june_is_read(lab):
    """31 May 2026 23:59:59 is taken, 1 June 00:00:00 is refused (R12)."""
    rows = H.late_rows(GOOD_LATE, 1)
    last = [{**r, "t": H.JUNE - 1, "day": "2026-05-31"} if r["day"] == H.D2 else r for r in rows]
    lab.is_pass(lab.check("late", last), "late")


# ---------- properties and the recount ----------

RANDOM = settings(max_examples=40, deadline=None, derandomize=True, suppress_health_check=[HealthCheck.too_slow])


@st.composite
def made_clocks(draw):
    """A random clocks table: 1 to 3 rows a clock and half."""
    rng = random.Random(draw(st.integers(0, 10**6)))
    lift = draw(st.sampled_from([-1.0, 0.0, 0.3, 1.5]))
    out = []
    for c in H.CLOCKS:
        for day in (H.D1, "2026-02-02", "2026-02-03"):
            for i in range(rng.randint(1, 3)):
                out.append({"clock": c, "coin": rng.choice(["AAA", "BBB"]), "t": H.day_s(day) + 60 * i + c, "day": day,
                            "r": rng.gauss(lift, 1.0), "oldest_reading_s": rng.uniform(0, 5), "oldest_reading": "x"})
    rng.shuffle(out)
    return out


@RANDOM
@given(made_clocks())
def test_recount_c1_clocks(rows):
    with tempfile.TemporaryDirectory() as folder:
        lab = H.Lab(Path(folder))
        said = lab.check("clocks", rows)
        want, eleven, twelve = H.recount_clocks(rows)
        H.same_lines(lab.rows("clocks"), want)
        assert said.number("mean of the 11 clocks") == pytest.approx(eleven, abs=1e-3)
        assert said.number("to report: the mean of the 12 clocks") == pytest.approx(twelve, abs=1e-3)
        fails = [n for n, (_, r) in want.items() if r == "FAIL"]
        if fails:
            lab.is_fail(said, "clocks", *fails)
        else:
            lab.is_pass(said, "clocks")


@RANDOM
@given(st.integers(0, 10**6), st.sampled_from([-0.5, 0.2, 1.0]))
def test_recount_c5_late(seed, lift):
    rng = random.Random(seed)
    spots = [(rng.choice(["AAA", "BBB"]), H.day_s(d) + 60 * i, d) for d in (H.D1, "2026-02-03") for i in range(4)]
    rows = [{"delay": d, "coin": c, "t": t, "day": day, "r": rng.gauss(lift, 0.6)} for d in H.DELAYS for c, t, day in spots]
    rng.shuffle(rows)
    with tempfile.TemporaryDirectory() as folder:
        lab = H.Lab(Path(folder))
        said = lab.check("late", rows)
        want = H.recount_late(rows)
        H.same_lines(lab.rows("late"), want)
        assert said.code == (1 if "FAIL" in {r for _, r in want.values()} else 0)


@RANDOM
@given(st.integers(0, 10**6), st.sampled_from([-0.5, 0.2, 1.0]))
def test_recount_c6_cliff(seed, lift):
    rng = random.Random(seed)
    rows = []
    for cut in ("size", "dial", "two words"):
        for step, n in ((0, 40), (-1, rng.choice([37, 38, 39])), (1, rng.choice([41, 42, 43]))):
            for i in range(n):
                day = H.D1 if i % 3 else H.D2
                rows.append({"cut": cut, "step": step, "coin": "AAA", "t": H.day_s(day) + i, "day": day,
                             "r": rng.gauss(lift, 1.0)})
    rng.shuffle(rows)
    with tempfile.TemporaryDirectory() as folder:
        lab = H.Lab(Path(folder))
        said = lab.check("cliff", rows)
        want = H.recount_cliff(rows)
        H.same_lines(lab.rows("cliff"), want)
        assert said.code == (1 if "FAIL" in {r for _, r in want.values()} else 0)


@RANDOM
@given(made_clocks(), st.sampled_from([0.25, 4.0]))
def test_property_c1_the_unit_of_r_does_not_change_the_answer(rows, scale):
    """Every r times a positive number: the same results, line by line; and the order of the rows says nothing."""
    with tempfile.TemporaryDirectory() as one, tempfile.TemporaryDirectory() as two:
        first, second = H.Lab(Path(one)), H.Lab(Path(two))
        a = first.check("clocks", rows)
        b = second.check("clocks", [{**r, "r": r["r"] * scale} for r in reversed(rows)])
        assert (a.code, a.last) == (b.code, b.last)
        assert first.results("clocks") == second.results("clocks")


# ---------- speed (C18, N1) ----------

@pytest.mark.parametrize("check", ["clocks", "late", "cliff"])
def test_speed_c18_a_table_check_under_two_seconds(lab, check):
    """The whole command, 300 trades a clock, delay or step; the best of three (other work runs on the Mac too)."""
    rows = {"clocks": lambda: H.example_1(150), "late": lambda: H.late_rows(GOOD_LATE, 150),
            "cliff": lambda: cliff({0: 300, -1: 285, 1: 315})}[check]()
    took = []
    for _ in range(3):
        start = time.perf_counter()
        said = lab.check(check, rows, how=H.run)
        took.append(time.perf_counter() - start)
        assert said.code == 0, said
    assert min(took) < 2.0, took
