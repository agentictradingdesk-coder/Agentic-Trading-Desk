"""T3 extra tests of screens_phone_check (tester2, 2026-12-10): the Node lines the T2 tests left unrun.

- line 48: a base that is not a URL at all is refused with the text itself as its host (ruling 2: exit 2, nothing written).
- line 397: two equal fault rows (the same console error twice) are both kept and sorted, so equal rows compare as equal.
"""
from test_screens_phone_check import HEAD, TAIL, REFUSED_LINE, DESK, run_tool, last_line, read_faults, serve


def test_extra_base_not_a_url_refused(tmp_path):
    """A base with no scheme cannot be read as a URL: refused before Chromium, exit 2, the text named as host."""
    out = tmp_path / "out"
    rc, so, _, _ = run_tool(["--base", "kurokolab", "--out", str(out)], timeout=60)
    assert rc == 2
    assert last_line(so) == REFUSED_LINE.format(host="kurokolab")
    assert not out.exists()


def test_extra_same_error_twice_kept(tmp_path):
    """The same console error logged twice gives two equal JS_ERROR rows, both written."""
    root = tmp_path / "site"
    (root / "twice").mkdir(parents=True)
    body = ('<div id="main"><p>errors twice</p></div>'
            '<script>console.error("same planted error");console.error("same planted error");</script>')
    (root / "twice" / "index.html").write_text(HEAD + body + TAIL)
    srv, port = serve(root)
    try:
        out = tmp_path / "out"
        rc, so, se, _ = run_tool(["--base", f"http://127.0.0.1:{port}", "--out", str(out), "--sizes", DESK,
                                  "--wait-s", "0.5", "--tabs", "/twice/"], timeout=120)
    finally:
        srv.shutdown()
    assert rc == 1, so + se
    _, rows = read_faults(out)
    errs = [r for r in rows if r["fault"] == "JS_ERROR"]
    assert len(errs) == 2
    assert errs[0] == errs[1]
    assert errs[0]["value"] == "same planted error"
    assert errs[0]["tab"] == "/twice/" and errs[0]["size"] == DESK
    assert last_line(so) == "FAIL: 2 faults on /twice/"
