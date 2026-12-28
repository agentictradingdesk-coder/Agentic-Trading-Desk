"""T3 extra tests (tester2, 2026-12-10): planted pages for survivors node_10 and node_21.

node_10: the design (ASK.md, Steps 1c) checks TEXT_TOO_SMALL on "every visible element with its own text". A 5 px div whose
only text sits in a 16 px child paragraph draws no 5 px text, so it gives no TEXT_TOO_SMALL row.
node_21: the design (Steps 1a) refuses only an --out that holds files, so an --out folder that exists and is empty is
taken, and faults.tsv and the screenshots are written into it.
"""
import pytest

from test_screens_phone_check import DESK, read_faults, run_tool, serve, tab, write_site

PAGES = {
    "owntext": ('<div id="main"><div style="font-size:5px">\n  <p style="font-size:16px">big enough</p>\n</div>'
                '<p>ok</p></div>'),
}


@pytest.fixture(scope="module")
def own_run(tmp_path_factory):
    root = tmp_path_factory.mktemp("own_site")
    write_site(root, PAGES)
    srv, port = serve(root)
    out = tmp_path_factory.mktemp("own_desk") / "out"
    out.mkdir()
    tabs = ",".join(tab(n) for n in PAGES)
    rc, so, se, _ = run_tool(["--base", f"http://127.0.0.1:{port}", "--out", str(out), "--sizes", DESK,
                              "--wait-s", "0.3", "--tabs", tabs])
    srv.shutdown()
    return {"rc": rc, "stdout": so, "stderr": se, "out": out}


def test_extra_parent_without_own_text_not_small(own_run):
    """Design 1c: only elements with their own text count; the 5 px parent holds only a 16 px child, so no row."""
    assert own_run["rc"] in (0, 1), own_run["stderr"]
    rows = read_faults(own_run["out"])[1]
    assert [r for r in rows if r["tab"] == tab("owntext") and r["fault"] == "TEXT_TOO_SMALL"] == []


def test_extra_existing_empty_out_is_taken(own_run):
    """Design 1a: only an --out that holds files is refused; an existing empty --out gets faults.tsv and one screenshot."""
    assert own_run["rc"] in (0, 1), own_run["stderr"]
    assert (own_run["out"] / "faults.tsv").is_file()
    assert len(list(own_run["out"].glob("*.png"))) == 1
