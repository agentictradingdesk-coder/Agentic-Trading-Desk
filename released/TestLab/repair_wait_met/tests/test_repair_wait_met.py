"""T2 tests for repair_wait_met, written from SCOPE, the ask and the contract (answers.toml) only.

The tool is run in-process through its own module (import repair_wait_met), so every line is counted, and once as the
card's command in a child process. A separate recount (recount() below) works each item line and the check line from
the same files by different code.
"""

import importlib
import re
import subprocess
import sys
import tempfile
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

LAB = Path("${HOME_DIR}/dev/AI_Trading_Team")
REAL_TOOLS = LAB / "testlab" / "tools"
REAL_DRILL = LAB / "ops" / "baker" / "requests" / "repair_wait_met" / "repairs_before_20261212.toml"
REAL_LIVE = LAB / "ops" / "baker" / "repairs.toml"
PASSED_LINE = "Step list: flow_two.toml. All steps passed: the tool may be used."
CHECK_RE = re.compile(r"^(ok no item waits for a tool|ok (\d+) items wait, none met|REPAIR_WAIT_MET \((\d+) items\))$")
ISO = "%Y-%m-%dT%H:%M:%SZ"


def tool_module():
    """The tool's module, found on the path conftest.py sets (import repair_wait_met)."""
    return importlib.import_module("repair_wait_met")


def run_tool(list_path, now, tools_root):
    """Run the tool in-process as its command would; return (exit code, stdout+stderr text)."""
    mod = tool_module()
    argv = ["repair_wait_met.py", "check", "--list", str(list_path), "--now", now, "--tools-root", str(tools_root)]
    old_argv = sys.argv
    sys.argv = argv
    code = 0
    out = _Capture()
    old_out, old_err = sys.stdout, sys.stderr
    sys.stdout = out
    sys.stderr = out
    try:
        main = getattr(mod, "main", None)
        if main is None:
            import runpy

            runpy.run_path(str(mod.__file__), run_name="__main__")
        else:
            back = main()
            code = back if isinstance(back, int) else 0
    except SystemExit as stop:
        code = stop.code if isinstance(stop.code, int) else (0 if stop.code is None else 2)
    finally:
        sys.stdout, sys.stderr = old_out, old_err
        sys.argv = old_argv
    return code, out.text()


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


def run_child(list_path, now, tools_root):
    """Run the card's command in a child process; return (exit code, stdout)."""
    script = Path(tool_module().__file__)
    cmd = [sys.executable, "-B", str(script), "check", "--list", str(list_path), "--now", now,
           "--tools-root", str(tools_root)]
    done = subprocess.run(cmd, capture_output=True, text=True, timeout=300, check=False)
    return done.returncode, done.stdout


def lines_of(text):
    return [ln for ln in text.splitlines() if ln.strip()]


def item_rows(text):
    return [ln.split("\t") for ln in lines_of(text) if "\t" in ln]


def check_line(text):
    return lines_of(text)[-1].strip()


# ---------------------------------------------------------------- planted files

def toml_item(item):
    parts = ["[[item]]"]
    if item.get("id") is not None:
        parts.append(f"id = {item['id']}")
    parts.append(f'name = "item {item.get("id")}"')
    parts.append('step = "held"')
    if item.get("updated") is not None:
        parts.append(f'updated = "{item["updated"]}"')
    if item.get("waits_for_tool") is not None:
        parts.append(f'waits_for_tool = "{item["waits_for_tool"]}"')
    parts.append(f'next = "{item.get("next", "wait")}"')
    return "\n".join(parts) + "\n"


def write_list(folder, items):
    path = Path(folder) / "repairs.toml"
    path.write_text("# planted list\n\n" + "\n".join(toml_item(it) for it in items), encoding="utf-8")
    return path


def write_status(root, tool, when, passed=True, line1=None, line3=None):
    home = Path(root) / tool
    home.mkdir(parents=True, exist_ok=True)
    first = line1 if line1 is not None else f"# {tool}: status ({when})"
    third = line3 if line3 is not None else (PASSED_LINE if passed else "Step list: flow_two.toml. Open: step T2.")
    later = "\n| step | who |\n| B1 | builder |\nAll steps passed\n"
    (home / "STATUS.md").write_text(f"{first}\n\n{third}\n{later}", encoding="utf-8")


# ---------------------------------------------------------------- the recount (separate code)

def parse_iso(text):
    if not isinstance(text, str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", text):
        return None
    try:
        return datetime.strptime(text, ISO).replace(tzinfo=UTC)
    except ValueError:
        return None


def recount(list_path, now, tools_root):
    """Expected (exit code, item rows, check line) worked from the files by the rules of the ask and contract."""
    import tomllib

    try:
        with open(list_path, "rb") as fh:
            data = tomllib.load(fh)
    except (OSError, tomllib.TOMLDecodeError):
        return 2, None, None
    now_t = parse_iso(now)
    kept = [it for it in data.get("item", []) if isinstance(it.get("waits_for_tool"), str) and it["waits_for_tool"]]
    for it in kept:
        name = it["waits_for_tool"]
        if "/" in name or "\\" in name or name.startswith(".") or name in (".", ".."):
            return 2, None, None
        if not isinstance(it.get("id"), int):
            return 2, None, None
        up = parse_iso(it.get("updated"))
        if up is None or up > now_t:
            return 2, None, None
    rows = []
    met = 0
    cache = {}
    for it in kept:
        tool = it["waits_for_tool"]
        if tool not in cache:
            status = Path(tools_root) / tool / "STATUS.md"
            if not status.is_file():
                cache[tool] = ("missing", "-")
            else:
                heads = status.read_text(encoding="utf-8").split("\n")[:3]
                while len(heads) < 3:
                    heads.append("")
                found = re.search(r"\((\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)\)\s*$", heads[0])
                stime = found.group(1) if found else "-"
                if stime != "-" and parse_iso(stime) > now_t:
                    return 2, None, None
                cache[tool] = ("yes" if "All steps passed" in heads[2] else "no", stime)
        out, stime = cache[tool]
        result = "ok"
        if out == "yes" and stime != "-" and parse_iso(it["updated"]) < parse_iso(stime):
            result = f"REPAIR_WAIT_MET {it['id']} {tool} out since {stime}"
            met += 1
        rows.append([str(it["id"]), tool, out, stime, result])
    if not kept:
        return 0, rows, "ok no item waits for a tool"
    if met:
        return 1, rows, ("REPAIR_WAIT_MET", met, len(kept))
    return 0, rows, f"ok {len(kept)} items wait, none met"


def assert_matches_recount(code, text, want):
    w_code, w_rows, w_check = want
    assert code == w_code, text
    if w_code == 2:
        assert "REFUSED" in text, text
        return
    assert item_rows(text) == w_rows, text
    got = check_line(text)
    assert CHECK_RE.match(got), got
    if isinstance(w_check, tuple):
        num = int(CHECK_RE.match(got).group(3))
        assert got.startswith("REPAIR_WAIT_MET (") and num in (w_check[1], w_check[2]), got
    else:
        assert got == w_check, got


def tree(root):
    return sorted((str(p.relative_to(root)), p.stat().st_size, p.stat().st_mtime_ns) for p in Path(root).rglob("*"))


# ---------------------------------------------------------------- known answers

def drill_copy(folder):
    """Example 1: the drill list as stored, and a planted tools root with the two STATUS.md as the ask quotes them."""
    lst = Path(folder) / "repairs_before_20261212.toml"
    lst.write_bytes(REAL_DRILL.read_bytes())
    root = Path(folder) / "tools"
    write_status(root, "feed_fill_before_build", "2026-12-10T17:11:10Z")
    write_status(root, "old_day_part_swap", "2026-12-08T17:34:45Z")
    return lst, root


def test_known_example1_both_waits_met(tmp_path):
    lst, root = drill_copy(tmp_path)
    code, text = run_tool(lst, "2026-12-11T10:15:00Z", root)
    assert code == 1, text
    assert item_rows(text) == [
        ["6", "feed_fill_before_build", "yes", "2026-12-10T17:11:10Z",
         "REPAIR_WAIT_MET 6 feed_fill_before_build out since 2026-12-10T17:11:10Z"],
        ["2", "old_day_part_swap", "yes", "2026-12-08T17:34:45Z",
         "REPAIR_WAIT_MET 2 old_day_part_swap out since 2026-12-08T17:34:45Z"],
    ]
    assert check_line(text) == "REPAIR_WAIT_MET (2 items)"


def test_known_example2_no_item_waits(tmp_path):
    root = tmp_path / "tools"
    write_status(root, "feed_fill_before_build", "2026-12-10T17:11:10Z")
    lst = write_list(tmp_path, [{"id": 6, "updated": "2026-12-12T08:33:00Z", "next": "feed_fill_before_build"},
                                {"id": 1, "updated": "2026-12-05T21:09:58Z"}])
    code, text = run_tool(lst, "2026-12-12T10:20:00Z", root)
    assert code == 0, text
    assert item_rows(text) == []
    assert lines_of(text) == ["ok no item waits for a tool"]


def test_known_example2_item_moved_after_status(tmp_path):
    root = tmp_path / "tools"
    write_status(root, "feed_fill_before_build", "2026-12-10T17:11:10Z")
    lst = write_list(tmp_path, [{"id": 6, "updated": "2026-12-12T08:33:00Z", "waits_for_tool": "feed_fill_before_build"}])
    code, text = run_tool(lst, "2026-12-12T10:20:00Z", root)
    assert code == 0, text
    assert item_rows(text) == [["6", "feed_fill_before_build", "yes", "2026-12-10T17:11:10Z", "ok"]]
    assert check_line(text) == "ok 1 items wait, none met"


def test_known_out_no_and_missing(tmp_path):
    root = tmp_path / "tools"
    write_status(root, "alpha_tool", "2026-12-01T00:00:00Z", passed=False)
    lst = write_list(tmp_path, [{"id": 11, "updated": "2026-11-30T00:00:00Z", "waits_for_tool": "alpha_tool"},
                                {"id": 12, "updated": "2026-11-30T00:00:00Z", "waits_for_tool": "beta_tool"}])
    code, text = run_tool(lst, "2026-12-02T00:00:00Z", root)
    assert code == 0, text
    assert item_rows(text) == [["11", "alpha_tool", "no", "2026-12-01T00:00:00Z", "ok"],
                               ["12", "beta_tool", "missing", "-", "ok"]]
    assert check_line(text) == "ok 2 items wait, none met"


def test_known_line1_without_time(tmp_path):
    root = tmp_path / "tools"
    write_status(root, "alpha_tool", "", line1="# alpha_tool: status")
    lst = write_list(tmp_path, [{"id": 3, "updated": "2026-11-30T00:00:00Z", "waits_for_tool": "alpha_tool"}])
    code, text = run_tool(lst, "2026-12-02T00:00:00Z", root)
    assert code == 0, text
    assert item_rows(text) == [["3", "alpha_tool", "yes", "-", "ok"]]


def test_known_updated_equal_is_ok(tmp_path):
    root = tmp_path / "tools"
    write_status(root, "alpha_tool", "2026-12-01T12:00:00Z")
    lst = write_list(tmp_path, [{"id": 7, "updated": "2026-12-01T12:00:00Z", "waits_for_tool": "alpha_tool"},
                                {"id": 8, "updated": "2026-12-01T11:59:59Z", "waits_for_tool": "alpha_tool"}])
    code, text = run_tool(lst, "2026-12-02T00:00:00Z", root)
    assert code == 1, text
    assert item_rows(text) == [["7", "alpha_tool", "yes", "2026-12-01T12:00:00Z", "ok"],
                               ["8", "alpha_tool", "yes", "2026-12-01T12:00:00Z",
                                "REPAIR_WAIT_MET 8 alpha_tool out since 2026-12-01T12:00:00Z"]]
    assert check_line(text).startswith("REPAIR_WAIT_MET (")


def test_known_line3_only_counts(tmp_path):
    """'All steps passed' further down the file is not line 3: out is no."""
    root = tmp_path / "tools"
    write_status(root, "alpha_tool", "2026-12-01T00:00:00Z", passed=False)
    lst = write_list(tmp_path, [{"id": 1, "updated": "2026-11-01T00:00:00Z", "waits_for_tool": "alpha_tool"}])
    code, text = run_tool(lst, "2026-12-02T00:00:00Z", root)
    assert code == 0, text
    assert item_rows(text)[0][2] == "no"


def test_known_writes_nothing(tmp_path):
    lst, root = drill_copy(tmp_path)
    before = tree(tmp_path)
    list_bytes = lst.read_bytes()
    run_tool(lst, "2026-12-11T10:15:00Z", root)
    assert tree(tmp_path) == before
    assert lst.read_bytes() == list_bytes


# ---------------------------------------------------------------- planted faults: refused

@pytest.mark.parametrize("bad", ["../../ops/proc", "a/b", ".hidden", "..", ".", "a\\\\b"])
def test_planted_tool_name_refused(tmp_path, bad):
    lst, root = drill_copy(tmp_path)
    text = lst.read_text(encoding="utf-8").replace('"feed_fill_before_build"', f'"{bad}"', 1)
    lst.write_text(text, encoding="utf-8")
    code, out = run_tool(lst, "2026-12-11T10:15:00Z", root)
    assert code == 2, out
    assert "REFUSED" in out
    assert "waits_for_tool" in out and "one folder name" in out, out
    assert "REPAIR_WAIT_MET" not in out


def test_planted_empty_tool_name_is_skipped(tmp_path):
    root = tmp_path / "tools"
    lst = write_list(tmp_path, [{"id": 1, "updated": "2026-11-01T00:00:00Z", "waits_for_tool": ""}])
    code, text = run_tool(lst, "2026-12-02T00:00:00Z", root)
    assert code == 0, text
    assert lines_of(text) == ["ok no item waits for a tool"]


@pytest.mark.parametrize("item", [
    {"id": None, "updated": "2026-11-01T00:00:00Z", "waits_for_tool": "alpha_tool"},
    {"id": 4, "updated": None, "waits_for_tool": "alpha_tool"},
    {"id": 4, "updated": "yesterday", "waits_for_tool": "alpha_tool"},
    {"id": 4, "updated": "2026-13-01T00:00:00Z", "waits_for_tool": "alpha_tool"},
    {"id": 4, "updated": "2026-12-03T00:00:00Z", "waits_for_tool": "alpha_tool"},
])
def test_planted_bad_item_refused(tmp_path, item):
    root = tmp_path / "tools"
    write_status(root, "alpha_tool", "2026-12-01T00:00:00Z")
    lst = write_list(tmp_path, [item])
    code, text = run_tool(lst, "2026-12-02T00:00:00Z", root)
    assert code == 2, text
    assert "REFUSED" in text


def test_planted_status_after_now_refused(tmp_path):
    lst, root = drill_copy(tmp_path)
    code, text = run_tool(lst, "2026-12-09T10:15:00Z", root)
    assert code == 2, text
    assert "REFUSED" in text and "after now" in text
    assert "REPAIR_WAIT_MET" not in text


@pytest.mark.parametrize("body", [b"[[item]\nid = = 3\n", b"\xff\xfe not toml at all"])
def test_planted_unreadable_list_refused(tmp_path, body):
    lst = tmp_path / "repairs.toml"
    lst.write_bytes(body)
    code, text = run_tool(lst, "2026-12-02T00:00:00Z", tmp_path)
    assert code == 2, text
    assert "REFUSED" in text


def test_planted_missing_list_refused(tmp_path):
    code, text = run_tool(tmp_path / "nowhere.toml", "2026-12-02T00:00:00Z", tmp_path)
    assert code == 2, text
    assert "REFUSED" in text


def test_planted_next_is_never_read(tmp_path):
    """The awaited tool comes only from waits_for_tool: a tool named in next is not an item line."""
    root = tmp_path / "tools"
    write_status(root, "alpha_tool", "2026-12-01T00:00:00Z")
    lst = write_list(tmp_path, [{"id": 5, "updated": "2026-11-01T00:00:00Z", "next": "when alpha_tool is out"}])
    code, text = run_tool(lst, "2026-12-02T00:00:00Z", root)
    assert code == 0, text
    assert lines_of(text) == ["ok no item waits for a tool"]


# ---------------------------------------------------------------- property and recount

BASE = datetime(2026, 12, 1, tzinfo=UTC)
NAMES = ["alpha_tool", "beta_tool", "gamma_tool"]

tool_state = st.sampled_from(["yes", "no", "missing", "notime"])
item_strategy = st.tuples(st.sampled_from(NAMES + [None]), st.integers(0, 4000))


def build_case(folder, states, times, items):
    root = Path(folder) / "tools"
    root.mkdir()
    for name, state, sec in zip(NAMES, states, times, strict=True):
        when = (BASE + timedelta(seconds=sec)).strftime(ISO)
        if state == "missing":
            continue
        if state == "notime":
            write_status(root, name, when, line1=f"# {name}: status")
        else:
            write_status(root, name, when, passed=state == "yes")
    rows = []
    for n, (tool, sec) in enumerate(items):
        row = {"id": 100 + n, "updated": (BASE + timedelta(seconds=sec)).strftime(ISO)}
        if tool is not None:
            row["waits_for_tool"] = tool
        rows.append(row)
    return write_list(folder, rows), root


@settings(max_examples=60, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(states=st.lists(tool_state, min_size=3, max_size=3), times=st.lists(st.integers(0, 4000), min_size=3, max_size=3),
       items=st.lists(item_strategy, min_size=0, max_size=8))
def test_property_lines_follow_the_rules(states, times, items):
    with tempfile.TemporaryDirectory() as folder:
        lst, root = build_case(folder, states, times, items)
        code, text = run_tool(lst, "2026-12-02T00:00:00Z", root)
        rows = item_rows(text)
        kept = [it for it in items if it[0] is not None]
        assert len(rows) == len(kept)
        assert [r[1] for r in rows] == [it[0] for it in kept]
        for row in rows:
            assert row[2] in ("yes", "no", "missing")
            if row[2] == "missing":
                assert row[3] == "-" and row[4] == "ok"
            if row[4] != "ok":
                assert row[2] == "yes" and row[4] == f"REPAIR_WAIT_MET {row[0]} {row[1]} out since {row[3]}"
        assert CHECK_RE.match(check_line(text))
        assert code == (1 if any(r[4] != "ok" for r in rows) else 0)


@settings(max_examples=60, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(states=st.lists(tool_state, min_size=3, max_size=3), times=st.lists(st.integers(0, 4000), min_size=3, max_size=3),
       items=st.lists(item_strategy, min_size=0, max_size=8))
def test_recount_random_lists(states, times, items):
    with tempfile.TemporaryDirectory() as folder:
        lst, root = build_case(folder, states, times, items)
        now = "2026-12-02T00:00:00Z"
        code, text = run_tool(lst, now, root)
        assert_matches_recount(code, text, recount(lst, now, root))


def test_recount_example1(tmp_path):
    lst, root = drill_copy(tmp_path)
    now = "2026-12-11T10:15:00Z"
    code, text = run_tool(lst, now, root)
    assert_matches_recount(code, text, recount(lst, now, root))


# ---------------------------------------------------------------- real inputs (the stores as they are)

def now_utc():
    return datetime.now(UTC).strftime(ISO)


def test_real_drill_copy_on_real_tools_root():
    """The drill copy and the keeper's real STATUS.md files, read where they lie; the clock is now."""
    now = now_utc()
    code, text = run_tool(REAL_DRILL, now, REAL_TOOLS)
    want = recount(REAL_DRILL, now, REAL_TOOLS)
    assert_matches_recount(code, text, want)
    assert [r[0] for r in item_rows(text)] == ["6", "2"]
    assert [r[1] for r in item_rows(text)] == ["feed_fill_before_build", "old_day_part_swap"]


def test_real_drill_copy_card_command():
    """The card's command in a child process on the real drill copy and real tools root."""
    now = now_utc()
    code, text = run_child(REAL_DRILL, now, REAL_TOOLS)
    assert_matches_recount(code, text, recount(REAL_DRILL, now, REAL_TOOLS))


def test_real_live_list():
    now = now_utc()
    code, text = run_tool(REAL_LIVE, now, REAL_TOOLS)
    assert_matches_recount(code, text, recount(REAL_LIVE, now, REAL_TOOLS))


# ---------------------------------------------------------------- speed (design: one item under 1 ms, full run under 50 ms)

def test_speed_six_items_in_process(tmp_path):
    root = tmp_path / "tools"
    for name in NAMES:
        write_status(root, name, "2026-12-01T00:00:00Z")
    lst = write_list(tmp_path, [{"id": n, "updated": "2026-11-01T00:00:00Z", "waits_for_tool": NAMES[n % 3]}
                                for n in range(6)])
    run_tool(lst, "2026-12-02T00:00:00Z", root)
    start = time.perf_counter()
    code, text = run_tool(lst, "2026-12-02T00:00:00Z", root)
    took = time.perf_counter() - start
    assert code == 1, text
    assert took < 0.05, took


def test_speed_card_command_under_limit():
    start = time.perf_counter()
    code, _ = run_child(REAL_DRILL, now_utc(), REAL_TOOLS)
    assert code in (0, 1)
    assert time.perf_counter() - start < 300
