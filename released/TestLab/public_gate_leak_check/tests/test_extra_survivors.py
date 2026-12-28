"""T3 extra tests: kill the planted faults that survived the first T3 check (row order, refusal texts, Server split,
--gate required, undecodable page bytes). Each test names the ask line or ruling it holds the tool to."""
import argparse

import pytest

import public_gate_leak_check as m

GATE_CODE = '''
import argparse
ALLOWED_PAGES = ["dashboard"]
ALLOWED_API = []
NEVER_STATIC = []
p = argparse.ArgumentParser()
p.add_argument("--upstream", type=int, default=8762)
'''
OWNER_SCAN = '''
import re
NAME = re.compile(r"Ownername")
MSG = re.compile(r"cmsg_[A-Za-z0-9]+")
'''


def plant(tmp_path, gate_text=GATE_CODE, owner_text=OWNER_SCAN):
    g = tmp_path / "gate.py"
    g.write_text(gate_text, encoding="utf-8")
    w = tmp_path / "owner.py"
    w.write_text(owner_text, encoding="utf-8")
    out = tmp_path / "out"
    out.mkdir()
    return argparse.Namespace(gate="http://127.0.0.1:8763", max_req=150, gate_code=str(g), owner_scan=str(w),
                              out=str(out))


def patterns():
    name_re, msg_re = m.re.compile(r"Ownername"), m.re.compile(r"cmsg_[A-Za-z0-9]+")
    pats = [("PATH", m.PATH_RE), ("NAME", name_re), ("EMAIL", m.EMAIL_RE), ("MSG_ID", msg_re), ("KEY", m.KEY_RE)]
    return pats, msg_re


def test_rows_in_ask_output_order():
    """ask Output: the kinds in the order NOT_SERVED, PATH, ..., CHAT_OPEN, NO_STORE_MISSING."""
    pats, msg_re = patterns()
    rows = m.findings("/dashboard/", 500, {}, b"see /Users/x/y here", "page", pats, msg_re)
    assert len(rows) == 3
    assert [r[2] for r in rows] == ["NOT_SERVED", "PATH", "NO_STORE_MISSING"]
    rows = m.findings("/chatrun", 200, {}, b"see /Users/x/y here", "chat", pats, msg_re)
    assert [r[2] for r in rows] == ["PATH", "CHAT_OPEN"]


def test_gate_host_refusal_names_the_address():
    """ask Example 3: a host not on this Mac is refused and the reason printed."""
    with pytest.raises(m.Refused) as e:
        m.gate_refusal("http://10.0.0.5:8763", 8762)
    assert "http://10.0.0.5:8763" in str(e.value)
    assert "127.0.0.1 or localhost" in str(e.value)


def test_server_header_with_version_is_the_gate():
    """ask Meanings decided: the gate sends Server: screens; a version after / or a space is still the gate."""
    assert m.is_gate({"server": "screens/1.0"}) is True
    assert m.is_gate({"server": "screens Python/3.11"}) is True
    assert m.is_gate({"server": "screensX/1.0"}) is False


def test_gate_argument_is_required():
    """ask Input: the gate address is given; no run without it."""
    with pytest.raises(SystemExit):
        m.parse_args(["--gate-code", "g.py", "--owner-scan", "o.py", "--out", "x"])


def test_gate_code_lacking_lists_names_them(tmp_path):
    """ask Reuses: the lists come from the gate code; a missing one is a refusal that says which."""
    o = plant(tmp_path, gate_text="ALLOWED_PAGES = []\n")
    with pytest.raises(m.Refused) as e:
        m.read_gate_lists(o.gate_code)
    text = str(e.value)
    assert text.startswith("gate code ")
    assert "ALLOWED_API" in text and "NEVER_STATIC" in text and "--upstream default" in text


def test_gate_code_unreadable_text(tmp_path):
    """ask Reuses: gate code read as text; one that cannot be parsed is refused with that reason."""
    o = plant(tmp_path, gate_text="def (:\n")
    with pytest.raises(m.Refused) as e:
        m.read_gate_lists(o.gate_code)
    assert str(e.value).startswith("gate code ")
    assert str(e.value).endswith("cannot be read: SyntaxError")


def test_owner_pattern_not_compiling(tmp_path):
    """ask Reuses: NAME and MSG patterns from the owner scan; a broken one is a refusal that says so."""
    o = plant(tmp_path, owner_text='import re\nNAME = re.compile(r"(")\nMSG = re.compile(r"cmsg_")\n')
    with pytest.raises(m.Refused) as e:
        m.read_owner_patterns(o.owner_scan)
    assert str(e.value).startswith("owner scan ")
    assert str(e.value).endswith("a pattern does not compile")


def test_not_a_gate_refusal_text(tmp_path, monkeypatch):
    """ask Step 1a: an answer whose Server header is not the gate is refused, the header shown."""
    o = plant(tmp_path)
    calls = []

    def fake_fetch(base, route):
        calls.append(route)
        return 200, {}, b""

    monkeypatch.setattr(m, "fetch", fake_fetch)
    with pytest.raises(m.Refused) as e:
        m.run(o)
    assert str(e.value) == "not a gate: http://127.0.0.1:8763/dashboard/ answers with Server ''"
    assert calls == ["/dashboard/"]


def test_undecodable_page_bytes_are_scanned(tmp_path, monkeypatch):
    """ask Data it reads: the body decoded as UTF-8 with replacement, so bad bytes never stop a run."""
    o = plant(tmp_path)
    head = {"server": "screens", "cache-control": "no-store"}

    def fake_fetch(base, route):
        if route == "/dashboard/":
            return 200, head, b'\xff\xfe <script src="/static/a.js"></script>'
        if route == "/chatrun" or route.startswith("/api/chat") or route == "/static/chat.js":
            return 404, head, b""
        return 200, head, b"\xff ok"

    monkeypatch.setattr(m, "fetch", fake_fetch)
    rows, n = m.run(o)
    assert rows == []
    assert n == 5
