"""T3 extra tests (tester2, 2026-12-10): planted pages for the visibility survivors, from ruling 13 (decision 3).

Ruling testlab/rulings/screens_phone_check_13.md: a box is visible only when its width and height are over 0 and it lies
inside the box of every ancestor that clips its content (overflow hidden or clip).
node_8: a zero-width box holding 6 px text is not visible. node_11: a parent clipping only up and down (overflow-x
visible, overflow-y clip) still clips text pushed below it. node_13: an svg element clips text drawn outside its
viewport (svg's own overflow is hidden by default).
"""
import pytest

from test_screens_phone_check import DESK, read_faults, run_tool, serve, tab, write_site

PAGES = {
    "zerow": ('<div id="main"><p>ok</p>'
              '<span style="display:inline-block;width:0;height:20px;white-space:nowrap;font-size:6px">zero</span></div>'),
    "clipv": ('<div id="main"><div style="overflow-x:visible;overflow-y:clip;height:20px;width:300px">'
              '<p style="position:relative;top:100px;margin:0;font-size:6px">below</p></div><p>ok</p></div>'),
    "svgout": ('<div id="main"><p>ok</p><svg width="200" height="40" viewBox="0 0 200 40">'
               '<text x="10" y="300" font-size="6">outside</text></svg></div>'),
}


@pytest.fixture(scope="module")
def vis_rows(tmp_path_factory):
    root = tmp_path_factory.mktemp("vis_site")
    write_site(root, PAGES)
    srv, port = serve(root)
    out = tmp_path_factory.mktemp("vis_desk") / "out"
    tabs = ",".join(tab(n) for n in PAGES)
    rc, so, se, _ = run_tool(["--base", f"http://127.0.0.1:{port}", "--out", str(out), "--sizes", DESK,
                              "--wait-s", "0.3", "--tabs", tabs])
    srv.shutdown()
    assert rc in (0, 1), se
    return read_faults(out)[1]


def small_rows(rows, name):
    return [r for r in rows if r["tab"] == tab(name) and r["fault"] == "TEXT_TOO_SMALL"]


def test_extra_zero_width_box_not_visible(vis_rows):
    """Ruling 13: width over 0 is needed, so 6 px text in a 0 px wide box gives no TEXT_TOO_SMALL row."""
    assert small_rows(vis_rows, "zerow") == []


def test_extra_vertical_clip_parent_clips(vis_rows):
    """Ruling 13: overflow clip on one axis clips: text 100 px below a 20 px overflow-y clip parent is not visible."""
    assert small_rows(vis_rows, "clipv") == []


def test_extra_svg_viewport_clips_text(vis_rows):
    """Ruling 13: an svg clips its content, so 6 px text drawn far below a 40 px svg is not visible."""
    assert small_rows(vis_rows, "svgout") == []
