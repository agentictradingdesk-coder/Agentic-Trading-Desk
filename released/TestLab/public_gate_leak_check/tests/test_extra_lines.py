"""T3 extra tests (tester, 10 Dec 2026): the refusal and failure lines the T2 tests left unrun.

Every refusal is exit 2 with REFUSED as the last line, no report and no request sent (ASK.md Steps, exit codes in
the tool's docstring: 2 refused, 3 the report cannot be written). The tool is called through the imported module's
main(argv), so the planted-fault run maps these tests to it.
"""
import runpy
import sys
import urllib.error
from pathlib import Path

import pytest

import public_gate_leak_check as mod
from test_public_gate_leak_check import OWNER_SCAN, argv_for, last_line, make_lab, run_tool, write_code

URL = "http://127.0.0.1:41999"


@pytest.fixture
def no_net(monkeypatch):
    """Any request is a test failure: a refused run sends none."""
    sent = []

    def spy(base, route):
        sent.append(base + route)
        raise AssertionError("a refused run sent a request: %s%s" % (base, route))

    monkeypatch.setattr(mod, "fetch", spy)
    return sent


def refused(monkeypatch, capsys, argv, out, words):
    rc, so, se = run_tool(monkeypatch, capsys, argv)
    assert rc == 2
    assert last_line(so) == "REFUSED"
    assert "REFUSED" in se
    for w in words:
        assert w in se, (w, se)
    assert not (Path(out) / "leak_report.tsv").exists()


def test_extra_gate_code_missing_refused(tmp_path, monkeypatch, capsys, no_net):
    code, owner, out = make_lab(tmp_path, ("dashboard",), ("day",))
    code.unlink()
    refused(monkeypatch, capsys, argv_for(URL, code, owner, out), out, ["gate code", "cannot be read", "FileNotFoundError"])


def test_extra_gate_code_not_python_refused(tmp_path, monkeypatch, capsys, no_net):
    code, owner, out = make_lab(tmp_path, ("dashboard",), ("day",))
    code.write_text("ALLOWED_PAGES = (\n", encoding="utf-8")
    refused(monkeypatch, capsys, argv_for(URL, code, owner, out), out, ["cannot be read", "SyntaxError"])


def test_extra_gate_code_list_not_literal_refused(tmp_path, monkeypatch, capsys, no_net):
    code, owner, out = make_lab(tmp_path, ("dashboard",), ("day",))
    text = code.read_text(encoding="utf-8").replace("ALLOWED_API = ('day',)", "ALLOWED_API = tuple(sorted(X))")
    assert "tuple(sorted(X))" in text
    code.write_text(text, encoding="utf-8")
    refused(monkeypatch, capsys, argv_for(URL, code, owner, out), out, ["ALLOWED_API", "not a literal list"])


def test_extra_owner_scan_missing_refused(tmp_path, monkeypatch, capsys, no_net):
    code, owner, out = make_lab(tmp_path, ("dashboard",), ("day",))
    owner.unlink()
    refused(monkeypatch, capsys, argv_for(URL, code, owner, out), out, ["owner scan", "cannot be read", "FileNotFoundError"])


def test_extra_owner_scan_without_msg_refused(tmp_path, monkeypatch, capsys, no_net):
    code, owner, out = make_lab(tmp_path, ("dashboard",), ("day",))
    owner.write_text(OWNER_SCAN.replace("MSG = ", "OTHER = "), encoding="utf-8")
    refused(monkeypatch, capsys, argv_for(URL, code, owner, out), out, ["lacks the NAME or MSG pattern"])


def test_extra_owner_scan_without_name_refused(tmp_path, monkeypatch, capsys, no_net):
    code, owner, out = make_lab(tmp_path, ("dashboard",), ("day",))
    owner.write_text(OWNER_SCAN.replace("NAME = ", "OTHER = "), encoding="utf-8")
    refused(monkeypatch, capsys, argv_for(URL, code, owner, out), out, ["lacks the NAME or MSG pattern"])


def test_extra_owner_pattern_not_compiling_refused(tmp_path, monkeypatch, capsys, no_net):
    code, owner, out = make_lab(tmp_path, ("dashboard",), ("day",))
    owner.write_text('import re\nNAME = re.compile(r"(zorblax")\nMSG = re.compile(r"cmsg_[A-Za-z0-9]{10,}")\n',
                     encoding="utf-8")
    refused(monkeypatch, capsys, argv_for(URL, code, owner, out), out, ["a pattern does not compile"])


def test_extra_bad_port_refused(tmp_path, monkeypatch, capsys, no_net):
    code, owner, out = make_lab(tmp_path, ("dashboard",), ("day",))
    refused(monkeypatch, capsys, argv_for("http://127.0.0.1:99999", code, owner, out), out, ["has no valid port"])


def test_extra_default_port_80_is_the_gate(tmp_path):
    assert mod.gate_refusal("http://localhost", 8762) == "http://localhost:80"
    with pytest.raises(mod.Refused):
        mod.gate_refusal("http://localhost", 80)


@pytest.mark.parametrize("n", [0, -1])
def test_extra_max_req_below_one_refused(tmp_path, monkeypatch, capsys, no_net, n):
    code, owner, out = make_lab(tmp_path, ("dashboard",), ("day",))
    refused(monkeypatch, capsys, argv_for(URL, code, owner, out, max_req=n), out, ["--max-req must be above 0"])


def test_extra_out_not_a_folder_refused(tmp_path, monkeypatch, capsys, no_net):
    code, owner, out = make_lab(tmp_path, ("dashboard",), ("day",))
    missing = tmp_path / "nowhere"
    refused(monkeypatch, capsys, argv_for(URL, code, owner, missing), missing, ["is not a folder"])
    f = tmp_path / "a_file"
    f.write_text("x", encoding="utf-8")
    rc, so, se = run_tool(monkeypatch, capsys, argv_for(URL, code, owner, f))
    assert rc == 2 and "is not a folder" in se


def test_extra_out_already_holds_report_refused(tmp_path, monkeypatch, capsys, no_net):
    code, owner, out = make_lab(tmp_path, ("dashboard",), ("day",))
    old = out / "leak_report.tsv"
    old.write_text("old\n", encoding="utf-8")
    rc, so, se = run_tool(monkeypatch, capsys, argv_for(URL, code, owner, out))
    assert rc == 2 and last_line(so) == "REFUSED"
    assert "already holds leak_report.tsv" in se
    assert old.read_text(encoding="utf-8") == "old\n"


def test_extra_report_not_writable_exit_3(tmp_path, monkeypatch, capsys):
    code, owner, out = make_lab(tmp_path, ("dashboard",), ("day",))

    def run_then_lose_out(o):
        Path(o.out).rmdir()
        return [("/dashboard/", 404, "NOT_SERVED", "")], 1

    monkeypatch.setattr(mod, "run", run_then_lose_out)
    rc, so, se = run_tool(monkeypatch, capsys, argv_for(URL, code, owner, out))
    assert rc == 3
    assert "leak_report.tsv cannot be written" in se
    assert "PASS" not in so and "FAIL" not in so


class Unreadable:
    def read(self, *args):
        raise OSError("gone")

    def close(self):
        return None


def test_extra_http_error_body_unreadable_is_empty(monkeypatch):
    class Opener:
        def open(self, req, timeout=None):
            assert req.get_method() == "GET" and timeout == 30
            raise urllib.error.HTTPError(req.full_url, 503, "down", {"Server": "screens", "X-A": "1"}, Unreadable())

    monkeypatch.setattr(mod, "OPENER", Opener())
    status, heads, body = mod.fetch("http://127.0.0.1:41999", "/dashboard/")
    assert status == 503
    assert heads == {"server": "screens", "x-a": "1"}
    assert body == b""


def test_extra_run_as_script(tmp_path, monkeypatch, capsys):
    code, owner, out = make_lab(tmp_path, ("dashboard",), ("day",))
    monkeypatch.setattr(sys, "argv", [mod.__file__, *argv_for(URL, code, owner, out, max_req=0)])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(mod.__file__, run_name="__main__")
    assert e.value.code == 2
    assert last_line(capsys.readouterr().out) == "REFUSED"


def test_extra_write_code_helper_shape(tmp_path):
    """The planted gate code used above is read back whole by the tool."""
    p = write_code(tmp_path, ("a", "b"), ("c",), upstream=9001, never=("chat.js", "x.js"))
    assert mod.read_gate_lists(p) == (("a", "b"), ("c",), ("chat.js", "x.js"), 9001)
