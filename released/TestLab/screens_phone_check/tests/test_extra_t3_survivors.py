"""T3 extra tests (tester2, 2026-12-10): planted pages aimed at the survivors of the planted-fault run.

node_3/node_4: the element path keeps at most 4 parts. node_10: a box pushed below a 20 px overflow-hidden parent is
clipped away. node_13/node_14: an untransformed element keeps its own font size even when its box height is fractional.
node_5: a fixed box starting exactly at the page's right edge is not visible. node_23: faults.tsv rows are sorted, so
TEXT_TOO_SMALL comes before WIDER_THAN_SCREEN on one tab and size, whatever order the page found them in.
"""
import pytest

from test_screens_phone_check import DESK, PHONE, read_faults, run_tool, serve, tab, write_site

EXTRA = {
    "deep": ('<div id="main"><div class="a"><div class="b"><div class="c"><div class="d">'
             '<span style="font-size:6px">deep</span></div></div></div></div><p>ok</p></div>'),
    "clipy": ('<div id="main"><div style="overflow:hidden;height:20px;width:300px">'
              '<p style="position:relative;top:100px;margin:0;font-size:6px">below</p></div><p>ok</p></div>'),
    "frac": ('<div id="main"><p style="margin:0;font-size:6px;line-height:10.4px;height:10.4px">frac</p>'
             '<p>ok</p></div>'),
    "edge": ('<div id="main"><p>ok</p></div>'
             '<p style="position:fixed;left:1600px;top:0;margin:0;width:40px;font-size:6px">edge</p>'),
    "order": ('<div id="main"><div style="width:1000px;height:20px">w</div>'
              '<p style="font-size:6px">s</p></div>'),
}


@pytest.fixture(scope="module")
def extra_site(tmp_path_factory):
    root = tmp_path_factory.mktemp("extra_site")
    write_site(root, EXTRA)
    srv, port = serve(root)
    yield port
    srv.shutdown()


@pytest.fixture(scope="module")
def desk_rows(extra_site, tmp_path_factory):
    out = tmp_path_factory.mktemp("extra_desk") / "out"
    tabs = ",".join(tab(n) for n in ("deep", "clipy", "frac", "edge"))
    rc, so, se, _ = run_tool(["--base", f"http://127.0.0.1:{extra_site}", "--out", str(out), "--sizes", DESK,
                              "--wait-s", "0.3", "--tabs", tabs])
    assert rc in (0, 1), se
    return read_faults(out)[1]


def small_rows(rows, name):
    return [r for r in rows if r["tab"] == tab(name) and r["fault"] == "TEXT_TOO_SMALL"]


def test_extra_element_path_keeps_four_parts(desk_rows):
    """A 6 px span five levels under #main is named by its last four parts only."""
    rows = small_rows(desk_rows, "deep")
    assert [r["element"] for r in rows] == ["div.b > div.c > div.d > span"]
    assert [r["value"] for r in rows] == ["6.00 px"]


def test_extra_box_below_clipping_parent_not_visible(desk_rows):
    """Text pushed 100 px below a 20 px overflow-hidden parent is clipped away: no TEXT_TOO_SMALL row."""
    assert small_rows(desk_rows, "clipy") == []


def test_extra_untransformed_fractional_box_keeps_font_size(desk_rows):
    """An untransformed 6 px paragraph 10.4 px tall is 6.00 px, not scaled by box height over offsetHeight."""
    rows = small_rows(desk_rows, "frac")
    assert [r["value"] for r in rows] == ["6.00 px"]


def test_extra_fixed_box_at_right_edge_not_visible(desk_rows):
    """A fixed box whose left is exactly the 1600 px page width is off screen, unless it widened the page."""
    wide = [r for r in desk_rows if r["tab"] == tab("edge") and r["fault"] == "WIDER_THAN_SCREEN"]
    if not wide:
        assert small_rows(desk_rows, "edge") == []


def test_extra_rows_sorted_within_one_tab(extra_site, tmp_path):
    """One tab at one size with two faults: rows come sorted by fault, TEXT_TOO_SMALL before WIDER_THAN_SCREEN."""
    out = tmp_path / "out"
    rc, so, se, _ = run_tool(["--base", f"http://127.0.0.1:{extra_site}", "--out", str(out), "--sizes", PHONE,
                              "--wait-s", "0.3", "--tabs", tab("order")])
    assert rc == 1, se
    _, rows = read_faults(out)
    assert [r["fault"] for r in rows] == ["TEXT_TOO_SMALL", "WIDER_THAN_SCREEN"]
