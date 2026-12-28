"""T3 extra tests: the two lines no T2 test ran (main's --now refusal, the __main__ exit), run in-process."""

import importlib.util
import runpy
import sys
from pathlib import Path

import pytest

BAD_NOW = "2026-12-12 11:00:00"
GOOD_NOW = "2026-12-12T11:00:00Z"


def find_src() -> Path:
    """The tool's src/repair_wait_met.py: the first parent of this test file that holds it (works in mutmut's copy)."""
    for parent in Path(__file__).resolve().parents:
        cand = parent / "src" / "repair_wait_met.py"
        if cand.is_file():
            return cand
    raise FileNotFoundError("src/repair_wait_met.py not found above the tests folder")


def load_tool():
    """Import the tool's module from its file."""
    spec = importlib.util.spec_from_file_location("repair_wait_met_extra", find_src())
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def empty_list(tmp_path: Path) -> Path:
    """A repair list with no item at all."""
    path = tmp_path / "REPAIR_LIST.toml"
    path.write_text("# no items\n", encoding="utf-8")
    return path


def argv(list_path: Path, now: str, root: Path) -> list[str]:
    """The command line for the check."""
    return ["repair_wait_met.py", "check", "--list", str(list_path), "--now", now, "--tools-root", str(root)]


def test_extra_main_bad_now_refused(tmp_path, monkeypatch, capsys):
    """main() with a --now that is not YYYY-MM-DDTHH:MM:SSZ prints REFUSED naming --now and returns 2."""
    mod = load_tool()
    monkeypatch.setattr(sys, "argv", argv(empty_list(tmp_path), BAD_NOW, tmp_path))
    code = mod.main()
    out = capsys.readouterr().out
    assert code == 2
    assert out.startswith("REFUSED: --now ")
    assert BAD_NOW in out
    assert out.count("\n") == 1


def test_extra_main_run_as_script_exits_with_code(tmp_path, monkeypatch, capsys):
    """Run as __main__, the file exits with main()'s code: 0 on an empty list, 2 on a bad --now."""
    root = tmp_path
    monkeypatch.setattr(sys, "argv", argv(empty_list(tmp_path), GOOD_NOW, root))
    with pytest.raises(SystemExit) as ok_exit:
        runpy.run_path(str(find_src()), run_name="__main__")
    assert ok_exit.value.code == 0
    assert capsys.readouterr().out == "ok no item waits for a tool\n"
    monkeypatch.setattr(sys, "argv", argv(empty_list(tmp_path), BAD_NOW, root))
    with pytest.raises(SystemExit) as bad_exit:
        runpy.run_path(str(find_src()), run_name="__main__")
    assert bad_exit.value.code == 2
    assert capsys.readouterr().out.startswith("REFUSED: --now ")
