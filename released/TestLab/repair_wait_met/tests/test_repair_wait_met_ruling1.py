"""T2 tests for lab owner ruling 1 (testlab/rulings/repair_wait_met_1.md).

Point 2: a waits_for_tool of only spaces is empty, so the item is skipped (no line, no refusal).
Point 4: in "REPAIR_WAIT_MET (<n> items)" n is the met count; in "ok <n> items wait, none met" n is the kept count.
"""

import importlib
import sys
from pathlib import Path

PASSED_LINE = "Step list: flow_two.toml. All steps passed: the tool may be used."


class _Capture:
    def __init__(self):
        self.parts = []

    def write(self, text):
        self.parts.append(text)
        return len(text)

    def flush(self):
        return None

    def text(self):
        return "".join(self.parts)


def run_tool(list_path, now, tools_root):
    """Run the tool in-process as its command would; return (exit code, stdout+stderr text)."""
    mod = importlib.import_module("repair_wait_met")
    old_argv = sys.argv
    sys.argv = ["repair_wait_met.py", "check", "--list", str(list_path), "--now", now, "--tools-root", str(tools_root)]
    out = _Capture()
    old_out, old_err = sys.stdout, sys.stderr
    sys.stdout = out
    sys.stderr = out
    code = 0
    try:
        back = mod.main()
        code = back if isinstance(back, int) else 0
    except SystemExit as stop:
        code = stop.code if isinstance(stop.code, int) else (0 if stop.code is None else 2)
    finally:
        sys.stdout, sys.stderr = old_out, old_err
        sys.argv = old_argv
    return code, out.text()


def lines_of(text):
    return [ln for ln in text.splitlines() if ln.strip()]


def plant_status(root, tool, when):
    home = Path(root) / tool
    home.mkdir(parents=True, exist_ok=True)
    (home / "STATUS.md").write_text(f"# {tool}: status ({when})\n\n{PASSED_LINE}\n", encoding="utf-8")


def plant_list(folder, items):
    parts = ["# planted list\n"]
    for item_id, updated, tool in items:
        parts.append(f'[[item]]\nid = {item_id}\nstep = "held"\nupdated = "{updated}"\n')
        if tool is not None:
            parts.append(f'waits_for_tool = "{tool}"\n')
    path = Path(folder) / "repairs.toml"
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def test_planted_spaces_only_tool_name_is_skipped(tmp_path):
    root = tmp_path / "tools"
    root.mkdir()
    lst = plant_list(tmp_path, [(1, "2026-11-01T00:00:00Z", "   ")])
    code, text = run_tool(lst, "2026-12-02T00:00:00Z", root)
    assert code == 0, text
    assert lines_of(text) == ["ok no item waits for a tool"]


def test_planted_spaces_item_skipped_beside_a_kept_one(tmp_path):
    root = tmp_path / "tools"
    plant_status(root, "alpha_tool", "2026-12-01T00:00:00Z")
    lst = plant_list(tmp_path, [(1, "2026-11-01T00:00:00Z", " "), (2, "2026-11-01T00:00:00Z", "alpha_tool")])
    code, text = run_tool(lst, "2026-12-02T00:00:00Z", root)
    assert code == 1, text
    assert lines_of(text) == ["2\talpha_tool\tyes\t2026-12-01T00:00:00Z\t"
                              "REPAIR_WAIT_MET 2 alpha_tool out since 2026-12-01T00:00:00Z",
                              "REPAIR_WAIT_MET (1 items)"]


def test_known_check_line_counts_met_items_only(tmp_path):
    """Three kept items, one met: n is 1, never 3."""
    root = tmp_path / "tools"
    plant_status(root, "alpha_tool", "2026-12-01T12:00:00Z")
    lst = plant_list(tmp_path, [(7, "2026-12-01T12:00:00Z", "alpha_tool"),
                                (8, "2026-12-01T11:00:00Z", "alpha_tool"),
                                (9, "2026-11-01T00:00:00Z", "beta_tool")])
    code, text = run_tool(lst, "2026-12-02T00:00:00Z", root)
    assert code == 1, text
    assert lines_of(text)[-1] == "REPAIR_WAIT_MET (1 items)"
    assert len(lines_of(text)) == 4


def test_known_ok_line_counts_kept_items(tmp_path):
    root = tmp_path / "tools"
    plant_status(root, "alpha_tool", "2026-12-01T12:00:00Z")
    lst = plant_list(tmp_path, [(7, "2026-12-01T13:00:00Z", "alpha_tool"),
                                (8, "2026-11-01T00:00:00Z", "beta_tool"),
                                (9, "2026-11-01T00:00:00Z", None)])
    code, text = run_tool(lst, "2026-12-02T00:00:00Z", root)
    assert code == 0, text
    assert lines_of(text)[-1] == "ok 2 items wait, none met"
