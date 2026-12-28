"""row_count_print T3 extra tests: the entry line, the words of a refusal, and the small guards (tester7, 2026-12-10)."""
import importlib.util
import runpy
from types import SimpleNamespace

import pytest

import row_count_print as R

PLANTED = "${HOME_DIR}/dev/AI_Trading_Team/ops/scribe/requests/row_count_print/planted/PLANTED_MINUTES.parquet"


def test_x_entry_point(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    """The file run as a program: the arguments come from sys.argv and the exit code is main's."""
    monkeypatch.setattr("sys.argv", ["other_name", "--table", PLANTED, "--column", "judged", "--print"])
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(R.__file__, run_name="__main__")
    assert stop.value.code == 0
    assert capsys.readouterr().out == "NOT_JUDGED:NO_CUTS\t3\nOK\t7\nTOTAL\t10\n"


def test_x_main_without_argv_reads_sys_argv(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    monkeypatch.setattr("sys.argv", ["other_name", "--table", PLANTED, "--column", "judged", "--print"])
    assert R.main() == 0
    assert capsys.readouterr().out == "NOT_JUDGED:NO_CUTS\t3\nOK\t7\nTOTAL\t10\n"


def test_x_main_with_argv_ignores_sys_argv(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    monkeypatch.setattr("sys.argv", ["other_name", "--bogus"])
    assert R.main(["--table", PLANTED, "--column", "judged", "--print"]) == 0
    assert capsys.readouterr().out.endswith("TOTAL\t10\n")


def test_x_refusal_words(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    monkeypatch.setattr("sys.argv", ["other_name"])
    with pytest.raises(SystemExit) as stop:
        R.main(["--table", PLANTED, "--column", "coin"])
    assert stop.value.code == 2
    err = capsys.readouterr().err
    assert err.startswith("usage: row_count_print ")
    assert err.endswith("row_count_print: error: give at least one of --print and --out\n")


@pytest.mark.parametrize("missing", ["--table", "--column"])
def test_x_required_argument_is_named(missing: str, capsys: pytest.CaptureFixture) -> None:
    given = {"--table": PLANTED, "--column": "coin"}
    del given[missing]
    with pytest.raises(SystemExit) as stop:
        R.main(["--print", *[word for pair in given.items() for word in pair]])
    assert stop.value.code == 2
    assert f"the following arguments are required: {missing}\n" in capsys.readouterr().err


@pytest.mark.parametrize("n_rows", [[], [1, 2]])
def test_x_unequal_lengths_are_never_printed(n_rows: list[int]) -> None:
    with pytest.raises(ValueError):
        R.count_lines(["a"], n_rows, 1)


def test_x_released_module_keeps_its_name() -> None:
    released = R.load_row_count()
    assert released.__name__ == "row_count"
    assert str(released.__file__).endswith("ROW_COUNT_V1_0/src/row_count.py")


@pytest.mark.parametrize("spec", [None, SimpleNamespace(loader=None)])
def test_x_no_loader_stops_at_once(monkeypatch: pytest.MonkeyPatch, spec: object) -> None:
    monkeypatch.setattr(importlib.util, "spec_from_file_location", lambda *args, **kwargs: spec)
    with pytest.raises(AssertionError):
        R.load_row_count()


def test_x_exit_code_of_the_released_tool_is_the_exit(monkeypatch: pytest.MonkeyPatch,
                                                      capsys: pytest.CaptureFixture) -> None:
    """With --out, any other exit than 0 of V1_0 ends the run; the arguments reach V1_0 as given."""
    seen: list[list[str]] = []

    def fake_main(argv: list[str]) -> int:
        seen.append(argv)
        return 1

    monkeypatch.setattr(R, "load_row_count", lambda: SimpleNamespace(main=fake_main))
    assert R.main(["--table", "t", "--column", "c", "--out", "o", "--print"]) == 1
    assert seen == [["--table", "t", "--column", "c", "--out", "o"]]
    assert capsys.readouterr().out == ""
