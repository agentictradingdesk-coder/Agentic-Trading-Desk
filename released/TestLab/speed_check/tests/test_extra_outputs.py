"""T3 extra tests: the output faults of speed_check (exit 3) and its run as a program, in this process."""
import runpy
import sys

import pytest

import speed_check as sc

PLANTED = "import sys\nwith open(sys.argv[2], 'wb') as f:\n    f.write(b'x')\n"


def make_args(tmp):
    prog = tmp / "planted.py"
    prog.write_text(PLANTED)
    paths = []
    for s in (1, 2):
        p = tmp / f"in_{s}.bin"
        p.write_bytes(bytes(s))
        paths.append(str(p))
    out = tmp / "out"
    return ["--run", f"{sys.executable} -B {prog} {{input}} {{output}}", "--inputs", ",".join(paths), "--sizes",
            "1,2", "--full-size", "10", "--limit-s", "1e9", "--out", str(out)], out


def test_receipt_tool_failure_gives_exit_3(tmp_path, monkeypatch, capsys):
    bad = tmp_path / "bad_receipt.py"
    bad.write_text("import sys\nsys.stderr.write('no')\nsys.exit(4)\n")
    monkeypatch.setattr(sc, "RECEIPT_TOOL", str(bad))
    args, out = make_args(tmp_path)
    assert sc.main(args) == 3
    assert "receipt tool exit 4: no" in capsys.readouterr().err
    assert (out / sc.SPEED).exists()


def test_write_failure_gives_exit_3(tmp_path, monkeypatch, capsys):
    def boom(table, path):
        raise OSError("disk full")

    monkeypatch.setattr(sc, "write_parquet", boom)
    args, _ = make_args(tmp_path)
    assert sc.main(args) == 3
    assert "cannot write outputs: disk full" in capsys.readouterr().err


def test_run_as_program_exits_with_main_code(tmp_path, monkeypatch):
    args, out = make_args(tmp_path)
    monkeypatch.setattr(sys, "argv", ["speed_check.py", *args])
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(sc.__file__, run_name="__main__")
    assert stop.value.code == 0
    assert (out / sc.SPEED).exists()
