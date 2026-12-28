"""T3 extra tests: each one kills a planted fault that survived the T2 tests (named in its docstring).

They run the tool in-process (import repair_wait_met) on planted tools roots in tmp_path, with names not in the examples.
"""

import importlib
import sys

import pytest

NOW = "2026-12-11T10:15:00Z"
PASSED_LINE = "Step list: flow_two.toml. All steps passed: the tool may be used."


def _run(monkeypatch, capsys, argv):
    """Run main() with argv; return (exit code, stdout)."""
    mod = importlib.import_module("repair_wait_met")
    monkeypatch.setattr(sys, "argv", ["repair_wait_met.py", *argv])
    code = mod.main()
    return code, capsys.readouterr().out


def _plant(tmp_path, items, status=None):
    """A list file with the given (id, tool, updated) items and STATUS.md files {tool: bytes}; return (list, root)."""
    root = tmp_path / "tools"
    root.mkdir()
    for tool, body in (status or {}).items():
        (root / tool).mkdir()
        (root / tool / "STATUS.md").write_bytes(body)
    text = "".join(
        f'[[item]]\nid = {i}\nstep = "fill"\nwaits_for_tool = "{t}"\nupdated = "{u}"\n\n' for i, t, u in items
    )
    lst = tmp_path / "repairs.toml"
    lst.write_text(text, encoding="utf-8")
    return lst, root


def _check(lst, root):
    return ["check", "--list", str(lst), "--now", NOW, "--tools-root", str(root)]


def test_extra_sv_status_after_now_names_the_tool(tmp_path, monkeypatch, capsys):
    """x_build_rows__mutmut_14: the 'after now' refusal names the tool whose STATUS.md time is late."""
    body = f"# alpha_tool: status (2026-12-11T10:15:01Z)\n\n{PASSED_LINE}\n".encode()
    lst, root = _plant(tmp_path, [(4, "alpha_tool", "2026-12-01T00:00:00Z")], {"alpha_tool": body})
    code, out = _run(monkeypatch, capsys, _check(lst, root))
    assert code == 2
    assert out.startswith("REFUSED: alpha_tool: ")
    assert "after now" in out


def test_extra_sv_refusal_names_the_item_id(tmp_path, monkeypatch, capsys):
    """x_kept_items__mutmut_16 and _19: 'REFUSED: item <id>: updated' carries the item's own id (design step 3)."""
    lst, root = _plant(tmp_path, [(7, "beta_tool", "not a time")])
    code, out = _run(monkeypatch, capsys, _check(lst, root))
    assert code == 2
    assert out == "REFUSED: item 7: updated\n"


def test_extra_sv_bad_name_refusal_names_the_item_id(tmp_path, monkeypatch, capsys):
    """x_kept_items__mutmut_16 and _19: the name refusal (Example 3) also carries the item's id."""
    lst, root = _plant(tmp_path, [(9, "a/b", "2026-12-01T00:00:00Z")])
    code, out = _run(monkeypatch, capsys, _check(lst, root))
    assert code == 2
    assert out.startswith("REFUSED: item 9: waits_for_tool must be one folder name")


def test_extra_sv_no_subcommand_is_a_usage_error(monkeypatch, capsys):
    """x_main__mutmut_9: the command word check is required; without it argparse stops with exit 2."""
    mod = importlib.import_module("repair_wait_met")
    monkeypatch.setattr(sys, "argv", ["repair_wait_met.py"])
    with pytest.raises(SystemExit) as stop:
        mod.main()
    assert stop.value.code == 2
    assert capsys.readouterr().out == ""


def test_extra_sv_status_time_is_the_last_parentheses(tmp_path, monkeypatch, capsys):
    """x_parse_status__mutmut_13: line 1 ends '(<UTC ISO>)', so the time is in the LAST parentheses."""
    body = f"# gamma_tool (draft): status (2026-12-01T10:00:00Z)\n\n{PASSED_LINE}\n".encode()
    lst, root = _plant(tmp_path, [(3, "gamma_tool", "2026-11-30T00:00:00Z")], {"gamma_tool": body})
    code, out = _run(monkeypatch, capsys, _check(lst, root))
    assert code == 1
    assert out.splitlines()[0] == (
        "3\tgamma_tool\tyes\t2026-12-01T10:00:00Z\tREPAIR_WAIT_MET 3 gamma_tool out since 2026-12-01T10:00:00Z"
    )


def test_extra_sv_close_paren_without_open_has_no_time(tmp_path, monkeypatch, capsys):
    """x_parse_status__mutmut_18: a line 1 ending ')' with no '(' does not end '(<UTC ISO>)': status_time is '-'."""
    body = f"2026-12-01T10:00:00Z)\n\n{PASSED_LINE}\n".encode()
    lst, root = _plant(tmp_path, [(5, "delta_tool", "2026-11-30T00:00:00Z")], {"delta_tool": body})
    code, out = _run(monkeypatch, capsys, _check(lst, root))
    assert code == 0
    assert out.splitlines() == ["5\tdelta_tool\tyes\t-\tok", "ok 1 items wait, none met"]


def test_extra_sv_text_after_the_parentheses_has_no_time(tmp_path, monkeypatch, capsys):
    """x_read_status_head__mutmut_23: only line ends are cut; a line 1 ending ')X' does not end in a time."""
    body = f"# eps_tool: status (2026-12-01T10:00:00Z)X\n\n{PASSED_LINE}\n".encode()
    lst, root = _plant(tmp_path, [(8, "eps_tool", "2026-11-30T00:00:00Z")], {"eps_tool": body})
    code, out = _run(monkeypatch, capsys, _check(lst, root))
    assert code == 0
    assert out.splitlines() == ["8\teps_tool\tyes\t-\tok", "ok 1 items wait, none met"]


def test_extra_sv_stray_bytes_in_status_do_not_stop_the_check(tmp_path, monkeypatch, capsys):
    """x_read_status_head__mutmut_14: a byte that is not UTF-8 in STATUS.md never crashes the check."""
    body = b"# zeta_tool: status (2026-12-01T10:00:00Z)\nnote \xff\xfe\n" + PASSED_LINE.encode() + b"\n"
    lst, root = _plant(tmp_path, [(2, "zeta_tool", "2026-11-30T00:00:00Z")], {"zeta_tool": body})
    code, out = _run(monkeypatch, capsys, _check(lst, root))
    assert code == 1
    assert out.splitlines()[-1] == "REPAIR_WAIT_MET (1 items)"
