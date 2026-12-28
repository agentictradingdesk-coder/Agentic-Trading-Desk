"""T3 extra tests (tester8, 2026-12-12): the planted faults that survived the first T3 check.

Sources: answers.toml command (argument faults exit 2, all arguments named), output_row (other_parts_same counts
the non-HL parts unchanged after the call, codes are the keys in the lab_days index.json, hl_job empty when no
RESULT line allowed the copy), claims (WAIT names the day and what is missing; 25 and 26 Oct copied with no
RESULT, ruling 2).
"""
import json

import pytest

import test_hl_into_lab_days as T

H = T.hl_into_lab_days
DAY = 20261210


@pytest.fixture
def w(tmp_path):
    return T.World(tmp_path)


# ---------- parse_day and get_args ----------

def test_extra_january_and_leap_century():
    assert H.parse_day("20270115") == 20270115
    assert H.parse_day("20000229") == 20000229
    with pytest.raises(H.ArgFault):
        H.parse_day("21000229")


def test_extra_bad_day_message_names_the_day():
    with pytest.raises(H.ArgFault) as e:
        H.parse_day("20261131")
    assert "20261131" in str(e.value)


@pytest.mark.parametrize("key", ["--cap-bytes", "--floor-bytes"])
def test_extra_cap_and_floor_required(w, key):
    w.day(DAY)
    argv = w.argv([DAY])
    i = argv.index(key)
    del argv[i:i + 2]
    with pytest.raises(SystemExit) as e:
        H.get_args(argv)
    assert e.value.code == 2


def test_extra_receipt_there_message_names_the_day(w):
    w.day(DAY)
    w.out.mkdir()
    (w.out / f"hl_into_lab_days_{DAY}.parquet").write_bytes(b"x")
    with pytest.raises(H.ArgFault) as e:
        H.get_args(w.argv([DAY]))
    assert str(DAY) in str(e.value)


# ---------- run_day ----------

def roots(w):
    return {"results_dir": w.results, "built_dir": w.built, "live_hl": w.live, "lab_days": w.lab}


def test_extra_refused_early_day_counts_other_parts(w):
    w.day(20261024)
    code, rows = H.run_day(20261024, roots(w), T.PARTS, T.CAP, 0)
    assert code == 2
    assert [r["other_parts_same"] for r in rows] == [len(T.OTHER)] * len(T.PARTS)


def test_extra_hl_job_empty_before_result_days(w):
    w.day(20261025, result=None, built=False)
    code, rows = H.run_day(20261025, roots(w), T.PARTS, T.CAP, 0)
    assert code == 0
    assert [r["hl_job"] for r in rows] == [""] * len(T.PARTS)
    assert all(r["verdict"] == "COPIED" for r in rows)


def test_extra_wait_lists_missing_parts_with_comma(w):
    w.day(DAY, parts=T.PARTS[2:])
    code, rows = H.run_day(DAY, roots(w), T.PARTS, T.CAP, 0)
    assert code == 3
    assert f"{T.PARTS[0]},{T.PARTS[1]}" in rows[0]["verdict"]
    assert "XX,XX" not in rows[0]["verdict"]


def test_extra_codes_read_from_lab_copy(w):
    """codes are the keys in the lab_days index.json (output_row): plant a lab copy that differs from live."""
    w.day(DAY)
    real_copy = H.copy_part

    def copy_then_change(src, day_dir, part):
        real_copy(src, day_dir, part)
        (day_dir / part / "index.json").write_text(json.dumps(T.index_doc(part, DAY, 1)))

    vars(H)["copy_part"] = copy_then_change
    try:
        code, rows = H.run_day(DAY, roots(w), T.PARTS, T.CAP, 0)
    finally:
        vars(H)["copy_part"] = real_copy
    assert code == 0
    assert [r["codes"] for r in rows] == [1] * len(T.PARTS)


def test_extra_other_parts_same_counts_after(w):
    """other_parts_same counts the non-HL parts unchanged after the call: change one during the copy."""
    w.day(DAY)
    real_copy = H.copy_part

    def copy_and_touch_other(src, day_dir, part):
        real_copy(src, day_dir, part)
        (day_dir / T.OTHER[0] / "index.json").write_text(json.dumps(T.index_doc(T.OTHER[0], DAY, 5)))

    vars(H)["copy_part"] = copy_and_touch_other
    try:
        code, rows = H.run_day(DAY, roots(w), T.PARTS, T.CAP, 0)
    finally:
        vars(H)["copy_part"] = real_copy
    assert code == 0
    assert [r["other_parts_same"] for r in rows] == [len(T.OTHER) - 1] * len(T.PARTS)
